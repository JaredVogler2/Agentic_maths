"""Search {2,3}-class IRDCS of [1,n] whose moduli form an interval [M,U] and whose first-point sequence a(d)
(d = M..U) is piecewise linear with as few breakpoints as possible (CP-SAT). Exploratory."""
import sys, json
from ortools.sat.python import cp_model
n = int(sys.argv[1]); tl = float(sys.argv[2]); N = n + 1
M = -(-N // 4)
m = cp_model.CpModel(); x = {}
byp = {p: [] for p in range(1, n + 1)}
D = list(range(M, n))
for d in D:
    for a in range(1, d + 1):
        pts = list(range(a, n + 1, d))
        if len(pts) in (2, 3):
            x[d, a] = m.NewBoolVar(""); [byp[p].append(x[d, a]) for p in pts]
for p in byp: m.AddExactlyOne(byp[p])
used = {d: m.NewBoolVar("") for d in D}
A = {}
for d in D:
    vs = [(a, x[d, a]) for a in range(1, d + 1) if (d, a) in x]
    m.Add(sum(v for _, v in vs) == used[d])
    A[d] = m.NewIntVar(0, d, ""); m.Add(A[d] == sum(a * v for a, v in vs))
for d in D[:-1]: m.AddImplication(used[d + 1], used[d])
m.Add(used[M] == 1)
brk = []
for d in D[1:-1]:
    b = m.NewBoolVar(""); brk.append(b)
    both = m.NewBoolVar(""); m.AddBoolAnd([used[d + 1]]).OnlyEnforceIf(both)
    m.Add(A[d + 1] - 2 * A[d] + A[d - 1] == 0).OnlyEnforceIf([used[d + 1], b.Not()])
m.Minimize(sum(brk))
s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tl; s.parameters.num_workers = 4
r = s.Solve(m); print(s.StatusName(r), s.ObjectiveValue() if r in (2, 4) else None, s.BestObjectiveBound())
if r in (2, 4):
    seq = [(d, s.Value(A[d]), len(range(s.Value(A[d]), n + 1, d))) for d in D if s.Value(used[d])]
    print(json.dumps({"n": n, "seq": seq}))
