"""Red-team checks of F10 / COMBINED_THEOREM Thm 4 with the independent DP rt10_dp.py.
Usage: python3 rt10_check.py NSETS N NCLOSED SEED [proc_index nprocs]
Formulas below are re-typed from the F10 claim text, not imported."""
import sys, random
from math import comb
from gmpy2 import mpq
from rt10_dp import solve, gain_table, expect_after

def L(n1, a, b):  # type-1 coefficient (F10 sA.2)
    s = mpq(0)
    for j in range(n1):
        pr = mpq(1)
        for i in range(j+1, n1+1): pr *= mpq(i)/(i+b)
        s += a/(a+j)*pr
    return s
def g(k, b): return sum((b/(b+j) for j in range(k)), mpq(0))
def L1(k, a): return sum((a/(a+j) for j in range(k)), mpq(0))
def poch(x, q):
    r = mpq(1)
    for i in range(q): r *= x+i
    return r
def betabin(m, a, k):  # law of Bin(m, P_k), P_k ~ Beta(a,k); P_0 = 1
    if k == 0: return [mpq(0)]*m + [mpq(1)]
    return [comb(m, j)*poch(a, j)*poch(mpq(k), m-j)/poch(a+k, m) for j in range(m+1)]
def Egbin(m, a, k, b): return sum((p*g(j, b) for j, p in enumerate(betabin(m, a, k))), mpq(0))
def Ep(t, r, b):  # E p^t (1-p)^r, p ~ Beta(b,1)
    d = mpq(1)
    for i in range(r+1): d *= b+t+i
    return b*poch(mpq(1), r)/d
def B_closed(n1, n2, a, b):
    # 1 + E g(Bin(n2-1, p P_K1)) - E g(Bin(n2, P_n1)); Bin(m, pP) = Bin(Bin(m,p), P) (positive sums)
    m = n2-1; t = mpq(0)
    for k in range(n1+1):
        for i in range(m+1):
            w = comb(n1, k)*comb(m, i)*Ep(k+i, n1-k+m-i, b)
            t += w*Egbin(i, a, k, b)
    return 1 + t - Egbin(n2, a, n1, b)
def X_edge(nmax, a, b):  # F07/F08 edge-A sequence
    Ls = [mpq(0)]; U = {1: mpq(0)}; X = {}
    for n in range(1, nmax+1):
        Ls.append(n*(Ls[n-1] + b/(b+n-1))/(n+a))
        if n >= 2: U[n] = ((n-1)*U[n-1] + b*Ls[n-1])/(n+b)
        X[n] = (b+1)*(Ls[n] - U[n])
    return X

def rand_rat(rng):
    p, q = rng.randint(1, 60), rng.randint(1, 60)
    return mpq(p, q)

