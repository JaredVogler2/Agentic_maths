#!/usr/bin/env python3
"""CP-SAT model for RCPSP (interval + cumulative). Writes schedule JSON for the independent checker."""
import sys, json, time, re
from ortools.sat.python import cp_model

def parse(path):  # separate parser from the checker's (line-agnostic token stream)
    nums = list(map(int, re.findall(r'-?\d+', open(path).read())))
    it = iter(nums); n = next(it); K = next(it); cap = [next(it) for _ in range(K)]
    acts = []
    for j in range(n):
        d = next(it); r = [next(it) for _ in range(K)]; s = next(it); su = [next(it) - 1 for _ in range(s)]
        acts.append((d, r, su))
    return n, K, cap, acts

def solve(path, tlim, workers=2, ub_hint=None, lb_hint=None, out=None, seed=0):
    n, K, cap, acts = parse(path)
    H = sum(a[0] for a in acts)
    if ub_hint is not None: H = min(H, ub_hint)
    m = cp_model.CpModel()
    S = [m.NewIntVar(0, H - acts[j][0] if H >= acts[j][0] else 0, 's%d' % j) for j in range(n)]
    I = [m.NewFixedSizeIntervalVar(S[j], acts[j][0], 'i%d' % j) for j in range(n)]
    for j in range(n):
        for k in acts[j][2]: m.Add(S[j] + acts[j][0] <= S[k])
    for k in range(K):
        idx = [j for j in range(n) if acts[j][1][k] > 0 and acts[j][0] > 0]
        m.AddCumulative([I[j] for j in idx], [acts[j][1][k] for j in idx], cap[k])
    C = m.NewIntVar(0, H, 'C')
    for j in range(n): m.Add(C >= S[j] + acts[j][0])
    if lb_hint is not None: pass  # never inject literature LBs into the model
    m.Minimize(C)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tlim; sv.parameters.num_workers = workers
    sv.parameters.random_seed = seed
    t0 = time.time(); st = sv.Solve(m); dt = time.time() - t0
    res = dict(instance=path, status=sv.StatusName(st), wall=round(dt, 2))
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res['makespan'] = int(sv.ObjectiveValue()); res['bound'] = int(round(sv.BestObjectiveBound()))
        res['starts'] = [int(sv.Value(S[j])) for j in range(n)]
    elif st == cp_model.INFEASIBLE:
        res['bound'] = None
    if out: json.dump(res, open(out, 'w'))
    return res

if __name__ == '__main__':
    print(solve(sys.argv[1], float(sys.argv[2])))
