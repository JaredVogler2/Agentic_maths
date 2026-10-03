"""Task C (exploration): Clar growth rate of tube-like spiral-shift families.
Bases: every fullerene with v <= VB (buckygen). For each split s (pentagons 1..s | s+1..12) and shift d in DS, the
family member j has pentagons s+1..12 shifted by j*d. Families valid for j = 1..JMAX are kept and deduplicated by the
canonical spirals of members j = 2, 3. For each family we compute C at j = J0..JMAX with HiGHS (exploratory: values
are HiGHS 'Optimal' values, not certified; witnesses ARE checked) and report the per-step increments.
The bound (v-20)/10 grows by d/5 per step; the family can stay below the bound forever only if the Clar increment
per step is <= d/5 on average. Output: results/tube_slopes.jsonl (resumable)."""
import sys, os, io, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from fullerene_io import read_planar_code
from goldberg import canonical_spiral
from spiral_build import from_spiral
from clar_mip import mip_clar
from clar_tools import check_witness
from fractions import Fraction
B = os.path.join(os.path.dirname(HERE), 'buckygen/buckygen-1.1/buckygen')
VB = int(sys.argv[1]) if len(sys.argv) > 1 else 50
DS = [5, 6, 7, 8, 9]
J0, JMAX = 2, 6
out = os.path.join(HERE, 'results', 'tube_slopes.jsonl')
done = set()
if os.path.exists(out):
    for l in open(out): done.add(json.loads(l)['key'])
seenfam = set(done)
for v0 in range(20, VB + 1, 2):
    if v0 == 22: continue
    gs = list(read_planar_code(io.BytesIO(subprocess.run([B, '-d', f'{v0}d'], capture_output=True).stdout)))
    for idx, g in enumerate(gs):
        sp = canonical_spiral(g)
        for s in range(1, 12):
            for d in DS:
                mem = []
                for j in range(J0, JMAX + 1):
                    v = v0 + 2 * j * d
                    spj = sp[:s] + [p + j * d for p in sp[s:]]
                    gj = from_spiral(v, spj)
                    if gj is None: break
                    mem.append((j, v, spj, gj))
                if len(mem) != JMAX - J0 + 1: continue
                key = json.dumps([d, canonical_spiral(mem[0][3]) if mem[0][1] <= 256 else mem[0][2],
                                  canonical_spiral(mem[1][3]) if mem[1][1] <= 256 else mem[1][2]])
                if key in seenfam: continue
                seenfam.add(key)
                vals = []
                for j, v, spj, gj in mem:
                    st, val, bd, sec, H, M = mip_clar(gj, tl=60, return_solution=True)
                    if H is not None: check_witness(gj, H, M)
                    vals.append({'j': j, 'v': v, 'C': val, 'status': st, 'deficit': str(Fraction(v - 20, 10) - val) if val is not None else None})
                inc = [vals[i + 1]['C'] - vals[i]['C'] for i in range(len(vals) - 1) if vals[i]['C'] is not None and vals[i + 1]['C'] is not None]
                rec = {'key': key, 'base_v': v0, 'base_idx': idx, 'base_spiral': sp, 'split': s, 'd': d, 'members': vals,
                       'increments': inc, 'bound_increment': str(Fraction(d, 5)),
                       'min_deficit': min((Fraction(x['deficit']) for x in vals if x['deficit'] is not None), default=None).__str__()}
                with open(out, 'a') as f: f.write(json.dumps(rec) + '\n')
                print(v0, idx, s, d, [x['C'] for x in vals], inc, flush=True)
