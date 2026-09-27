#!/usr/bin/env python3
"""Least length L(M) at the LP threshold (faster variant of least_length.py).

For each M, starting from the bound of Theorem LB:
  1. for n = lbn, lbn+1, ...: while the LP relaxation is infeasible, prove it with an exact rational dual certificate
     (lp_exact.certify); stop at the first n0 where the LP is feasible or the exact certificate fails;
  2. at n0, look for a cover with the structured "fluid template" model (all moduli in [M, U] used, triples below
     ceil((n0+1)/3), pairs above), then with the generic CP-SAT model.  A cover found at n0 gives L(M) = n0, because
     every smaller n was excluded exactly (steps below lbn by Theorem LB).
The cover is written to certs/M###_n###.json after a literal-definition check.  One JSON line per M in
least_length_fast.jsonl.  Usage: least_length_fast.py M_LO M_HI TIME_LIMIT [WORKERS]
"""
import json, math, sys, time
from pathlib import Path
from verify_lb import first_unexcluded_n
from ortools.sat.python import cp_model
from least_length import lp_feasible, cpsat, check, LAM
from lp_exact import certify
from template_defect import solve as defect_template
HERE = Path(__file__).resolve().parent


def template(n, M, tl, workers):
    N = n + 1
    T = -(-N // 3)
    t = T - M
    r = n - 3 * t
    if t < 0 or r < 0 or r % 2:
        return "TEMPLATE_N/A", []
    U = T + r // 2 - 1
    md = cp_model.CpModel()
    y = {}
    for m in range(M, U + 1):
        h = 3 if m < T else 2
        for a in range(1, m + 1):
            last = a + (h - 1) * m
            if last <= n and last + m >= N:
                y[a, m] = md.NewBoolVar("")
        l = [y[a, m] for a in range(1, m + 1) if (a, m) in y]
        if not l:
            return "TEMPLATE_N/A", []
        md.AddExactlyOne(l)
    for x in range(1, n + 1):
        l = [v for (a, m), v in y.items() if a <= x and (x - a) % m == 0 and x <= a + (2 if m < T else 1) * m]
        if not l:
            return "TEMPLATE_INFEASIBLE_TRIVIAL", []
        md.AddExactlyOne(l)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(md)
    sol = [c for c, v in y.items() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(v)]
    return "TEMPLATE_" + s.StatusName(st), sol


if __name__ == "__main__":
    lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    for M in range(lo, hi + 1):
        t0 = time.time()
        lbn = first_unexcluded_n(M)   # exact (verify_lb.m_prime)
        row = {"M": M, "theoremLB_excludes_n_below": lbn, "steps": {}}
        n = lbn
        while True:
            if lp_feasible(n, M):
                break
            ok, _ = certify(n, M)
            if not ok:
                row["steps"][n] = "LP_INFEASIBLE_NOT_EXACTLY_CERTIFIED"
                break
            row["steps"][n] = "EXACT_LP_DUAL"
            n += 1
        row["lp_threshold"] = n
        L = None
        if "NOT_EXACTLY" not in json.dumps(row["steps"]):
            st, sol = template(n, M, tl, workers)
            row["at_threshold"] = [st]
            if not sol:   # one-defect template (template_defect.py): settles odd-r thresholds such as M = 26, 27
                st2, sol = defect_template(M, n, tl, 1, workers)
                row["at_threshold"].append("DEFECT_TEMPLATE_" + st2)
            if not sol:
                st2, sol = cpsat(n, M, tl, workers)
                row["at_threshold"].append("CPSAT_" + st2)
            if sol:
                check(n, sol, M)
                (HERE / "certs").mkdir(exist_ok=True)
                (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
                    {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
                L = n
        row["least_length"] = L
        row["4M-3"] = 4 * M - 3
        row["secs"] = round(time.time() - t0, 1)
        with open(HERE / "least_length_fast.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
