#!/usr/bin/env python3
"""Relaxed fluid template for least-length searches (exploratory search model; any cover found is re-checked).

Model: the moduli are exactly the consecutive block [M, U]; every class has 2 or 3 points (free choice per modulus,
unlike least_length_fast.template, which fixes triples below N/3); every point of [1, n] is covered exactly once.
With t triples and p pairs, t + p = U - M + 1 and 3t + 2p = n, so U determines t.  Tries each feasible U in turn.
Usage: template_free.py n M TIME_LIMIT_PER_U [WORKERS [U1,U2,... [--moments]]]
Writes certs/M###_n###.json on success (after least_length.check, the literal-definition check).
"""
import json, sys
from pathlib import Path
from ortools.sat.python import cp_model
from least_length import check
HERE = Path(__file__).resolve().parent
MOMENTS = False


def solve(n, M, U, tl, workers):
    K = U - M + 1
    t = n - 2 * K
    if t < 0 or t > K:
        return "N/A", []
    md = cp_model.CpModel()
    y = {}
    for m in range(M, U + 1):
        for a in range(1, m + 1):
            k = len(range(a, n + 1, m))
            if k in (2, 3):
                y[a, m] = md.NewBoolVar("")
        md.AddExactlyOne([y[a, m] for a in range(1, m + 1) if (a, m) in y])
    for x in range(1, n + 1):
        md.AddExactlyOne([v for (a, m), v in y.items() if a <= x and (x - a) % m == 0])
    md.Add(sum(v for (a, m), v in y.items() if len(range(a, n + 1, m)) == 3) == t)
    if MOMENTS:  # redundant: the first and second moments of the covered points are those of [1, n]
        md.Add(sum(sum(range(a, n + 1, m)) * v for (a, m), v in y.items()) == n * (n + 1) // 2)
        md.Add(sum(sum(p * p for p in range(a, n + 1, m)) * v for (a, m), v in y.items())
               == n * (n + 1) * (2 * n + 1) // 6)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(md)
    sol = [c for c, v in y.items() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(v)]
    return s.StatusName(st), sol


if __name__ == "__main__":
    n, M, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    Us = [int(u) for u in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
    MOMENTS = "--moments" in sys.argv
    # try U in order of distance from the fluid-template prediction U ~ 0.721(n+1)
    for U in sorted(range(M + n // 3 - 1, n), key=lambda u: abs(u - 0.721 * (n + 1))):
        if Us and U not in Us:
            continue
        st, sol = solve(n, M, U, tl, workers)
        if st == "N/A":
            continue
        print(json.dumps({"n": n, "M": M, "U": U, "status": st}), flush=True)
        if sol:
            check(n, sol, M)
            (HERE / "certs").mkdir(exist_ok=True)
            (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
                {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
            print("FOUND", n, M, U, flush=True)
            break
