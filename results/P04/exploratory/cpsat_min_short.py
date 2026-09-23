#!/usr/bin/env python3
"""Existence heuristic for P04: over ordinary exact covers (>= 2 hits, distinct
moduli), minimise the number of classes with exactly 2 hits.  An optimum of 0
is a P04 cover (it is verified with verifiers/p04_verify.py before being
reported).  Optionally restrict moduli to a band [lo_frac*n, n/2] (heuristic:
near-covers found so far use moduli between about n/6 and n/2).

Every improving solution is printed; the best is written to
results/P04/candidates/ only if it has 0 two-hit classes and verifies.
"""
import argparse
import json
import os
import subprocess
import sys
import time

from ortools.sat.python import cp_model

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


class Printer(cp_model.CpSolverSolutionCallback):
    def __init__(self, x, n, two, t0):
        super().__init__()
        self.x, self.n, self.two, self.t0 = x, n, two, t0
        self.best = None

    def on_solution_callback(self):
        sol = [[a, m] for (m, a), v in self.x.items() if self.Value(v)]
        k2 = sum(1 for (m, a) in self.two if self.Value(self.x[(m, a)]))
        self.best = (k2, sol)
        print(json.dumps({"n": self.n, "t": round(time.time() - self.t0, 1), "two_hit": k2}), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--lo-frac", type=float, default=0.0, help="only moduli >= lo_frac*n (0 = all)")
    ap.add_argument("--time", type=float, default=600)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    n = args.n
    mlo = max(2, int(args.lo_frac * n))
    classes = [(m, a) for m in range(mlo, n) for a in range(1, m + 1) if a + m <= n]
    mdl = cp_model.CpModel()
    x = {c: mdl.NewBoolVar(f"x_{c[1]}_{c[0]}") for c in classes}
    cov = [[] for _ in range(n + 1)]
    bym = {}
    two = []
    for (m, a) in classes:
        pts = range(a, n + 1, m)
        for e in pts:
            cov[e].append(x[(m, a)])
        bym.setdefault(m, []).append(x[(m, a)])
        if len(pts) == 2:
            two.append((m, a))
    for e in range(1, n + 1):
        mdl.AddExactlyOne(cov[e])
    for v in bym.values():
        mdl.AddAtMostOne(v)
    mdl.Minimize(sum(x[c] for c in two))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = args.time
    s.parameters.num_workers = args.threads
    s.parameters.random_seed = args.seed
    cb = Printer(x, n, two, time.time())
    st = s.Solve(mdl, cb)
    out = {"n": n, "status": s.StatusName(st), "lo_frac": args.lo_frac, "min_modulus": mlo,
           "best_two_hit": (cb.best[0] if cb.best else None), "bound": s.BestObjectiveBound(),
           "seconds": round(s.WallTime(), 1)}
    if cb.best and cb.best[0] == 0:
        path = os.path.join(ROOT, "results", "P04", "candidates", f"minshort_H3_n{n}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            json.dump({"n": n, "classes": sorted(cb.best[1]), "min_hits": 3}, fh)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "verifiers", "p04_verify.py"), "--min-hits", "3", path],
                           capture_output=True, text=True)
        out["certificate"] = path
        out["verifier"] = r.stdout.strip()
    elif cb.best:
        out["best_cover"] = sorted(cb.best[1])
    print("RESULT " + json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
