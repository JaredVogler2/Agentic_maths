"""Exact normality oracle 1 (CP-SAT). normal(inst) -> (True, starts) | (False, None) | (None, None) on timeout.
Normal <=> a schedule of makespan T = max(Lmax, dmax) exists. Integer start times are w.l.o.g. for integer data
(for fixed machine/job orders the earliest-start schedule is integral)."""
from ortools.sat.python import cp_model
from common import target
def normal(inst, time_limit=120.0, workers=1):
    T = target(inst)
    m = cp_model.CpModel(); mach = [[] for _ in range(3)]; jobs = [[] for _ in inst]; st = {}
    for j, job in enumerate(inst):
        for i, p in enumerate(job):
            if p == 0: continue
            s = m.NewIntVar(0, T - p, f"s{i}_{j}")
            iv = m.NewIntervalVar(s, p, s + p, f"iv{i}_{j}")
            mach[i].append(iv); jobs[j].append(iv); st[(i, j)] = s
    for L in mach: m.AddNoOverlap(L)
    for L in jobs:
        if len(L) > 1: m.AddNoOverlap(L)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_search_workers = workers
    r = sv.Solve(m)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE): return True, {k: sv.Value(v) for k, v in st.items()}
    if r == cp_model.INFEASIBLE: return False, None
    return None, None
