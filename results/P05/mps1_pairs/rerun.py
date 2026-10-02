import sys, json, time
from pairs import solve
tl = float(sys.argv[1])
for n in map(int, sys.argv[2:]):
    for seed in (1, 2, 3):
        t = time.time(); st, sol = solve(n, 2, h3=True, tl=tl, seed=seed)
        print(json.dumps({"n": n, "seed": seed, "status": st, "secs": round(time.time() - t, 1), "classes": sorted(sol)}), flush=True)
        if st in ("OPTIMAL", "FEASIBLE", "INFEASIBLE"): break
