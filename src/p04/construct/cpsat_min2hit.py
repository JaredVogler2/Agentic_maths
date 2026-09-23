#!/usr/bin/env python3
"""CP-SAT: over ordinary covers of [1,n] (>= Hmin hits, distinct moduli, exact), minimise the cost
   cost = #(classes with < L hits) [+ #holes if --holes].
With L = 3 an optimum 0 is an H = 3 cover (P04).  Heuristic construction tool (P04 construction line).

Options restrict the moduli (--minmod, --maxmod, --exclude) or add a backbone (--fix a:m,...).
Prints one JSON line per improving solution and a final JSON line; writes nothing else.
Usage: python3 cpsat_min2hit.py N [--time S] [--workers W] [--seed K] [--hint cert.json] ...
"""
import argparse
import json
import sys
import time

from ortools.sat.python import cp_model


def build(n, Hmin=2, L=3, minmod=2, maxmod=None, exclude=(), holes=False, fix=(), forbid_short=False, band=None):
    maxmod = maxmod or n
    mdl = cp_model.CpModel()
    x, cost_terms = {}, []
    cov = [[] for _ in range(n + 1)]
    bym = {}
    for m in range(max(2, minmod), maxmod + 1):
        if m in exclude:
            continue
        for a in range(1, m + 1):
            k = (n - a) // m + 1 if a <= n else 0
            if k < Hmin:
                continue
            if forbid_short and k < L:
                continue
            v = mdl.NewBoolVar(f"c_{a}_{m}")
            x[(a, m)] = (v, k)
            for e in range(a, n + 1, m):
                cov[e].append(v)
            bym.setdefault(m, []).append(v)
            if k < L:
                cost_terms.append(v)
    hv = {}
    if holes:
        for e in range(1, n + 1):
            hv[e] = mdl.NewBoolVar(f"h_{e}")
            cov[e].append(hv[e])
            cost_terms.append(hv[e])
    for e in range(1, n + 1):
        mdl.AddExactlyOne(cov[e])
    for m, vs in bym.items():
        mdl.AddAtMostOne(vs)
    if band:   # every modulus in [lo, hi] is used exactly once (structural restriction)
        lo, hi = band
        for m in range(lo, hi + 1):
            if m in exclude:
                continue
            mdl.AddExactlyOne(bym.get(m, []))
    for (a, m) in fix:
        mdl.Add(x[(a, m)][0] == 1)
    obj = sum(cost_terms)
    mdl.Minimize(obj)
    return mdl, x, hv


class CB(cp_model.CpSolverSolutionCallback):
    def __init__(self, n, x, hv, t0):
        super().__init__()
        self.n, self.x, self.hv, self.t0 = n, x, hv, t0
        self.best = None

    def on_solution_callback(self):
        cls = sorted([[a, m] for (a, m), (v, k) in self.x.items() if self.Value(v)], key=lambda t: t[1])
        holes = [e for e, v in self.hv.items() if self.Value(v)]
        c = int(self.ObjectiveValue())
        self.best = (c, cls, holes)
        print(json.dumps({"event": "sol", "n": self.n, "t": round(time.time() - self.t0, 2), "cost": c,
                          "cert": {"n": self.n, "classes": cls, "holes": holes}}), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--Hmin", type=int, default=2)
    ap.add_argument("--L", type=int, default=3)
    ap.add_argument("--minmod", type=int, default=2)
    ap.add_argument("--maxmod", type=int, default=None)
    ap.add_argument("--exclude", type=str, default="")
    ap.add_argument("--holes", action="store_true")
    ap.add_argument("--fix", type=str, default="", help="a:m,a:m,... classes forced in")
    ap.add_argument("--hint", type=str, default=None, help="cert json to use as solution hint")
    ap.add_argument("--band", type=str, default=None, help="lo:hi -- force every modulus in [lo,hi] to be used")
    ap.add_argument("--time", type=float, default=60)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    n = args.n
    exclude = {int(t) for t in args.exclude.split(",") if t}
    fix = [tuple(int(u) for u in t.split(":")) for t in args.fix.split(",") if t]
    band = tuple(int(t) for t in args.band.split(":")) if args.band else None
    mdl, x, hv = build(n, args.Hmin, args.L, args.minmod, args.maxmod, exclude, args.holes, fix, band=band)
    if args.hint:
        cert = json.load(open(args.hint))
        chosen = {((a - 1) % m + 1, m) for a, m in cert["classes"]}
        for key, (v, k) in x.items():
            mdl.AddHint(v, 1 if key in chosen else 0)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = args.time
    s.parameters.num_workers = args.workers
    s.parameters.random_seed = args.seed
    t0 = time.time()
    cb = CB(n, x, hv, t0)
    st = s.Solve(mdl, cb)
    out = {"event": "final", "n": n, "status": s.StatusName(st), "secs": round(time.time() - t0, 2),
           "best_cost": cb.best[0] if cb.best else None, "bound": s.BestObjectiveBound(),
           "workers": args.workers, "minmod": args.minmod, "maxmod": args.maxmod, "exclude": sorted(exclude),
           "holes": args.holes, "fix": fix, "band": band, "Hmin": args.Hmin}
    if cb.best:
        out["cert"] = {"n": n, "classes": cb.best[1], "holes": cb.best[2]}
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
