#!/usr/bin/env python3
"""Deliberately simple, independent brute-force COUNTER of P04-style covers.

Definition counted (see research/P04_SOURCE_DOSSIER.md): for a given n and
H, a *cover* is a set of congruence classes x == a (mod m) with pairwise
distinct moduli m >= 2 such that every x in {1..n} lies in exactly one class
and every class contains at least H elements of {1..n}.  Covers are counted
as unordered sets of congruences.  Two congruences with the same modulus and
the same residue are the same congruence; a congruence is identified here by
(least element of the class in [1,n], m), which is a bijection for classes
with >= 1 element in [1,n].

Algorithm (kept as plain as possible, on purpose, so that it shares no ideas
with the optimised solvers it is meant to cross-check):

    rec(covered, used):
        if covered == {1..n}: count one cover
        x = smallest uncovered integer
        for every modulus m = 2..n not in `used`:
            C = {y in [1,n] : y == x (mod m)}        # the forced residue
            if |C| >= H and C is disjoint from covered:
                rec(covered | C, used | {m})

No other pruning is used (in particular the "m >= x" observation is NOT
hard-coded: classes with m < x are rejected by the disjointness test, since
x - m >= 1 is already covered).  Every cover is found exactly once because the
class containing the smallest uncovered integer is uniquely determined by
its modulus.  Moduli m > n are never useful for H >= 2 (at most one hit);
for H <= 1 they would give infinitely many congruences, so H >= 2 is required.

`--method right` runs the mirror-image recursion (branch on the LARGEST
uncovered integer) as a cheap self-consistency check: both methods must give
identical counts.

Sets are Python ints used as bitmasks (bit y <-> integer y).

Usage:
    python3 tests/p04/bruteforce_count.py --H 2 --n 11           # one count
    python3 tests/p04/bruteforce_count.py --H 3 --range 3 40      # a table
    python3 tests/p04/bruteforce_count.py --table --tables 2 --h2-max 27 --ledger
    python3 tests/p04/bruteforce_count.py --table --tables 3 --h3-max 64 --ledger
        -> merges tables into data/p04/bruteforce_counts.json; --ledger appends
           one line per n to results/P04/ledger.jsonl
"""

import argparse
import json
import os
import platform
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_OUT = os.path.join(REPO, "data", "p04", "bruteforce_counts.json")
LEDGER = os.path.join(REPO, "results", "P04", "ledger.jsonl")


def class_mask(n, x, m):
    """Bitmask of {y in [1,n] : y == x (mod m)} and its size."""
    y = (x - 1) % m + 1          # least positive member of the class
    mask = 0
    size = 0
    while y <= n:
        mask |= 1 << y
        size += 1
        y += m
    return mask, size


def count_covers(n, H, method="left", max_examples=1, time_limit=None,
                 stop_after=None):
    """Return (count, examples, nodes, finished).

    examples: up to max_examples covers, each a sorted list of [a, m]
    with a = least element of the class in [1,n].
    stop_after: if given, stop as soon as this many covers were found
    (finished is then False unless the search space was exhausted first).
    """
    if H < 2:
        raise ValueError("H must be >= 2 (for H <= 1 the count is infinite)")
    if n < 1:
        raise ValueError("n must be >= 1")
    full = (1 << (n + 1)) - 2                  # bits 1..n
    # candidates[x] = list of (m, mask) for the class of x modulo m
    candidates = [None] * (n + 1)
    for x in range(1, n + 1):
        lst = []
        for m in range(2, n + 1):
            mask, size = class_mask(n, x, m)
            if size >= H:
                lst.append((m, mask))
        candidates[x] = lst

    count = 0
    nodes = 0
    examples = []
    chosen = []
    deadline = None if time_limit is None else time.monotonic() + time_limit

    class Timeout(Exception):
        pass

    class Enough(Exception):
        pass

    def pick(covered):
        free = full & ~covered
        if method == "left":
            return (free & -free).bit_length() - 1
        return free.bit_length() - 1

    def rec(covered, used):
        nonlocal count, nodes
        nodes += 1
        if deadline is not None and (nodes & 0xFFFF) == 0 and time.monotonic() > deadline:
            raise Timeout()
        if covered == full:
            count += 1
            if len(examples) < max_examples:
                examples.append(sorted(chosen))
            if stop_after is not None and count >= stop_after:
                raise Enough()
            return
        x = pick(covered)
        for m, mask in candidates[x]:
            if (used >> m) & 1:
                continue
            if mask & covered:
                continue
            chosen.append([(x - 1) % m + 1, m])
            rec(covered | mask, used | (1 << m))
            chosen.pop()

    finished = True
    try:
        rec(0, 0)
    except (Timeout, Enough):
        finished = False
    return count, examples, nodes, finished


