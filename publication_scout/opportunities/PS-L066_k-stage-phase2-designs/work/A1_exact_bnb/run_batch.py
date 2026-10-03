#!/usr/bin/env python3
"""Resumable batch: certified optimal / minimax designs at every parameter point of
Chen et al. (2026, JCGS) Tables S1 (K=4) and S2 (K=5), in
  class C (inccap=1): the source's parameterisation, 0 <= R_k - R_{k-1} <= n_k, n_k >= 1
  class U (inccap=0): only 0 <= R_1 <= ... <= R_K, n_k >= 1.
Optimal: N_K <= Nmax = published N + SLACK; UB = published EN (the published design
is exactly feasible and lies in both classes, checked in A2_published_check).
Minimax: N scanned from K up to the published minimax N.
usage: run_batch.py class(C|U) K-filter(4|5|all) [SLACK]
"""
import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from certify import optimal, minimax, fmt

cls, kf = sys.argv[1], sys.argv[2]
SLACK = int(sys.argv[3]) if len(sys.argv) > 3 else 25
inccap = 1 if cls == 'C' else 0
pub = json.load(open(os.path.join(here, '../A2_published_check/published_checked.json')))
outp = os.path.join(here, f'results_{cls}.jsonl')
done = set()
if os.path.exists(outp):
    for line in open(outp):
        r = json.loads(line)
        done.add((r['K'], r['p0'], r['alpha'], r['beta'], r['type']))
for d in pub:
    if kf != 'all' and d['K'] != int(kf):
        continue
    key = (d['K'], d['p0'], d['alpha'], d['beta'], d['type'])
    if key in done:
        continue
    t0 = time.time()
    try:
        if d['type'] == 'optimal':
            Nmax = min(d['Nmax'] + SLACK, 380)
            st, best, en, meta = optimal(d['K'], d['p0'], d['p1'], d['alpha'], d['beta'], Nmax, inccap, ub=d['EN_exact'])
            N = best[0][1][-1][1] if best else None
        else:
            Nmax = d['Nmax']
            st, best, en, meta, N = minimax(d['K'], d['p0'], d['p1'], d['alpha'], d['beta'], Nmax, inccap,
                                            ub_at_Nmax=d['EN_exact'])
    except Exception as e:   # subprocess timeout (CERT_TIMEOUT): recorded as NOT certified
        print('TIMEOUT/ERROR', key, repr(e)[:200], flush=True)
        with open(os.path.join(here, f'timeouts_{cls}.jsonl'), 'a') as f:
            f.write(json.dumps(dict(key=key, err=repr(e)[:200], secs=round(time.time() - t0, 1))) + '\n')
        continue
    rec = dict(K=d['K'], p0=d['p0'], p1=d['p1'], alpha=d['alpha'], beta=d['beta'], type=d['type'], cls=cls,
               Nmax_searched=Nmax, status=st, EN_exact=str(en) if en is not None else None,
               EN=float(en) if en is not None else None, N=N, designs=[fmt(b[1]) for b in best],
               alpha_exact=[float(b[2]) for b in best], power_exact=[float(b[3]) for b in best],
               pub_design=d['design'], pub_EN=d['EN_exact'], pub_N=d['Nmax'],
               nodes=meta.get('nodes'), leaves=meta.get('leaves'), secs=round(time.time() - t0, 1))
    with open(outp, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
