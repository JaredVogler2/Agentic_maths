#!/usr/bin/env python3
"""Fluid template with defects, for thresholds where the plain template is N/A (odd r).

Moduli form a consecutive block [M, U] (U free: used[m+1] => used[m]); modulus m carries one maximal AP
{a, a+m, ..., a+(h-1)m} in [1, n] with a <= m, a+h*m >= n+1, h in {2, 3, 4}.  The base hit count is 3 below
T = ceil((n+1)/3) and 2 above; at most D moduli deviate from it.  Every x in [1, n] is covered exactly once.
Any solution is an exact cover, re-checked by least_length.check (literal definition).
Usage: template_defect.py M n TIME_LIMIT [D] [WORKERS]
"""
import json, sys, time
from pathlib import Path
from ortools.sat.python import cp_model
from least_length import check
HERE = Path(__file__).resolve().parent


def solve(M, n, tl, D=1, workers=4):
    N = n + 1
    T = -(-N // 3)
    md = cp_model.CpModel()
    y, used, dev = {}, {}, []
    for m in range(M, n):
        vs = []
        for h in (2, 3, 4):
            for a in range(1, m + 1):
                if a + (h - 1) * m <= n and a + h * m >= N:
                    v = md.NewBoolVar("")
                    y[a, m, h] = v
                    vs.append(v)
                    if h != (3 if m < T else 2):
                        dev.append(v)
        if not vs:
            break
        used[m] = md.NewBoolVar("")
        md.Add(sum(vs) == used[m])
    ms = sorted(used)
    md.Add(used[ms[0]] == 1)
    for m in ms[1:]:
        md.AddImplication(used[m], used[m - 1])
    md.Add(sum(dev) <= D)
    for x in range(1, n + 1):
        md.AddExactlyOne([v for (a, m, h), v in y.items() if a <= x <= a + (h - 1) * m and (x - a) % m == 0])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(md)
    sol = [[a, m] for (a, m, h), v in y.items() if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) and s.Value(v)]
    return s.StatusName(st), sol


if __name__ == "__main__":
    M, n, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    D = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    t0 = time.time()
    st, sol = solve(M, n, tl, D, w)
    row = {"M": M, "n": n, "D": D, "status": "DEFECT_TEMPLATE_" + st, "secs": round(time.time() - t0, 1)}
    if sol:
        check(n, sol, M)
        (HERE / "certs").mkdir(exist_ok=True)
        (HERE / "certs" / f"M{M:03d}_n{n}_defect.json").write_text(json.dumps(
            {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
        row["cert"] = f"certs/M{M:03d}_n{n}_defect.json"
    with open(HERE / "template_defect.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
