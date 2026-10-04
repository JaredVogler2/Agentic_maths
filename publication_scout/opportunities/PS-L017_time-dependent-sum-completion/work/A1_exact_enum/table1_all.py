"""All 22 cells of S1 Table 1: empirical sampling distribution of r_II (exact counts from venum, K instances per n,
components drawn uniformly without repetition from {lo..99}) and Monte Carlo p-values for the published k-run averages
(lower tail P(mean_k <= pub), upper tail P(mean_k >= pub)); B resamples with numpy (seeded).
Usage: table1_all.py seed K lo B"""
import random, subprocess, sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE1 = {6: (37.50, 36.67), 7: (20.00, 18.75), 8: (31.25, 30.21), 9: (17.19, 16.56), 10: (26.25, 26.56),
          11: (14.77, 15.34), 12: (18.44, 12.51), 13: (13.75, 13.95), 14: (20.96, 18.30), 15: (13.64, 13.10),
          16: (18.84, 13.63)}
seed, K, lo, B = map(int, sys.argv[1:5])
rng = random.Random(seed); g = np.random.default_rng(seed)
print(f"seed={seed} K={K} pool={lo}..99 B={B}")
tot = 0
for n in range(6, 17):
    inp = ''.join(f"{n} 1 {' '.join(map(str, rng.sample(range(lo, 100), n)))}\n" for _ in range(K))
    out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip', '--allow1'], input=inp, capture_output=True,
                         text=True, check=True).stdout.strip().split('\n')
    assert len(out) == K; tot += K
    r = np.array([100 * int(dict(t.split('=', 1) for t in l.split())['nVII']) /
                  int(dict(t.split('=', 1) for t in l.split())['nV']) for l in out])
    for k, pub in zip((5, 15), TABLE1[n]):
        means = r[g.integers(0, K, size=(B, k))].mean(axis=1)
        plo = (means <= pub + 1e-9).mean(); phi = (means >= pub - 1e-9).mean()
        print(f"n={n:2d} k={k:2d} pub={pub:6.2f} mean={r.mean():6.2f} sd={r.std():5.2f} P_low={plo:.2e} P_high={phi:.2e}")
print(f"instances_checked={tot}")
