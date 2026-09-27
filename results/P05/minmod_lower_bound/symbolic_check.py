#!/usr/bin/env python3
"""sympy check of the continuous part of Theorem LB (research/P05_MINMOD_LOWER_BOUND_2026-09-27.md).
With mu0 = 1/3 - d, kappa = (1-d)/2, theta = 1/12 + 3d/4:
  F(d) = [kappa(1-kappa) - theta] - int_{mu0}^{1/3} (1 + kappa - 3 theta - 2t) dt - int_{1/3}^{1-2 theta} (1 - 2 theta - t) dt
equals 1/24 - 7d/12 + 3d^2/8, its smaller root is d* = (7 - 2 sqrt 10)/9, lambda = 1/3 - d* = (2 sqrt 10 - 4)/9,
and (kappa, theta) are the stationary point of F in (kappa, theta) at fixed mu0."""
import sympy as sp
d, t, K, Th = sp.symbols('d t K Th', real=True)
mu0 = sp.Rational(1, 3) - d
Fgen = (K * (1 - K) - Th) - sp.integrate(1 + K - 3 * Th - 2 * t, (t, mu0, sp.Rational(1, 3))) \
       - sp.integrate(1 - 2 * Th - t, (t, sp.Rational(1, 3), 1 - 2 * Th))
stat = sp.solve([sp.diff(Fgen, K), sp.diff(Fgen, Th)], [K, Th], dict=True)[0]
assert sp.simplify(stat[K] - (1 - d) / 2) == 0 and sp.simplify(stat[Th] - (sp.Rational(1, 12) + 3 * d / 4)) == 0
F = sp.expand(Fgen.subs(stat))
assert sp.simplify(F - (sp.Rational(1, 24) - 7 * d / 12 + 3 * d**2 / 8)) == 0
dstar = (7 - 2 * sp.sqrt(10)) / 9
assert sp.simplify(F.subs(d, dstar)) == 0
lam = sp.Rational(1, 3) - dstar
assert sp.simplify(lam - (2 * sp.sqrt(10) - 4) / 9) == 0
assert sp.simplify(1 / lam - (6 + 3 * sp.sqrt(10)) / 4) == 0
slope = sp.Rational(3, 8) * (sp.Rational(4, 9) * sp.sqrt(10))
assert sp.simplify(slope - sp.sqrt(10) / 6) == 0
print("F(d) =", F, "; d* =", dstar, "; lambda =", sp.N(lam), "; 1/lambda =", sp.N(1 / lam))
print("margin constant: sqrt(10)/6*2.16 - 13/12 =", sp.N(sp.sqrt(10) / 6 * sp.Rational(216, 100) - sp.Rational(13, 12)))
