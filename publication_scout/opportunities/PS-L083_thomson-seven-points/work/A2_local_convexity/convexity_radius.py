#!/usr/bin/env python3
"""Certified local uniqueness box around the PBP (N=7, Coulomb), gauge chart of energy_check.py:
point 0 = north pole fixed, point 1 = an equator point moving only along its 'north' tangent e1, the other 5 points
free in tangent coordinates (a, b): x = (p + a e1 + b e2)/sqrt(1+a^2+b^2). 11 variables.
For a box B = [-r, r]^11 the second-order jets are evaluated with every variable an arb ball [0 +/- r], so the computed
Hessian entries enclose the Hessian at every point of B; interval LDL^T with all pivots > 0 proves every symmetric
matrix in that interval matrix is PD, so E is strictly convex on B; B contains the PBP (a critical point), hence the
PBP is the unique critical point and unique minimiser of E in B (in this slice). Bisection on r (floats choose r;
the certificate is the interval LDL^T at that r). Also returns a certified lower bound on E - E(PBP) on the boundary
of B via the strong-convexity modulus: E(x) - E(P) >= (mu/2)|x|^2 >= (mu/2) r^2 on the boundary (sup-norm r means
|x|_2 >= r)."""
import sys, json, time
sys.path.insert(0, '../../verification')
from energy_check import Jet, energy_jet, pbp, ldl_pivots, gauge_active, min_eig_lower
from flint import arb, ctx
ctx.prec = 128

def order(P):
    return [P[0], P[2], P[1]] + P[3:]

def box_jet(P, r, s=1):
    act = gauge_active(P)
    n = len(act)
    # monkeypatch: variables are balls of radius r
    orig = Jet.var
    Jet.var = staticmethod(lambda val, k, n: orig(arb(0, r), k, n))
    try:
        E = energy_jet(P, s, act)
    finally:
        Jet.var = staticmethod(orig)
    return E

def certified(r):
    E = box_jet(order(pbp()), r)
    piv, ok = ldl_pivots(E.h)
    return ok, E

t0 = time.time()
lo, hi = 0.0, 0.05
for _ in range(14):
    mid = (lo + hi) / 2
    if certified(mid)[0]:
        lo = mid
    else:
        hi = mid
ok, E = certified(lo)
mu = min_eig_lower(E.h, 1.0) if ok else 0.0
res = {"slice": "point0 = north pole fixed; point1 = equator point (1,0,0), moves along e1 only; 11 tangent coords",
       "r_certified_sup_norm": lo, "certified": ok, "strong_convexity_modulus_lower_bound": mu,
       "boundary_energy_gap_lower_bound": mu * lo * lo / 2, "seconds": time.time() - t0}
print(json.dumps(res, indent=1))
json.dump(res, open('convexity_radius_result.json', 'w'), indent=1)
if not ok:
    sys.exit(1)
