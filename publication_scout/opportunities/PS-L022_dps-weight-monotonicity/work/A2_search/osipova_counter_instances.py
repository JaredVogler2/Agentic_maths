#!/usr/bin/env python3
"""F02: exact instances where Osipova's sufficient condition (y_1 >= y_2 >= y_3) fails while the Kim-Kim derivatives
are positive.  Exact rationals."""
import sys, os
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "A1_exact_fmi"))
from exact_point import exact_derivs

cases = [
    ("tie mu1 = mu2", [Fr(1, 10), Fr(3, 10), Fr(1, 10)], [Fr(1), Fr(1), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 4)]),
    ("equal arrival rates (Osipova's setting), tie", [Fr(1, 5), Fr(1, 5), Fr(1, 5)], [Fr(1), Fr(1), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 4)]),
    ("strict mu1 > mu2", [Fr(1, 10), Fr(3, 10), Fr(1, 10)], [Fr(1), Fr(99, 100), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 2)]),
]
n = 0
for name, lam, mu, g in cases:
    rho = sum(l / m for l, m in zip(lam, mu))
    EN, T, y, D = exact_derivs(lam, mu, g)
    print(f"{name}: lam={[str(x) for x in lam]} mu={[str(x) for x in mu]} g={[str(x) for x in g]} rho={rho}")
    print(f"   y1 - y2 = {y[0] - y[1]}  (= {float(y[0] - y[1]):.6g})   y2 - y3 = {float(y[1] - y[2]):.6g}")
    print(f"   dE/dx1 = {float(D[0]):.6g}  dE/dx2 = {float(D[1]):.6g}  (exact signs {[(d > 0) - (d < 0) for d in D]})")
    assert y[0] < y[1] and all(d > 0 for d in D)
    n += 1
print(f"{n} exact instances: y non-monotone (Osipova Lemma 7-8 route inapplicable) but both KK derivatives > 0")
