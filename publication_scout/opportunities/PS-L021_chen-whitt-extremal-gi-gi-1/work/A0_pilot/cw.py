"""Pilot: Chen-Whitt display (1), line 1, k >= 2, finite n, exact rational arithmetic.
W_0 = 0, W_{i+1} = (W_i + V_i - U_i)^+ ; distributions are dicts value -> prob (Fractions)."""
from fractions import Fraction as Fr
import random, sys, itertools
def lindley_moment(F, G, n, k):
    W = {Fr(0): Fr(1)}
    D = {}
    for v, pv in G.items():
        for u, pu in F.items():
            D[v - u] = D.get(v - u, 0) + pv * pu
    for _ in range(n):
        N = {}
        for w, pw in W.items():
            for d, pd in D.items():
                x = w + d
                if x < 0: x = Fr(0)
                N[x] = N.get(x, 0) + pw * pd
        W = N
    return sum(p * w ** k for w, p in W.items())
def F0(c2): return {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def moments(F): return sum(p for p in F.values()), sum(p * x for x, p in F.items()), sum(p * x * x for x, p in F.items())
def three_point(c2, M, rng, den=12):
    """random 3-point law on [0,M] with mean 1, second moment 1+c2 (solve for probabilities given support)."""
    for _ in range(200):
        xs = sorted({Fr(rng.randint(0, int(M * den)), den) for _ in range(3)})
        if len(xs) < 3: continue
        # solve p1+p2+p3=1, sum p x = 1, sum p x^2 = 1+c2
        a = [[Fr(1)] * 3, xs, [x * x for x in xs]]; b = [Fr(1), Fr(1), 1 + c2]
        # Cramer's rule
        def det(m): return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
        D0 = det(a)
        if D0 == 0: continue
        ps = []
        for j in range(3):
            mj = [row[:] for row in a]
            for i in range(3): mj[i][j] = b[i]
            ps.append(det(mj) / D0)
        if all(p > 0 for p in ps): return dict(zip(xs, ps))
    return None
if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    k = 2; found = 0; tests = 0
    for trial in range(int(sys.argv[2]) if len(sys.argv) > 2 else 300):
        c2 = rng.choice([Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(3)])
        M = 1 + c2 + rng.choice([Fr(1, 2), Fr(1), Fr(2), Fr(3)])
        F = three_point(c2, M, rng)
        if F is None: continue
        rho = rng.choice([Fr(1, 2), Fr(7, 10), Fr(9, 10)])
        # service: random 2- or 3-point law with mean rho (any variance)
        vs = sorted({Fr(rng.randint(0, 30), 10) for _ in range(rng.choice([2, 3]))})
        if len(vs) < 2 or vs[0] >= rho or vs[-1] <= rho: continue
        # probabilities: choose random weights then fix mean by mixing endpoints
        w = [Fr(rng.randint(1, 9)) for _ in vs]; s = sum(w); w = [x / s for x in w]
        mean = sum(p * v for p, v in zip(w, vs))
        # adjust via mixing with a 2-point law on endpoints having mean rho
        lo, hi = vs[0], vs[-1]; q = (rho - lo) / (hi - lo)
        t = Fr(1, 2); G = {}
        for p, v in zip(w, vs): G[v] = G.get(v, 0) + t * p
        # correct mean: need t*mean + (1-t)*m2 = rho with m2 from endpoints mixture weights r
        m2 = (rho - t * mean) / (1 - t)
        if not (lo <= m2 <= hi): continue
        r = (m2 - lo) / (hi - lo)
        G[lo] += (1 - t) * (1 - r); G[hi] += (1 - t) * r
        assert moments(F)[1] == 1 and moments(F)[2] == 1 + c2 and sum(G.values()) == 1 and sum(p*v for v,p in G.items()) == rho
        for n in (1, 2, 3, 4):
            tests += 1
            eF = lindley_moment(F, G, n, k); e0 = lindley_moment(F0(c2), G, n, k); eu = lindley_moment(Fu(c2, M), G, n, k)
            if eF > e0 or eF < eu:
                found += 1
                print(f"VIOLATION n={n} k={k} c2={c2} M={M} rho={rho} F={F} G={G} E_F={float(eF):.6f} E_F0={float(e0):.6f} E_Fu={float(eu):.6f}", flush=True)
    print("tests", tests, "violations", found)
