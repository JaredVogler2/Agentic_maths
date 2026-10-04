"""Certify that NO radial configuration of the case admits ANY AC power-flow solution with all |V| >= vlim.
For each tree, the Part-L iteration of certify.py yields rigorous upper bounds vU_j >= |V_j|^2 valid for every AC
solution; if min_j vU_j < vlim^2 (exact comparison on ball upper endpoints), the tree is infeasible under the limit.
Usage: python3 vlimit_infeasible.py <case.m> <trees.json> <vlim as fraction, e.g. 19/20>"""
import sys, os, json
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from certify import load, lower_bound, A
case, trees_f, vl = sys.argv[1:4]; vl = Fr(vl)
d = load(case); m = len(d['branches'])
R = [A(b[2]) for b in d['branches']]; X = [A(b[3]) for b in d['branches']]
P = [A(x) for x in d['Pd']]; Q = [A(x) for x in d['Qd']]
thr = A(vl * vl); ok = 0; bad = []; worst = None
for opens in json.load(open(trees_f)):
    s = set(o - 1 for o in opens); closed = [k for k in range(m) if k not in s]
    info = {}
    st, lb, it = lower_bound(d, R, X, P, Q, closed, iters=400, info=info)
    if st == 'INFEASIBLE':
        ok += 1; continue
    mn = min(info['vU'][1:], key=lambda a: float(a.mid()))
    if mn.upper() < thr:
        ok += 1
        v = float(mn.upper().mid()) ** 0.5
        if worst is None or v > worst[0]: worst = (v, opens)
    else:
        bad.append(opens)
print('trees checked', ok + len(bad), 'certified infeasible under |V| >=', vl, ':', ok, 'not certified:', len(bad))
print('largest certified upper bound on min|V| over trees: %.9f at open set %s' % worst)
if bad: print('first uncertified', bad[:5])
