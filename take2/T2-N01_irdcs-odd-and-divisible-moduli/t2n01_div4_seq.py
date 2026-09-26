#!/usr/bin/env python3
"""T2-N01 (session 2): every modulus divisible by q (default 4), SEQUENTIAL randomized lane search.

Lane roles for N (lanes mod q): one lane = single class (r0, q) (lane modulus 1); one lane = doubling chain
(t2n01_lanes.chain_cover); the remaining q-2 lanes are filled ONE AT A TIME by single-lane SAT calls (cadical, short
limit), each avoiding the lane moduli already used.  Before each attempt the "small" lane moduli (< --small) that are
still free are split at random between the SAT lanes (a lane may only use its own share of small moduli, plus any
large modulus still free).  Many cheap attempts replace one long joint SAT run.
Every certificate is checked with t2n01_check.check(..., ["div:q"]) before it is written.

    python3 t2n01_div4_seq.py --N 300 --attempts 40 --time 2 --outdir certs/div4
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
from t2n01_lanes import lane_len, chain_cover, lane_sat  # noqa: E402
from t2n01_multi import budget_add  # noqa: E402

LEDGER = os.path.join(HERE, "search_ledger.jsonl")


def one(N, q, rng, tl, small, opts, split_all=False):
    lens = {r: lane_len(N, q, r) for r in range(1, q + 1)}
    order = sorted(lens, key=lambda r: (lens[r], rng.random()))
    rs = order[0]                        # single class on a shortest lane
    rest = order[1:]
    rng.shuffle(rest)
    rx = rest[0]
    X = chain_cover(lens[rx])
    if X is None:
        return None, {"status": "NO_CHAIN"}
    lanes = {rs: [[1, 1]], rx: X}
    used = {1} | {d for _, d in X}
    sat_lanes = rest[1:]
    top = max(lens.values()) if split_all else small
    free_small = [d for d in range(2, top) if d not in used]
    share = {r: set() for r in sat_lanes}
    for d in free_small:
        share[rng.choice(sat_lanes)].add(d)
    t_used = 0.0
    for r in sat_lanes:
        forb = set(used) | {d for rr in sat_lanes if rr != r for d in share[rr]}
        t0 = time.time()
        st, res = lane_sat([lens[r]], forb, tl, rng.randrange(10 ** 6), shuffle=True, opts=opts)
        t_used += time.time() - t0
        if res is None:
            return None, {"status": st, "failed_lane": r, "time": round(t_used, 2)}
        lanes[r] = res[0]
        used |= {d for _, d in res[0]}
        for rr in sat_lanes:          # the small moduli of lanes still to come stay reserved
            pass
    classes = sorted([[r + q * (c - 1), q * d] for r, cov in lanes.items() for c, d in cov],
                     key=lambda t: (t[1], t[0]))
    ok, msg = check(N, classes, [f"div:{q}"])
    return (classes, lanes) if ok else None, {"status": "SAT" if ok else "REJECTED", "check": msg,
                                              "time": round(t_used, 2)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--N", type=int, nargs="+", required=True)
    ap.add_argument("--q", type=int, default=4)
    ap.add_argument("--attempts", type=int, default=30)
    ap.add_argument("--time", type=float, default=2)
    ap.add_argument("--small", type=int, default=12)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--opts", default="--sat")
    ap.add_argument("--budget", type=float, default=60, help="solver seconds per N")
    ap.add_argument("--split-all", action="store_true",
                    help="split ALL free lane moduli at random between the SAT lanes (independent lane problems)")
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args(argv)
    rng = random.Random(args.seed)
    os.makedirs(args.outdir, exist_ok=True)
    for N in args.N:
        path = os.path.join(args.outdir, f"n{N:04d}.json")
        if os.path.exists(path):
            print(json.dumps({"N": N, "status": "EXISTS"}))
            continue
        spent, recs, got = 0.0, [], None
        for i in range(args.attempts):
            if spent > args.budget:
                break
            res, info = one(N, args.q, rng, args.time, args.small, args.opts.split(), args.split_all)
            spent += info.get("time", 0.0)
            recs.append(info)
            if res is not None:
                got = res
                break
        budget_add(f"div{args.q}-seq N={N} {'SAT' if got else 'FAIL'} attempts={len(recs)}", spent)
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"N": N, "q": args.q, "method": "sequential lanes (t2n01_div4_seq.py, cadical 1.7.3)",
                                "attempts": len(recs), "time_limit_per_lane": args.time, "small": args.small, "split_all": args.split_all,
                                "seed": args.seed, "status": "SAT" if got else "FAIL", "time": round(spent, 2),
                                "attempt_statuses": [r["status"] for r in recs],
                                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
        if got:
            classes, lanes = got
            json.dump({"n": N, "classes": classes, "family": f"div:{args.q}",
                       "found_by": "t2n01_div4_seq.py (single class + lifted doubling chain + sequential single-lane "
                                   "SAT), cadical 1.7.3, 1 thread",
                       "lanes": {str(r): lanes[r] for r in sorted(lanes)}, "seed": args.seed,
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(path, "w"))
        print(json.dumps({"N": N, "status": "SAT" if got else "FAIL", "time": round(spent, 2),
                          "attempts": len(recs), "last": recs[-1] if recs else None}), flush=True)


if __name__ == "__main__":
    main()
