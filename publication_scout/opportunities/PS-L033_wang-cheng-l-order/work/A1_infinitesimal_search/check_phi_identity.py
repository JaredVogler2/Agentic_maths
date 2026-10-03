"""Sanity check of the reformulation: a_i(lam,t) = d/dt d/dlam_i log f_lam(t) equals (1/t) dPhi/dx_i at x = lam t
times t ... precisely: d/dt G_i = d_i Phi(x) with Phi(x) = 1 + f_x'(1)/f_x(1), x = lam*t.  Checked with mpmath
(50 digits, numerical differentiation of Phi built directly from f) against the float64 search formula."""
import numpy as np, mpmath as mp
from lib import dg_terms
mp.mp.dps = 50
def Phi(x):
    f = lambda t: mp.diff(lambda s: mp.fprod([1 - mp.e**(-xi * s) for xi in x]), t)
    fp = lambda t: mp.diff(lambda s: mp.fprod([1 - mp.e**(-xi * s) for xi in x]), t, 2)
    return 1 + fp(1) / f(1)
rng = np.random.default_rng(5); worst = 0; cnt = 0
for _ in range(6):
    n = rng.integers(2, 7); lam = np.sort(rng.exponential(2, n)) + 0.1; t = float(rng.exponential(1.5)) + 0.05
    x = [mp.mpf(float(l * t)) for l in lam]
    for i in range(n):
        dphi = mp.diff(lambda y: Phi(x[:i] + [y] + x[i + 1:]), x[i])
        a = dg_terms(lam, np.array([t]))[i, 0]
        worst = max(worst, abs(float(dphi) - a) / (1 + abs(a))); cnt += 1
print("components checked", cnt, "max rel diff", worst); assert cnt > 0 and worst < 1e-8
