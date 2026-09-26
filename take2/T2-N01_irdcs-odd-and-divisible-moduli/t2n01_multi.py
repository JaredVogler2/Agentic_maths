#!/usr/bin/env python3
"""T2-N01 randomized-restart SAT driver (session 2).  Same model as t2n01_sat.py, plus:

* the CNF is rebuilt for every try with a seed-dependent random permutation of the class variables and of the clause
  order (CaDiCaL's own --seed changes little; permuting the input gives genuinely different runs);
* cadical options per try (default: --sat --phase=0, i.e. "all classes unused" as initial phase);
* forced classes (--force A M ...), forced moduli (--use-all), at-least-one-of (--use-any), forbidden moduli;
* classes that meet a forced class, or share its modulus, are removed before encoding;
* optional heft bound (--heft-lt P/Q): the pseudo-Boolean constraint sum_m u_m / m < P/Q is encoded exactly with an
  ordered-decision-diagram over the moduli (integer weights w_m = D/m with D = lcm of the allowed moduli would be huge,
  so the constraint is encoded with weights ceil(K/m) and bound K*P/Q - 1, which is SUFFICIENT for heft < P/Q; every
  model's exact heft is re-computed with Fractions and the model is only accepted if the exact heft is < P/Q);
* a "portfolio" loop: up to --tries tries of --try-time seconds each, stop at the first SAT;
* every try is one line of search_ledger.jsonl (n, constraints, seed, cadical options, time, status);
* every model is decoded and re-checked with t2n01_check.check before it is written.

Examples
    python3 t2n01_multi.py --family odd --lengths 102 103 --tries 6 --try-time 8 --outdir certs/odd
    python3 t2n01_multi.py --family odd --n 240 --force 1 3 --tries 6 --try-time 20 --outdir certs/odd_mod3
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_check import check, family_ok  # noqa: E402

LEDGER = os.path.join(HERE, "search_ledger.jsonl")
BUDGET = os.path.join(HERE, "cpu_budget_session2.txt")
SCRATCH = os.environ.get("T2N01_SCRATCH",
                         "/tmp/claude-0/-home-user-Agentic-maths/47c967c1-85b1-5b9c-9c0d-c04b1d770cc1/scratchpad")


class Enc:
    def __init__(self):
        self.nv = 0
        self.clauses = []

    def new(self):
        self.nv += 1
        return self.nv

    def amo(self, lits):
        """sequential-counter at-most-one"""
        k = len(lits)
        if k <= 1:
            return
        if k <= 4:
            for i in range(k):
                for j in range(i + 1, k):
                    self.clauses.append([-lits[i], -lits[j]])
            return
        s = [self.new() for _ in range(k - 1)]
        self.clauses.append([-lits[0], s[0]])
        for i in range(1, k - 1):
            self.clauses.append([-lits[i], s[i]])
            self.clauses.append([-s[i - 1], s[i]])
            self.clauses.append([-lits[i], -s[i - 1]])
        self.clauses.append([-lits[k - 1], -s[k - 2]])


def points(a, m, n):
    return list(range(a, n + 1, m))


def build(n, families, seed, forbid=(), minmod=2, maxmod=None, use_any=(), use_all=(), force=(), heft_lt=None,
          heft_K=None, restrict=None):
    """Return (enc, var dict {(a,m): v}, error).  restrict: optional predicate on (a, m) (extra pruning)."""
    rng = random.Random(seed)
    fb = set(forbid)
    forced_pts = set()
    forced_mods = set()
    for a, m in force:
        forced_mods.add(m)
        forced_pts.update(points(a, m, n))
    cand = []
    for m in range(max(2, minmod), n):
        if m in fb or (maxmod and m > maxmod) or not all(family_ok(m, f) for f in families):
            continue
        for a in range(1, min(m, n - m) + 1):
            if (a, m) in force:
                cand.append((a, m))
                continue
            if m in forced_mods:
                continue
            if forced_pts.intersection(points(a, m, n)):
                continue
            if restrict is not None and not restrict(a, m):
                continue
            cand.append((a, m))
    rng.shuffle(cand)
    enc = Enc()
    var = {}
    for c in cand:
        var[c] = enc.new()
    cover = [[] for _ in range(n + 1)]
    bym = {}
    for (a, m), v in var.items():
        bym.setdefault(m, []).append(v)
        for x in range(a, n + 1, m):
            cover[x].append(v)
    xs = list(range(1, n + 1))
    rng.shuffle(xs)
    for x in xs:
        if not cover[x]:
            return None, None, f"point {x} uncoverable"
        enc.clauses.append(list(cover[x]))
        enc.amo(cover[x])
    ms = list(bym)
    rng.shuffle(ms)
    for m in ms:
        enc.amo(bym[m])
    if use_any:
        lits = [v for m in use_any for v in bym.get(m, [])]
        if not lits:
            return None, None, "no --use-any modulus available"
        enc.clauses.append(lits)
    for m in use_all:
        if m not in bym:
            return None, None, f"modulus {m} unavailable"
        enc.clauses.append(list(bym[m]))
    for a, m in force:
        if (a, m) not in var:
            return None, None, f"class {(a, m)} unavailable"
        enc.clauses.append([var[(a, m)]])
    if heft_lt is not None:
        # exact bookkeeping for forced moduli; for the free moduli u_m <-> OR_a y_(a,m) and
        #   sum_free ceil(K/m) u_m <= ceil(K*beta) - 1,   beta = heft_lt - sum_forced 1/m,
        # which is SUFFICIENT for sum_free 1/m u_m < beta, i.e. heft < heft_lt (the caller re-checks exactly).
        K = heft_K or 4000
        beta = Fraction(heft_lt) - sum(Fraction(1, m) for m in forced_mods)
        if beta <= 0:
            return None, None, "forced moduli already reach the heft bound"
        kb = K * beta
        bound = -(-kb.numerator // kb.denominator) - 1
        items = []
        for m in sorted(bym):
            if m in forced_mods:
                continue
            u = enc.new()
            for v in bym[m]:
                enc.clauses.append([-v, u])
            enc.clauses.append([-u] + bym[m])
            items.append((-(-K // m), u))
        pb_leq(enc, items, bound)
    return enc, var, None


def pb_leq(enc, items, bound):
    """sum w_i x_i <= bound via a reduced ordered decision diagram (states = partial sums capped at bound + 1)."""
    # items sorted by decreasing weight tends to keep the diagram small
    items = sorted(items, key=lambda t: -t[0])
    suffix = [0] * (len(items) + 1)
    for i in range(len(items) - 1, -1, -1):
        suffix[i] = suffix[i + 1] + items[i][0]
    memo = {}
    TRUE, FALSE = "T", "F"

    def node(i, rest):  # rest = remaining capacity
        if rest < 0:
            return FALSE
        if suffix[i] <= rest:
            return TRUE
        key = (i, rest)
        if key in memo:
            return memo[key]
        w, x = items[i]
        hi = node(i + 1, rest - w)
        lo = node(i + 1, rest)
        if hi == lo:
            memo[key] = hi
            return hi
        v = enc.new()
        # v -> (x -> hi) and (-x -> lo)   (v means "the constraint on the suffix holds")
        if hi == FALSE:
            enc.clauses.append([-v, -x])
        elif hi != TRUE:
            enc.clauses.append([-v, -x, hi])
        if lo == FALSE:
            enc.clauses.append([-v, x])
        elif lo != TRUE:
            enc.clauses.append([-v, x, lo])
        memo[key] = v
        return v

    sys.setrecursionlimit(100000)
    root = node(0, bound)
    if root == FALSE:
        enc.clauses.append([])
    elif root != TRUE:
        enc.clauses.append([root])
    return len(memo)


def run_cadical(enc, tl, seed, opts):
    os.makedirs(SCRATCH, exist_ok=True)
    cnf = os.path.join(SCRATCH, f"t2n01m_{os.getpid()}.cnf")
    with open(cnf, "w") as f:
        f.write(f"p cnf {enc.nv} {len(enc.clauses)}\n")
        f.write("".join(" ".join(map(str, c)) + " 0\n" for c in enc.clauses))
    cmd = ["cadical", "-q", "-t", str(int(max(1, tl))), f"--seed={seed}"] + list(opts) + [cnf]
    t0 = time.time()
    try:
        pr = subprocess.run(cmd, capture_output=True, text=True, timeout=tl + 15)
        out, rc = pr.stdout, pr.returncode
    except subprocess.TimeoutExpired:
        out, rc = "", -1
    dt = time.time() - t0
    try:
        os.remove(cnf)
    except OSError:
        pass
    lits = set()
    if rc == 10:
        for line in out.splitlines():
            if line.startswith("v "):
                lits.update(int(t) for t in line[2:].split() if int(t) > 0)
    return {10: "SAT", 20: "UNSAT", -1: "HARD_TIMEOUT"}.get(rc, "UNKNOWN"), lits, dt


def heft(classes):
    return sum(Fraction(1, m) for _, m in classes)


def middle_info(n, classes):
    mids = [(n + 1) // 2] if n % 2 else [n // 2, n // 2 + 1]
    res = []
    for x in mids:
        res.append([x, [m for a, m in classes if (x - a) % m == 0][0]])
    return res


def budget_add(label, secs):
    with open(BUDGET, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{label}\t{secs:.2f}\n")


def attempt(n, families, tries, try_time, seed0=0, opts=("--sat", "--phase=0"), label="", **kw):
    """portfolio loop; returns (classes or None, list of try records)"""
    recs = []
    for t in range(tries):
        seed = seed0 + t
        tb = time.time()
        enc, var, err = build(n, families, seed, **kw)
        if enc is None:
            recs.append({"status": "MODEL_INFEASIBLE", "note": err, "seed": seed, "time": 0.0})
            break
        st, lits, dt = run_cadical(enc, try_time, seed, opts)
        rec = {"status": st, "seed": seed, "time": round(dt, 2), "build": round(time.time() - tb - dt, 2),
               "nvars": enc.nv, "nclauses": len(enc.clauses)}
        classes = None
        if st == "SAT":
            classes = sorted([list(k) for k, v in var.items() if v in lits], key=lambda c: (c[1], c[0]))
            ok, msg = check(n, classes, families)
            if not ok:
                rec["status"] = "REJECTED_BY_CHECKER"
                rec["note"] = msg
                classes = None
            else:
                h = heft(classes)
                rec["heft"] = f"{h.numerator}/{h.denominator}"
                rec["heft_float"] = round(float(h), 6)
                if kw.get("heft_lt") is not None and not h < kw["heft_lt"]:
                    rec["status"] = "REJECTED_HEFT"
                    classes = None
        recs.append(rec)
        budget_add(f"{label} n={n} seed={seed} {st}", dt)
        if classes is not None or st == "UNSAT":
            return classes, recs
    return None, recs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", action="append", default=[])
    ap.add_argument("--n", type=int)
    ap.add_argument("--range", type=int, nargs=2)
    ap.add_argument("--lengths", type=int, nargs="*")
    ap.add_argument("--tries", type=int, default=4)
    ap.add_argument("--try-time", type=float, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--opts", default="--sat --phase=0")
    ap.add_argument("--forbid", type=int, nargs="*", default=[])
    ap.add_argument("--minmod", type=int, default=2)
    ap.add_argument("--maxmod", type=int, default=None)
    ap.add_argument("--use-any", type=int, nargs="*", default=[])
    ap.add_argument("--use-all", type=int, nargs="*", default=[])
    ap.add_argument("--force", type=int, nargs="*", default=[], help="A1 M1 A2 M2 ...")
    ap.add_argument("--heft-lt", default=None, help="P/Q")
    ap.add_argument("--heft-K", type=int, default=20000)
    ap.add_argument("--full", action="store_true",
                    help="only 'full' classes: (a, m) with ceil(n/m) points, i.e. a <= n - (ceil(n/m)-1) m; then every "
                         "class has N_i >= n/m_i, so sum N_i = n forces heft = sum 1/m_i <= 1 (< 1 unless all m_i | n)")
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args(argv)
    lengths = [args.n] if args.n else (args.lengths or list(range(args.range[0], args.range[1] + 1)))
    force = [(args.force[i], args.force[i + 1]) for i in range(0, len(args.force), 2)]
    hl = Fraction(args.heft_lt) if args.heft_lt else None
    opts = args.opts.split()
    for n in lengths:
        path = os.path.join(args.outdir, f"n{n:04d}{args.tag}.json") if args.outdir else None
        if args.skip_existing and path and os.path.exists(path):
            continue
        restrict = (lambda a, m, n=n: a <= n - (-(-n // m) - 1) * m) if args.full else None
        classes, recs = attempt(n, args.family, args.tries, args.try_time, args.seed, opts, label=args.tag,
                                restrict=restrict, forbid=args.forbid, minmod=args.minmod, maxmod=args.maxmod, use_any=args.use_any,
                                use_all=args.use_all, force=force, heft_lt=hl, heft_K=args.heft_K)
        base = {"n": n, "families": args.family, "forbid": args.forbid, "minmod": args.minmod, "maxmod": args.maxmod,
                "use_any": args.use_any, "use_all": args.use_all, "force": force,
                "heft_lt": args.heft_lt, "full": args.full, "try_time": args.try_time, "opts": args.opts, "tag": args.tag,
                "method": "SAT-multi (t2n01_multi.py, cadical 1.7.3 binary, 1 thread)"}
        with open(LEDGER, "a") as f:
            for r in recs:
                f.write(json.dumps({**base, **r, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
        summary = {"n": n, "tries": [(r["seed"], r["status"], r["time"]) for r in recs]}
        if classes is not None:
            h = heft(classes)
            summary.update({"k": len(classes), "minmod": min(m for _, m in classes), "heft": round(float(h), 6),
                            "middle": middle_info(n, classes)})
            if path:
                os.makedirs(args.outdir, exist_ok=True)
                with open(path, "w") as f:
                    json.dump({"n": n, "classes": classes, "family": args.family,
                               "found_by": "t2n01_multi.py (cadical 1.7.3 binary, randomized CNF), 1 thread",
                               "seed": recs[-1]["seed"], "cadical_opts": args.opts,
                               "constraints": {"forbid": args.forbid, "minmod": args.minmod, "maxmod": args.maxmod,
                                               "use_any": args.use_any, "use_all": args.use_all,
                                               "force": force, "heft_lt": args.heft_lt, "full": args.full},
                               "heft": f"{h.numerator}/{h.denominator}", "heft_float": float(h),
                               "middle_position_moduli": middle_info(n, classes),
                               "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, f)
                summary["file"] = os.path.relpath(path, HERE)
        print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
