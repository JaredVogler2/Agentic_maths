"""Red-team C-E check: HiGHS (not SCIP) time-indexed MIP on the candidate grid {r_i + kP : 0<=k<N},
built from the red-team C++ constructor (rt build).  Solver-reported (floating point); the incumbent
schedule is re-evaluated exactly with Python ints and compared with the paper's formula (29).
Usage: python3 highs_ti.py n [first_idx last_idx]
"""
import sys, subprocess, itertools, json, time, os
import highspy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from driver import graphs, delta_for, RT


def build(n, D, mut=0):
    out = subprocess.run([RT, "build", str(n), str(mut), "1"] + [str(x) for x in D], capture_output=True, text=True).stdout
    lines = out.strip().split("\n"); h = lines[0].split()
    par = {h[i]: int(h[i + 1]) for i in range(0, len(h), 2)}
    jobs = [(l.split()[0],) + tuple(map(int, l.split()[1:])) for l in lines[1:]]
    return par, jobs


def formula(n, D, par):
    E = list(itertools.combinations(range(n), 2)); best = 0
    for x in range(1 << n):
        best = max(best, sum(D[i] for i, (a, b) in enumerate(E) if (x >> a & 1) != (x >> b & 1)))
    return par["K"] - par["P"] // 2 * best


def solve(par, jobs, UB):
    P, N = par["P"], len(jobs)
    rel = sorted({r for _, r, _, _ in jobs})
    grid = sorted({r + k * P for r in rel for k in range(N)})
    cand = []
    for (nm, r, d, w) in jobs:
        # any job with w*T > UB cannot appear in a schedule of cost <= UB (valid UB filter)
        T = [t for t in grid if t >= r and w * max(0, t + P - d) <= UB]
        cand.append(T)
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
    h.setOptionValue("mip_rel_gap", 0.0); h.setOptionValue("mip_abs_gap", 0.5); h.setOptionValue("time_limit", 600.0)
    var = []; idx = 0; cols_cost = []
    for j, (nm, r, d, w) in enumerate(jobs):
        for t in cand[j]:
            var.append((j, t)); cols_cost.append(float(w * max(0, t + P - d)))
    nv = len(var)
    import numpy as np
    h.addVars(nv, np.zeros(nv), np.ones(nv))
    h.changeColsCost(nv, np.arange(nv, dtype=np.int32), np.array(cols_cost))
    h.changeColsIntegrality(nv, np.arange(nv, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * nv))
    byjob = {}
    for k, (j, t) in enumerate(var): byjob.setdefault(j, []).append(k)
    for j in range(N):
        ks = byjob.get(j, [])
        if not ks: return None
        h.addRow(1.0, 1.0, len(ks), np.array(ks, dtype=np.int32), np.ones(len(ks)))
    times = sorted({t for _, t in var})
    # capacity at every candidate start tau: starts in (tau-P, tau]
    srt = sorted(range(nv), key=lambda k: var[k][1]); ts = [var[k][1] for k in srt]
    import bisect
    for tau in times:
        lo = bisect.bisect_right(ts, tau - P); hi = bisect.bisect_right(ts, tau)
        ks = srt[lo:hi]
        if len(ks) > 1: h.addRow(-highspy.kHighsInf, 1.0, len(ks), np.array(ks, dtype=np.int32), np.ones(len(ks)))
    t0 = time.time(); h.run(); el = time.time() - t0
    st = h.modelStatusToString(h.getModelStatus()); info = h.getInfo()
    sol = h.getSolution().col_value
    starts = {}
    for k, (j, t) in enumerate(var):
        if sol[k] > 0.5: starts[j] = t
    return dict(status=st, obj=info.objective_function_value, dual=info.mip_dual_bound, gap=info.mip_gap, wall=round(el, 2),
                nvars=nv, starts=starts)


def exact_eval(par, jobs, starts):
    P = par["P"]
    if len(starts) != len(jobs): return None
    iv = sorted((starts[j], j) for j in range(len(jobs)))
    for (s, j) in iv:
        if s < jobs[j][1]: return None
    for (a, _), (b, _) in zip(iv, iv[1:]):
        if b < a + P: return None
    return sum(jobs[j][3] * max(0, starts[j] + P - jobs[j][2]) for j in range(len(jobs)))


if __name__ == "__main__":
    n = int(sys.argv[1]); gl = graphs(n)
    lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(gl) - 1)
    agree = tot = 0
    for gi in range(lo, hi + 1):
        E = gl[gi]; D = delta_for(n, E); par, jobs = build(n, D); V = formula(n, D, par)
        res = solve(par, jobs, par["K"])
        ex = exact_eval(par, jobs, res["starts"])
        ok = res["status"] == "Optimal" and ex == V and res["dual"] > V - 1
        tot += 1; agree += ok
        print(json.dumps(dict(idx=gi, edges=[[a + 1, b + 1] for a, b in E], formula=V, exact_eval=ex, status=res["status"],
                              dual=res["dual"], wall=res["wall"], nvars=res["nvars"], agree=ok)), flush=True)
    print(f"SUMMARY highs n={n} instances={tot} agree={agree}")
