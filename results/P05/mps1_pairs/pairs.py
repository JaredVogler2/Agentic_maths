"""Pairs-only IRDCS: partition [1,n] into 2-point classes {a, a+d} (a <= d, a+2d >= n+1),
pairwise distinct d >= M. Optionally allow 3-point classes (h3=1). CP-SAT feasibility."""
import sys, json
from ortools.sat.python import cp_model

def solve(n, M, h3=False, tl=60, seed=0):
    N = n + 1
    m = cp_model.CpModel()
    cls = []
    for d in range(M, n):
        for a in range(1, d + 1):
            pts = list(range(a, n + 1, d))
            if len(pts) == 2 or (h3 and len(pts) == 3):
                cls.append((d, a, pts))
    v = [m.NewBoolVar("") for _ in cls]
    byp = {x: [] for x in range(1, n + 1)}
    byd = {}
    for i, (d, a, pts) in enumerate(cls):
        for x in pts: byp[x].append(v[i])
        byd.setdefault(d, []).append(v[i])
    for x in byp: m.AddExactlyOne(byp[x])
    for d in byd: m.AddAtMostOne(byd[d])
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = 4; s.parameters.random_seed = seed
    r = s.Solve(m)
    st = s.StatusName(r)
    sol = [cls[i][2] for i in range(len(cls)) if st in ("OPTIMAL", "FEASIBLE") and s.Value(v[i])]
    return st, sol

if __name__ == "__main__":
    n, M = int(sys.argv[1]), int(sys.argv[2]); h3 = len(sys.argv) > 3 and sys.argv[3] == "1"
    st, sol = solve(n, M, h3)
    print(json.dumps({"n": n, "M": M, "h3": h3, "status": st, "classes": sorted(sol)}))
