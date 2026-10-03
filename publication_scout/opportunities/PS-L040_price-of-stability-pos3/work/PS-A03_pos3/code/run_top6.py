#!/usr/bin/env python3
"""Exhaustive pattern B&B (all target equilibria N, all optima O; fastroot.FastBnB) on the top instances of the
n = 6 heuristic screen (results/search_n6.jsonl), tau = 1.5737, node limit 500 / 3 s per pattern, 90 s cap per
instance.  Usage: python3 run_top6.py <how_many> <out.jsonl>"""
import os
import sys
import json
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
k, out = int(sys.argv[1]), sys.argv[2]
L = [json.loads(l) for l in open(os.path.join(HERE, '..', 'results', 'search_n6.jsonl'))]
L.sort(key=lambda r: -(r.get('exact_float') or 1.0))
done = set()
if os.path.exists(out):
    for line in open(out):
        J = json.loads(line)
        done.add((J['atlas'], J['pairs']))
tmpdir = os.path.join(HERE, '..', 'results', 'top6_runs')
os.makedirs(tmpdir, exist_ok=True)
fo = open(out, 'a')
for r in L[:k]:
    if (r['atlas'], r['pairs']) in done:
        continue
    tag = f"a{r['atlas']}_{r['pairs'].replace(' ', '_')}"
    path = os.path.join(tmpdir, tag + '.jsonl')
    t0 = time.time()
    try:
        subprocess.run([sys.executable, os.path.join(HERE, 'exhaustive_fast.py'), '6', r['pairs'], '1.5737', path,
                        '500', '3', r['edges']], timeout=90, env=dict(os.environ, OMP_NUM_THREADS='1'))
        status = 'finished'
    except subprocess.TimeoutExpired:
        status = 'capped at 90 s'
    J = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    last = [x for x in J if x['type'] in ('done', 'progress')]
    last = last[-1] if last else {}
    leaves = [x['polished'] for x in J if x['type'] == 'leaf']
    rec = {'atlas': r['atlas'], 'pairs': r['pairs'], 'edges': r['edges'], 'screen_value': r.get('exact_float'),
           'status': status, 'patterns': last.get('patterns'), 'root_pruned': last.get('root_pruned'),
           'unresolved': last.get('not_exhausted'), 'leaves_above_tau': leaves, 'time': round(time.time() - t0, 1)}
    fo.write(json.dumps(rec) + '\n')
    fo.flush()
    print(json.dumps(rec), flush=True)
