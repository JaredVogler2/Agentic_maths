#!/usr/bin/env python3
"""Check the general-rate edge-B formula (any mu_i, gamma_i, w_i) against the exact DP:
while SP1 is optimal at (k,1) for all k < n,
   Delta(n,1) = w1 L(n; mu1/g1, mu2/g1) - w2 [1 - psi(n-1)],  psi(n-1) = prod_{i=0}^{n-1} (mu1 + i g1)/(mu1 + i g1 + g2),
where L(n; a, al) = sum_{j<n} (a/(a+j)) prod_{i=j+1}^{n} i/(i+al).
Usage: python3 edgeB_general.py"""
import random, sys
from fractions import Fraction as Fr
sys.path.insert(0, "../A1_exact_dp")
from clearing_dp import solve_exact
from strip_formulas import L_seq

def edgeB(p, N):
    mu1, mu2, g1, g2, w1, w2 = p
    L = L_seq(N, mu1 / g1, mu2 / g1)
    out, psi = {}, Fr(1)
    for n in range(1, N + 1):
        psi *= (mu1 + (n - 1) * g1) / (mu1 + (n - 1) * g1 + g2)
        out[n] = w1 * L[n] - w2 * (1 - psi)
    return out

rng = random.Random(7)
pts = [tuple(Fr(x) for x in ("0.3900", "0.3413", "0.7804", "0.6238", "0.7225", "0.8112"))]  # Table 1 row 3
pts += [tuple(Fr(rng.randint(1, 9), rng.randint(1, 6)) for _ in range(6)) for _ in range(40)]
checked = 0
for p in pts:
    N = 15
    D = solve_exact(tuple("%d/%d" % (x.numerator, x.denominator) for x in p), N, 1)["Delta"]
    F = edgeB(p, N)
    for n in range(1, N + 1):
        assert Fr(int(D[(n, 1)].numerator), int(D[(n, 1)].denominator)) == F[n], (p, n)
        checked += 1
        if D[(n, 1)] < 0:
            break  # formula only claimed up to the first violation on the edge
print("general-rate edge-B formula equals the exact DP at %d edge states (%d parameter points incl. Table 1 row 3)"
      % (checked, len(pts)))
p = pts[0]
F = edgeB(p, 12)
print("Table 1 row 3 (gamma1 > gamma2): first n with formula < 0:", next(n for n in range(1, 13) if F[n] < 0),
      "value %.6e" % float(F[10]))
