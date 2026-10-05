"""Distributional re-check of S1 Table 1 (average r_II = 100 |V_II|/|V_I| over random instances, components drawn
without repetition from {1..99}). S1's instances are not published, so only consistency of the published averages with
the sampling distribution can be tested. Here "n" in Table 1 is taken in the convention of S1's Examples 1-5
(n = number of coefficients including a_0; |V_I| = 2^(n-2)); this convention is confirmed by Examples 1-5 (see
examples_out.txt). Exact counts come from venum (C), whose |V_II| agrees with pdef.py on all cross-check instances.
Usage: python3 table1.py <seed> <K> <pool: 1_99 | 2_99>
"""
import random, subprocess, sys, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE1 = {6: (37.50, 36.67), 7: (20.00, 18.75), 8: (31.25, 30.21), 9: (17.19, 16.56), 10: (26.25, 26.56),
          11: (14.77, 15.34), 12: (18.44, 12.51), 13: (13.75, 13.95), 14: (20.96, 18.30), 15: (13.64, 13.10),
          16: (18.84, 13.63)}
seed, K, pool = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
lo = 1 if pool == '1_99' else 2
rng = random.Random(seed)
print(f"seed={seed} K={K} pool={pool}")
print("n  mean_rII  sd_rII  min  max  | S1 r(5) r(15) | z5 z15 (z = (published-mean)/(sd/sqrt k))  P(r_II const)")
for n in range(6, 17):
    inp = ''.join(f"{n} 1 {' '.join(map(str, rng.sample(range(lo, 100), n)))}\n" for _ in range(K))
    out = subprocess.run([os.path.join(HERE, 'venum'), '--noflip', '--allow1'], input=inp, capture_output=True,
                         text=True, check=True).stdout.strip().split('\n')
    assert len(out) == K
    r = []
    for line in out:
        kv = dict(t.split('=', 1) for t in line.split())
        r.append(100 * int(kv['nVII']) / int(kv['nV']))
    mu, sd = st.mean(r), st.pstdev(r)
    p5, p15 = TABLE1[n]
    z5 = (p5 - mu) / (sd / 5 ** .5) if sd > 0 else float('nan')
    z15 = (p15 - mu) / (sd / 15 ** .5) if sd > 0 else float('nan')
    print(f"{n:2d} {mu:8.2f} {sd:7.2f} {min(r):6.2f} {max(r):6.2f} | {p5:6.2f} {p15:6.2f} | {z5:6.2f} {z15:6.2f}")
print(f"instances_checked={11 * K}")
