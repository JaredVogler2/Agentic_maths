"""Independent normalized linear programs, all row corners and synthetic tests."""
from csv import DictReader
from fractions import Fraction as F
from itertools import product
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

if not __debug__:
    raise SystemExit("Enable assertions")


def adversary(lo, hi, p):
    # One scaled row y and inverse minimum z for each system, plus scalar c.
    # Lower bound y >= 1. Only the nominated row needs an equality.
    n, m = lo.shape
    size = n*m+n+1
    H = np.zeros((2*n*m+n, size))
    for s, j in product(range(n), range(m)):
        i = s*m+j
        H[2*i, i], H[2*i, n*m+s] = -1, lo[s, j]
        H[2*i+1, i], H[2*i+1, n*m+s] = 1, -hi[s, j]
    bound = [(1, None)]*(n*m) + [(0, None)]*(n+1)
    best = float("inf")
    checked = 0
    for j in range(m):
        H[-n:, :] = 0
        for s in range(n):
            H[-n+s, s*m+j] = 1
            H[-n+s, -1] = -1
        for t in range(n):
            target = np.zeros(size)
            target[-1] = 1
            target[m*t:m*(t+1)] = -p
            for k in np.where(lo[t] <= hi[t].min())[0]:
                bounds = bound.copy()
                bounds[m*t+k] = (1, 1)
                fit = linprog(target, H, np.zeros(len(H)), bounds=bounds,
                              options={"primal_feasibility_tolerance": 1e-10,
                                       "dual_feasibility_tolerance": 1e-10})
                assert fit.success
                best = min(best, fit.fun)
                checked += 1
    return best, checked


def row_corners(L, U, p):
    choices = []
    for low, high in zip(L, U):
        options = []
        for x in product(*zip(low, high)):
            ratios = [v/min(x) for v in x]
            options.append((ratios, sum(w*y for w, y in zip(p, ratios))))
        choices.append(options)
    best = None
    for j in range(len(p)):
        costs = [min(x[j] for x, _ in options) for options in choices]
        for t, options in enumerate(choices):
            other = max(costs[:t]+costs[t+1:])
            value = min(max(other, x[j])-v for x, v in options)
            best = value if best is None else min(value, best)
    return best


def main():
    if sys.argv[1:] == ["--panel"]:
        with Path("results/panel.csv").open(newline="") as f:
            raw = [dict(dataset=row["system"], model=row["model"], paradigm=g,
                        rmse=F(int(row[g]), 10000)) for row in DictReader(f)
                   for g in ("real_finetuning", "simulated_training")]
        assert len(raw) == 100
    else:
        raw = json.loads(Path(sys.argv[1]).read_text(), parse_float=F)["records"]
    cases = json.loads(Path("results/uncertain.json").read_text())
    count = 0
    for regime, tests in cases.items():
        lookup = {(r["dataset"], r["model"]): r["rmse"] for r in raw
                  if r["paradigm"] == regime and r["model"] != "DMD"}
        systems = sorted(set(d for d, m in lookup))
        names = sorted(set(m for d, m in lookup))
        for label, case in tests.items():
            p = [F(case["policy"].get(m, 0)) for m in names]
            v = F(case["gain"])
            radius = F(case["radius"])

            def offset(x, sign):
                return x*(1 + sign*radius) if case["relative"] else x + sign*radius

            L, U = [[[offset(lookup[d, m], sign) for m in names] for d in systems]
                    for sign in (-1, 1)]
            if label.endswith("corners"):
                assert row_corners(L, U, p) == v
                print("Passed exact endpoint check for 5120 row corners")
                continue
            value, n = adversary(np.array(L, float), np.array(U, float), np.array(p, float))
            assert abs(value-float(v)) < 1e-10, (regime, label, value, v)
            count += n
    print("Passed", count, "normalized linear programs across 16 policies")

    from uncertain import game
    for delta in (F(1, 2), F(1, 100), F(1, 10**6)):
        p = 4 / (8-delta)
        table = [[F(1), F(2), F(3)], [F(6), F(4), F(2)]]
        L = [table[0], [F(6), F(4), 2-delta]]
        U = [table[0], [F(6), F(4), 2+delta]]
        assert row_corners(L, U, [p, 0, 1-p]) == delta/(8-delta)
        rows, _ = game(L, U)
        assert min(r[1] for r in rows) == 0
        assert (1, 0, -1) in rows and (-1, 0, 1) in rows
    print("Passed three exact interior counterexample checks")


if __name__ == "__main__":
    main()
