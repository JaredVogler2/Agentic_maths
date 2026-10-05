"""Exact method 1b: time-indexed 0-1 model on the candidate start grid Omega = {r_i + k p : 0 <= k < N},
solved by CP-SAT (exact integer arithmetic; boolean model, LP-strong).

Grid restriction: the earliest (left-shifted) schedule of any permutation starts every job at some r_i + k p,
0 <= k < N (standard; Baptiste et al. 2004, van den Akker et al. 2010; restated as eq. (1) in Chen-Hall).
Non-overlap on a grid: for every t' in Omega, at most one start lies in (t' - p, t'] (two overlapping starts
t1 < t2 are both counted at t' = t2). No structural lemma of Chen-Hall is used.
"""
from ortools.sat.python import cp_model


def solve_ti(jobs, P, ub=None, time_limit=1500.0, workers=2, hint=None):
    N = len(jobs)
    Om = sorted({j["r"] + k * P for j in jobs for k in range(N)})
    md = cp_model.CpModel()
    X = {}
    for idx, j in enumerate(jobs):
        for t in Om:
            if t >= j["r"]:
                X[idx, t] = md.NewBoolVar(f"x{idx}_{t}")
        md.AddExactlyOne([X[idx, t] for t in Om if (idx, t) in X])
    # capacity
    import bisect
    for tp in Om:
        lo = bisect.bisect_right(Om, tp - P)
        hi = bisect.bisect_right(Om, tp)
        win = Om[lo:hi]
        lits = [X[idx, t] for idx in range(N) for t in win if (idx, t) in X]
        if len(lits) > 1:
            md.AddAtMostOne(lits)
    obj = []
    for (idx, t), v in X.items():
        j = jobs[idx]
        c = j["w"] * max(0, t + P - j["d"])
        if c:
            obj.append(c * v)
    objexpr = sum(obj)
    if ub is not None:
        md.Add(objexpr <= ub)
    md.Minimize(objexpr)
    if hint:
        for idx, j in enumerate(jobs):
            s = hint[j["name"]]
            for t in Om:
                if (idx, t) in X:
                    md.AddHint(X[idx, t], 1 if t == s else 0)
    sv = cp_model.CpSolver()
    sv.parameters.max_time_in_seconds = time_limit
    sv.parameters.num_workers = workers
    st = sv.Solve(md)
    res = dict(status=sv.StatusName(st), wall=round(sv.WallTime(), 2), nvars=len(X), grid=len(Om))
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res["obj"] = int(round(sv.ObjectiveValue()))
        res["bound"] = int(round(sv.BestObjectiveBound()))
        start = {}
        for (idx, t), v in X.items():
            if sv.Value(v):
                start[jobs[idx]["name"]] = t
        res["start"] = start
    return res
