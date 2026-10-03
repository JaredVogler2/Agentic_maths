#!/usr/bin/env python3
"""Red-team part 2: full (untargeted) monotone LB iteration on every tree -> infeasibility count,
largest certified upper bound on min|V|; tight Krawczyk enclosure for the winner."""
import sys, json, time
from rt_replicate import *
path = sys.argv[1]
t0 = time.time()
Pd, Qd, branches = parse(path); nb = max(Pd)
trees = enumerate_trees(nb, branches)
PdA = {i: A(Pd[i]) for i in Pd}; QdA = {i: A(Qd[i]) for i in Qd}
best = (7, 9, 14, 32, 37)
order = orient(nb, branches, set(best))
_, _, V = sweep_float(nb, order, Pd, Qd, tol=1e-15, itmax=500)
for rad in (1e-12, 1e-13):
    ok, maxabs, lossX, vm = krawczyk(nb, order, Pd, Qd, V, rad=rad)
    print('Krawczyk rad', rad, 'contained', ok, 'max|K-x| %.3e' % maxabs, 'loss kW', (lossX * 10000).str(20, radius=True),
          '[%.12f, %.12f]' % (float((lossX*10000).lower()), float((lossX*10000).upper())))
U = hi(lossX)
inf = []; stats = {}; maxmin = (0.0, None); itmaxhit = []
for t in trees:
    o = orient(nb, branches, set(t))
    LB, st, vU, it = lower_bound(nb, o, PdA, QdA, itmax=3000)
    stats[st] = stats.get(st, 0) + 1
    if st == 'infeasible': inf.append(t); continue
    if st == 'itmax': itmaxhit.append(t)
    m = min(float(vU[i].upper()) for i in vU if i != 1)
    if m > maxmin[0]: maxmin = (m, t)
print('objects checked', len(trees), 'status counts', stats)
print('certified infeasible (some vU<=0):', len(inf))
print('largest certified upper bound on min|V| over non-infeasible trees: %.9f at %s' % (maxmin[0] ** 0.5, maxmin[1]))
res = json.load(open('rt_results33.json'))
fl_fail = {k for k, v in res.items() if v[0] is None}
infk = {' '.join(map(str, t)) for t in inf}
print('float-sweep failures', len(fl_fail), ' infeasible-certified', len(infk), ' inf subset of fail:', infk <= fl_fail, ' fail-not-inf', len(fl_fail - infk))
json.dump(sorted(infk), open('rt_infeasible33.json', 'w'))
json.dump(sorted(' '.join(map(str, t)) for t in itmaxhit), open('rt_itmax33.json', 'w'))
print('done %.0fs' % (time.time() - t0))
