"""Exact (Fraction) check of Conjecture 2 on a rational grid: OPT_nested by implementation A (bitmask DP) and by
implementation C (multiset DP), GPTA* = min over orders (implementation A, memoised GPTA recursion).
Usage: python3 exact_grid.py N v1,v2,... (p values in percent). Writes exact_grid_N<N>_<tag>.jsonl."""
import sys, json, time
sys.path.insert(0, '../work')
from fractions import Fraction as F
from itertools import combinations_with_replacement
from nested_dp import make_solver, gpta_best, pairwise_adaptive
from opt_multiset import opt as optC
N = int(sys.argv[1]); grid = [int(v) for v in sys.argv[2].split(',')]
tag = '-'.join(map(str, grid)); out = open(f"exact_grid_N{N}_{tag}.jsonl", "w")
n = nv = nmis = 0; t0 = time.time(); mingap = None; maxgap = None
for ps in combinations_with_replacement(grid, N):
    p = [F(k, 100) for k in ps]; q = [1 - x for x in p]
    V, f = make_solver(q, one=F(1)); oA = V(f, 0); oC = optC(p)
    g, order = gpta_best(q, one=F(1)); w = pairwise_adaptive(q, one=F(1))
    n += 1; nmis += (oA != oC); gap = g - oA; nv += (gap > 0)
    mingap = gap if mingap is None else min(mingap, gap); maxgap = gap if maxgap is None else max(maxgap, gap)
    out.write(json.dumps({"p_percent": ps, "optA": str(oA), "optC_equal": oA == oC, "gpta_star": str(g),
                          "order": order, "adaptive_eq_opt": w == oA, "gap": str(gap)}) + "\n")
print(f"N={N} grid={grid}: checked {n} instances exactly; A!=C mismatches {nmis}; violations (GPTA*>OPT) {nv}; "
      f"gap range [{float(mingap):.3e}, {float(maxgap):.3e}]; {time.time()-t0:.1f}s")
