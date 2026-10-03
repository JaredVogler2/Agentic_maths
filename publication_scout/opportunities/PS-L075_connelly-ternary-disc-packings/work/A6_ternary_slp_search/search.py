"""A6 sweep: SLP small-cell periodic search over open cases, ternary and binary compositions.
usage: search.py SHARD NSHARDS OUTFILE    (deterministic seeds: seed = 1000*N + start index)
Compositions: all non-unary (n1,nr,ns) with n1+nr+ns in 2..4, plus ternary (all >=1) with total 5.
Starts per composition: 2N+2. Results appended as JSON lines (written after each case)."""
import json, sys, time, itertools
import numpy as np
from slp import optimise
shard, nsh, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rows = json.load(open('../A1_binary_flow_competitors/compare_out.json'))
openc = [r for r in rows if r['status'].startswith('open') and r['case'] not in (78, 123)]
openc.sort(key=lambda r: -r['margin'])
assert len(openc) == 70, len(openc)
import os
if os.environ.get('CASES'):  # pipeline controls: run on named (non-open) cases instead
    want = [int(x) for x in os.environ['CASES'].split(',')]
    openc = [r for r in rows if r['case'] in want]
comps = [c for N in (2, 3, 4) for c in itertools.product(range(N + 1), repeat=3) if sum(c) == N and sum(x > 0 for x in c) >= 2]
comps += [c for c in itertools.product(range(1, 4), repeat=3) if sum(c) == 5]
done = set()
try:
    for l in open(out): done.add(json.loads(l)['case'])
except FileNotFoundError:
    pass
for idx, row in enumerate(openc):
    if idx % nsh != shard or row['case'] in done: continue
    t0 = time.time(); r, s = row['r'], row['s']; dT = float(row['delta_T'])
    res = []; nruns = 0
    for c in comps:
        R = [1.0] * c[0] + [r] * c[1] + [s] * c[2]; N = sum(c)
        best = (0, None)
        for st in range(2 * N + 2):
            d, B, F, it = optimise(R, 1000 * N + st); nruns += 1
            if d > best[0]: best = (d, dict(B=B.tolist(), F=F.tolist(), seed=1000 * N + st))
        res.append(dict(comp=c, dens=best[0], cfg=best[1]))
    res.sort(key=lambda x: -x['dens'])
    tern = [x for x in res if min(x['comp']) > 0]
    rec = dict(case=row['case'], status=row['status'], r=r, s=s, deltaT=dT, A1_comp=float(row['best_comp']), runs=nruns,
               best=res[0], best_ternary=tern[0], top5=[(x['comp'], round(x['dens'], 9)) for x in res[:5]],
               margin=res[0]['dens'] - dT, margin_ternary=tern[0]['dens'] - dT,
               flag=bool(res[0]['dens'] > dT + 1e-7), sec=round(time.time() - t0, 1))
    with open(out, 'a') as f: f.write(json.dumps(rec, default=lambda o: list(o) if isinstance(o, tuple) else float(o)) + '\n')
    print(row['case'], 'margin %.3e tern %.3e' % (rec['margin'], rec['margin_ternary']), rec['top5'][:2], rec['sec'], flush=True)
