"""Oracle 1: exact Om||Cmax solver with OR-tools CP-SAT.

Instance: P[i][j] = processing time of job j on machine i (non-negative integers).
Model: one interval per nonzero operation; NoOverlap per machine and per job; minimize makespan.
Returns (status_name, makespan, starts) where starts[(i,j)] = start time of operation (i,j).
Single worker for reproducibility.
"""
from ortools.sat.python import cp_model


def solve(P, time_limit=60.0, upper=None, fixed_makespan=None):
    m = len(P)
    n = len(P[0])
    horizon = sum(sum(r) for r in P)
    if horizon == 0:
        return "OPTIMAL", 0, {}
    model = cp_model.CpModel()
    C = model.NewIntVar(0, horizon, "C")
    starts, ivs_m, ivs_j = {}, [[] for _ in range(m)], [[] for _ in range(n)]
    for i in range(m):
        for j in range(n):
            p = P[i][j]
            if p == 0:
                continue
            s = model.NewIntVar(0, horizon - p, f"s{i}_{j}")
            iv = model.NewFixedSizeIntervalVar(s, p, f"iv{i}_{j}")
            starts[(i, j)] = s
            ivs_m[i].append(iv)
            ivs_j[j].append(iv)
            model.Add(s + p <= C)
    for L in ivs_m + ivs_j:
        if len(L) > 1:
            model.AddNoOverlap(L)
    if fixed_makespan is not None:
        model.Add(C <= fixed_makespan)
    else:
        if upper is not None:
            model.Add(C <= upper)
        model.Minimize(C)
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = time_limit
    st = solver.Solve(model)
    name = solver.StatusName(st)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return name, int(solver.Value(C)), {k: int(solver.Value(v)) for k, v in starts.items()}
    return name, None, None


def beta(P):
    loads = [sum(r) for r in P]
    lens = [sum(P[i][j] for i in range(len(P))) for j in range(len(P[0]))]
    return max(loads + lens)
