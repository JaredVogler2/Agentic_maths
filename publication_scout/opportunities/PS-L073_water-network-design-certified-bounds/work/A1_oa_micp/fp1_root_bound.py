"""Step 4: one OA-MILP relaxation solve of waternd_fosspoly1 (no no-goods), report HiGHS dual bound.
Valid lower bound because every tangent underestimates its convex term, so the MILP feasible set contains the
exact MICP feasible set (which equals the set of feasible designs); NOT a certified bound (floating point MILP)."""
import json, sys, time
from oa_solve import build, parse
ntan = int(sys.argv[1]); tl = float(sys.argv[2])
inst = parse('../data/waternd_fosspoly1.gms')
st = build(inst, ntan); h = st['h']
h.setOptionValue('time_limit', tl); h.setOptionValue('mip_rel_gap', 1e-6)
t0 = time.time(); h.run(); info = h.getInfo()
r = dict(instance=inst['name'], ntan=ntan, tangents=st['ntan'], status=h.modelStatusToString(h.getModelStatus()),
         dual_bound=info.mip_dual_bound, primal=info.objective_function_value, nodes=info.mip_node_count,
         seconds=round(time.time() - t0, 1), compare_tasseff_LB=27269.65)
print(json.dumps(r)); json.dump(r, open(f'fp1_root_bound_ntan{ntan}.json', 'w'), indent=1)
print('instances checked: 1 (fosspoly1), arcs', len(inst['arcs']))
