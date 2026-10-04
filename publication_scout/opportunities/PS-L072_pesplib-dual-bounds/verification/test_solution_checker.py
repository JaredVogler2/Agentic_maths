#!/usr/bin/env python3
"""Negative controls for check_solution.py on the R1L1 best published solution: mutated solutions must be rejected."""
import sys, os, random, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_solution import check, read_rows
inst, sol = sys.argv[1], sys.argv[2]
acts = {a[0]: a for a in read_rows(inst, 6)}
rows = read_rows(sol, 2)
ok, obj = check(inst, sol, verbose=False); assert ok
rng = random.Random(7); rejected = 0; tried = 0
for trial in range(20):
    r = [list(x) for x in rows]
    k = rng.randrange(len(r)); n, d = r[k]; l, u = acts[n][3], acts[n][4]
    if trial % 2 == 0:
        cands = [v for v in (d - 1, d + 1) if l <= v <= u and (v - d) % 60]
        if not cands: continue
        r[k][1] = cands[0]; kind = 'shift one duration by 1 within bounds'
    else:
        r[k][1] = u + 60; kind = 'duration out of bounds (same residue)'
    f = tempfile.NamedTemporaryFile('w', suffix='.sol', delete=False)
    f.write(''.join('%d; %d\n' % tuple(x) for x in r)); f.close()
    ok2, msg = check(inst, f.name, verbose=False); os.unlink(f.name); tried += 1
    if not ok2: rejected += 1
    else: print('NOT REJECTED', kind, k)
r = [list(x) for x in rows]; r = r[:-1]
f = tempfile.NamedTemporaryFile('w', suffix='.sol', delete=False); f.write(''.join('%d; %d\n' % tuple(x) for x in r)); f.close()
ok3, _ = check(inst, f.name, verbose=False); os.unlink(f.name); tried += 1; rejected += (not ok3)
print('negative controls: %d/%d mutated solutions rejected; unmutated objective %d' % (rejected, tried, obj))
assert tried >= 10 and rejected == tried
