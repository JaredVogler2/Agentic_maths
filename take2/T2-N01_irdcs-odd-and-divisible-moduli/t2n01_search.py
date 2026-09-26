#!/usr/bin/env python3
"""T2-N01 CP-SAT search for IRDCS with restricted moduli (adapted from the model of src/p05/base_search.py; own code).

Model for length n and an allowed-modulus predicate P:
    y_(a,m) for every m >= 2 with P(m) and 1 <= a <= min(m, n - m)   (class has >= 2 points of [1, n]);
    ExactlyOne over the classes containing x, for every x in [1, n];
    AtMostOne over a, for every modulus m.
Options add: forced use of some modulus (--use-mod), forbidden moduli, a heft bound, a hint certificate.
Every SAT answer is re-checked with t2n01_check.check before it is written.  Always 1 worker.

Families (--family, repeatable, all must hold): see t2n01_check.family_ok (odd, div:K, ndiv:K, v2:J, v:P:J, vge:P:J,
minmod:M).

Examples
    python3 t2n01_search.py --family odd --n 83 --time 60
    python3 t2n01_search.py --family odd --range 102 120 --time 120 --outdir certs/odd
    python3 t2n01_search.py --family div:4 --n 300 --time 300 --outdir certs/div4
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from fractions import Fraction

from ortools.sat.python import cp_model
import ortools

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check, family_ok  # noqa: E402

LEDGER = os.path.join(HERE, "search_ledger.jsonl")


def allowed_pred(families, forbid):
    fb = set(forbid)
    return lambda m: m not in fb and all(family_ok(m, f) for f in families)


def build(n, pred, use_mods=(), use_any=(), heft_lt=None, force=()):
    model = cp_model.CpModel()
    y = {}
    cover = [[] for _ in range(n + 1)]
    by_m = {}
    for m in range(2, n):
        if not pred(m):
            continue
        for a in range(1, min(m, n - m) + 1):
            v = model.NewBoolVar(f"y{a}_{m}")
            y[(a, m)] = v
            by_m.setdefault(m, []).append(v)
            for x in range(a, n + 1, m):
                cover[x].append(v)
    for x in range(1, n + 1):
        if not cover[x]:
            return None, None, f"point {x} uncoverable"
        model.AddExactlyOne(cover[x])
    for m, vs in by_m.items():
        if len(vs) > 1:
            model.AddAtMostOne(vs)
    for m in use_mods:
        if m not in by_m:
            return None, None, f"modulus {m} unavailable"
        model.AddExactlyOne(by_m[m])
    if use_any:
        lits = [v for m in use_any for v in by_m.get(m, [])]
        if not lits:
            return None, None, "no modulus of --use-any available"
        model.AddBoolOr(lits)
    for a, m in force:
        if (a, m) not in y:
            return None, None, f"forced class {(a, m)} unavailable"
        model.Add(y[(a, m)] == 1)
    if heft_lt is not None:
        # sum 1/m < heft_lt  <=>  sum (L/m) < heft_lt * L with L = lcm-free scaling: use integer weights
        # w_m = floor(S/m) with S large; strict bound with safety margin checked exactly afterwards
        S = 10 ** 9
        terms = []
        for m, vs in by_m.items():
            for v in vs:
                terms.append((S // m + 1, v))  # over-estimate each 1/m  => constraint is sufficient
        model.Add(sum(w * v for w, v in terms) < int(heft_lt * S))
    return model, y, None


def solve(n, families, time_limit, seed, forbid=(), use_mods=(), use_any=(), heft_lt=None, hint=None, force=()):
    pred = allowed_pred(families, forbid)
    t0 = time.time()
    model, y, err = build(n, pred, use_mods, use_any, heft_lt, force)
    if model is None:
        return {"status": "MODEL_INFEASIBLE", "note": err, "time": 0.0}, None
    if hint:
        hs = {tuple(c) for c in hint}
        for k, v in y.items():
            model.AddHint(v, 1 if k in hs else 0)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = float(time_limit)
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = int(seed)
    st = solver.Solve(model)
    dt = time.time() - t0
    name = solver.StatusName(st)
    info = {"status": name, "time": round(dt, 2), "vars": len(y), "seed": seed}
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        classes = sorted([list(k) for k, v in y.items() if solver.Value(v)], key=lambda c: (c[1], c[0]))
        ok, msg = check(n, classes, families)
        if not ok:
            info["status"] = "REJECTED_BY_CHECKER"
            info["note"] = msg
            return info, None
        heft = sum(Fraction(1, m) for _, m in classes)
        if heft_lt is not None and not heft < Fraction(heft_lt).limit_denominator(10 ** 12):
            info["status"] = "HEFT_CHECK_FAILED"
            return info, None
        info["heft"] = float(heft)
        info["heft_exact"] = f"{heft.numerator}/{heft.denominator}"
        return info, classes
    return info, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", action="append", default=[])
    ap.add_argument("--n", type=int)
    ap.add_argument("--range", type=int, nargs=2)
    ap.add_argument("--time", type=float, default=60)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--forbid", type=int, nargs="*", default=[])
    ap.add_argument("--use-mod", type=int, nargs="*", default=[])
    ap.add_argument("--use-any", type=int, nargs="*", default=[])
    ap.add_argument("--heft-lt", type=float, default=None)
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--chain-hint", action="store_true",
                    help="hint each length with the previous solution (classes that still fit)")
    args = ap.parse_args(argv)
    lengths = [args.n] if args.n else list(range(args.range[0], args.range[1] + 1))
    prev = None
    for n in lengths:
        hint = None
        if args.chain_hint and prev:
            hint = [c for c in prev if c[0] + c[1] <= n]
        info, classes = solve(n, args.family, args.time, args.seed, args.forbid, args.use_mod, args.use_any,
                              args.heft_lt, hint)
        rec = {"n": n, "families": args.family, "forbid": args.forbid, "use_mod": args.use_mod,
               "use_any": args.use_any, "heft_lt": args.heft_lt, "time_limit": args.time, "tag": args.tag,
               "ortools": ortools.__version__, **info,
               "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if classes is not None:
            prev = classes
            rec["classes_count"] = len(classes)
            rec["min_modulus"] = min(m for _, m in classes)
            if args.outdir:
                os.makedirs(args.outdir, exist_ok=True)
                path = os.path.join(args.outdir, f"n{n:04d}{args.tag}.json")
                with open(path, "w") as f:
                    json.dump({"n": n, "classes": classes, "family": args.family,
                               "found_by": "t2n01_search.py CP-SAT 1 worker", "seed": args.seed,
                               "heft": info.get("heft_exact")}, f)
                rec["file"] = os.path.relpath(path, HERE)
        with open(LEDGER, "a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec[k] for k in ("n", "status", "time", "vars") if k in rec}
                         | ({"minmod": rec["min_modulus"], "heft": round(rec["heft"], 5)} if classes else {})),
              flush=True)


if __name__ == "__main__":
    main()
