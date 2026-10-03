"""Exact grid search for violations of the LOWER side E[W_n(F_u,G)^k] <= E[W_n(F,G)^k], n=2,3, k=2..4.
F: two-point (lower point a) or three-point on grid; F_u for M > max supp F; G two-point."""
from fractions import Fraction as Fr
from exact import *
import json, sys
res = []
for c2 in [Fr(1, 10), Fr(1, 4), Fr(1, 2), Fr(1)]:
    for rho in [Fr(1, 2), Fr(9, 10), Fr(19, 20)]:
        for g1f in [Fr(0), Fr(1, 10), Fr(1, 2)]:
            for g2f in [Fr(11, 10), Fr(5, 4), Fr(3, 2), Fr(2), Fr(4)]:
                g1, g2 = g1f * rho, g2f * rho; q = (rho - g1) / (g2 - g1); G = {g1: 1 - q, g2: q}
                for Mx in [Fr(1, 10), Fr(3, 10), Fr(1), Fr(3)]:
                    M = 1 + c2 + Mx; fu = Fu(c2, M)
                    for n in (2, 3):
                        for k in (2, 3, 4):
                            eu = moment_A(fu, G, n, k)
                            au = 1 - c2 / (M - 1)
                            for t in [Fr(i, 10) for i in range(1, 10)]:
                                F = two_point(c2, t * au)
                                eF = moment_A(F, G, n, k)
                                if eF < eu: res.append(dict(rel=float(1 - eF / eu), n=n, k=k, c2=str(c2), M=str(M), rho=str(rho), a=str(t * au), G={str(x): str(p) for x, p in G.items()}))
res.sort(key=lambda r: -r["rel"]); print(len(res))
import collections; print(collections.Counter((r["n"], r["k"]) for r in res))
for r in res[:8]: print(json.dumps(r))
