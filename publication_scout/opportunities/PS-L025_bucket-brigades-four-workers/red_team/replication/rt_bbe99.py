"""Spot-check BBE99 Sec.5 Region-k cycle lengths (v = (r1, 0.75, 1)) with the red-team float event sim.
Float only (EXPERIMENTAL-level evidence). usage: python3 rt_bbe99.py burnin maxper r1 [r1 ...]"""
import sys, random
from rt_sim import one_reset
burn = int(sys.argv[1]); maxper = int(sys.argv[2])
for r1 in map(float, sys.argv[3:]):
    v = [r1, 0.75, 1.0]
    rng = random.Random(1)
    p = [0.0] + sorted([rng.random(), rng.random()])
    for _ in range(burn): p = one_reset(p, v, tol=1e-13)
    q0 = p; per = None
    for k in range(1, maxper+1):
        p = one_reset(p, v, tol=1e-13)
        if max(abs(a-b) for a, b in zip(p, q0)) < 1e-9:
            per = k; break
    print(f"r1={r1}: period {per} (burn-in {burn})", flush=True)
