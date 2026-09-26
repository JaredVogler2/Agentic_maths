#!/usr/bin/env python3
"""T2-N01 SAT search (CaDiCaL 1.5.3 via python-sat) for IRDCS with restricted moduli.  Single-threaded.

Variables y_(a,m) for every allowed m in [2, n-1] and 1 <= a <= min(m, n - m) (so each class has >= 2 points).
Clauses: for every x in [1,n] at-least-one + at-most-one (sequential counter) over the classes containing x;
at-most-one per modulus.  Options: --use-any M1 M2 ... (at least one of these moduli is used), --forbid, --minmod,
--maxmod, --phase-from-prev (use the previous length's solution as decision phases).
Every model is decoded and re-checked with t2n01_check.check (and the family predicates) before being written.

Families: the predicates of t2n01_check.family_ok (odd, div:K, ndiv:K, v2:J, v:P:J, vge:P:J, minmod:M).

Examples
    python3 t2n01_sat.py --family odd --range 102 200 --time 60 --outdir certs/odd
    python3 t2n01_sat.py --family odd --n 200 --use-any 3 5 7 --time 120 --outdir certs/odd_small_modulus
    python3 t2n01_sat.py --family div:4 --n 300 --time 120 --outdir certs/div4
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from fractions import Fraction

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check, family_ok  # noqa: E402

LEDGER = os.path.join(HERE, "search_ledger.jsonl")


def encode(n, families, forbid=(), minmod=2, maxmod=None, use_any=(), use_all=(), force=()):
    pool = IDPool()
    var = {}
    cover = [[] for _ in range(n + 1)]
    bym = {}
    fb = set(forbid)
    for m in range(max(2, minmod), n):
        if m in fb or (maxmod and m > maxmod) or not all(family_ok(m, f) for f in families):
            continue
        for a in range(1, min(m, n - m) + 1):
            v = pool.id((a, m))
            var[(a, m)] = v
            bym.setdefault(m, []).append(v)
            for x in range(a, n + 1, m):
                cover[x].append(v)
    clauses = []
    for x in range(1, n + 1):
        if not cover[x]:
            return None, None, f"point {x} uncoverable"
        clauses.append(list(cover[x]))
        if len(cover[x]) > 1:
            clauses += CardEnc.atmost(cover[x], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    for m, vs in bym.items():
        if len(vs) > 1:
            clauses += CardEnc.atmost(vs, 1, vpool=pool, encoding=EncType.seqcounter).clauses
    if use_any:
        lits = [v for m in use_any for v in bym.get(m, [])]
        if not lits:
            return None, None, "no --use-any modulus available"
        clauses.append(lits)
    for m in use_all:
        if m not in bym:
            return None, None, f"modulus {m} unavailable"
        clauses.append(list(bym[m]))
    for a, m in force:
        if (a, m) not in var:
            return None, None, f"class {(a, m)} unavailable"
        clauses.append([var[(a, m)]])
    return var, clauses, None


def solve(n, families, tl, forbid=(), minmod=2, maxmod=None, use_any=(), use_all=(), force=(), phases=None,
          solver_name="cadical153"):
    t0 = time.time()
    var, clauses, err = encode(n, families, forbid, minmod, maxmod, use_any, use_all, force)
    if var is None:
        return {"status": "MODEL_INFEASIBLE", "note": err, "time": 0.0}, None
    s = Solver(name=solver_name, bootstrap_with=clauses)
    if phases:
        ph = [var[k] if k in phases else -var[k] for k in var]
        try:
            s.set_phases(ph)
        except Exception:
            pass
    timer = threading.Timer(tl, lambda: s.interrupt())
    timer.start()
    r = s.solve_limited(expect_interrupt=True)
    timer.cancel()
    dt = time.time() - t0
    info = {"status": {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[r], "time": round(dt, 2), "vars": len(var),
            "solver": solver_name}
    classes = None
    if r:
        model = set(l for l in s.get_model() if l > 0)
        classes = sorted([list(k) for k, v in var.items() if v in model], key=lambda c: (c[1], c[0]))
        ok, msg = check(n, classes, families)
        if not ok:
            info["status"] = "REJECTED_BY_CHECKER"
            info["note"] = msg
            classes = None
        else:
            h = sum(Fraction(1, m) for _, m in classes)
            info["heft"] = float(h)
            info["heft_exact"] = f"{h.numerator}/{h.denominator}"
    s.delete()
    return info, classes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", action="append", default=[])
    ap.add_argument("--n", type=int)
    ap.add_argument("--range", type=int, nargs=2)
    ap.add_argument("--lengths", type=int, nargs="*")
    ap.add_argument("--time", type=float, default=60)
    ap.add_argument("--forbid", type=int, nargs="*", default=[])
    ap.add_argument("--minmod", type=int, default=2)
    ap.add_argument("--maxmod", type=int, default=None)
    ap.add_argument("--use-any", type=int, nargs="*", default=[])
    ap.add_argument("--use-all", type=int, nargs="*", default=[])
    ap.add_argument("--phase-from-prev", action="store_true")
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args(argv)
    if args.n:
        lengths = [args.n]
    elif args.lengths:
        lengths = args.lengths
    else:
        lengths = list(range(args.range[0], args.range[1] + 1))
    prev = None
    for n in lengths:
        path = os.path.join(args.outdir, f"n{n:04d}{args.tag}.json") if args.outdir else None
        if args.skip_existing and path and os.path.exists(path):
            continue
        phases = {tuple(c) for c in prev} if (args.phase_from_prev and prev) else None
        info, classes = solve(n, args.family, args.time, args.forbid, args.minmod, args.maxmod, args.use_any,
                              args.use_all, phases=phases)
        rec = {"n": n, "families": args.family, "forbid": args.forbid, "minmod": args.minmod, "maxmod": args.maxmod,
               "use_any": args.use_any, "use_all": args.use_all, "time_limit": args.time, "tag": args.tag,
               "method": "SAT", **info, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if classes is not None:
            prev = classes
            rec["classes_count"] = len(classes)
            rec["min_modulus"] = min(m for _, m in classes)
            if path:
                os.makedirs(args.outdir, exist_ok=True)
                with open(path, "w") as f:
                    json.dump({"n": n, "classes": classes, "family": args.family,
                               "found_by": "t2n01_sat.py (CaDiCaL 1.5.3 via python-sat), 1 thread",
                               "constraints": {"forbid": args.forbid, "minmod": args.minmod, "maxmod": args.maxmod,
                                               "use_any": args.use_any, "use_all": args.use_all},
                               "heft": info.get("heft_exact")}, f)
                rec["file"] = os.path.relpath(path, HERE)
        with open(LEDGER, "a") as f:
            f.write(json.dumps(rec) + "\n")
        out = {k: rec[k] for k in ("n", "status", "time", "vars") if k in rec}
        if classes is not None:
            out.update({"minmod": rec["min_modulus"], "heft": round(rec["heft"], 5), "k": len(classes)})
        print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
