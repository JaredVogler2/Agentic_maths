"""Independent re-check of candidate violations: (1) exact Fractions via Lindley recursion (cw_lattice.exact_moment);
(2) brute force over all (U_0..U_{n-1}, V_0..V_{n-1}) paths with W_n = max(0, max_k sum_{i>=n-k} (V_i - U_i)) —
written from scratch, not using the recursion."""
import itertools, random, sys
from fractions import Fraction as Fr
from cw_lattice import F0, Fu, exact_moment
from cw_search import three_point, scaled

def brute(F, G, n, k):
    tot = Fr(0)
    Fi = list(F.items()); Gi = list(G.items())
    for us in itertools.product(Fi, repeat=n):
        for vs in itertools.product(Gi, repeat=n):
            p = Fr(1); x = []
            for (u, pu), (v, pv) in zip(us, vs):
                p *= pu * pv; x.append(v - u)
            # W_n = max over j of sum_{i=j}^{n-1} x_i (j = n gives the empty sum 0)
            best = Fr(0); s = Fr(0)
            for i in range(n - 1, -1, -1):
                s += x[i]; best = max(best, s)
            tot += p * best ** k
    return tot

def moments(D):
    m0 = sum(D.values()); m1 = sum(p * x for x, p in D.items()); m2 = sum(p * x * x for x, p in D.items())
    return m0, m1, m2

rng = random.Random(1); q = 12; shown = 0
for t in range(400):
    ca2 = Fr(rng.randint(1, 12), 4); Ma = 1 + ca2 + Fr(rng.randint(1, 16), 4)
    grid = [Fr(i, q) for i in range(0, int(Ma * q) + 1)]
    F = None
    for _ in range(50):
        xs = sorted(rng.sample(grid, 3)); F = three_point(xs, ca2)
        if F: break
    if not F: continue
    rho = Fr(rng.randint(3, 11), 12)
    cs2 = Fr(rng.randint(1, 12), 4); Ms = 1 + cs2 + Fr(rng.randint(1, 16), 4)
    G = None
    gridG = [Fr(i, q) for i in range(0, int(rho * Ms * q) + 1)]
    for _ in range(50):
        xs = sorted(rng.sample(gridG, 3)); Gs = three_point([x / rho for x in xs], cs2)
        if Gs: G = scaled(Gs, rho); break
    if not G: continue
    G0 = scaled(F0(cs2), rho); Gu = scaled(Fu(cs2, Ms), rho)
    for fname, FF in (("F", F), ("F0", F0(ca2)), ("Fu", Fu(ca2, Ma))):
        a = exact_moment(FF, G0, 2, 2); b = exact_moment(FF, G, 2, 2); c = exact_moment(FF, Gu, 2, 2)
        if b < a:
            ab = brute(FF, G0, 2, 2); bb = brute(FF, G, 2, 2)
            print(f"t={t} F-choice={fname} n=2 k=2  E[W(F,G0)^2]={float(a):.6f} (brute {float(ab):.6f})  E[W(F,G)^2]={float(b):.6f} (brute {float(bb):.6f})  E[W(F,Gu)^2]={float(c):.6f}")
            print("   F =", {str(x): str(p) for x, p in FF.items()}, "moments", [str(v) for v in moments(FF)])
            print("   G =", {str(x): str(p) for x, p in G.items()}, "moments", [str(v) for v in moments(G)], "rho", rho, "cs2", cs2, "Ms", Ms)
            print("   G0=", {str(x): str(p) for x, p in G0.items()}, "moments", [str(v) for v in moments(G0)])
            print("   Gu=", {str(x): str(p) for x, p in Gu.items()}, "moments", [str(v) for v in moments(Gu)])
            shown += 1
            break
    if shown >= 3: break
