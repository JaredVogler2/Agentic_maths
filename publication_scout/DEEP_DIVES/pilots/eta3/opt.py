"""Exact open-shop makespan (m machines) via CP-SAT. inst: list of jobs, each a tuple of m nonneg ints."""
from ortools.sat.python import cp_model
def lb(inst):
    m = len(inst[0])
    return max(max(sum(j[i] for j in inst) for i in range(m)), max(sum(j) for j in inst))
def omax(inst): return max(max(j) for j in inst)
def opt(inst, time_limit=30.0, workers=1):
    m = len(inst[0]); H = sum(sum(j) for j in inst)
    md = cp_model.CpModel(); mach = [[] for _ in range(m)]; ends = []
    for jj, job in enumerate(inst):
        ivs = []
        for i, p in enumerate(job):
            if p == 0: continue
            s = md.NewIntVar(0, H, ""); e = md.NewIntVar(0, H, "")
            iv = md.NewIntervalVar(s, p, e, ""); mach[i].append(iv); ivs.append(iv); ends.append(e)
        if len(ivs) > 1: md.AddNoOverlap(ivs)
    for L in mach: md.AddNoOverlap(L)
    C = md.NewIntVar(lb(inst), H, "C"); md.AddMaxEquality(C, ends); md.Minimize(C)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = time_limit; sv.parameters.num_search_workers = workers
    st = sv.Solve(md)
    if st == cp_model.OPTIMAL: return sv.Value(C)
    return None
