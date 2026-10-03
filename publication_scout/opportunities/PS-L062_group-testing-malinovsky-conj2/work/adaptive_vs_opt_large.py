"""Float check, N=9,10 (GPTA* by brute force over orders is too costly here): does OPT_nested equal the
adaptive GPTA-structured pairwise optimum? Random p_i = k/100000, k in [29290,38196]."""
import random, time
from nested_dp import make_solver, pairwise_adaptive
rng = random.Random(910)
for N in (9, 10):
    n = eq = 0; t0 = time.time(); md = 0
    for _ in range(20):
        q = [1 - rng.randint(29290, 38196) / 100000 for _ in range(N)]
        V, f = make_solver(q, one=1.0); o = V(f, 0); w = pairwise_adaptive(q, one=1.0)
        n += 1; eq += abs(o - w) < 1e-9; md = max(md, abs(o - w))
    print(f"N={N}: checked {n} random instances; adaptive==opt (1e-9) in {eq}; max |diff| {md:.2e}; {time.time()-t0:.1f}s")
