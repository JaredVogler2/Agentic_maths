#!/usr/bin/env python3
"""Robustness of certificates C1, C2 (n=2, k=2) to replacing the atomic F and G by laws with continuous densities.
Perturbations (all keep the constraints exactly):
  G'  = (1-d) Law((1-e)V + eY) + d Law(Y),  Y = (9/5) Beta(2,2) (mean 9/10, continuous density on (0, 9/5)),
        so E[V'] = 9/10 and G' has a continuous density, positive on (0, 9/5).
  F'  = (1-d) F + d H,  H = (6/5) Beta(5/6, 1/6) (mean 1, variance 1/10, density continuous & positive on (0,6/5)),
        so F' stays in P_2(1, 1/10, [0, 6/5]).  (F_0 and F_u are two-point by definition and are not perturbed.)
Bounds (W_2 = max(0, X1, X1+X0) is 1-Lipschitz in each V_i and each U_i; 0 <= W_2 <= V0+V1 <= 18/5):
  coupling V -> (1-e)V + eY moves each V_i by at most e*9/5, so |dE[W_2^2]| <= eta (2*18/5 + eta), eta = 2*e*9/5;
  each d-mixture of a coordinate law changes the joint law of (U0,U1,V0,V1) by total variation <= 2d per mixed
  pair, and W_2^2 <= (18/5)^2, so |dE[W_2^2]| <= 2d (18/5)^2 per mixed law (G' for all three, F' for F only).
We check exactly that the sum of all perturbation bounds on both sides is below the exact gap."""
from fractions import Fraction as Fr
import json, os
here = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(here, "verify_transient_values.json")))
e = d = Fr(1, 100000); B = Fr(18, 5)
eta = 2 * e * Fr(9, 5)
pert_G = eta * (2 * B + eta) + 2 * d * B ** 2          # per expectation, from G -> G'
pert_F = 2 * d * B ** 2                                # from F -> F' (only for the non-extremal F)
ok = True
for cid, ref in (("C1", "EF0"), ("C2", "EFu")):
    eF, eR = Fr(V[cid]["EF"]), Fr(V[cid][ref]); gap = abs(eF - eR)
    total = 2 * pert_G + pert_F
    print(f"{cid}: exact gap = {gap} ~ {float(gap):.6e}; total perturbation bound = {float(total):.6e}; robust = {total < gap}")
    ok &= total < gap
print("SMOOTHED VERSIONS ALSO VIOLATE (e = d = 1e-5):", ok)