def find_one(n, H, time_limit=None):
    """Return one cover (sorted list of [a, m]) or None if none exists.

    Raises TimeoutError if the time limit is hit before a decision."""
    cnt, ex, nodes, finished = count_covers(n, H, max_examples=1,
                                            time_limit=time_limit, stop_after=1)
    if cnt:
        return ex[0]
    if not finished:
        raise TimeoutError(f"no decision for n={n}, H={H}")
    return None


def append_ledger(entry):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    line = json.dumps(entry, sort_keys=True) + "\n"
    # single O_APPEND write: append-only, never truncates
    fd = os.open(LEDGER, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, line.encode())
    finally:
        os.close(fd)


def run_table(H, lo, hi, method, time_budget, per_n_limit, ledger, verbose=True):
    rows = []
    t_start = time.monotonic()
    for n in range(lo, hi + 1):
        if time_budget is not None and time.monotonic() - t_start > time_budget:
            if verbose:
                print(f"H={H}: time budget exhausted before n={n}", flush=True)
            break
        t0 = time.monotonic()
        cnt, ex, nodes, finished = count_covers(n, H, method=method,
                                                time_limit=per_n_limit)
        dt = time.monotonic() - t0
        row = {"n": n, "H": H, "count": cnt if finished else None,
               "partial_count": None if finished else cnt,
               "finished": finished, "nodes": nodes,
               "seconds": round(dt, 3), "method": method,
               "example": ex[0] if ex else None}
        rows.append(row)
        if verbose:
            print(f"H={H} n={n:3d} count={cnt if finished else 'TIMEOUT(>=%d)' % cnt}"
                  f" nodes={nodes} t={dt:.2f}s", flush=True)
        if ledger:
            if not finished:
                status = "SAT" if cnt > 0 else "UNKNOWN"
            else:
                status = "SAT" if cnt > 0 else "UNSAT"
            append_ledger({
                "n": n, "min_hits": H, "solver": "bruteforce_count.py",
                "status": status, "seconds": round(dt, 3), "threads": 1,
                "params": {"method": method, "exhaustive": True,
                           "per_n_time_limit": per_n_limit},
                "note": (f"exhaustive count of covers = {cnt}" if finished else
                         f"TIMEOUT after {nodes} nodes; covers found so far = {cnt}")
                        + "; independent plain backtracking (tests/p04/bruteforce_count.py)",
            })
        if not finished:
            break
    return rows


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--H", type=int, default=3, help="minimum hits per class")
    ap.add_argument("--n", type=int, help="count covers for a single n")
    ap.add_argument("--range", type=int, nargs=2, metavar=("LO", "HI"))
    ap.add_argument("--method", choices=["left", "right"], default="left")
    ap.add_argument("--examples", type=int, default=1,
                    help="print up to this many covers (single-n mode)")
    ap.add_argument("--table", action="store_true",
                    help="tables for n=3..HMAX, merged into the --out JSON file")
    ap.add_argument("--tables", default="2,3",
                    help="comma-separated H values for --table (default 2,3)")
    ap.add_argument("--start", type=int, default=3,
                    help="first n for --table (rows are merged by n)")
    ap.add_argument("--hmax", type=int, default=30,
                    help="largest n for H values other than 2 and 3")
    ap.add_argument("--h2-max", type=int, default=30)
    ap.add_argument("--h3-max", type=int, default=40)
    ap.add_argument("--budget", type=float, default=600.0,
                    help="total seconds per H table (table mode)")
    ap.add_argument("--per-n-limit", type=float, default=300.0,
                    help="seconds allowed for a single n before giving up")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--ledger", action="store_true",
                    help="append one line per n to results/P04/ledger.jsonl")
    args = ap.parse_args(argv)

    if args.n is not None:
        t0 = time.monotonic()
        cnt, ex, nodes, finished = count_covers(args.n, args.H, args.method,
                                                max_examples=args.examples,
                                                time_limit=args.per_n_limit)
        dt = time.monotonic() - t0
        print(json.dumps({"n": args.n, "H": args.H, "count": cnt,
                          "finished": finished, "nodes": nodes,
                          "seconds": round(dt, 3), "examples": ex}))
        if args.ledger:
            status = ("SAT" if cnt > 0 else "UNSAT") if finished else \
                     ("SAT" if cnt > 0 else "UNKNOWN")
            append_ledger({
                "n": args.n, "min_hits": args.H, "solver": "bruteforce_count.py",
                "status": status, "seconds": round(dt, 3), "threads": 1,
                "params": {"method": args.method, "exhaustive": True,
                           "per_n_time_limit": args.per_n_limit},
                "note": (f"exhaustive count of covers = {cnt}" if finished else
                         f"TIMEOUT after {nodes} nodes; covers found so far = {cnt}")
                        + "; independent plain backtracking (tests/p04/bruteforce_count.py)",
            })
        return 0

    if args.range is not None:
        rows = run_table(args.H, args.range[0], args.range[1], args.method,
                         args.budget, args.per_n_limit, args.ledger)
        print(json.dumps(rows))
        return 0

    if args.table:
        # merge into an existing output file so that H tables can be produced by
        # separate (shorter) runs
        out = None
        if os.path.exists(args.out):
            try:
                with open(args.out) as fh:
                    out = json.load(fh)
            except (OSError, ValueError):
                out = None
        if not isinstance(out, dict) or "tables" not in out:
            out = {"tables": {}}
        out["description"] = (
            "Exhaustive counts of covers of [1,n] by congruence classes with pairwise "
            "distinct moduli m>=2, exactly-once coverage, and >=H hits per class (P04). "
            "Covers counted as unordered sets. Produced by tests/p04/bruteforce_count.py "
            "(plain backtracking on the smallest uncovered integer). A row with "
            "finished=false hit the per-n time limit: its count is unknown "
            "(partial_count is a lower bound).")
        out.setdefault("runs", []).append({
            "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "python": sys.version.split()[0],
            "machine": platform.machine(),
            "command": "python3 tests/p04/bruteforce_count.py " + " ".join(argv),
        })
        wanted = [int(h) for h in args.tables.split(",") if h.strip()]
        for H in wanted:
            hi = args.h2_max if H == 2 else args.h3_max if H == 3 else args.hmax
            rows = run_table(H, args.start, hi, args.method, args.budget,
                             args.per_n_limit, args.ledger)
            key = str(H) if args.method == "left" else f"{H}_{args.method}"
            # merge by n: new rows replace old rows for the same n
            merged = {row["n"]: row for row in out["tables"].get(key, [])}
            merged.update({row["n"]: row for row in rows})
            out["tables"][key] = [merged[k] for k in sorted(merged)]
            os.makedirs(os.path.dirname(args.out), exist_ok=True)
            tmp = args.out + ".tmp"
            with open(tmp, "w") as fh:
                json.dump(out, fh, indent=1)
                fh.write("\n")
            os.replace(tmp, args.out)
            print("wrote", args.out, "table", key)
        return 0

    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
