#!/usr/bin/env python3
"""Independent exact method for m = 5 (and m = 4): enumerate EVERY challenger map f (no symmetry, no tree),
solve the LP  max t  s.t. P_x(f(W),W) >= t, x in simplex  (HiGHS, 1 thread), take its dual y (a probability
vector on the 3-sets), rationalise, and certify exactly  alpha_f <= max_s sum_W y_W [f(W) above W in s].
alpha*(m,3) = max_f alpha_f, so the max of these exact bounds is an exact upper bound on alpha*."""
import itertools, sys
from fractions import Fraction
import numpy as np
import highspy

m = int(sys.argv[1])
perms = list(itertools.permutations(range(m)))
N = len(perms)
pos = np.array([[p.index(c) for c in range(m)] for p in perms])
Ws = list(itertools.combinations(range(m), 3))
ch = {W: [c for c in range(m) if c not in W] for W in Ws}
ind = {(W, c): (pos[:, c] < pos[:, list(W)].min(axis=1)).astype(np.int64) for W in Ws for c in ch[W]}

worst = Fraction(0); count = 0
for choice in itertools.product(*[ch[W] for W in Ws]):
    f = dict(zip(Ws, choice))
    # dual LP: min v s.t. sum_W y_W ind[W,f(W)](s) <= v for all s, sum y = 1, y >= 0
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    K = len(Ws)
    for _ in range(K):
        h.addVar(0, 1)
    h.addVar(-highspy.kHighsInf, highspy.kHighsInf)
    h.changeColCost(K, 1.0)
    A = np.array([ind[(W, f[W])] for W in Ws]).T  # N x K
    for s in range(N):
        idx = [k for k in range(K) if A[s, k]] + [K]
        val = [1.0] * (len(idx) - 1) + [-1.0]
        h.addRow(-highspy.kHighsInf, 0, len(idx), np.array(idx, dtype=np.int32), np.array(val))
    h.addRow(1, 1, K, np.arange(K, dtype=np.int32), np.ones(K))
    h.run()
    y = [max(Fraction(v).limit_denominator(1000), Fraction(0)) for v in h.getSolution().col_value[:K]]
    sy = sum(y); y = [v / sy for v in y]
    bound = max(sum((y[k] for k in range(K) if A[s, k]), Fraction(0)) for s in range(N))
    worst = max(worst, bound); count += 1
print('m=%d maps enumerated=%d rankings=%d exact max_f (dual bound on alpha_f) = %s ; < 1/2: %s'
      % (m, count, N, worst, worst < Fraction(1, 2)))
