#!/usr/bin/env python3
"""Red-team check of the discovery's ring controls via the closed-form circulant spectrum (no matrices):
C_n(1..k) with q-twisted state theta_j = 2 pi q j / n is an exact equilibrium (by symmetry j -> -j around each
vertex), and its Hessian is circulant with eigenvalues
   lam_m = sum_{s=1..k} 2 cos(2 pi q s / n) (1 - cos(2 pi m s / n)),  m = 0..n-1  (lam_0 = 0, rotation).
Strict stability on 1-perp  <=>  lam_m > 0 for m = 1..n-1, checked in interval arithmetic (mpmath.iv)."""
import json, os
from fractions import Fraction as Fr
from mpmath import iv
iv.dps = 30
def ring(n, k, q=1):
    lam = []
    for m in range(1, n):
        s_ = iv.mpf(0)
        for s in range(1, k + 1):
            s_ += 2 * iv.cos(2 * iv.pi * q * s / n) * (1 - iv.cos(2 * iv.pi * m * s / n))
        lam.append(s_)
    pos = all(l.a > 0 for l in lam)
    neg = any(l.b < 0 for l in lam)
    delta = 2 * k
    return dict(n=n, k=k, q=q, delta=delta, mu_dnm1=float(Fr(delta, n - 1)), mu_d1n=float(Fr(delta + 1, n)),
                certified_stable=pos, certified_unstable=neg, min_eig_lower=float(min(l.a for l in lam)))
cases = [((100, 30), True), ((200, 67), True), ((100, 35), False), ((100, 34), None), ((50, 17), None)]
out = []
for (n, k), exp in cases:
    r = ring(n, k); r["expect_stable"] = exp
    r["pass"] = None if exp is None else (r["certified_stable"] if exp else r["certified_unstable"])
    out.append(r); print(r)
assert out
print("checked", len(out), "rings")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rt_rings_results.json"), "w"), indent=1)
