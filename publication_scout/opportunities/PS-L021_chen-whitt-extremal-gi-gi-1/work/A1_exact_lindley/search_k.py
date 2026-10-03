"""Exact grid search over two-point F (lower point a; includes F_u when M = upper point) and two-point G,
n in {2,3}, k in {2,3,4}: records exact violations of either side of line 1 of display (1)."""
from fractions import Fraction as Fr
from exact import *
import sys, json
K = [int(x) for x in sys.argv[1].split(",")]; NS = [int(x) for x in sys.argv[2].split(",")]
res = []
for c2 in [Fr(1, 20), Fr(1, 10), Fr(1, 4), Fr(1, 2), Fr(1), Fr(2)]:
    for rho in [Fr(1, 2), Fr(4, 5), Fr(9, 10), Fr(19, 20)]:
        for g1f in [Fr(0), Fr(1, 10), Fr(1, 4), Fr(1, 2)]:
            for g2f in [Fr(21, 20), Fr(11, 10), Fr(5, 4), Fr(3, 2), Fr(2), Fr(4)]:
                g1, g2 = g1f * rho, g2f * rho; q = (rho - g1) / (g2 - g1); G = {g1: 1 - q, g2: q}
                for n in NS:
                    for k in K:
                        e0 = moment_A(F0(c2), G, n, k)
                        for a in [Fr(i, 10) for i in range(1, 10)]:
                            F = two_point(c2, a); M = max(F)
                            eF = moment_A(F, G, n, k)
                            if eF > e0: res.append(dict(side="upper(F=F_u with M=max supp)", rel=float(eF / e0 - 1), n=n, k=k, c2=str(c2), rho=str(rho), a=str(a), G={str(x): str(p) for x, p in G.items()}))
res.sort(key=lambda r: -r["rel"]); print(len(res))
for r in res[:8]: print(json.dumps(r))
