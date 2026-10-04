#!/usr/bin/env python3
"""Resumable runner. usage: run_set.py OUT.jsonl TLIMIT [mip] INSTANCE_NAMES...
Writes one JSON line per instance (skips names already in OUT); solutions to sols/<name>.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hhc_model import load, solve_cpsat, solve_mip, S
out, tl = sys.argv[1], float(sys.argv[2]); args = sys.argv[3:]
do_mip = args and args[0] == 'mip'; names = args[1:] if do_mip else args
here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{here}/sols', exist_ok=True)
done = set()
if os.path.exists(out):
    done = {json.loads(l)['name'] for l in open(out) if l.strip()}
for nm in names:
    if nm in done: continue
    inst = load(f'{here}/../data/instances_mankowska/{nm}.json')
    r = solve_cpsat(inst, tl, workers=2)
    rec = dict(name=nm, tlimit=tl, cpsat_status=r['status'], cpsat_lb_scaled=r['lb'], cpsat_ub_scaled=r.get('ub'), cpsat_time=round(r['time'], 2),
               cost_lb=r['lb'] / 3 / S, cost_ub=(r['ub'] / 3 / S if 'ub' in r else None))
    if 'solution' in r: json.dump(r['solution'], open(f'{here}/sols/{nm}.json', 'w'))
    if do_mip:
        import subprocess
        for be in ('highs', 'scip'):
            q = json.loads(subprocess.run([sys.executable, f'{here}/run_mip.py', nm, str(tl), be], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1])
            rec[f'{be}_status'] = q['status']; rec[f'{be}_ub_scaled'] = q['ub']; rec[f'{be}_lb_scaled'] = q['lb']; rec[f'{be}_time'] = round(q['time'], 2)
    with open(out, 'a') as f: f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
