#!/usr/bin/env python3
"""Float hill-climb (NOT a certificate) on the reduced P=0 problem: maximise (N_c, N_c - N_h) by random
multiplicative/additive perturbations of b. Looks for N_c = 6 (would mean 20 real)."""
import numpy as np, sys, json
from sample import counts, frustr
seed, iters, restarts = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
best_overall = {}
for r in range(restarts):
    b = rng.standard_normal(6); nc, nh = counts(b); score = (nc, nc - nh)
    step = 0.3
    for it in range(iters):
        bn = b + step * rng.standard_normal(6) * np.abs(b).mean()
        try: c = counts(bn)
        except Exception: continue
        s = (c[0], c[0] - c[1])
        if s >= score:
            b, score = bn, s
        if it % 500 == 499: step = max(step * 0.7, 1e-3)
    key = (frustr(b),) + score
    best_overall[str(key)] = best_overall.get(str(key), 0) + 1
    print(json.dumps(dict(restart=r, neg_tri=int(frustr(b)), N_c=score[0], Nc_minus_Nh=score[1], b=list(b / np.abs(b).max()))), flush=True)
print('endpoint tally', best_overall); print('objects checked:', restarts * iters)
