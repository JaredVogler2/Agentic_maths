"""Float check of the steady-state (n -> infinity) second moment for the t=6 example (case (b), F = Fu).
Iterates the lattice Lindley recursion until E[W_n^2] stabilises. Exploratory (not rigorous)."""
import numpy as np
from fractions import Fraction as Fr
from cw_lattice import F0, Fu
def stationary_moments(F, G, q, nmax=200000, tol=1e-13, cap=None):
    vmax = max(G); umax = max(F)
    lo = -int(round(umax * q)); hi = int(round(vmax * q))
    d = np.zeros(hi - lo + 1)
    for v, pv in G.items():
        for u, pu in F.items():
            d[int(round((v - u) * q)) - lo] += float(pv * pu)
    size = cap or 4000 * q
    w = np.zeros(size); w[0] = 1.0; grid = np.arange(size) / q; prev = None
    for n in range(1, nmax + 1):
        c = np.convolve(w, d)
        neg = c[:-lo].sum(); pos = c[-lo:]
        w = np.zeros(size); m = min(len(pos), size); w[:m] = pos[:m]; w[0] += neg
        if n % 500 == 0:
            m2 = (w * grid ** 2).sum()
            if prev is not None and abs(m2 - prev) < tol * max(1, m2): return n, (w * grid).sum(), m2, w[-q:].sum()
            prev = m2
    return nmax, (w * grid).sum(), (w * grid ** 2).sum(), w[-q:].sum()
F = Fu(Fr(2), Fr(13, 4))
G = {Fr(1, 12): Fr(107, 156), Fr(13, 6): Fr(17, 56), Fr(10, 3): Fr(23, 2184)}
rho = Fr(3, 4); cs2 = Fr(7, 4); Ms = Fr(11, 2)
G0 = {rho * x: p for x, p in F0(cs2).items()}; Gu = {rho * x: p for x, p in Fu(cs2, Ms).items()}
import math
L = 1
for D in (F, G, G0, Gu):
    for x in D: L = L * x.denominator // math.gcd(L, x.denominator)
print("lattice q =", L)
for name, GG in (("G0", G0), ("G", G), ("Gu", Gu)):
    n, m1, m2, tail = stationary_moments(F, GG, L, cap=600 * L)
    print(f"F=Fu, {name}: iterations {n}, E[W]={m1:.8f}, E[W^2]={m2:.8f}, mass in last cell {tail:.2e}")
