"""Pilot: exact normality test for O3||Cmax integer instances via CP-SAT.
Instance: list of jobs, each a tuple of 3 nonnegative ints (p_1j, p_2j, p_3j).
Normal <=> a schedule with makespan Lmax exists (Lmax = max machine load)."""
from ortools.sat.python import cp_model
def lmax(inst): return max(sum(j[i] for j in inst) for i in range(3))
def omax(inst): return max(max(j) for j in inst)
def is_normal(inst, T=None, time_limit=60.0, workers=1):
    if T is None: T = lmax(inst)
    if max(sum(j) for j in inst) > T: return False, None
    m = cp_model.CpModel()
    mach = [[] for _ in range(3)]; jobs = [[] for _ in inst]; starts = {}
    for jj, job in enumerate(inst):
        for i, p in enumerate(job):
            if p == 0: continue
            s = m.NewIntVar(0, T - p, f"s{i}_{jj}")
            iv = m.NewIntervalVar(s, p, s + p, f"iv{i}_{jj}")
            mach[i].append(iv); jobs[jj].append(iv); starts[(i, jj)] = s
    for L in mach: m.AddNoOverlap(L)
    for L in jobs:
        if len(L) > 1: m.AddNoOverlap(L)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_search_workers = workers
    st = sv.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return True, {k: sv.Value(v) for k, v in starts.items()}
    if st == cp_model.INFEASIBLE: return False, None
    return None, None
if __name__ == "__main__":
    # known bad instance (Sevastyanov): one job (K,K,K) + 3 fillers of K-1 on each machine
    K = 20
    inst = [(K, K, K)] + [(K - 1, 0, 0)] * 3 + [(0, K - 1, 0)] * 3 + [(0, 0, K - 1)] * 3
    print("Lmax/omax =", lmax(inst) / omax(inst), "normal:", is_normal(inst)[0])
    inst2 = [(K, K, K)] + [(K - 1, 0, 0)] * 4 + [(0, K - 1, 0)] * 4 + [(0, 0, K - 1)] * 4
    print("with 4 fillers: Lmax/omax =", lmax(inst2) / omax(inst2), "normal:", is_normal(inst2)[0])
