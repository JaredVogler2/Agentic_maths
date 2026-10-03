"""A2: transient and steady-state E[W_n^k] for lattice F, G by iterating the Lindley map on an integer grid (float64).
Values are scaled by L (common denominator). W_n is stochastically increasing in n from W_0=0, so E[W_n^k] increases
to E[W^k]; we iterate until the increment is < tol and the mass beyond the grid is negligible."""
import numpy as np
from fractions import Fraction as Fr
from math import lcm
def to_int(D, L): return {int(x * L): float(p) for x, p in D.items()}
def run(F, G, ks=(1, 2, 3), nmax=200000, tol=1e-15, grid=None, record=()):
    L = 1
    for x in list(F) + list(G): L = lcm(L, Fr(x).denominator)
    Fi, Gi = to_int(F, L), to_int(G, L)
    X = {}
    for v, pv in Gi.items():
        for u, pu in Fi.items(): X[v - u] = X.get(v - u, 0) + pv * pu
    lo, hi = min(X), max(X)
    xs = np.arange(lo, hi + 1); xp = np.zeros(len(xs))
    for d, p in X.items(): xp[d - lo] += p
    N = grid or 20000
    w = np.zeros(N); w[0] = 1.0; grid_pts = np.arange(N) / L
    rec = {}; prev = None
    for n in range(1, nmax + 1):
        c = np.convolve(w, xp)  # index j corresponds to value j + lo
        new = np.zeros(N)
        new[0] = c[: -lo + 1].sum() if lo < 0 else 0.0
        seg = c[-lo + 1: -lo + N] if lo < 0 else None
        new[1: 1 + len(seg)] = seg
        lost = 1 - new.sum(); w = new
        if n in record: rec[n] = {k: float(w @ grid_pts ** k) for k in ks}
        m = float(w @ grid_pts ** 2)
        if prev is not None and abs(m - prev) < tol * max(1, m) and n > 100: break
        prev = m
    return n, lost, {k: float(w @ grid_pts ** k) for k in ks}, rec
if __name__ == "__main__":
    c2, rho = Fr(1, 10), Fr(9, 10)
    F = {Fr(2, 5): Fr(5, 23), Fr(7, 6): Fr(18, 23)}; G = {Fr(0): Fr(1, 5), Fr(9, 8): Fr(4, 5)}
    F0 = {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}; M = Fr(7, 6)
    Fu = {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
    rec = (1, 2, 3, 4, 5, 10, 20, 50, 100, 1000)
    for name, FF in (("F", F), ("F0", F0), ("Fu", Fu)):
        n, lost, m, r = run(FF, G, record=rec)
        print(name, "iters", n, "lost", lost, "steady", m)
        for k in sorted(r): print("   n", k, r[k])
