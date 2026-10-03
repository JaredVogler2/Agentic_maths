#!/usr/bin/env python3
"""Second method (red team, 2026-10-03): direct MILP for
   alpha*(m,3) = max_x min_{|W|=3} max_{c notin W} P_x(c,W)
(Zilberstein et al. arXiv:2604.19851v1 eq. (1)), with binary challenger choice, NO symmetry breaking,
full m! ranking variables, HiGHS single thread.  Floating point; the primal x is then rationalised and
the value min_W max_c P_x(c,W) recomputed EXACTLY (Fraction) as a certified lower bound.
Usage: rt_milp.py m [time_limit_s]
"""
import itertools, sys, time
from fractions import Fraction
import numpy as np
import highspy

m = int(sys.argv[1]); TL = float(sys.argv[2]) if len(sys.argv) > 2 else 1200
perms = list(itertools.permutations(range(m)))
N = len(perms)
pos = np.zeros((N, m), dtype=int)
for s, p in enumerate(perms):
    for r, c in enumerate(p):
        pos[s, c] = r
Ws = list(itertools.combinations(range(m), 3))
pairs = [(W, c) for W in Ws for c in range(m) if c not in W]
ind = {(W, c): (pos[:, c] < pos[:, list(W)].min(axis=1)) for W, c in pairs}

h = highspy.Highs()
h.setOptionValue('threads', 1)
h.setOptionValue('time_limit', TL)
h.setOptionValue('output_flag', False)
inf = highspy.kHighsInf
# vars: x_0..x_{N-1}, alpha, z_(W,c)
for s in range(N):
    h.addVar(0, 1)
h.addVar(0, 1)
ia = N
zi = {}
for k, pc in enumerate(pairs):
    h.addVar(0, 1); zi[pc] = N + 1 + k
nv = N + 1 + len(pairs)
h.changeColsIntegrality(len(pairs), np.array(list(zi.values()), dtype=np.int32),
                        np.array([highspy.HighsVarType.kInteger] * len(pairs)))
h.changeColCost(ia, -1.0)  # minimise -alpha
h.addRow(1, 1, N, np.arange(N, dtype=np.int32), np.ones(N))
for W in Ws:
    idx = [zi[(W, c)] for c in range(m) if c not in W]
    h.addRow(1, 1, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
for W, c in pairs:
    # P(c,W) + (1 - z) >= alpha   <=>  P(c,W) - z - alpha >= -1
    S = np.nonzero(ind[(W, c)])[0]
    idx = list(S) + [zi[(W, c)], ia]
    val = [1.0] * len(S) + [-1.0, -1.0]
    h.addRow(-1, inf, len(idx), np.array(idx, dtype=np.int32), np.array(val))
t0 = time.time()
h.run()
info = h.getInfo()
st = h.modelStatusToString(h.getModelStatus())
sol = h.getSolution().col_value
ub = -info.mip_dual_bound
lb_float = sol[ia]
# exact recomputation of the value of the found x
x = [Fraction(v).limit_denominator(10**6) if v > 1e-9 else Fraction(0) for v in sol[:N]]
tot = sum(x); x = [v / tot for v in x]
val = min(max(sum((x[s] for s in np.nonzero(ind[(W, c)])[0]), Fraction(0)) for c in range(m) if c not in W) for W in Ws)
print('m=%d N=%d binaries=%d status=%s time=%.1fs alpha_float=%.6f dual_bound=%.6f exact_value_of_found_x=%s (%.6f)'
      % (m, N, len(pairs), st, time.time() - t0, lb_float, ub, val, float(val)))
print('dual bound < 1/2 :', ub < 0.5)
