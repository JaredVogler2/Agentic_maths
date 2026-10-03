"""Red-team independent re-implementation (shares NO code with work/).
Explicit 4 directions (no e1<->e2 symmetry reduction), own eta table derived from the L edge list,
own up-set enumeration, own box iteration and exact-rational certificate.
States: index 0=00,1=10(lower only),2=01(upper only),3=11.  lower=layer0, upper=layer1.
L edges between S-neighbours u, w=u+e_i:  (u,0)-(w,0), (u,1)-(w,1), (u,1)-(w,0)  [diagonal (x,y,1)-(x+1,y,0) etc.]
Usage: python3 rt_independent_certifier.py NUM DEN
"""
import sys, math
from fractions import Fraction as F
from itertools import product

LOW = [0, 1, 0, 1]; UPP = [0, 0, 1, 1]
def adj(u, w):  # u is the smaller endpoint (w = u + e_i)
    pairs = [(0, 0), (1, 1), (1, 0)]  # (layer of u, layer of w)
    lay = lambda s, l: (LOW if l == 0 else UPP)[s]
    return int(any(lay(u, a) and lay(w, b) for a, b in pairs))
DIRS = ['+1', '+2', '-1', '-2']
def opp(d): return ('-' if d[0] == '+' else '+') + d[1]
def fac(a, b, d, obs):  # vertex state a, neighbour in direction d has state b
    e = adj(a, b) if d[0] == '+' else adj(b, a)
    return 1 if e == obs else 0

def prior(p):
    q = 1 - p
    return [q * q, p * q, q * p, p * p]

# box = list of 4 (lo,hi) of ratios x_s/x_11 ; component 3 == (1,1)
def corners(B):
    return product(*[sorted(set(iv)) for iv in B])
def msg(B, d, obs):
    vals = []
    for g in corners(B):
        m = [sum(fac(a, b, d, obs) * g[b] for b in range(4)) for a in range(4)]
        assert m[3] > 0
        vals.append([m[i] / m[3] for i in range(4)])
    return [(min(v[i] for v in vals), max(v[i] for v in vals)) for i in range(4)]
def bmul(A, B): return [(A[i][0] * B[i][0], A[i][1] * B[i][1]) for i in range(4)]
def bhull(L): return [(min(b[i][0] for b in L), max(b[i][1] for b in L)) for i in range(4)]
def inside(big, s): return all(big[i][0] <= s[i][0] and s[i][1] <= big[i][1] for i in range(4))
def pt(v): return [(v[i] / v[3], v[i] / v[3]) for i in range(4)]
ONE = [(1, 1)] * 4

def child_opts(U, P, d):
    # neighbour in direction d of v, not parent, not target: absent / rejected (fresh prior, eta=0) / accepted
    return [ONE, msg(P, d, 0), msg(U[opp(d)], d, 1)]   # child's parent (v) is in child's direction opp(d)

def kids_box(U, P, dirs):
    acc = [ONE]
    for d in dirs:
        acc = [bmul(a, o) for a in acc for o in child_opts(U, P, d)]
    return bhull(acc)

def step(U, D, DR, P, PR):
    nU = {dp: bmul(P, kids_box(U, P, [d for d in DIRS if d != dp])) for dp in DIRS}
    nD = {}
    for dp in DIRS:
        # parent w is in direction dp of v; v is in direction opp(dp) of w.  w's belief excl. v: D[(any, opp(dp))] or DR
        src = [D[(x, opp(dp))] for x in DIRS if x != opp(dp) and (x, opp(dp)) in D] + [DR[opp(dp)]]
        pm = msg(bhull(src), dp, 1)
        for dt in DIRS:
            if dt == dp: continue
            nD[(dp, dt)] = bmul(bmul(P, pm), kids_box(U, P, [d for d in DIRS if d not in (dp, dt)]))
    nDR = {dt: bmul(PR, kids_box(U, P, [d for d in DIRS if d != dt])) for dt in DIRS}
    return nU, nD, nDR

def upsets(k):
    pts = list(product((0, 1), repeat=k)); out = []
    for mask in range(1, 2 ** len(pts) - 1):
        A = {pts[i] for i in range(len(pts)) if mask >> i & 1}
        if all(tuple(1 if j == jj else x[j] for j in range(k)) in A for x in A for jj in range(k)):
            out.append(A)
    return out

def law_children(p, post, kdirs):
    pr = prior(p)
    law = {}
    tot = sum(post)
    for b in range(4):
        if post[b] == 0: continue
        pk = [sum(pr[a] * fac(b, a, d, 1) for a in range(4)) for d in kdirs]
        for x in product((0, 1), repeat=len(kdirs)):
            t = post[b] / tot
            for xi, pi in zip(x, pk): t *= pi if xi else 1 - pi
            law[x] = law.get(x, 0) + t
    return law

