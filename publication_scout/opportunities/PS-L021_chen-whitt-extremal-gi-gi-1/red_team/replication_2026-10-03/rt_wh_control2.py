"""Second control for the root method (exercises the interior-root conditions, a > 1): compare with a plain
float64 Lindley iteration on the lattice for S2's F_B and F_u (truncated grid, many iterations)."""
from fractions import Fraction as Q
import numpy as np
from rt_steady_wh_roots import steady_moments, Fu
G = {Q(0): Q(1, 5), Q(9, 8): Q(4, 5)}
for name, F in (("F_B", {Q(1, 5): Q(5, 37), Q(9, 8): Q(32, 37)}), ("F_u", Fu(Q(1, 10), Q(6, 5)))):
    m, d = steady_moments(F, G, kmax=2); L = d["L"]
    X = {}
    for v, pv in G.items():
        for u, pu in F.items():
            k = int((v - u) * L); X[k] = X.get(k, 0) + float(pv * pu)
    N = 20000; w = np.zeros(N); w[0] = 1.0
    for _ in range(20000):
        nw = np.zeros(N)
        for x, p in X.items():
            if x >= 0:
                nw[x:] += p * w[:N - x]
            else:
                nw[0] += p * w[:-x].sum(); nw[:N + x] += p * w[-x:]
        w = nw
    j = np.arange(N) / L
    print(name, "root E[W^2]=%.12f  lindley-float E[W^2]=%.12f  mass_lost=%.1e" % (float(m[2]), (w * j ** 2).sum(), 1 - w.sum()))
