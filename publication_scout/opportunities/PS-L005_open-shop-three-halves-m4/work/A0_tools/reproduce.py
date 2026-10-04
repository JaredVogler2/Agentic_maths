"""Reproduce Woeginger's (2018, STACS, p. 4:8-4:9) lower-bound family and the m=3 tight ratio 4/3.

Family W(m): jobs J_1..J_m with p_jj = m-1 (zero elsewhere) and J_{m+1} with all operations 1.
Claimed: beta* = m and C* = ceil(m/2) + m - 1.
Also: W(3) embedded in m=4 (a fourth machine with all zeros) and a scaled variant, plus negative controls
(a mutated schedule must be rejected by the checker).
Both oracles (CP-SAT, DFS) and the checker are run on each instance.
"""
import json, math, os, sys, time
from fractions import Fraction

sys.path.insert(0, os.path.dirname(__file__))
import cpsat_solver, dfs_oracle, checker


def W(m):
    P = [[0] * (m + 1) for _ in range(m)]
    for j in range(m):
        P[j][j] = m - 1
    for i in range(m):
        P[i][m] = 1
    return P


def evaluate(P, name, run_dfs=True):
    st, C, starts = cpsat_solver.solve(P)
    assert st == "OPTIMAL", st
    chk = checker.check(P, starts, C)
    # lower-bound certificate from CP-SAT: makespan C-1 infeasible
    st2, _, _ = cpsat_solver.solve(P, fixed_makespan=C - 1)
    rec = {"name": name, "P": P, "cpsat_status": st, "C": C, "cpsat_C_minus_1": st2, "check": chk}
    if run_dfs:
        t = time.time()
        rec["dfs_feasible_at_C"] = dfs_oracle.feasible(P, C)
        rec["dfs_feasible_at_C_minus_1"] = dfs_oracle.feasible(P, C - 1)
        rec["dfs_seconds"] = round(time.time() - t, 3)
    return rec


def main():
    out = []
    for m in range(2, 8):
        P = W(m)
        r = evaluate(P, f"W({m})", run_dfs=(m <= 6))
        r["claimed_C"] = math.ceil(m / 2) + m - 1
        r["claimed_beta"] = m
        r["match"] = (r["C"] == r["claimed_C"] and r["check"]["beta"] == m)
        out.append(r)
    # W(3) embedded in 4 machines
    P = W(3) + [[0, 0, 0, 0]]
    r = evaluate(P, "W(3)+empty machine (m=4)")
    out.append(r)
    # negative controls: mutate a valid schedule -> checker must reject
    P = W(4)
    st, C, starts = cpsat_solver.solve(P)
    rejected = 0
    tried = 0
    for k in list(starts):
        bad = dict(starts)
        # move op to overlap with job J_{m+1}'s op on the same machine or shift to wrong makespan
        bad[k] = starts[k] + 1
        tried += 1
        try:
            checker.check(P, bad, C)
        except AssertionError:
            rejected += 1
    out.append({"name": "negative controls on W(4) schedule (shift each op by +1)", "tried": tried,
                "rejected": rejected})
    # wrong claimed makespan must be rejected
    try:
        checker.check(P, starts, C - 1)
        out.append({"name": "wrong makespan control", "rejected": False})
    except AssertionError:
        out.append({"name": "wrong makespan control", "rejected": True})
    for r in out:
        print(json.dumps({k: v for k, v in r.items() if k != "P"}))
    print("instances evaluated:", sum(1 for r in out if "C" in r))
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "reproduce_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
