#!/usr/bin/env python3
"""Exact least length L(M) of an IRDCS with minimum modulus >= M.

For each M, scan n upward from the bound of Theorem LB (no IRDCS with all moduli >= M below it):
  * if the LP relaxation (GLOP) is infeasible, there is no cover at n;
  * otherwise run CP-SAT: INFEASIBLE = no cover (single-solver result); SAT = a cover, written to certs/ and checked
    by the literal definition.  The first SAT n is L(M), provided every smaller n was LP- or CP-SAT-infeasible.
One JSON line per M in least_length.jsonl.

Usage: least_length.py M_LO M_HI TIME_LIMIT_PER_SOLVE [WORKERS]
"""
import json, math, sys, time
from pathlib import Path
from verify_lb import first_unexcluded_n
from ortools.linear_solver import pywraplp
from ortools.sat.python import cp_model
HERE = Path(__file__).resolve().parent
LAM = (2 * math.sqrt(10) - 4) / 9


def classes(n, M):
    return [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]


def lp_feasible(n, M):
    s = pywraplp.Solver.CreateSolver("GLOP")
    cl = classes(n, M)
    y = {c: s.NumVar(0, 1, "") for c in cl}
    for m in range(M, n):
        l = [y[a, m] for a in range(1, m + 1) if (a, m) in y]
        if l:
            s.Add(sum(l) <= 1)
    for p in range(1, n + 1):
        s.Add(sum(v for (a, m), v in y.items() if a <= p and (p - a) % m == 0) == 1)
    return s.Solve() == pywraplp.Solver.OPTIMAL


def cpsat(n, M, tl, workers=4):
    md = cp_model.CpModel()
    cl = classes(n, M)
    y = {c: md.NewBoolVar("") for c in cl}
    for m in range(M, n):
        l = [y[a, m] for a in range(1, m + 1) if (a, m) in y]
        if l:
            md.AddAtMostOne(l)
    for p in range(1, n + 1):
        md.AddExactlyOne([v for (a, m), v in y.items() if a <= p and (p - a) % m == 0])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(md)
    sol = [c for c, v in y.items() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(v)]
    return s.StatusName(st), sol


def check(n, cl, M):
    cov = [0] * (n + 1)
    mods = set()
    for a, m in cl:
        assert 1 <= a <= m and m >= M and m not in mods
        mods.add(m)
        pts = list(range(a, n + 1, m))
        assert len(pts) >= 2
        for p in pts:
            cov[p] += 1
    assert all(c == 1 for c in cov[1:])


if __name__ == "__main__":
    lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    for M in range(lo, hi + 1):
        t0 = time.time()
        lbn = first_unexcluded_n(M)   # exact (verify_lb.m_prime)
        row = {"M": M, "theoremLB_excludes_n_below": lbn, "steps": {}}
        n, L = lbn, None
        while n <= 4 * M - 3:
            if not lp_feasible(n, M):
                row["steps"][n] = "LP_INFEASIBLE"
            else:
                st, sol = cpsat(n, M, tl, workers)
                row["steps"][n] = "CPSAT_" + st
                if sol:
                    check(n, sol, M)
                    (HERE / "certs").mkdir(exist_ok=True)
                    (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
                        {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
                    L = n
                    break
                if st != "INFEASIBLE":
                    break  # UNKNOWN: L(M) not determined
            n += 1
        proven = L is not None and all(v in ("LP_INFEASIBLE", "CPSAT_INFEASIBLE")
                                       for k, v in row["steps"].items() if int(k) < L)
        row["least_length"] = L if proven else None
        row["upper_bound_found"] = L
        row["4M-3"] = 4 * M - 3
        row["secs"] = round(time.time() - t0, 1)
        with open(HERE / "least_length.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
