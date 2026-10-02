"""Find a {2,3}-class IRDCS of [1,n] minimising the number of classes (d,a) that are NOT the middle or an end of a
linear run (d-k,a-s),(d,a),(d+k,a+s) with k in {1,2}, |s| <= 3, all three classes of the same size. Exploratory."""
import sys, json
from ortools.sat.python import cp_model
n = int(sys.argv[1]); tl = float(sys.argv[2]); N = n + 1; M = -(-N // 4)
m = cp_model.CpModel(); x = {}; h = {}
byp = {p: [] for p in range(1, n + 1)}; byd = {}
for d in range(M, n):
    for a in range(1, d + 1):
        pts = list(range(a, n + 1, d))
        if len(pts) in (2, 3):
            x[d, a] = m.NewBoolVar(""); h[d, a] = len(pts)
            for p in pts: byp[p].append(x[d, a])
            byd.setdefault(d, []).append(x[d, a])
for p in byp: m.AddExactlyOne(byp[p])
for d in byd: m.AddAtMostOne(byd[d])
# middle-of-run indicators
mid = {}
for (d, a) in x:
    for k in (1, 2):
        for s in range(-3, 4):
            L, R = (d - k, a - s), (d + k, a + s)
            if L in x and R in x and h[L] == h[d, a] == h[R]:
                y = m.NewBoolVar(""); m.AddImplication(y, x[L]); m.AddImplication(y, x[R]); m.AddImplication(y, x[d, a])
                mid[(d, a, k, s)] = y
inrun = {}
for (d, a) in x:
    terms = []
    for k in (1, 2):
        for s in range(-3, 4):
            for c in ((d, a), (d - k, a - s), (d + k, a + s)):
                if (c[0], c[1], k, s) in mid: terms.append(mid[(c[0], c[1], k, s)])
    z = m.NewBoolVar("");  # z = 1 means class used and not in any run
    m.Add(sum(terms) + z >= 1).OnlyEnforceIf(x[d, a]); inrun[d, a] = z
m.Minimize(sum(inrun.values()))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 4
r = s.Solve(m); print(s.StatusName(r), s.ObjectiveValue() if r in (2, 4) else None, s.BestObjectiveBound(), flush=True)
if r in (2, 4):
    sol = sorted((d, a, h[d, a], s.Value(inrun[d, a])) for (d, a) in x if s.Value(x[d, a]))
    print(json.dumps({"n": n, "classes": sol}))
