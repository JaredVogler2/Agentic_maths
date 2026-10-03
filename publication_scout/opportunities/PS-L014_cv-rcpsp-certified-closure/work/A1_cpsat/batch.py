#!/usr/bin/env python3
"""Batch: reproduce closed instances (horizon not restricted) and attack open ones. Sequential, 2 workers each."""
import csv, json, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from solve import solve
W = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(W, '..', 'data')
def table(name):
    r = list(csv.reader(open(os.path.join(D, name + '_sheet.csv')))); h = r[0]
    L, U = h.index('LB-lit'), h.index('UB-lit')
    return [(x[4], int(float(x[L])), int(float(x[U]))) for x in r[1:] if x[4]]
mode, tlim = sys.argv[1], float(sys.argv[2])
cv = table('CV'); rg = table('RG30')
jobs = []
if mode == 'repro':
    closed = [x for x in cv if x[1] == x[2]]
    random.seed(20261003); jobs = [('CV', x) for x in random.sample(closed, 12)]
elif mode == 'open':
    jobs = [('CV', x) for x in cv if x[1] < x[2]] + [('RG30', x) for x in rg if x[1] < x[2]]
outd = os.path.join(W, 'runs_' + mode); os.makedirs(outd, exist_ok=True)
for setn, (fn, lb, ub) in jobs:
    p = os.path.join(D, 'x', 'CV', 'CV', fn) if setn == 'CV' else os.path.join(D, 'x', 'RG', 'RG30', *fn.split('\\'))
    tag = (setn + '_' + fn.replace('\\', '_').replace(' ', '')).replace('.rcp', '')
    res = solve(p, tlim, workers=2, out=os.path.join(outd, tag + '.json'))
    print(json.dumps(dict(tag=tag, lit_LB=lb, lit_UB=ub, status=res['status'], cpsat_UB=res.get('makespan'),
                          cpsat_LB=res.get('bound'), wall=res['wall'])), flush=True)
