#!/usr/bin/env python3
"""T2-N01 large-neighbourhood search (LNS) across lengths (session 2).

Given a certificate of length n0 and a target length n1, place the old classes on [1, n1] with a shift s (class
(a, m) -> residue a + s mod m), keep ("fix") a subset of them -- (A) every class with modulus <= T, or (B) a random subset
with keep-probability p -- and let SAT (t2n01_multi.build + cadical, short limit) complete the cover of [1, n1] with
the remaining allowed moduli.  Fixed classes must stay pairwise disjoint on [1, n1] and keep >= 2 points; SAT prunes
every class meeting a fixed point.  Every model is re-checked with t2n01_check.check (family predicates included).

Walk mode (--walk): start from the given certificate, go to n0+1, n0+2, ... (or the listed targets), always starting
from the most recent solution; each success is written to --outdir as n<NNNN><tag>.json.

    python3 t2n01_lns.py --family odd --start certs/emanuel/n101_101.json --walk 102 140 --outdir certs/odd
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
from t2n01_multi import build, run_cadical, heft, middle_info, budget_add, LEDGER  # noqa: E402


def placed(classes, s, n1):
    """shift classes by s onto [1, n1]; return normalised classes with >= 2 points, pairwise disjoint (greedy by
    modulus, small first); also return the dropped ones."""
    keep, used = [], set()
    for a, m in sorted(classes, key=lambda c: c[1]):
        a1 = ((a + s - 1) % m) + 1
        pts = set(range(a1, n1 + 1, m))
        if len(pts) < 2 or pts & used:
            continue
        keep.append((a1, m))
        used |= pts
    return keep


def lns_step(sol, n0, n1, families, rng, tl, strategy, opts, extra_forbid=(), label="lns", heft_lt=None, heft_K=4000):
    """one LNS attempt; returns (classes or None, record)"""
    s = strategy["shift"]
    cand = placed(sol, s, n1)
    if strategy["kind"] == "core":
        fix = [c for c in cand if c[1] <= strategy["T"]]
    elif strategy["kind"] == "rcore":
        # k random classes among the smallest `frac` part of the placed classes
        small = sorted(cand, key=lambda c: c[1])[:max(1, int(strategy["frac"] * len(cand)))]
        fix = rng.sample(small, min(strategy["k"], len(small)))
    else:
        fix = [c for c in cand if rng.random() < strategy["p"]]
    seed = rng.randrange(10 ** 6)
    t0 = time.time()
    enc, var, err = build(n1, families, seed, forbid=extra_forbid, force=fix, heft_lt=heft_lt, heft_K=heft_K)
    rec = {"n0": n0, "n": n1, "strategy": strategy, "fixed": len(fix), "seed": seed}
    if enc is None:
        rec.update({"status": "MODEL_INFEASIBLE", "note": err, "time": 0.0})
        return None, rec
    st, lits, dt = run_cadical(enc, tl, seed, opts)
    budget_add(f"{label} {n0}->{n1} {strategy} {st}", dt)
    rec.update({"status": st, "time": round(dt, 2), "nvars": enc.nv})
    if st != "SAT":
        return None, rec
    classes = sorted([list(k) for k, v in var.items() if v in lits], key=lambda c: (c[1], c[0]))
    ok, msg = check(n1, classes, families)
    if not ok:
        rec.update({"status": "REJECTED_BY_CHECKER", "note": msg})
        return None, rec
    h = heft(classes)
    rec["heft"] = f"{h.numerator}/{h.denominator}"
    if heft_lt is not None and not h < heft_lt:
        rec["status"] = "REJECTED_HEFT"
        return None, rec
    return classes, rec


def strategies(n0, n1, sol, rng):
    """ordered list of neighbourhoods to try"""
    d = n1 - n0
    shifts = sorted(set([0, d, max(0, d // 2)] if d >= 0 else [0, d]))
    mods = sorted(m for _, m in sol)
    out = []
    for frac in (0.55, 0.45, 0.35, 0.25, 0.15, 0.08):
        T = mods[int(frac * len(mods))]
        for s in shifts:
            out.append({"kind": "core", "T": T, "shift": s})
    for p in (0.6, 0.45, 0.3, 0.2, 0.1):
        for s in shifts:
            out.append({"kind": "rand", "p": p, "shift": s})
    return out


def adaptive(n1, pool, families, rng, tl, opts, forbid, max_tries, budget, label, k0=8, heft_lt=None, heft_K=4000,
             kinds=("rcore",)):
    """adaptive LNS: random source from the pool (lengths near n1), random shift, k random small classes fixed;
    k decreases after quick UNSAT answers and increases after UNKNOWN (too hard)."""
    k = k0
    recs = []
    spent = 0.0
    for _ in range(max_tries):
        if spent > budget:
            break
        n0, sol, src = rng.choice(pool)
        d = n1 - n0
        s = rng.randint(min(0, d) - 1, max(0, d) + 1)
        kind = rng.choice(kinds)
        st = {"kind": kind, "k": k, "frac": 0.6 if kind == "rcore" else 1.0, "shift": s}
        if kind == "rall":
            st["kind"] = "rcore"
        classes, rec = lns_step(sol, n0, n1, families, rng, tl, st, opts, forbid, label=label, heft_lt=heft_lt,
                                heft_K=heft_K)
        rec["from"] = os.path.relpath(src, HERE)
        spent += rec.get("time", 0.0)
        recs.append(rec)
        if classes is not None:
            return classes, recs, src
        if rec["status"] in ("UNSAT", "MODEL_INFEASIBLE"):
            k = max(2, k - 1) if rng.random() < 0.5 else k
        else:
            k = k + 1
    return None, recs, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", action="append", default=[])
    ap.add_argument("--start", required=True)
    ap.add_argument("--walk", type=int, nargs=2, help="first and last target length")
    ap.add_argument("--targets", type=int, nargs="*")
    ap.add_argument("--try-time", type=float, default=4)
    ap.add_argument("--max-tries", type=int, default=20, help="per target length")
    ap.add_argument("--opts", default="--sat")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--forbid", type=int, nargs="*", default=[])
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--tag", default="")
    ap.add_argument("--stop-on-fail", action="store_true")
    ap.add_argument("--also-from", nargs="*", default=[], help="extra source certificates for the pool")
    ap.add_argument("--sources", type=int, default=3, help="how many pool members (newest first) to try per target")
    ap.add_argument("--budget", type=float, default=600, help="total solver seconds for this call")
    ap.add_argument("--adaptive", action="store_true", help="adaptive random-core LNS with a pool of nearby sources")
    ap.add_argument("--pool-glob", nargs="*", default=[], help="certificate globs for the adaptive pool")
    ap.add_argument("--pool-radius", type=int, default=4)
    ap.add_argument("--per-target-budget", type=float, default=30)
    ap.add_argument("--heft-lt", default=None, help="P/Q: only accept covers with heft < P/Q (PB-constrained LNS)")
    ap.add_argument("--heft-K", type=int, default=4000)
    ap.add_argument("--same-length", action="store_true", help="adaptive pool may contain the target length itself")
    ap.add_argument("--kinds", nargs="*", default=["rcore"], help="rcore (random small classes) and/or rall")
    ap.add_argument("--k0", type=int, default=8)
    args = ap.parse_args(argv)
    rng = random.Random(args.seed)
    d = json.load(open(args.start))
    n0, sol = d["n"], [tuple(c) for c in d["classes"]]
    targets = args.targets or list(range(args.walk[0], args.walk[1] + 1))
    opts = args.opts.split()
    spent = 0.0
    os.makedirs(args.outdir, exist_ok=True)
    src = args.start
    pool = [(n0, sol, src)]
    for extra in args.also_from:
        dd = json.load(open(extra))
        pool.append((dd["n"], [tuple(c) for c in dd["classes"]], extra))
    if args.adaptive:
        import glob
        allc = {}
        for g in args.pool_glob:
            for f in glob.glob(os.path.join(HERE, g)):
                dd = json.load(open(f))
                allc[f] = (dd["n"], [tuple(c) for c in dd["classes"]], f)
        for n1 in targets:
            lo = 0 if args.same_length else 1
            near = [v for v in allc.values() if lo <= abs(v[0] - n1) <= args.pool_radius]
            if not near:
                print(json.dumps({"n": n1, "status": "NO_SOURCE"}))
                continue
            got, recs, src = adaptive(n1, near, args.family, rng, args.try_time, opts, args.forbid, args.max_tries,
                                      min(args.per_target_budget, args.budget - spent), f"alns{args.tag}", k0=args.k0,
                                      heft_lt=Fraction(args.heft_lt) if args.heft_lt else None, heft_K=args.heft_K,
                                      kinds=tuple(args.kinds))
            spent += sum(r.get("time", 0) for r in recs)
            with open(LEDGER, "a") as f:
                for r in recs:
                    f.write(json.dumps({**r, "families": args.family,
                                        "method": "adaptive LNS (t2n01_lns.py, cadical 1.7.3)",
                                        "try_time": args.try_time, "opts": args.opts,
                                        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
            summ = {"n": n1, "tries": len(recs), "time": round(sum(r.get("time", 0) for r in recs), 2),
                    "status": "SAT" if got else "FAIL"}
            if got:
                h = heft(got)
                path = os.path.join(args.outdir, f"n{n1:04d}{args.tag}.json")
                json.dump({"n": n1, "classes": got, "family": args.family,
                           "found_by": "t2n01_lns.py --adaptive (LNS from a nearby length + cadical 1.7.3), 1 thread",
                           "derived_from": os.path.relpath(src, HERE), "neighbourhood": recs[-1]["strategy"],
                           "heft": f"{h.numerator}/{h.denominator}", "heft_float": float(h),
                           "middle_position_moduli": middle_info(n1, got),
                           "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(path, "w"))
                allc[path] = (n1, [tuple(c) for c in got], path)
                summ.update({"k": len(got), "minmod": min(m for _, m in got), "heft": round(float(h), 5),
                             "mid": middle_info(n1, got), "from": os.path.basename(src)})
            print(json.dumps(summ), flush=True)
            if spent > args.budget:
                print(json.dumps({"stopped": "budget", "spent": round(spent, 1)}))
                break
        return
    for n1 in targets:
        got = None
        recs = []
        for (pn0, psol, psrc) in pool[::-1][:args.sources]:
            strat = strategies(pn0, n1, psol, rng)
            for i in range(min(args.max_tries, len(strat))):
                if spent > args.budget:
                    break
                classes, rec = lns_step(psol, pn0, n1, args.family, rng, args.try_time, strat[i], opts,
                                        args.forbid, label=f"lns{args.tag}")
                rec["from"] = os.path.relpath(psrc, HERE)
                spent += rec.get("time", 0.0)
                recs.append(rec)
                if classes is not None:
                    got = classes
                    n0, sol, src = pn0, psol, psrc
                    break
            if got:
                break
        with open(LEDGER, "a") as f:
            for r in recs:
                f.write(json.dumps({**r, "families": args.family, "method": "LNS (t2n01_lns.py, cadical 1.7.3)",
                                    "try_time": args.try_time, "opts": args.opts,
                                    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
        summ = {"n": n1, "from_n": n0, "tries": len(recs), "time": round(sum(r.get("time", 0) for r in recs), 2),
                "status": "SAT" if got else "FAIL"}
        if got:
            h = heft(got)
            path = os.path.join(args.outdir, f"n{n1:04d}{args.tag}.json")
            json.dump({"n": n1, "classes": got, "family": args.family,
                       "found_by": "t2n01_lns.py (LNS from the previous length + cadical 1.7.3), 1 thread",
                       "derived_from": os.path.relpath(src, HERE), "neighbourhood": recs[-1]["strategy"],
                       "heft": f"{h.numerator}/{h.denominator}", "heft_float": float(h),
                       "middle_position_moduli": middle_info(n1, got),
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(path, "w"))
            summ.update({"k": len(got), "minmod": min(m for _, m in got), "heft": round(float(h), 5),
                         "mid": middle_info(n1, got), "strategy": recs[-1]["strategy"]})
            n0, sol, src = n1, [tuple(c) for c in got], path
            pool.append((n0, sol, src))
        print(json.dumps(summ), flush=True)
        if not got and args.stop_on_fail:
            break
        if spent > args.budget:
            print(json.dumps({"stopped": "budget", "spent": round(spent, 1)}))
            break


if __name__ == "__main__":
    main()
