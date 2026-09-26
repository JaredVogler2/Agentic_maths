#!/usr/bin/env python3
"""T2-N01 (session 2): IRDCS with every modulus divisible by 4 from an ODD lane.

Lanes mod 4 of [1, N]: lane r has length l_r = floor((N - r)/4) + 1.  Put
  * the single class (r0, 4) on one lane,
  * the lift of an ODD IRDCS O (certificate from certs/emanuel or certs/odd) on a lane of the right length,
  * the lift of the doubling chain X = chain_cover(l) (t2n01_lanes.chain_cover: {(1,2)} + 2*chain(...); all moduli
    even) on a third lane -- or let SAT choose X (--free-x),
  * the lift of a cover Y found by SAT on the last lane, with lane moduli avoiding those of O and X.
Lane-modulus sets pairwise disjoint + lane modulus 1 used once => all lifted moduli 4d distinct and divisible by 4.
Every certificate is checked with t2n01_check.check(..., ["div:4"]) before it is written.

    python3 t2n01_div4_odd.py --N 360 --time 10 --outdir certs/div4
"""
from __future__ import annotations

import argparse
import glob
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
from t2n01_lanes import lane_len, chain_cover, lane_sat  # noqa: E402
from t2n01_multi import budget_add  # noqa: E402

LEDGER = os.path.join(HERE, "search_ledger.jsonl")


def odd_covers():
    res = {}
    for f in sorted(glob.glob(os.path.join(HERE, "certs/emanuel/*.json")) +
                    glob.glob(os.path.join(HERE, "certs/odd/n0*.json"))):
        d = json.load(open(f))
        ok, _ = check(d["n"], d["classes"], ["odd"])
        if ok:
            res.setdefault(d["n"], []).append((f, d["classes"]))
    return res


def attempt(N, odd, tl, seed, free_x=False, opts=()):
    q = 4
    lens = {r: lane_len(N, q, r) for r in range(1, 5)}
    tried = []
    # lane roles: (single, odd, x, y); prefer the single class on a SHORT lane
    for roles in itertools.permutations(range(1, 5)):
        rs, ro, rx, ry = roles
        if lens[ro] not in odd:
            continue
        if lens[rs] > min(lens.values()):
            continue
        for fO, O in odd[lens[ro]][:2]:
            key = (lens[ro], lens[rx], lens[ry], fO)
            if key in tried:
                continue
            tried.append(key)
            usedO = {m for _, m in O}
            if free_x:
                st, res = lane_sat([lens[rx], lens[ry]], usedO | {1}, tl, seed, shuffle=True, opts=opts)
                if res is None:
                    yield {"roles": roles, "odd": os.path.relpath(fO, HERE), "status": st}, None
                    continue
                X, Y = res
            else:
                X = chain_cover(lens[rx])
                if X is None:
                    continue
                usedX = {d for _, d in X}
                if usedX & usedO:
                    continue
                st, res = lane_sat([lens[ry]], usedO | usedX | {1}, tl, seed, shuffle=True, opts=opts)
                if res is None:
                    yield {"roles": roles, "odd": os.path.relpath(fO, HERE), "status": st}, None
                    continue
                Y = res[0]
            lanes = {rs: [[1, 1]], ro: O, rx: X, ry: Y}
            classes = sorted([[r + q * (c - 1), q * d] for r, cov in lanes.items() for c, d in cov],
                             key=lambda t: (t[1], t[0]))
            ok, msg = check(N, classes, ["div:4"])
            info = {"roles": roles, "odd": os.path.relpath(fO, HERE), "status": "SAT" if ok else "REJECTED",
                    "check": msg}
            yield info, (classes if ok else None, lanes)
            if ok:
                return


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--N", type=int, nargs="+", required=True)
    ap.add_argument("--time", type=float, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--free-x", action="store_true")
    ap.add_argument("--opts", default="--sat")
    ap.add_argument("--max-attempts", type=int, default=3)
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args(argv)
    odd = odd_covers()
    os.makedirs(args.outdir, exist_ok=True)
    for N in args.N:
        path = os.path.join(args.outdir, f"n{N:04d}.json")
        if os.path.exists(path):
            print(json.dumps({"N": N, "status": "EXISTS"}))
            continue
        t0 = time.time()
        got = None
        recs = []
        for i, (info, res) in enumerate(attempt(N, odd, args.time, args.seed, args.free_x, args.opts.split())):
            info["elapsed"] = round(time.time() - t0, 2)
            recs.append(info)
            if res is not None and res[0] is not None:
                got = res
                break
            if i + 1 >= args.max_attempts:
                break
        dt = time.time() - t0
        budget_add(f"div4-odd N={N} {'SAT' if got else 'FAIL'}", dt)
        with open(LEDGER, "a") as f:
            for r in recs:
                f.write(json.dumps({"N": N, "method": "div4 odd-lane (t2n01_div4_odd.py, cadical 1.7.3)",
                                    "free_x": args.free_x, "time_limit": args.time, "seed": args.seed, **r,
                                    "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
        if got:
            classes, lanes = got
            json.dump({"n": N, "classes": classes, "family": "div:4",
                       "found_by": "t2n01_div4_odd.py (single class + lifted odd IRDCS + lifted doubling chain "
                                   "+ SAT lane), cadical 1.7.3, 1 thread",
                       "lanes": {str(r): lanes[r] for r in sorted(lanes)}, "odd_lane_source": recs[-1]["odd"],
                       "roles_single_odd_x_y": recs[-1]["roles"],
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(path, "w"))
        print(json.dumps({"N": N, "status": "SAT" if got else "FAIL", "time": round(dt, 2),
                          "attempts": [(r["status"], r["elapsed"]) for r in recs]}), flush=True)


if __name__ == "__main__":
    main()
