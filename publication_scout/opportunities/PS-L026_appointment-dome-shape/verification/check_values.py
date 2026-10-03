"""Cross-check 1: chain objective (work/A1) vs the symbolic Lindley closed form (verification/lindley_symbolic.py)
at random rational gap vectors, n = 3..5, V1 and V2 weights.  Agreement is required to 1e-40 (both are exact
closed forms evaluated at 60 digits).  Cross-check 2 (sanity only): Monte Carlo on the Lindley recursion.
Negative control: the chain objective at a *different* gap vector must disagree."""
import sys, os, random, math
import sympy as sp, mpmath as mp
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', 'work', 'A1_poisson_chain'))
from lindley_symbolic import closed_form
from chain import objective

mp.mp.dps = 60
random.seed(20261003)
checked = 0
fails = 0
neg_rejected = 0
cases = []
for n in (3, 4, 5):
    for (wW, wI, wO, Tf) in [(sp.Rational(1, 2), sp.Rational(1, 2), 0, None),
                             (sp.Rational(1, 10), sp.Rational(9, 10), 0, None),
                             (1, sp.Rational(1, 5), 5, sp.Rational(6, 5))]:
        T = Tf * n if Tf is not None else None
        xs, F = closed_form(n, wW, wI, wO, T)
        for trial in range(6):
            x = [sp.Rational(random.randint(0, 300), 100) for _ in range(n - 1)]
            if T is not None and sum(x) >= T:
                continue
            vs = sp.N(F.subs(dict(zip(xs, x))), 60)
            vc = objective([mp.mpf(v.p) / v.q for v in x], n, mp.mpf(wW.p if hasattr(wW, 'p') else wW) / (wW.q if hasattr(wW, 'q') else 1),
                           mp.mpf(wI.p) / wI.q, wO, (mp.mpf(T.p) / T.q) if T is not None else None, exp=mp.exp, one=mp.mpf(1))
            err = abs(mp.mpf(str(vs)) - vc)
            checked += 1
            if err > mp.mpf('1e-40'):
                fails += 1
                print('MISMATCH', n, x, vs, vc)
            # negative control: perturb one gap by 1/1000, values must differ by > 1e-12
            x2 = list(x); x2[0] = x2[0] + sp.Rational(1, 1000)
            v2 = objective([mp.mpf(v.p) / v.q for v in x2], n, mp.mpf(wW.p if hasattr(wW, 'p') else wW) / (wW.q if hasattr(wW, 'q') else 1),
                           mp.mpf(wI.p) / wI.q, wO, (mp.mpf(T.p) / T.q) if T is not None else None, exp=mp.exp, one=mp.mpf(1))
            if abs(mp.mpf(str(vs)) - v2) > mp.mpf('1e-12'):
                neg_rejected += 1
print('symbolic-vs-chain: checked %d points, %d mismatches; negative controls rejected %d/%d' % (checked, fails, neg_rejected, checked))

# Monte Carlo sanity (not a proof): n = 6, omega = 0.5, a fixed schedule, 2e6 replications
rng = np.random.default_rng(1)
n, om = 6, 0.5
x = [0.5, 1.2, 1.5, 1.4, 1.0]
R = 2_000_000
S = rng.exponential(1.0, size=(R, n))
W = np.zeros(R); sw = np.zeros(R); si = np.zeros(R)
for i in range(n - 1):
    V = W + S[:, i]
    si += np.maximum(x[i] - V, 0.0)
    W = np.maximum(V - x[i], 0.0)
    sw += W
mc = (1 - om) * sw + om * si
est, se = mc.mean(), mc.std() / math.sqrt(R)
ex = objective(x, n, 1 - om, om, exp=math.exp, one=1.0)
print('Monte Carlo n=6: exact %.6f  MC %.6f +/- %.6f (z = %.2f), %d replications' % (ex, est, se, (est - ex) / se, R))
assert checked > 0 and fails == 0 and neg_rejected == checked
assert abs(est - ex) < 5 * se
print('ALL CHECKS PASSED (%d exact comparisons)' % checked)
