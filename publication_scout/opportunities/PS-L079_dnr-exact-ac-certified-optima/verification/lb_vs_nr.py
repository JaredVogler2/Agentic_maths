"""Soundness cross-check of the Part-L lower bound: compute it (no early stop) for every tree and compare with the
NR (implementation B) loss where NR converged. A valid bound must satisfy LB <= NR loss (+1e-9 kW float slack).
Also compares INFEASIBLE certificates with NR non-convergence. Writes work/A1_enum33/lb33.json."""
import sys, os, json, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from certify import load, lower_bound, A
case, trees_f, nr_f, out = sys.argv[1:5]
d = load(case); m = len(d['branches']); kW = d['baseMVA'] * 1000
R = [A(b[2]) for b in d['branches']]; X = [A(b[3]) for b in d['branches']]
P = [A(x) for x in d['Pd']]; Q = [A(x) for x in d['Qd']]
nr = {tuple(r[0]): r for r in json.load(open(nr_f))}
res = []; viol = 0; t0 = time.time(); inf_nr_conv = 0; inf = 0; gaps = []
for opens in json.load(open(trees_f)):
    s = set(o - 1 for o in opens); closed = [k for k in range(m) if k not in s]
    st, lb, it = lower_bound(d, R, X, P, Q, closed, iters=400)
    lbk = float((lb * A(kW)).lower().mid()) if lb is not None else None
    r = nr[tuple(opens)]
    if st == 'INFEASIBLE':
        inf += 1; inf_nr_conv += int(bool(r[4]))
    elif r[4]:
        if lbk > r[1] + 1e-9: viol += 1
        gaps.append(r[1] - lbk)
    res.append([opens, st, lbk, it])
json.dump(res, open(out, 'w'))
print('trees checked', len(res), 'INFEASIBLE certificates', inf, '(of which NR converged:', inf_nr_conv, ')',
      'LB>NR violations', viol, 'max NR-LB gap kW %.3e' % max(gaps), 'median gap %.3e' % sorted(gaps)[len(gaps)//2],
      'time %.0fs' % (time.time() - t0))
