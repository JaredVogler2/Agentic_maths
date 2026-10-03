#!/usr/bin/env python3
"""A2: LP-diving primal heuristic + reduced-cost variable fixing + HiGHS MIP, for hard weighted instances.
1. Solve the LP (CF-CYCLE or PIEF-CYCLE + PIEF-CHAIN), keep its exact dual bound UB (kep_solve.lp_dual_bound).
2. Dive: repeatedly fix to 1 every column with LP value >= 0.9 (or the largest fractional one), re-solve, until integral.
3. Reduced-cost fixing: with incumbent value z and LP bound U, any column whose LP reduced cost r_j satisfies
   U - |r_j| < z + 1 cannot be 1 in a solution better than z (standard RCVF argument; integer objective). Those columns
   are fixed to 0 and the remaining MIP is solved with HiGHS starting from the incumbent.
   NOTE: the RCVF step uses floating-point reduced costs, so its optimality claim is EXPERIMENTAL unless the final
   bound is re-certified (the exact LP dual bound of step 1 is certified independently of this step).
Usage: dive_then_mip.py INSTANCE K L w|u --cycle cf|pief --time T --out OUT.json
"""
import argparse, json, sys, time, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "A1_cf_pief_highs"))
import highspy
from kep_solve import load, build, make_highs, lp_dual_bound, extract

ap = argparse.ArgumentParser()
ap.add_argument("inst"); ap.add_argument("K", type=int); ap.add_argument("L", type=int); ap.add_argument("w")
ap.add_argument("--cycle", default="cf"); ap.add_argument("--time", type=float, default=1200); ap.add_argument("--out")
a = ap.parse_args()
t0 = time.time()
V, nR, nN, arcs = load(a.inst, a.w == "w")
c, M, lo, hi, rkeys, rtype, meta = build(V, nR, nN, arcs, a.K, a.L, a.cycle)
res = dict(instance=os.path.basename(a.inst), K=a.K, L=a.L, weighted=a.w == "w", cycle_model=a.cycle, chain_model="pief",
           method="LP-dive + RCVF + HiGHS MIP", ncols=len(c), nrows=M.shape[0])
h = make_highs(c, M, lo, hi, False, a.time)
h.run()
lpv = h.getInfo().objective_function_value
sol = h.getSolution()
B = lp_dual_bound(c, M, rkeys, rtype, sol.row_dual)
U = B.numerator // B.denominator
res.update(lp_value=lpv, lp_dual_bound_exact=f"{B.numerator}/{B.denominator}", lp_dual_bound_floor=U)
rc = np.array(sol.col_dual)  # reduced costs of the root LP
print("LP", lpv, "certified floor", U, "t", round(time.time() - t0, 1), flush=True)
# ---- dive
nc = len(c)
lower = np.zeros(nc)
x = np.array(sol.col_value)
it = 0
while True:
    frac = (x > 1e-6) & (x < 1 - 1e-6)
    if not frac.any():
        break
    it += 1
    cand = np.where((x >= 0.9) & (lower < 1))[0]
    if len(cand) == 0:
        j = int(np.argmax(np.where(frac, x, -1)))
        cand = np.array([j])
    for j in cand:
        lower[j] = 1
    h.changeColsBounds(len(cand), cand.astype(np.int32), np.ones(len(cand)), np.ones(len(cand)))
    h.run()
    if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        # infeasible after fixing: undo last batch, fix only the single largest
        h.changeColsBounds(len(cand), cand.astype(np.int32), np.zeros(len(cand)), np.ones(len(cand)))
        for j in cand: lower[j] = 0
        j = int(cand[np.argmax(x[cand])])
        lower[j] = 1
        h.changeColsBounds(1, np.array([j], dtype=np.int32), np.ones(1), np.ones(1))
        h.run()
        if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
            print("dive failed"); break
    x = np.array(h.getSolution().col_value)
    if time.time() - t0 > a.time / 3:
        print("dive time budget hit"); break
xi = (x > 0.5).astype(float)
# feasibility of xi w.r.t. rows
Ax = M @ xi
feas = bool(np.all(Ax <= hi + 1e-9) and np.all(Ax >= lo - 1e-9)) and not ((x > 1e-6) & (x < 1 - 1e-6)).any()
z = int(round(float(c @ xi))) if feas else 0
res.update(dive_iters=it, dive_value=z, dive_feasible=feas, dive_s=round(time.time() - t0, 1))
print("dive", z, feas, "iters", it, "t", round(time.time() - t0, 1), flush=True)
best_x = xi if feas else None
# ---- RCVF + MIP
keep = np.ones(nc, dtype=bool)
if feas:
    # for a max problem, a column at 0 in the LP optimum has reduced cost <= 0; setting it to 1 costs >= |rc|
    keep = ~((x_root := np.array(sol.col_value)) < 1e-9) | (lpv - np.abs(rc) >= z + 1 - 1e-6)
    keep |= xi > 0.5
res["rcvf_kept_cols"] = int(keep.sum())
print("RCVF keeps", int(keep.sum()), "of", nc, flush=True)
idx = np.where(keep)[0]
cs = c[idx]; Ms = M[:, idx]
rem = max(10.0, a.time - (time.time() - t0))
h2 = make_highs(cs, Ms, lo, hi, True, rem)
if best_x is not None:
    hs = highspy.HighsSolution(); hs.col_value = list(best_x[idx]); hs.value_valid = True
    h2.setSolution(hs)
h2.run()
info = h2.getInfo(); st = h2.getModelStatus()
res["mip_status"] = h2.modelStatusToString(st)
res["mip_dual_bound_highs_on_rcvf_model"] = info.mip_dual_bound
xs = np.array(h2.getSolution().col_value) if info.primal_solution_status == 2 else None
if xs is not None:
    xfull = np.zeros(nc); xfull[idx] = (xs > 0.5)
    v2 = int(round(float(c @ xfull)))
    if best_x is None or v2 > z:
        best_x = xfull; z = v2
if best_x is not None:
    res["primal_value"] = z
    cy, ch = extract(list(best_x), meta, nR, V)
    res["solution"] = dict(cycles=cy, chains=ch)
res["certified_gap"] = (U - z) if best_x is not None else None
res["total_s"] = round(time.time() - t0, 1)
if a.out:
    json.dump(res, open(a.out, "w"))
print(json.dumps({k: v for k, v in res.items() if k != "solution"}), flush=True)
