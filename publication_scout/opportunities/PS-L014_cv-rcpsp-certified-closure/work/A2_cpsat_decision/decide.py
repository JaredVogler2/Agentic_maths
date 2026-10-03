#!/usr/bin/env python3
"""Decision (destructive) tests on the 8 open instances: is there a schedule with makespan <= T?
T = UB_lit - 1 (would improve the upper bound; any schedule found is written for the independent checker)
T = LB_lit     (if INFEASIBLE, CP-SAT claims LB_lit + 1 is a lower bound; uncertified, no proof log).
CP-SAT, 2 workers, fixed time limit per test."""
import csv, json, os, sys, time, re
from ortools.sat.python import cp_model
W = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(W, '..', 'data')
sys.path.insert(0, os.path.join(W, '..', 'A1_cpsat'))
from solve import parse
def table(name):
    r = list(csv.reader(open(os.path.join(D, name + '_sheet.csv')))); h = r[0]
    L, U = h.index('LB-lit'), h.index('UB-lit')
    return [(x[4], int(float(x[L])), int(float(x[U]))) for x in r[1:] if x[4]]
def feasible(path, T, tlim):
    n, K, cap, acts = parse(path)
    m = cp_model.CpModel()
    S = [m.NewIntVar(0, max(0, T - acts[j][0]), 's%d' % j) for j in range(n)]
    I = [m.NewFixedSizeIntervalVar(S[j], acts[j][0], 'i%d' % j) for j in range(n)]
    for j in range(n):
        for k in acts[j][2]: m.Add(S[j] + acts[j][0] <= S[k])
    for k in range(K):
        idx = [j for j in range(n) if acts[j][1][k] > 0 and acts[j][0] > 0]
        m.AddCumulative([I[j] for j in idx], [acts[j][1][k] for j in idx], cap[k])
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tlim; sv.parameters.num_workers = 2
    t0 = time.time(); st = sv.Solve(m)
    starts = [int(sv.Value(S[j])) for j in range(n)] if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    return sv.StatusName(st), round(time.time() - t0, 1), starts
tlim = float(sys.argv[1])
jobs = [('CV', x) for x in table('CV') if x[1] < x[2]] + [('RG30', x) for x in table('RG30') if x[1] < x[2]]
os.makedirs(os.path.join(W, 'runs'), exist_ok=True)
for setn, (fn, lb, ub) in jobs:
    p = os.path.join(D, 'x', 'CV', 'CV', fn) if setn == 'CV' else os.path.join(D, 'x', 'RG', 'RG30', *fn.split('\\'))
    tag = (setn + '_' + fn.replace('\\', '_').replace(' ', '')).replace('.rcp', '')
    for kind, T in (('improveUB', ub - 1), ('raiseLB', lb)):
        st, dt, starts = feasible(p, T, tlim)
        if starts is not None:
            json.dump(dict(instance=os.path.relpath(p, os.path.join(W, '..', '..')), starts=starts,
                           makespan=None, T=T), open(os.path.join(W, 'runs', '%s_%s_T%d.json' % (tag, kind, T)), 'w'))
        print(json.dumps(dict(tag=tag, lit_LB=lb, lit_UB=ub, test=kind, T=T, status=st, wall=dt)), flush=True)
