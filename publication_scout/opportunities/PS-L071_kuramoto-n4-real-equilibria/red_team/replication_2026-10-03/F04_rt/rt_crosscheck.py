#!/usr/bin/env python3
"""Match msolve's certified real boxes (ref node 4) one-to-one with the Krawczyk-certified angle roots."""
import json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_f04, rt_numeric
B, P = rt_f04.load('f04_params.json')
var, polys = rt_f04.system_strings(B, P, 4)
_, sols = rt_f04.run_msolve(var, polys, 'f04_xcheck')
ang = []
for s in sols:
    m = [float((a + b) / 2) for a, b in s]
    ang.append(np.array([np.arctan2(m[1], m[0]), np.arctan2(m[3], m[2]), np.arctan2(m[5], m[4])]))
out, R, C = rt_numeric.main('f04_params.json', 3000)
used = set(); maxd = 0
for a in ang:
    d = [np.max(np.abs(np.angle(np.exp(1j*(a - r))))) for r in R]
    j = int(np.argmin(d)); used.add(j); maxd = max(maxd, d[j])
res = [np.max(np.abs(rt_numeric.F(a, rt_numeric.load('f04_params.json')[0], np.array([float(p) for p in P[:3]])))) for a in ang]
print(json.dumps({'msolve_boxes': len(ang), 'matched_distinct_numeric_roots': len(used), 'max_angle_mismatch': maxd, 'max_residual_at_msolve_midpoints': max(res)}))
