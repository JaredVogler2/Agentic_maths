"""Exact grid search, n = 2, k = 2: F two-point in P_2(1,c2,[0,M]) (lower point a), G two-point with mean rho."""
from fractions import Fraction as Fr
from exact import *
import sys
res = []
for c2 in [Fr(1, 10), Fr(1, 4), Fr(1, 2), Fr(1)]:
    for rho in [Fr(1, 2), Fr(9, 10)]:
        for g1 in [Fr(i, 10) for i in range(0, 9)]:
            g1 = g1 * rho
            for g2m in [Fr(11, 10), Fr(5, 4), Fr(3, 2), Fr(2), Fr(3), Fr(5)]:
                g2 = g2m * rho; q = (rho - g1) / (g2 - g1); G = {g1: 1 - q, g2: q} if g1 != g2 else {rho: Fr(1)}
                e0 = moment_A(F0(c2), G, 2, 2)
                for a in [Fr(i, 20) for i in range(1, 20)]:
                    if a >= 1: continue
                    F = two_point(c2, a); M = max(F)
                    eF = moment_A(F, G, 2, 2); eu = moment_A(Fu(c2, M), G, 2, 2)
                    if eF > e0: res.append(("upper", float(eF / e0 - 1), c2, rho, a, G))
                    if eF < eu: res.append(("lower", float(1 - eF / eu), c2, rho, a, G))
res.sort(key=lambda r: -r[1]); print(len(res))
for r in res[:10]: print(r)
