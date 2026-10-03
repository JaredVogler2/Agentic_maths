#!/usr/bin/env python3
"""Independent exact second method (red team 2026-10-03) for 'no Condorcet dimension >= 4 at m candidates'.
Design deliberately different from the F04 tree: pure pair rows only (no aggregated rows), no isomorphism
reuse except the root WLOG f({0,1,2}) = 3, branching W chosen as the unassigned 3-set whose strongest
challenger is weakest under the current LP-optimal x.  A node is pruned only when a rationalised dual y
(y >= 0 on the assigned pairs) satisfies EXACTLY  2 * max_s sum y_W [f(W) above W in s] < sum y  (integers).
If a complete map survives with LP value >= 1/2 the program reports a candidate counterexample.
Usage: rt_dfs.py m [node_limit]"""
import itertools, sys, time
from fractions import Fraction
from math import lcm
import numpy as np
import highspy

m = int(sys.argv[1]); LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 10**7
THR = Fraction(sys.argv[3]) if len(sys.argv) > 3 else Fraction(1, 2)  # negative control: lower threshold
perms = list(itertools.permutations(range(m)))
N = len(perms)
pos = np.array([[p.index(c) for c in range(m)] for p in perms])
Ws = list(itertools.combinations(range(m), 3))
ind = {(W, c): (pos[:, c] < pos[:, list(W)].min(axis=1)).astype(np.int64) for W in Ws for c in range(m) if c not in W}
stats = {'nodes': 0, 'pruned': 0, 'exact_fail': 0, 'maxdepth': 0}


def lp(g):
    items = list(g.items())
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    for _ in range(N):
        h.addVar(0, highspy.kHighsInf)
    h.addVar(-highspy.kHighsInf, highspy.kHighsInf)
    h.changeColCost(N, -1.0)
    for W, c in items:
        S = np.nonzero(ind[(W, c)])[0]
        idx = np.concatenate([S, [N]]).astype(np.int32)
        h.addRow(0, highspy.kHighsInf, len(idx), idx, np.concatenate([np.ones(len(S)), [-1.0]]))
    h.addRow(1, 1, N, np.arange(N, dtype=np.int32), np.ones(N))
    h.run()
    sol = h.getSolution()
    return sol.col_value[N], np.array(sol.col_value[:N]), [abs(v) for v in sol.row_dual[:len(items)]], items


def exact_prune(items, ydual):
    for den in (10**3, 10**6, 10**9):
        y = [Fraction(v).limit_denominator(den) for v in ydual]
        L = lcm(*[q.denominator for q in y]) if y else 1
        yi = [int(q * L) for q in y]
        if sum(yi) == 0:
            continue
        acc = np.zeros(N, dtype=object)
        for (W, c), w in zip(items, yi):
            if w:
                acc = acc + w * ind[(W, c)]
        if max(acc) < THR * sum(yi):
            return True
    return False


def dfs(g, depth):
    stats['nodes'] += 1; stats['maxdepth'] = max(stats['maxdepth'], depth)
    if stats['nodes'] > LIMIT:
        raise RuntimeError('node limit')
    t, x, yd, items = lp(g)
    if t < float(THR) - 1e-7:
        if exact_prune(items, yd):
            stats['pruned'] += 1
            return
        stats['exact_fail'] += 1
    free = [W for W in Ws if W not in g]
    if not free:
        print('CANDIDATE COUNTEREXAMPLE map (LP value %.6f):' % t, g); sys.exit(2)
    # branch on the free W whose best challenger is weakest under x
    def strength(W):
        return max(float(ind[(W, c)] @ x) for c in range(m) if c not in W)
    Wb = min(free, key=strength)
    for c in range(m):
        if c not in Wb:
            g[Wb] = c; dfs(g, depth + 1); del g[Wb]


t0 = time.time()
dfs({(0, 1, 2): 3}, 0)
print('m=%d rankings=%d: ALL challenger maps refuted (exact integer Farkas, pair rows only). nodes=%d leaves_pruned=%d '
      'exact_fail=%d maxdepth=%d time=%.1fs' % (m, N, stats['nodes'], stats['pruned'], stats['exact_fail'],
                                                 stats['maxdepth'], time.time() - t0))
