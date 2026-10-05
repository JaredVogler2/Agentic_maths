"""Exact method 3 (solver-reported, floating point): time-indexed 0-1 MIP on the candidate grid solved by SCIP or HiGHS.

Same formulation as lp_dual_cert.py (columns of cost > ub dropped, which preserves the optimum when ub is the
cost of a verified feasible schedule). All column costs are integers <= ub < 2^53, so they are represented
exactly in double precision; the solver's optimality claim is still floating-point and is labelled
"solver-reported". The returned schedule is re-evaluated by the exact definition-level checker.
"""
import bisect

from lp_dual_cert import grid


def build_cols(jobs, P, ub):
    Om = grid(jobs, P)
    cols = []
    for j, jb in enumerate(jobs):
        for ti, t in enumerate(Om):
            c = jb["w"] * max(0, t + P - jb["d"])
            if t >= jb["r"] and c <= ub:
                cols.append((j, ti, c))
    return Om, cols


def solve_scip(jobs, P, ub, time_limit=1500):
    from pyscipopt import Model, quicksum
    Om, cols = build_cols(jobs, P, ub)
    assert ub < 2**53
    m = Model()
    m.hideOutput()
    m.setParam("limits/time", time_limit)
    m.setParam("limits/gap", 0.0)
    m.setParam("limits/absgap", 0.0)
    m.setParam("lp/threads", 1)
    x = [m.addVar(vtype="B") for _ in cols]
    byjob = {}
    cap = [[] for _ in Om]
    for k, (j, ti, c) in enumerate(cols):
        byjob.setdefault(j, []).append(x[k])
        hi = bisect.bisect_left(Om, Om[ti] + P)
        for tp in range(ti, hi):
            cap[tp].append(x[k])
    for j in range(len(jobs)):
        m.addCons(quicksum(byjob[j]) == 1)
    for lst in cap:
        if len(lst) > 1:
            m.addCons(quicksum(lst) <= 1)
    m.setObjective(quicksum(c * x[k] for k, (_, _, c) in enumerate(cols)), "minimize")
    m.optimize()
    st = m.getStatus()
    res = dict(status=st, ncols=len(cols))
    if m.getNSols() > 0:
        start = {}
        for k, (j, ti, c) in enumerate(cols):
            if m.getVal(x[k]) > 0.5:
                start[jobs[j]["name"]] = Om[ti]
        res["start"] = start
        res["obj_float"] = m.getObjVal()
        res["dual_float"] = m.getDualbound()
    return res
