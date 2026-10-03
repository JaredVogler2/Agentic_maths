"""Random rational samples p_i = k/100000, k uniform in [29290, 38196] (strictly inside the R-range).
mode exact: Fractions (A: OPT and GPTA*); mode float: floats. Seed fixed. Writes random_<mode>_N<N>.jsonl"""
import sys, json, random, time
from fractions import Fraction as F
from nested_dp import make_solver, gpta_best, pairwise_adaptive
N, cnt, mode, seed = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
rng = random.Random(seed); out = open(f"random_{mode}_N{N}.jsonl", "w")
n = nv = 0; t0 = time.time(); gaps = []
for _ in range(cnt):
    ks = [rng.randint(29290, 38196) for _ in range(N)]
    p = [F(k, 100000) for k in ks] if mode == "exact" else [k / 100000 for k in ks]
    q = [1 - x for x in p]; one = F(1) if mode == "exact" else 1.0
    V, f = make_solver(q, one=one); o = V(f, 0); g, order = gpta_best(q, one=one); w = pairwise_adaptive(q, one=one)
    gap = g - o; viol = gap > 0 if mode == "exact" else gap > 1e-9
    n += 1; nv += viol; gaps.append(float(gap))
    out.write(json.dumps({"k": ks, "opt": str(o), "gpta_star": str(g), "order": order,
                          "adaptive_eq_opt": (w == o) if mode == "exact" else abs(w - o) < 1e-9,
                          "gap": str(gap), "viol": bool(viol)}) + "\n")
print(f"N={N} mode={mode} seed={seed}: checked {n} random instances; violations {nv}; max gap {max(gaps):.3e}; "
      f"{time.time()-t0:.1f}s", flush=True)
