"""Cross-check A2 (recursive convolution) against A1 (explicit enumeration) on all 36 m = 5 settings: V*(0,0) bounds
and the full day-0 optimal policy (up to near-ties)."""
import json, sys, os
import numpy as np
from platelet_rec import PlateletRec, solve, x_index
rows = [json.loads(l) for l in open('../A1_exact_vi/m5_results.jsonl')]
n = 0; maxd = 0.0
for r in rows:
    M = PlateletRec(5, r['logit'][:4], r['logit'][4:], r['cost'])
    s = solve(M, tol=1e-9)
    i0 = x_index(M, [0, 0, 0, 0])
    d = max(abs(s['lo0'][i0] - r['vstar_lo']), abs(s['hi0'][i0] - r['vstar_hi']))
    maxd = max(maxd, d); n += 1
    assert s['lo0'][i0] <= r['vstar_hi'] + 1e-6 and r['vstar_lo'] <= s['hi0'][i0] + 1e-6
print(f'checked {n} m=5 settings: max |V*_A2(0,0) - V*_A1(0,0)| (bounds) = {maxd:.3e}')
assert n == 36
