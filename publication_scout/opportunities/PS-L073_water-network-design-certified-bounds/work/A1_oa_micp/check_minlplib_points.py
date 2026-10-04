"""Re-check MINLPLib reference points (design read from the b-variables of the .sol file) with the independent
hydraulic checker: recompute cost from the cost table and the unique hydraulic state from the design alone
(the .sol's own heads/flows are NOT used)."""
import glob
import json
import os

from checker import check
from wnd_instance import parse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
rows = []
for sol in sorted(glob.glob(os.path.join(DATA, 'sol', '*.sol'))):
    base = os.path.basename(sol)
    inst = parse(os.path.join(DATA, base.split('.')[0] + '.gms'))
    vals = {}
    for line in open(sol):
        p = line.split()
        if len(p) == 2:
            vals[p[0]] = float(p[1])
    design = []
    for a in inst['arcs']:
        sel = [k for k, o in enumerate(a['options']) if vals.get(o['b'], 0) > 0.5]
        assert len(sel) == 1, (base, a)
        design.append(sel[0])
    r = check(inst, design)
    r.update(point=base, objvar_in_sol=vals.get('objvar'))
    rows.append(r)
    print(json.dumps({k: r[k] for k in ('point', 'cost', 'objvar_in_sol', 'feasible', 'min_head_margin',
                                         'min_velocity_margin', 'min_upper_margin', 'conservation_residual')}))
    json.dump(dict(design=design), open(os.path.join(HERE, 'designs', base + '.json'), 'w'))
json.dump(rows, open(os.path.join(HERE, 'minlplib_points_check.json'), 'w'), indent=1)
assert rows, 'no points checked'
print('points checked:', len(rows))
