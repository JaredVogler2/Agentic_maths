"""Exact method 1: CP-SAT over integer start times (interval + NoOverlap), generic model.

Integer starts suffice (left-shift argument, standard; Sec. 3 eq. (1) of the paper and Baptiste et al. 2004).
No structural lemma of the paper is used. Objective = sum w_j * max(0, s_j + P - d_j), exact integers.
An upper bound on the objective (cost of a verified feasible schedule) may be supplied; it only restricts
the search to schedules of cost <= ub and therefore cannot hide a better schedule.
"""
import json
import sys
from ortools.sat.python import cp_model


def solve(jobs, P, ub=None, time_limit=1500.0, workers=2, hint=None):
    N = len(jobs)
    horizon = max(j["r"] for j in jobs) + N * P
    md = cp_model.CpModel()
    S, T, iv = [], [], []
    for idx, j in enumerate(jobs):
        s = md.NewIntVar(j["r"], horizon - P, f"s{idx}")
        t = md.NewIntVar(0, horizon, f"t{idx}")
        md.Add(t >= s + P - j["d"])
        iv.append(md.NewFixedSizeIntervalVar(s, P, f"i{idx}"))
        S.append(s)
        T.append(t)
    md.AddNoOverlap(iv)
    obj = sum(j["w"] * T[i] for i, j in enumerate(jobs))
    if ub is not None:
        md.Add(obj <= ub)
    md.Minimize(obj)
    if hint:
        for i, j in enumerate(jobs):
            md.AddHint(S[i], hint[j["name"]])
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_workers = workers
    st = sv.Solve(md)
    res = dict(status=sv.StatusName(st), wall=sv.WallTime())
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res["obj"] = int(round(sv.ObjectiveValue()))
        res["bound"] = int(round(sv.BestObjectiveBound()))
        res["start"] = {j["name"]: sv.Value(S[i]) for i, j in enumerate(jobs)}
    return res
