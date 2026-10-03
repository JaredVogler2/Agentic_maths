"""Manuscript Section 7 claim (k = 1, steady state): F = {0: 29/88, 11/8: 32/99, 8/5: 25/72} beats F_0 given G_0
(rho = 1/2, c_a^2 = c_s^2 = 1/2): 0.332019 against 0.325694.  Root-free certification, plus k = 2, 3 for the same law
(the manuscript says 'that particular law does not beat F_0' for k = 2, 3).
Run: python3 rt_k1_reproduction_check.py > rt_k1_reproduction_check.log"""
from fractions import Fraction as Q
from rt_laws import law, check_class, F0, G0, fmt
from rt_steady_monotone import bounds
F = law({0: Q(29, 88), Q(11, 8): Q(32, 99), Q(8, 5): Q(25, 72)})
print("F =", fmt(F), "class:", check_class(F, Q(1), Q(1, 2), Q(0), Q(10)))
Fz, Gz = F0(Q(1, 2)), G0(Q(1, 2), Q(1, 2))
print("F_0 =", fmt(Fz), " G_0 =", fmt(Gz))
for k in (1, 2, 3):
    lo1, up1, _ = bounds(F, Gz, 400, 200, 10**6, k, verbose=False)
    lo0, up0, _ = bounds(Fz, Gz, 400, 200, 10**6, k, verbose=False)
    print("k=%d: E[W^k](F,G_0) in [%s, %s] ; E[W^k](F_0,G_0) in [%s, %s] ; F beats F_0 (certified): %s ; F_0 beats F (certified): %s"
          % (k, lo1.lower().str(12, radius=False), up1.upper().str(12, radius=False), lo0.lower().str(12, radius=False),
             up0.upper().str(12, radius=False), bool(lo1.lower() > up0.upper()), bool(lo0.lower() > up1.upper())))
