#!/usr/bin/env python3
"""Second solver: pulse time-indexed MIP (Pritsker et al. 1969 style, aggregated precedences) solved with HiGHS.
Question: does a schedule with makespan <= T exist?  x[j,t]=1 iff activity j starts at t.
Own parser (independent of the CP-SAT code)."""
import sys, time
import numpy as np, highspy
def read(path):
    v = [int(x) for x in open(path).read().split()]
    n, K = v[0], v[1]; cap = v[2:2 + K]; p = 2 + K; acts = []
    for _ in range(n):
        d = v[p]; r = v[p + 1:p + 1 + K]; s = v[p + 1 + K]; su = v[p + 2 + K:p + 2 + K + s]; p += 2 + K + s
        acts.append((d, r, [x - 1 for x in su]))
    return n, K, cap, acts
def run(path, T, tlim):
    n, K, cap, acts = read(path)
    # earliest starts by forward pass, latest starts by backward pass from T
    es = [0] * n
    for j in range(n):            # file order is topological for OR&S/PSPLIB files; assert it
        for k in acts[j][2]:
            assert k > j
            es[k] = max(es[k], es[j] + acts[j][0])
    ls = [T - acts[j][0] for j in range(n)]
    for j in reversed(range(n)):
        for k in acts[j][2]: ls[j] = min(ls[j], ls[k] - acts[j][0])
    if any(ls[j] < es[j] for j in range(n)): return 'INFEASIBLE_BY_CPM', 0.0
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', float(tlim))
    h.setOptionValue('threads', 2)
    idx = {}; c = 0
    for j in range(n):
        for t in range(es[j], ls[j] + 1): idx[j, t] = c; c += 1
    h.addVars(c, np.zeros(c), np.ones(c))
    h.changeColsIntegrality(c, np.arange(c, dtype=np.int32), np.ones(c, dtype=np.uint8))
    def row(cols, vals, lo, hi): h.addRow(lo, hi, len(cols), np.array(cols, dtype=np.int32), np.array(vals, dtype=float))
    for j in range(n):
        cols = [idx[j, t] for t in range(es[j], ls[j] + 1)]; row(cols, [1] * len(cols), 1, 1)
    for j in range(n):            # S_k - S_j >= d_j
        for k in acts[j][2]:
            cols = [idx[k, t] for t in range(es[k], ls[k] + 1)] + [idx[j, t] for t in range(es[j], ls[j] + 1)]
            vals = [t for t in range(es[k], ls[k] + 1)] + [-t for t in range(es[j], ls[j] + 1)]
            row(cols, vals, acts[j][0], highspy.kHighsInf)
    for r in range(K):
        for t in range(T):
            cols, vals = [], []
            for j in range(n):
                d, dem = acts[j][0], acts[j][1][r]
                if dem == 0 or d == 0: continue
                for s in range(max(es[j], t - d + 1), min(ls[j], t) + 1): cols.append(idx[j, s]); vals.append(dem)
            if cols: row(cols, vals, -highspy.kHighsInf, cap[r])
    t0 = time.time(); h.run(); st = h.modelStatusToString(h.getModelStatus())
    return st, round(time.time() - t0, 1)
if __name__ == '__main__':
    print(run(sys.argv[1], int(sys.argv[2]), float(sys.argv[3])))
