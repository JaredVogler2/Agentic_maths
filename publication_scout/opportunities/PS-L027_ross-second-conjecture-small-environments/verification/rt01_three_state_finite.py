"""RT01: independent truncation-free spot check of F08 (3-state, finite traffic) with the G-matrix formula.
Random 3-state generators (half near-cyclic), f in (0,1] scaled so that peak load max(eps f) = 0.6;
Erlang-k service (k in {1, 10}); w(c) on a 12-point speed grid; report any increase > 1e-12 (relative)."""
import sys; sys.path.insert(0, '.')
import numpy as np
from flint import arb, ctx
from rt01_gmatrix_finite_traffic import EW
ctx.prec = 120
rng = np.random.default_rng(7); n = 0; worst = -1e9; ninc = 0
cs = [0.05, 0.1, 0.2, 0.4, 0.7, 1, 1.5, 2.5, 4, 7, 12, 20]
for t in range(60):
    Qn = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            if i != j: Qn[i, j] = rng.exponential(1)
    if t % 2 == 0:
        for i in range(3): Qn[i, (i+1) % 3] += 5; Qn[i, (i+2) % 3] *= 0.02
    Q = [[arb(float(Qn[i, j])) if i != j else arb(0) for j in range(3)] for i in range(3)]
    for i in range(3): Q[i][i] = -sum((Q[i][j] for j in range(3) if j != i), arb(0))
    fn = rng.uniform(0, 1, 3); fn /= fn.max()
    f = [arb(float(x)) for x in fn]
    for k in (1, 10):
        ws = [EW(Q, f, arb(c), arb("0.6"), k, tol=1e-30)[0] for c in cs]; n += len(cs)
        for a, b in zip(ws, ws[1:]):
            r = float((b - a)/a); worst = max(worst, r)
            if r > 1e-12: ninc += 1
print(f"max relative increase of w over consecutive speeds = {worst:.3e}; increases > 1e-12: {ninc}")
print(f"CHECKED: {n} mean-workload evaluations (60 environments x 2 service laws x 12 speeds)")
