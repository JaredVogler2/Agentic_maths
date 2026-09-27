#!/usr/bin/env python3
"""Conjecture 5.1 of Emanuel's thesis (attributed there to [23]): for all sufficiently large M there is an IRDCS of
length exactly 4M - 3 with minimum modulus M.  Emanuel established it for M < 20 and did not find one for M = 20.

For each M in [LO, HI], CP-SAT looks for an IRDCS of [1, 4M-3] with every modulus >= M and at least one modulus
equal to M (so the minimum modulus is exactly M).  Each solution is checked by the literal definition and written
to certs51/M###.json.  Usage: conj51.py LO HI TIME_LIMIT [WORKERS]
"""
import json, sys, time
from pathlib import Path
from ortools.sat.python import cp_model
HERE = Path(__file__).resolve().parent


def solve(M, tl, workers):
    n = 4 * M - 3
    md = cp_model.CpModel()
    y = {(a, m): md.NewBoolVar("") for m in range(M, n) for a in range(1, m + 1) if a + m <= n}
    for m in range(M, n):
        l = [y[a, m] for a in range(1, m + 1) if (a, m) in y]
        (md.AddExactlyOne if m == M else md.AddAtMostOne)(l)
    for p in range(1, n + 1):
        md.AddExactlyOne([v for (a, m), v in y.items() if a <= p and (p - a) % m == 0])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(md)
    sol = sorted([c for c, v in y.items() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(v)],
                 key=lambda c: c[1])
    return n, s.StatusName(st), sol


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
    assert all(c == 1 for c in cov[1:]) and min(mods) == M


if __name__ == "__main__":
    lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    (HERE / "certs51").mkdir(exist_ok=True)
    for M in range(lo, hi + 1):
        out = HERE / "certs51" / f"M{M:03d}.json"
        if out.exists():
            continue
        t0 = time.time()
        n, st, sol = solve(M, tl, workers)
        row = {"M": M, "n": n, "status": st, "secs": round(time.time() - t0, 1)}
        if sol:
            check(n, sol, M)
            out.write_text(json.dumps({"n": n, "min_modulus": M, "classes": sol}) + "\n")
        with open(HERE / "conj51.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
