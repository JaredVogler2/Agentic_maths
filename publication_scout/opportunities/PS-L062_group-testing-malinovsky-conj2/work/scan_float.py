"""Float screen of Conjecture 2: OPT_nested vs GPTA* (min over orders), plus adaptive GPTA-structured optimum.
Grid: all multisets of size N from p in {30,...,38}/100 (all strictly inside (1-1/sqrt2,(3-sqrt5)/2)).
Writes one JSON line per instance. Exact confirmation is done separately (exact_confirm.py)."""
import json, sys, time
from itertools import combinations_with_replacement
from nested_dp import make_solver, gpta_best, pairwise_adaptive
N = int(sys.argv[1]); out = open(f"scan_float_N{N}.jsonl", "w")
grid = list(range(30, 39))
n = nviol = 0; maxgap = 0.0; t0 = time.time()
for ps in combinations_with_replacement(grid, N):
    q = [1 - k / 100 for k in ps]
    V, f = make_solver(q, one=1.0); o = V(f, 0)
    g, order = gpta_best(q, one=1.0)
    w = pairwise_adaptive(q, one=1.0)
    gap = g - o; n += 1
    viol = gap > 1e-9
    nviol += viol; maxgap = max(maxgap, gap)
    out.write(json.dumps({"p_percent": ps, "opt": o, "gpta_star": g, "best_order": order, "adaptive_pairwise": w,
                          "gap": gap, "viol": bool(viol)}) + "\n")
print(f"N={N} checked {n} grid instances, float violations (gap>1e-9): {nviol}, max gap {maxgap:.3e}, "
      f"{time.time()-t0:.1f}s")