def dom_slack(p, law, k, ups):
    r = 1 - p; worst = None
    for A in ups:
        piA = sum(math.prod(r if xi else 1 - r for xi in x) for x in A) if not isinstance(r, F) else \
            sum((lambda x: __import__('functools').reduce(lambda s, t: s * t, [r if xi else 1 - r for xi in x], F(1)))(x) for x in A)
        s = sum(law.get(x, 0) for x in A) - piA
        worst = s if worst is None or s < worst else worst
    return worst

def run(p, exact):
    P = pt(prior(p)); pr0 = prior(p); pr0[0] = 0 * pr0[0]; PR = pt(pr0)
    U = {d: P for d in DIRS}
    # start D/DR from DR-derived values
    DR = {dt: bmul(PR, kids_box(U, P, [d for d in DIRS if d != dt])) for dt in DIRS}
    D = {}
    for it in range(400):
        nU, nD, nDR = step(U, D, DR, P, PR)
        nU = {k: bhull([U[k], nU[k]]) for k in nU}
        nD = {k: (bhull([D[k], nD[k]]) if k in D else nD[k]) for k in nD}
        nDR = {k: bhull([DR[k], nDR[k]]) for k in nDR}
        ch = max(abs(a[i][j] - b[i][j]) for dd, ee in ((U, nU), (D, nD), (DR, nDR)) for k in ee if k in dd
                 for a, b in [(dd[k], ee[k])] for i in range(4) for j in range(2)) if D else 1
        U, D, DR = nU, nD, nDR
        if ch < 1e-15 and it > 5: break
    return U, D, DR, P, PR

def certify(num, den):
    pf = num / den; p = F(num, den)
    U, D, DR, _, _ = run(pf, False)
    DEN = 2 ** 60; eps = 1e-6
    def fr(B):
        return [(F(math.floor(B[i][0] * (1 - eps) * DEN), DEN) if B[i][0] > 0 else F(0),
                 F(math.ceil(B[i][1] * (1 + eps) * DEN), DEN)) if i < 3 else (F(1), F(1)) for i in range(4)]
    U = {k: fr(v) for k, v in U.items()}; D = {k: fr(v) for k, v in D.items()}; DR = {k: fr(v) for k, v in DR.items()}
    P = pt(prior(p)); pr0 = prior(p); pr0[0] = F(0); PR = pt(pr0)
    for rnd in range(300):
        nU, nD, nDR = step(U, D, DR, P, PR)
        ok = all(inside(U[k], nU[k]) for k in U) and all(inside(D[k], nD[k]) for k in D) and \
            all(inside(DR[k], nDR[k]) for k in DR) and all(inside(U[k], P) for k in U)
        if ok: break
        def wid(a, b):  # push out by 2x the excess of the image over the box, plus tiny absolute slack
            out = []
            for i in range(4):
                if i == 3: out.append((F(1), F(1))); continue
                lo = a[i][0] if b[i][0] >= a[i][0] else max(F(0), b[i][0] - 2 * (a[i][0] - b[i][0]) - F(1, 10**12))
                hi = a[i][1] if b[i][1] <= a[i][1] else b[i][1] + 2 * (b[i][1] - a[i][1]) + F(1, 10**12)
                out.append((F(math.floor(lo * DEN), DEN), F(math.ceil(hi * DEN), DEN)))
            return out
        U = {k: wid(U[k], nU[k]) for k in U}; D = {k: wid(D[k], nD[k]) for k in D}
        DR = {k: wid(DR[k], nDR[k]) for k in DR}
    ncont = len(U) * 2 + len(D) + len(DR)
    print(f'p={num}/{den}: inflation rounds {rnd}; containment checks {ncont}; post-fixed point: {ok}')
    ups3 = upsets(3); ups4 = upsets(4)
    assert len(ups3) == 18 and len(ups4) == 166
    worst = None; n = 0; nboxes = 0
    pr = prior(p)
    for dc in DIRS:   # b2 lies in direction dc of its parent c; c lies in direction opp(dc) of b2
        src = [D[(x, dc)] for x in DIRS if x != dc] + [DR[dc]]
        for H in src:   # check each box separately (finer than hull), corners
            nboxes += 1
            for h in corners(H):
                post = [pr[b] * sum(fac(b, g, opp(dc), 1) * h[g] for g in range(4)) for b in range(4)]
                kd = [d for d in DIRS if d != opp(dc)]
                law = law_children(p, post, kd)
                s = dom_slack(p, law, 3, ups3); n += len(ups3)
                worst = s if worst is None or s < worst else worst
    law = law_children(p, pr0, DIRS)
    rs = dom_slack(p, law, 4, ups4); n += len(ups4)
    print(f'  parent boxes checked {nboxes}; domination inequalities {n}; min slack {float(worst):.6e}; root slack {float(rs):.6e}')
    good = ok and worst > 0 and rs > 0
    print(f'  INDEPENDENT CERTIFICATE p_c^site(Z^2) >= {float(1-p):.6f}: {good}')
    return good

if __name__ == '__main__':
    certify(int(sys.argv[1]), int(sys.argv[2]))
