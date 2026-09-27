"""Randomised lattice search for violations of display (1), lines 1 and 2, k in {2,3}, n in {1..N}."""
import random, sys, time, json
from fractions import Fraction as Fr
from cw_lattice import F0, Fu, exact_moment, lattice_moments

def three_point(xs, c2):
    """probabilities of a law on support xs (3 points) with mean 1 and 2nd moment 1+c2; None if infeasible."""
    x1, x2, x3 = xs
    # solve [1 1 1; x1 x2 x3; x1^2 x2^2 x3^2] p = [1, 1, 1+c2]
    import itertools
    A = [[Fr(1), Fr(1), Fr(1)], [x1, x2, x3], [x1 * x1, x2 * x2, x3 * x3]]; b = [Fr(1), Fr(1), 1 + c2]
    def det(m): return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
    D0 = det(A)
    if D0 == 0: return None
    ps = []
    for j in range(3):
        mj = [row[:] for row in A]
        for i in range(3): mj[i][j] = b[i]
        ps.append(det(mj) / D0)
    if min(ps) <= 0: return None
    return dict(zip(xs, ps))

def scaled(F, rho):
    return {rho * x: p for x, p in F.items()}

def main(seed, trials, q=12, N=8):
    rng = random.Random(seed); t0 = time.time(); found = []; checked = 0
    for t in range(trials):
        ca2 = Fr(rng.randint(1, 12), 4); Ma = 1 + ca2 + Fr(rng.randint(1, 16), 4)
        # F: random 3-point law in P2(1, ca2, [0, Ma]) on the lattice 1/q
        grid = [Fr(i, q) for i in range(0, int(Ma * q) + 1)]
        F = None
        for _ in range(50):
            xs = sorted(rng.sample(grid, 3)); F = three_point(xs, ca2)
            if F: break
        if not F: continue
        rho = Fr(rng.randint(3, 11), 12)
        cs2 = Fr(rng.randint(1, 12), 4); Ms = 1 + cs2 + Fr(rng.randint(1, 16), 4)
        # G: random 3-point law with mean rho and scv cs2 on [0, rho*Ms] (for line 2), also used as "any G" in line 1
        G = None
        gridG = [Fr(i, q) for i in range(0, int(rho * Ms * q) + 1)]
        for _ in range(50):
            xs = sorted(rng.sample(gridG, 3))
            Gs = three_point([x / rho for x in xs], cs2)
            if Gs: G = scaled(Gs, rho); break
        if not G: continue
        # lattice requirement: all atoms multiples of 1/q -> choose ca2, Ma, rho so F0, Fu atoms are on the lattice; skip otherwise
        cands = {"F": F, "F0": F0(ca2), "Fu": Fu(ca2, Ma)}
        gc = {"G": G, "G0": scaled(F0(cs2), rho), "Gu": scaled(Fu(cs2, Ms), rho)}
        allpts = [x for d in list(cands.values()) + list(gc.values()) for x in d]
        L = 1
        for x in allpts: L = L * x.denominator // __import__("math").gcd(L, x.denominator)
        if L > 240: continue
        n_list = list(range(1, N + 1)); k_list = [2, 3]
        val = {}
        for fn, FF in cands.items():
            for gn, GG in gc.items():
                val[(fn, gn)] = lattice_moments(FF, GG, n_list, k_list, L)
        checked += 1
        for n in n_list:
            for k in k_list:
                # line 1: E[W(Fu,G)] <= E[W(F,G)] <= E[W(F0,G)] for G in {G, G0, Gu}
                for gn in gc:
                    a, b, c = val[("Fu", gn)][(n, k)], val[("F", gn)][(n, k)], val[("F0", gn)][(n, k)]
                    tol = 1e-9 * max(1.0, abs(c))
                    if b > c + tol or b < a - tol:
                        found.append(("line1", n, k, gn, a, b, c, ca2, Ma, rho, cs2, Ms, F, G))
                # line 2: E[W(F,G0)] <= E[W(F,G)] <= E[W(F,Gu)] for F in {F, F0, Fu}
                for fn in cands:
                    a, b, c = val[(fn, "G0")][(n, k)], val[(fn, "G")][(n, k)], val[(fn, "Gu")][(n, k)]
                    tol = 1e-9 * max(1.0, abs(c))
                    if b > c + tol or b < a - tol:
                        found.append(("line2", n, k, fn, a, b, c, ca2, Ma, rho, cs2, Ms, F, G))
    print(f"seed {seed}: parameter sets checked {checked}, float violations {len(found)}, time {time.time()-t0:.1f}s")
    for f in found[:10]:
        print("  ", f[:7], "ca2", f[7], "Ma", f[8], "rho", f[9], "cs2", f[10], "Ms", f[11])
    return found

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
