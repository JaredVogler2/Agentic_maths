"""Task B: GC_{2,0} (v -> 4v) and GC_{1,1} (leapfrog, v -> 3v) of every fullerene with v <= 40 (buckygen -d order,
0-based idx), and GC_{2,0}, GC_{1,1}, GC_{2,1} of the 8 F01 counterexamples. Resumable (results/gc.jsonl)."""
import sys, os, io, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from fullerene_io import read_planar_code
from goldberg import gc_transform, canonical_spiral
from eval_core import evaluate, done_names
B = os.path.join(os.path.dirname(HERE), 'buckygen/buckygen-1.1/buckygen')
out = os.path.join(HERE, 'results', 'gc.jsonl')
done = done_names(out)
jobs = []
cs = json.load(open(os.path.join(os.path.dirname(HERE), 'results/counterexample_certificates.json')))
for c in cs:
    for (h, k) in [(2, 0), (1, 1), (2, 1)]:
        jobs.append((f"gc{h}{k}_F01_{c['label'].replace(':', '-')}", c['rotation_system'], h, k,
                     {'source': c['label'], 'source_v': c['v'], 'source_C': c['clar_number']}))
for v in range(20, 41, 2):
    if v == 22: continue
    gs = list(read_planar_code(io.BytesIO(subprocess.run([B, '-d', f'{v}d'], capture_output=True).stdout)))
    for idx, g in enumerate(gs):
        for (h, k) in [(1, 1), (2, 0)]:
            jobs.append((f'gc{h}{k}_v{v}_{idx}', g, h, k, {'source': f'buckygen v={v} idx={idx}', 'source_v': v,
                                                          'source_spiral': canonical_spiral(g)}))
print('jobs', len(jobs), flush=True)
for name, g, h, k, meta in jobs:
    if name in done: continue
    G = gc_transform(g, h, k)
    r = evaluate(G, name, f'GC_{{{h},{k}}}', {'h': h, 'k': k}, out, mip_tl=300, bb_tl=900, bb_vmax=200, cpsat_vmax=200, extra=meta)
    print(name, r['v'], r['C_lower'], r['bound'], r['cert'], r.get('aut_order'), r['sec'], flush=True)