def one_set(idx, N, NC, rng, stats, out):
    while True:
        gam = rng.choice([mpq(1), mpq(1, 7), mpq(3, 2), mpq(5), mpq(2, 9), mpq(13, 4)])
        a, b = rand_rat(rng), rand_rat(rng)
        if idx % 10 == 0: b = a + mpq(1, 1000)*(1 if rng.random() < .5 else -1)  # near-tie a ~ b
        if idx % 10 == 1: b = a + 1 if rng.random() < .5 else a - 1 if a > 1 else a + 2
        if b > 0 and a != b: break
    mu1, mu2 = a*gam, b*gam
    c0, c1 = b/a, (b+1)/(a+1); rC = max(c0, c1)
    # SP1 evaluation, separately for w=(1,0) and (0,1): G = w1 A - w2 B
    VA, A1, A2 = solve(mu1, mu2, gam, gam, mpq(1), mpq(0), N, N, 'sp1')
    VB, B1, B2 = solve(mu1, mu2, gam, gam, mpq(0), mpq(1), N, N, 'sp1')
    GA = gain_table(VA, A1, A2, mpq(1), mpq(0), N, N)
    GB = gain_table(VB, B1, B2, mpq(0), mpq(1), N, N)
    Ltab = [None] + [L(n, a, b) for n in range(1, N+1)]
    for (n1, n2), v in GA.items():
        stats['A=L'] += 1
        if v != Ltab[n1]: stats['A=L FAIL'] += 1
    # Beta law: V_SP1 = w1 L1(n1) + w2 E g(Bin(n2, P_n1)) (all mixed moments), small box
    for n1 in range(NC+1):
        for n2 in range(NC+1):
            stats['Vsp1 closed'] += 1
            if VA[n1][n2] != L1(n1, a) or VB[n1][n2] != Egbin(n2, a, n1, b): stats['Vsp1 closed FAIL'] += 1
            if n1 >= 1 and n2 >= 1:
                stats['B closed'] += 1
                if -GB[(n1, n2)] != B_closed(n1, n2, a, b): stats['B closed FAIL'] += 1
                # negative control: perturbed Beta law a -> a+1/10
                stats['NC beta-perturbed'] += 1
                if -GB[(n1, n2)] == B_closed(n1, n2, a+mpq(1, 10), b): stats['NC beta-perturbed UNEXPECTED MATCH'] += 1
    # P(K1 <= j) after a type-2 service from n1 type-1 waiting (F04 Lemma B form)
    for n1 in range(1, NC+1):
        for j in range(n1):
            f = [[mpq(1) if k <= j else mpq(0)] for k in range(n1+1)]
            E = expect_after(f, mu2, gam, gam, n1, 0)
            pr = mpq(1)
            for i in range(j+1, n1+1): pr *= mpq(i)/(i+b)
            stats['P(K<=j)'] += 1
            if E[n1][0] != pr: stats['P(K<=j) FAIL'] += 1
    # T, Lemma M, betweenness, edges
    T = {m: -GB[m]/Ltab[m[0]] for m in GA}
    lo, hi = min(c0, c1), max(c0, c1)
    sgn = 1 if a > b else -1  # M: decreasing in n2 if a > b
    Xs = X_edge(N, a, b)
    for n1 in range(1, N+1):
        Q = (a+n1)*Ltab[n1]/n1
        stats['edgeB T=1/Q'] += 1
        if T[(n1, 1)] != 1/Q: stats['edgeB T=1/Q FAIL'] += 1
        for n2 in range(1, N+1):
            t = T[(n1, n2)]
            if n1 == 1:
                stats['edgeA T=X'] += 1
                if t != Xs[n2]: stats['edgeA T=X FAIL'] += 1
            stats['between'] += 1
            if (n1, n2) == (1, 1):
                if t != c1: stats['T(1,1)!=c1'] += 1
            elif not (lo < t < hi): stats['between FAIL'] += 1
            if n2 >= 2:
                stats['M'] += 1
                if not (sgn*(T[(n1, n2-1)] - t) > 0): stats['M FAIL'] += 1
            if n1 >= 2:
                stats['n1-mono (N1)'] += 1
                if not (sgn*(T[(n1-1, n2)] - t) > 0) and not (sgn*(t - T[(n1-1, n2)]) > 0): pass
    # N1 control: is T monotone in n1 (either direction, uniformly) for this set?
    inc = all(T[(n1, n2)] >= T[(n1-1, n2)] for n1 in range(2, N+1) for n2 in range(1, N+1))
    dec = all(T[(n1, n2)] <= T[(n1-1, n2)] for n1 in range(2, N+1) for n2 in range(1, N+1))
    stats['sets'] += 1
    if not (inc or dec): stats['sets with T non-monotone in n1 (N1 control)'] += 1
    rsup = max(T.values())
    if rsup > rC: stats['sup T (box) > max(c0,c1)  COUNTEREXAMPLE'] += 1
    # Equivalence: SP1 optimal everywhere in box <=> G>=0 in box <=> r >= max T
    eps = rsup/10**9
    for tag, r in (('rC', rC), ('rsup', rsup), ('rsup-eps', rsup-eps), ('rC*0.97', rC*mpq(97, 100))):
        w1, w2 = r, mpq(1)
        R, C1, C2 = solve(mu1, mu2, gam, gam, w1, w2, N, N, 'opt')
        Gm = {m: w1*GA[m] - w2*(-GB[m]) for m in GA}
        V = [[w1*VA[i][j] + w2*VB[i][j] for j in range(N+1)] for i in range(N+1)]
        allopt = all(R[i][j] == V[i][j] for i in range(N+1) for j in range(N+1))
        allG = all(v >= 0 for v in Gm.values())
        stats[f'equiv[{tag}]'] += 1
        if allopt != allG or allG != (r >= rsup): stats[f'equiv[{tag}] FAIL'] += 1
        if tag in ('rC', 'rsup') and not allopt: stats[f'SP1 not optimal at {tag}'] += 1
        if tag == 'rsup-eps' and allopt: stats['rsup-eps still optimal (bad)'] += 1
        # statewise: G(m)<0 => R>V; G>=0 on downward box of m => R(m)=V(m)
        okbelow = [[True]*(N+1) for _ in range(N+1)]
        for i in range(N+1):
            for j in range(N+1):
                here = Gm.get((i, j), mpq(0)) >= 0
                ok = here and (okbelow[i-1][j] if i else True) and (okbelow[i][j-1] if j else True)
                okbelow[i][j] = ok
                stats['statewise'] += 1
                if (i, j) in Gm and Gm[(i, j)] < 0 and not R[i][j] > V[i][j]: stats['statewise FAIL (G<0 but R=V)'] += 1
                if ok and R[i][j] != V[i][j]: stats['statewise FAIL (G>=0 below but R>V)'] += 1
        if tag == 'rC':
            # Delta (optimal continuation) = G where SP1 optimal below; Delta >= 0
            Dopt = gain_table(R, C1, C2, w1, w2, N, N)
            for m, v in Dopt.items():
                stats['Delta_opt>=0 under (C)'] += 1
                if v < 0: stats['Delta_opt<0 under (C) COUNTEREXAMPLE'] += 1
            # D12 identity: G = D12 + E[G(K); K1,K2>=1], K after one type-1 service
            # (reuse SP1 continuation tables of value V)
            CV2 = [[w1*A2[i][j] + w2*B2[i][j] for j in range(N+1)] for i in range(N+1)]
            f = [[(w2 + CV2[i][j-1]) if (i >= 1 and j >= 1) else V[i][j] for j in range(N+1)] for i in range(N+1)]
            h = [[Gm[(i, j)] if (i >= 1 and j >= 1) else mpq(0) for j in range(N+1)] for i in range(N+1)]
            E1f = expect_after(f, mu1, gam, gam, N, N)
            E1h = expect_after(h, mu1, gam, gam, N, N)
            E2h = expect_after(h, mu2, gam, gam, N, N)
            for (n1, n2), G in Gm.items():
                V12 = w1 + E1f[n1-1][n2]
                Vdev = w2 + CV2[n1][n2-1]
                D12 = V12 - Vdev
                stats['D12 identity'] += 1
                if G != D12 + E1h[n1-1][n2]: stats['D12 identity FAIL'] += 1
                # negative control: K after a type-2 service instead
                if G == D12 + E2h[n1-1][n2] and E1h[n1-1][n2] != E2h[n1-1][n2]: stats['NC D12 wrong-K UNEXPECTED MATCH'] += 1
                if a > b:
                    stats['D12>=0 (a>b, r=rC)'] += 1
                    if D12 < 0: stats['D12<0 (a>b) FAIL'] += 1
    out.append((str(a), str(b), str(gam), float(rsup), float(rC)))

if __name__ == '__main__':
    from collections import Counter
    nsets, N, NC, seed = map(int, sys.argv[1:5])
    pi, npr = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 1)
    rng = random.Random(seed); stats = Counter(); out = []
    for idx in range(nsets):
        st = rng.getstate(); r2 = random.Random(seed*100003 + idx)
        if idx % npr == pi: one_set(idx, N, NC, r2, stats, out)
    for k in sorted(stats): print(f'{k}: {stats[k]}')
    for o in out: print('set', *o)
