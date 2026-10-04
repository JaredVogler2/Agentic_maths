#!/usr/bin/env python3
"""Lazy-constraint MILP (HiGHS) for the largest MMS gap given fixed 'MMS partitions' P_i (goods, n = 3).

Variables x[i][j] >= 0 (agent i's value of item j), delta. Constraints:
  every bundle B of P_i: x_i(B) >= 1           (so MMS_i >= 1)
  sum_j x[i][j] <= CAP                         (search-class restriction, recorded in the ledger)
  for every allocation A in the cut pool: OR_i  x_i(A_i) <= 1 - delta   (big-M with binaries z[A,i])
maximise delta. Separation: enumerate all 3^m allocations with numpy, add the allocations in which every agent
gets > 1 - delta (most violated first). At convergence, every allocation gives some agent <= (1-delta)*1 <= (1-delta)
MMS_i, i.e. Gap >= delta for the float solution; the solution is then rationalised and re-checked exactly by
verification/mms_exact.py. Discovery tool only.
usage: cutgen.py structure.json name
"""
import itertools, json, sys, time
import numpy as np, highspy

def solve(P, m, CAP=3.3, maxit=400, per_it=40, tlim=330, verbose=True):
    n = 3
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("mip_rel_gap", 1e-7); h.setOptionValue("time_limit", 60.0)
    inf = highspy.kHighsInf
    # columns: x[i][j] -> i*m+j ; delta -> 3m
    for i in range(n):
        for j in range(m):
            h.addCol(0.0, 0.0, CAP, 0, np.array([], dtype=np.int32), np.array([]))
    h.addCol(-1.0, 0.0, 0.25, 0, np.array([], dtype=np.int32), np.array([]))  # minimise -delta
    D = 3 * m
    for i in range(n):
        for B in P[i]:
            idx = np.array([i * m + j for j in B], dtype=np.int32)
            h.addRow(1.0, inf, len(idx), idx, np.ones(len(idx)))
        idx = np.array([i * m + j for j in range(m)], dtype=np.int32)
        h.addRow(-inf, CAP, len(idx), idx, np.ones(len(idx)))
    allocs = np.array(list(itertools.product(range(n), repeat=m)), dtype=np.int8)
    masks = [(allocs == i).astype(np.float64) for i in range(n)]
    BIG = CAP + 1.0
    t0 = time.time(); pool = 0
    for it in range(maxit):
        h.run()
        sol = np.array(h.getSolution().col_value)
        x = sol[:D].reshape(n, m); delta = sol[D]
        vals = np.stack([masks[i] @ x[i] for i in range(n)], axis=1)
        worst = vals.min(axis=1)
        viol = np.where(worst > 1 - delta + 1e-9)[0]
        if verbose:
            print(f"it {it} pool {pool} delta {delta:.6f} violated {len(viol)} t {time.time()-t0:.1f}", flush=True)
        if len(viol) == 0 or time.time() - t0 > tlim:
            return delta, x, len(viol) == 0, pool
        viol = viol[np.argsort(-worst[viol])][:per_it]
        for a in viol:
            A = allocs[a]
            zc = []
            for i in range(n):
                h.addCol(0.0, 0.0, 1.0, 0, np.array([], dtype=np.int32), np.array([]))
                zc.append(h.getNumCol() - 1)
                h.changeColIntegrality(zc[-1], highspy.HighsVarType.kInteger)
                # x_i(A_i) + delta + BIG*z <= 1 + BIG
                idx = [i * m + j for j in range(m) if A[j] == i] + [D, zc[-1]]
                coef = [1.0] * (len(idx) - 2) + [1.0, BIG]
                h.addRow(-inf, 1.0 + BIG, len(idx), np.array(idx, dtype=np.int32), np.array(coef))
            h.addRow(1.0, inf, 3, np.array(zc, dtype=np.int32), np.ones(3))
            pool += 1
    return delta, x, False, pool

if __name__ == "__main__":
    st = json.load(open(sys.argv[1]))[sys.argv[2]]
    d, x, conv, pool = solve(st["P"], st["m"], CAP=st.get("CAP", 3.3))
    print("RESULT", sys.argv[2], "delta", d, "converged", conv, "pool", pool)
    print("X", json.dumps(np.round(x, 6).tolist()))
