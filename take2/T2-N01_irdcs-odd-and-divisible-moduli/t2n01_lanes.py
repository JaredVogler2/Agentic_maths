#!/usr/bin/env python3
"""T2-N01 lane search: IRDCS of length N with every modulus divisible by q (q = 4, 5, ...), built on the lanes mod q.

Lane lemma (repository P05 proof, Lemma 2.3): a cover C of [1, l_r] (l_r = lane length of residue r mod q) lifts to the
classes (r + q(c-1), q d), (c, d) in C, which partition the lane {x = r mod q} of [1, N]; the single class (r, q)
(lane-modulus d = 1) covers the whole lane.  Conversely every IRDCS with all moduli divisible by q is of this form.
So: all-divisible-by-q IRDCS of length N  <=>  one cover per lane, lane-modulus sets pairwise disjoint, d = 1 used at
most once (Lemma L of README).

This script fixes some lanes with explicit covers ("chain" = doubling chain down to a repository base IRDCS) and asks
SAT (cadical binary) to cover the remaining lanes, then lifts, checks with t2n01_check.check (div:q) and writes the
certificate.

    python3 t2n01_lanes.py --q 4 --N 280 --single 1 --chain 2 --time 60 --outdir certs/div4
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402
from t2n01_sat import SCRATCH  # noqa: E402

BASE11 = [[1, 6], [2, 9], [3, 3], [4, 4], [5, 5]]


def lane_len(N, q, r):
    return (N - r) // q + 1


def base_cover(l):
    if l == 11:
        return [list(c) for c in BASE11]
    p = os.path.join(REPO, "results", "P05", "base", "P", f"n{l:04d}.json")
    if os.path.exists(p):
        return json.load(open(p))["classes"]
    return None


def chain_cover(l):
    """doubling as deep as possible: C(l) = {(1,2)} + 2*C(floor(l/2)) while floor(l/2) = 11 or >= 17; then a base cover
    (length 11 MPS example, or the repository certificate results/P05/base/P/n<l>.json, min modulus >= 3)."""
    h = l // 2
    if h == 11 or h >= 17:
        sub = chain_cover(h)
        if sub is not None:
            return [[1, 2]] + [[2 * c, 2 * d] for c, d in sub]
    return base_cover(l)


def lane_sat(lens, forbidden, tl, seed=0, allow_single=False, shuffle=False, lane_forbid=None, opts=()):
    """Covers for lanes of the given lengths with pairwise disjoint lane-modulus sets avoiding `forbidden`."""
    pool = IDPool()
    var = {}
    clauses = []
    bym = {}
    import random as _r
    rng = _r.Random(seed)
    for li, l in enumerate(lens):
        cover = [[] for _ in range(l + 1)]
        cand = []
        for d in range(1 if allow_single else 2, l):
            if d in forbidden or (lane_forbid and d in lane_forbid.get(li, ())):
                continue
            amax = min(d, l - d) if d >= 2 else 1
            for c in range(1, amax + 1):
                cand.append((c, d))
        if shuffle:
            rng.shuffle(cand)       # session 2: seed-dependent variable order (genuinely different runs)
        for c, d in cand:
            v = pool.id((li, c, d))
            var[(li, c, d)] = v
            bym.setdefault(d, []).append(v)
            for x in range(c, l + 1, d):
                cover[x].append(v)
        for x in range(1, l + 1):
            if not cover[x]:
                return "MODEL_INFEASIBLE", None
            clauses.append(cover[x])
            if len(cover[x]) > 1:
                clauses += CardEnc.atmost(cover[x], 1, vpool=pool, encoding=EncType.seqcounter).clauses
    for d, vs in bym.items():
        if len(vs) > 1:
            clauses += CardEnc.atmost(vs, 1, vpool=pool, encoding=EncType.seqcounter).clauses
    nv = max(max(abs(t) for c in clauses for t in c), max(var.values()))
    cnf = os.path.join(SCRATCH, f"t2n01_lane_{os.getpid()}.cnf")
    with open(cnf, "w") as f:
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")
    try:
        pr = subprocess.run(["cadical", "-q", "-t", str(int(max(1, tl))), f"--seed={seed}"] + list(opts) + [cnf],
                            capture_output=True, text=True, timeout=tl + 30)
        rc, out = pr.returncode, pr.stdout
    except subprocess.TimeoutExpired:
        rc, out = -1, ""
    os.remove(cnf)
    if rc != 10:
        return {20: "UNSAT", -1: "TIMEOUT"}.get(rc, "UNKNOWN"), None
    lits = set()
    for line in out.splitlines():
        if line.startswith("v "):
            lits.update(int(t) for t in line[2:].split() if int(t) > 0)
    res = [[] for _ in lens]
    for (li, c, d), v in var.items():
        if v in lits:
            res[li].append([c, d])
    return "SAT", res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--q", type=int, default=4)
    ap.add_argument("--N", type=int, nargs="+", required=True)
    ap.add_argument("--single", type=int, default=1, help="lane residue r (1..q) carrying the single class (r,q); 0=none")
    ap.add_argument("--chain", type=int, nargs="*", default=[], help="lane residues fixed with the doubling chain cover")
    ap.add_argument("--time", type=float, default=60)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--shuffle", action="store_true", help="seed-dependent variable order (session 2)")
    ap.add_argument("--opts", default="", help="extra cadical options, e.g. --sat")
    args = ap.parse_args(argv)
    q = args.q
    for N in args.N:
        t0 = time.time()
        fixed = {}
        used = set()
        if args.single:
            fixed[args.single] = [[1, 1]]
            used.add(1)
        ok = True
        for r in args.chain:
            cc = chain_cover(lane_len(N, q, r))
            if cc is None or any(d in used for _, d in cc):
                ok = False
                break
            fixed[r] = cc
            used |= {d for _, d in cc}
        if not ok:
            print(json.dumps({"N": N, "status": "NO_CHAIN"}))
            continue
        free = [r for r in range(1, q + 1) if r not in fixed]
        st, res = lane_sat([lane_len(N, q, r) for r in free], used, args.time, args.seed, shuffle=args.shuffle,
                           opts=args.opts.split())
        rec = {"N": N, "q": q, "single": args.single, "chain": args.chain, "free_lanes": free, "status": st,
               "time": round(time.time() - t0, 2), "seed": args.seed, "shuffle": args.shuffle, "opts": args.opts}
        try:
            sys.path.insert(0, HERE)
            from t2n01_multi import budget_add
            budget_add(f"lanes q={q} N={N} seed={args.seed} {st}", rec["time"])
        except Exception:
            pass
        if res is not None:
            for r, cov in zip(free, res):
                fixed[r] = cov
            classes = []
            for r, cov in fixed.items():
                for c, d in cov:
                    classes.append([r + q * (c - 1), q * d])
            classes.sort(key=lambda t: (t[1], t[0]))
            good, msg = check(N, classes, [f"div:{q}"])
            rec["check"] = msg
            if good and args.outdir:
                os.makedirs(args.outdir, exist_ok=True)
                path = os.path.join(args.outdir, f"n{N:04d}.json")
                json.dump({"n": N, "classes": classes, "family": f"div:{q}",
                           "found_by": "t2n01_lanes.py (lane lemma + cadical 1.7.3)",
                           "lanes": {str(r): fixed[r] for r in sorted(fixed)}, "seed": args.seed}, open(path, "w"))
                rec["file"] = os.path.relpath(path, HERE)
            elif not good:
                rec["status"] = "REJECTED_BY_CHECKER"
        with open(os.path.join(HERE, "search_ledger.jsonl"), "a") as f:
            f.write(json.dumps({**rec, "method": "lanes", "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
                    + "\n")
        print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
