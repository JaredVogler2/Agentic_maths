"""Follow-up: long spiral-shift sequences (j = 0..JMAX) for selected (base v, idx, split, d) families; HiGHS values
(witness-checked; exploratory, not certified UB). Output results/long_tubes.jsonl, one line per member (resumable)."""
import sys, os, io, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from fullerene_io import read_planar_code
from goldberg import canonical_spiral
from spiral_build import from_spiral
from clar_mip import mip_clar
from clar_tools import check_witness
from fractions import Fraction
B = os.path.join(os.path.dirname(HERE), 'buckygen/buckygen-1.1/buckygen')
out = os.path.join(HERE, 'results', 'long_tubes.jsonl')
done = set()
if os.path.exists(out):
    for l in open(out): r = json.loads(l); done.add((r['base_v'], r['base_idx'], r['split'], r['d'], r['j']))
specs = [tuple(map(int, s.split('/'))) for s in sys.argv[2:]]
JMAX = int(sys.argv[1])
cache = {}
for (v0, idx, s, d) in specs:
    if v0 not in cache:
        cache = {v0: list(read_planar_code(io.BytesIO(subprocess.run([B, '-d', f'{v0}d'], capture_output=True).stdout)))}
    sp = canonical_spiral(cache[v0][idx])
    for j in range(0, JMAX + 1):
        if (v0, idx, s, d, j) in done: continue
        v = v0 + 2 * j * d
        spj = sp[:s] + [p + j * d for p in sp[s:]]
        g = from_spiral(v, spj)
        if g is None:
            rec = {'base_v': v0, 'base_idx': idx, 'split': s, 'd': d, 'j': j, 'v': v, 'valid': False}
        else:
            st, val, bd, sec, H, M = mip_clar(g, tl=300, return_solution=True)
            if H is not None: check_witness(g, H, M)
            rec = {'base_v': v0, 'base_idx': idx, 'base_spiral': sp, 'split': s, 'd': d, 'j': j, 'v': v, 'valid': True,
                   'spiral': spj, 'C': val, 'status': st, 'dual_bound': bd, 'deficit': str(Fraction(v - 20, 10) - val)}
        with open(out, 'a') as f: f.write(json.dumps(rec) + '\n')
        print(v0, idx, s, d, j, rec.get('v'), rec.get('C'), rec.get('status'), rec.get('deficit'), flush=True)
