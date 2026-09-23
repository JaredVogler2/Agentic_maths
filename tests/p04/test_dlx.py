#!/usr/bin/env python3
"""Tests for the P04 dancing-links solver src/p04/dlx.c (and a sweep driver).

Run (no pytest needed; ~1-2 minutes):

    python3 tests/p04/test_dlx.py            # all tests
    python3 tests/p04/test_dlx.py --quick    # smaller ranges

It is also pytest-compatible (every test_* function takes no arguments).

What is tested
  * a tiny independent reference backtracker written here (plain recursion on
    the smallest uncovered point, Python int bitmasks; it shares no code with
    dlx.c) is compared with dlx.c for H = 2 and H = 3, n <= 22 (H=2) / 40 (H=3),
    including --min-modulus / --exclude-moduli / --max-modulus variants;
  * counts for H = 2 and H = 3 against data/p04/bruteforce_counts.json
    (another agent's exhaustive counter), every finished row;
  * all three engines (dlx, bits, inc) with and without --sym, --probe and
    every --order give the same counts; without --probe the three engines
    visit exactly the same search tree (identical node counts), and bits/inc
    agree on node counts with --probe as well;
  * every cover printed (--all-certs, --first) is accepted by the
    definition-only verifier verifiers/p04_verify.py, covers are distinct, and
    with --sym the printed covers together with their mirror images are
    exactly the covers printed without --sym;
  * --part k/K: the parts' counts add up to the total and the parts' covers
    partition the full set of covers; UNSAT stays UNSAT in every part;
  * --time-limit gives status UNKNOWN; bad options exit with code 2.

Sweep driver (appends one line per n to results/P04/ledger.jsonl with
--ledger; only full-problem runs, UNSAT only when the search completed):

    python3 tests/p04/test_dlx.py --sweep 3 95 -- --engine inc --sym --probe 99 --probe-len 2 --order 2
    python3 tests/p04/test_dlx.py --sweep 96 100 --ledger --time-limit 600 -- --engine dlx --sym
    python3 tests/p04/test_dlx.py --sweep 101 110 --jobs 4 --split-depth 4 --ledger -- --engine inc --sym --probe 99 --probe-len 2 --order 2

With --jobs K every n is run as K concurrent --part k/K processes whose
results are combined (UNSAT only if every part finished with UNSAT).
"""

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(REPO, "src", "p04", "dlx.c")
BRUTE = os.path.join(REPO, "data", "p04", "bruteforce_counts.json")
LEDGER = os.path.join(REPO, "results", "P04", "ledger.jsonl")
VERIFIER = os.path.join(REPO, "verifiers", "p04_verify.py")
CFLAGS = ["-O3", "-march=native"]

QUICK = False
_BIN = None
_VERIFY = None


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def binary():
    """Compile dlx.c into a private temp dir once (never trusts a stale binary)."""
    global _BIN
    if _BIN is None:
        d = tempfile.mkdtemp(prefix="p04_dlx_test_")
        out = os.path.join(d, "dlx")
        subprocess.run(["gcc", *CFLAGS, "-Wall", "-Wextra", "-Werror", "-o", out, SRC], check=True)
        _BIN = out
    return _BIN


def verifier():
    global _VERIFY
    if _VERIFY is None:
        spec = importlib.util.spec_from_file_location("p04_verify", VERIFIER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _VERIFY = mod.verify
    return _VERIFY


def run(n, h, *args, check=True):
    """Run dlx; return (result dict, list of certificate dicts)."""
    cmd = [binary(), "-n", str(n), "--min-hits", str(h), *map(str, args)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise AssertionError(f"{cmd} exited {p.returncode}: {p.stderr}")
    res, certs = None, []
    for line in p.stdout.splitlines():
        if line.startswith("RESULT "):
            res = json.loads(line[7:])
        elif line.startswith("CERT "):
            certs.append(json.loads(line[5:]))
    return res, certs


def canon(classes):
    return tuple(sorted((a % m, m) for a, m in classes))


def reflect(n, classes):
    out = []
    for a, m in classes:
        e = a + ((n - a) // m) * m          # largest element of the class
        out.append((n + 1 - e, m))
    return canon(out)


# ----------------------------------------------------------------------------
# independent reference: smallest-uncovered-point backtracking
# ----------------------------------------------------------------------------
def reference_count(n, h, min_mod=2, max_mod=None, exclude=(), limit_certs=True):
    """Count covers of [1,n] (distinct moduli >= min_mod, >= h hits each).

    Returns (count, set of canonical covers).  Written from the definition:
    the smallest uncovered x must be covered by some class through x; a class
    of modulus m through x is determined by x mod m and consists of all points
    of [1,n] congruent to x mod m.
    """
    full = (1 << (n + 1)) - 2                       # bits 1..n
    classes_through = {}
    for x in range(1, n + 1):
        lst = []
        for m in range(max(2, min_mod), n + 1):
            if m in exclude or (max_mod is not None and m > max_mod):
                continue
            pts = [y for y in range(1, n + 1) if (y - x) % m == 0]
            if len(pts) < h:
                continue
            mask = 0
            for y in pts:
                mask |= 1 << y
            lst.append((m, mask, pts[0]))
        classes_through[x] = lst
    found = set()
    count = 0

    def rec(covered, used, chosen):
        nonlocal count
        if covered == full:
            count += 1
            found.add(canon(chosen))
            return
        x = 1
        while covered >> x & 1:
            x += 1
        for m, mask, a in classes_through[x]:
            if m in used or covered & mask:
                continue
            used.add(m)
            chosen.append((a, m))
            rec(covered | mask, used, chosen)
            chosen.pop()
            used.discard(m)

    rec(0, set(), [])
    return count, found


# ----------------------------------------------------------------------------
# tests
# ----------------------------------------------------------------------------
ENGINE_VARIANTS = [
    ["--engine", "dlx"],
    ["--engine", "dlx", "--sym"],
    ["--engine", "dlx", "--sym", "--order", "2"],
    ["--engine", "dlx", "--probe", "99"],
    ["--engine", "dlx", "--sym", "--probe", "99", "--probe-len", "2"],
    ["--engine", "dlx", "--mod-branch"],
    ["--engine", "bits"],
    ["--engine", "bits", "--sym", "--order", "1"],
    ["--engine", "bits", "--sym", "--probe", "99", "--order", "2"],
    ["--engine", "inc"],
    ["--engine", "inc", "--sym", "--order", "3"],
    ["--engine", "inc", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"],
    ["--engine", "inc", "--sym", "--sym-point", "1", "--probe", "5"],
]


def test_reference_small():
    """dlx == independent reference, all engine variants, H=2 n<=22, H=3 n<=40."""
    nmax2 = 18 if QUICK else 22
    nmax3 = 30 if QUICK else 40
    for h, nmax in ((2, nmax2), (3, nmax3)):
        for n in range(1, nmax + 1):
            ref, ref_set = reference_count(n, h)
            for v in ENGINE_VARIANTS:
                if "--sym-point" in v and n < 2:
                    continue                  # (1, n+1-1) is not a mirror pair for n=1
                res, _ = run(n, h, *v)
                assert res["count_complete"], (n, h, v, res)
                assert res["count"] == ref, (n, h, v, res["count"], ref)
                assert res["status"] == ("SAT" if ref else "UNSAT"), (n, h, v, res)


def test_reference_restricted():
    """--min-modulus, --max-modulus, --exclude-moduli against the reference."""
    nmax = 18 if QUICK else 21
    cases = [dict(min_mod=3), dict(min_mod=4), dict(exclude=(2,)), dict(exclude=(2, 3)),
             dict(exclude=(4, 6)), dict(max_mod=8), dict(min_mod=3, exclude=(5,))]
    for kw in cases:
        args = []
        if "min_mod" in kw:
            args += ["--min-modulus", kw["min_mod"]]
        if "max_mod" in kw:
            args += ["--max-modulus", kw["max_mod"]]
        if "exclude" in kw:
            args += ["--exclude-moduli", ",".join(map(str, kw["exclude"]))]
        for h in (2, 3):
            for n in range(3, nmax + 1):
                ref, ref_set = reference_count(n, h, **kw)
                for v in (["--engine", "dlx"], ["--engine", "inc", "--sym", "--probe", "99"],
                          ["--engine", "bits", "--sym"]):
                    res, certs = run(n, h, *args, *v, "--all-certs")
                    assert res["count"] == ref, (n, h, kw, v, res["count"], ref)
                res, certs = run(n, h, *args, "--all-certs")
                got = {canon(c["classes"]) for c in certs}
                assert got == ref_set, (n, h, kw)


def _brute_rows():
    if not os.path.exists(BRUTE):
        return []
    data = json.load(open(BRUTE))
    rows = []
    for key, tab in data.get("tables", {}).items():
        for r in tab:
            if r.get("finished") and r.get("count") is not None:
                rows.append((key, r["n"], r["H"], r["count"]))
    return rows


def test_bruteforce_table():
    """Counts equal data/p04/bruteforce_counts.json for every finished row."""
    rows = _brute_rows()
    if not rows:
        print("  (skipped: data/p04/bruteforce_counts.json absent)")
        return
    for key, n, h, cnt in rows:            # every table ('2', '3', '2_right', ...)
        if QUICK and n > (24 if h == 2 else 50):
            continue
        for v in (["--engine", "dlx"], ["--engine", "dlx", "--sym", "--order", "2"],
                  ["--engine", "inc", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"]):
            res, _ = run(n, h, *v)
            assert res["count_complete"] and res["count"] == cnt, (key, n, h, v, res["count"], cnt)


# H=2 counts beyond the finished brute-force rows, computed by this solver
# (dlx engine plain, and inc engine with --sym --probe); regression values.
H2_COUNTS_DLX = {29: 1770, 30: 2164, 31: 5554, 32: 9244}


def test_h2_extended():
    """H=2, n=29..32: plain dlx == inc+sym+probe == bits+sym (regression values)."""
    for n, cnt in H2_COUNTS_DLX.items():
        if QUICK and n > 30:
            continue
        for v in (["--engine", "dlx"], ["--engine", "inc", "--sym", "--probe", "99", "--order", "2"],
                  ["--engine", "bits", "--sym", "--order", "1"]):
            res, _ = run(n, 2, *v)
            assert res["count_complete"] and res["count"] == cnt, (n, v, res["count"], cnt)


def test_same_tree_across_engines():
    """Without --probe the three engines visit the identical tree; with --probe bits == inc."""
    cases = [(2, n) for n in (11, 17, 20, 24, 27)] + [(3, n) for n in (30, 45, 60, 70)]
    for h, n in cases:
        for extra in ([], ["--sym"], ["--order", "1"], ["--order", "2", "--sym"], ["--order", "3"]):
            vals = {}
            for e in ("dlx", "bits", "inc"):
                res, _ = run(n, h, "--engine", e, *extra)
                vals[e] = (res["count"], res["nodes"], res["leaves"], res["max_depth"])
            assert len(set(vals.values())) == 1, (h, n, extra, vals)
        for extra in (["--probe", "99"], ["--probe", "99", "--probe-len", "2", "--sym", "--order", "2"],
                      ["--probe", "4", "--sym"]):
            vals = {}
            for e in ("bits", "inc"):
                res, _ = run(n, h, "--engine", e, *extra)
                vals[e] = (res["count"], res["nodes"], res["leaves"])
            assert len(set(vals.values())) == 1, (h, n, extra, vals)
        # the dlx engine's probe must reach the same fixpoint (same tree)
        a, _ = run(n, h, "--engine", "dlx", "--probe", "99")
        b, _ = run(n, h, "--engine", "inc", "--probe", "99")
        assert (a["count"], a["nodes"]) == (b["count"], b["nodes"]), (h, n, a["nodes"], b["nodes"])


def test_certificates_verified():
    """Every printed cover passes verifiers/p04_verify.py; --sym covers + mirrors = all covers."""
    verify = verifier()
    nmax = 22 if QUICK else 26
    for n in range(3, nmax + 1):
        for e in ("dlx", "bits", "inc"):
            res, certs = run(n, 2, "--engine", e, "--all-certs")
            full = set()
            for c in certs:
                ok, why = verify(c["n"], [list(p) for p in c["classes"]], min_hits=2)
                assert ok, (n, e, c, why)
                full.add(canon(c["classes"]))
            assert len(full) == len(certs) == res["count"], (n, e, len(full), len(certs), res["count"])
            res2, certs2 = run(n, 2, "--engine", e, "--sym", "--order", "2", "--all-certs")
            half = {canon(c["classes"]) for c in certs2}
            assert len(half) == res2["leaves"], (n, e)
            closure = half | {reflect(n, c) for c in half}
            assert closure == full, (n, e)
            # weights: covers whose class through p also contains n+1-p count once
            assert res2["count"] == res["count"], (n, e, res2["count"], res["count"])
    # H = 3: nothing is ever printed for n <= 60 (no covers)
    for n in (20, 40, 60):
        res, certs = run(n, 3, "--all-certs")
        assert res["status"] == "UNSAT" and not certs


def test_first_solution():
    verify = verifier()
    for n in (11, 17, 18, 22, 30, 40, 50):
        for e in ("dlx", "bits", "inc"):
            res, certs = run(n, 2, "--engine", e, "--first", "--sym", "--probe", "99")
            assert res["status"] == "SAT" and len(certs) == 1, (n, e, res)
            c = certs[0]
            ok, why = verify(c["n"], [list(p) for p in c["classes"]], min_hits=2)
            assert ok, (n, e, why)
            assert not res["count_complete"] or res["count"] >= 1
    for n in (12, 16):
        res, certs = run(n, 2, "--first")
        assert res["status"] == "UNSAT" and not certs


def test_parts():
    """--part k/K partitions the covers (and the work)."""
    cases = [(2, 20), (2, 24), (2, 26), (3, 40), (3, 66)]
    for h, n in cases:
        full, fcerts = run(n, h, "--all-certs")
        fullset = {canon(c["classes"]) for c in fcerts}
        for e_args in (["--engine", "dlx"], ["--engine", "inc", "--sym", "--probe", "99"],
                       ["--engine", "bits", "--sym"]):
            for K, D in ((3, 2), (5, 3), (2, 0), (7, 1)):
                tot, allc = 0, []
                for k in range(K):
                    res, certs = run(n, h, *e_args, "--part", f"{k}/{K}", "--split-depth", D, "--all-certs")
                    assert res["count_complete"]
                    tot += res["count"]
                    allc += [canon(c["classes"]) for c in certs]
                    if h == 3:
                        assert res["status"] == "UNSAT"
                assert tot == full["count"], (h, n, e_args, K, D, tot, full["count"])
                assert len(allc) == len(set(allc)), (h, n, e_args, K, D)
                if "--sym" not in e_args:
                    assert set(allc) == fullset, (h, n, e_args, K, D)


def test_time_limit_and_errors():
    res, _ = run(115, 3, "--time-limit", "0.3")
    assert res["status"] == "UNKNOWN" and not res["count_complete"], res
    for bad in (["-n", "0"], ["-n", "10", "--min-hits", "1"], ["-n", "10", "--part", "3/3"],
                ["-n", "10", "--engine", "xyz"], ["-n", "10", "--bogus"], ["-n", "x"],
                ["-n", "11", "--sym", "--sym-point", "6"]):
        p = subprocess.run([binary(), *bad], capture_output=True, text=True)
        assert p.returncode == 2, (bad, p.returncode)


def test_h3_known_range():
    """No H=3 cover for n <= 70 (fast; the full range is settled by the sweeps)."""
    nmax = 60 if QUICK else 70
    for n in range(1, nmax + 1):
        res, certs = run(n, 3, "--engine", "inc", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2")
        assert res["status"] == "UNSAT" and res["count_complete"], (n, res)
        res, certs = run(n, 3, "--engine", "dlx")
        assert res["status"] == "UNSAT" and res["count_complete"], (n, res)


# ----------------------------------------------------------------------------
# sweep driver
# ----------------------------------------------------------------------------
def git_commit():
    try:
        return subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return None


def run_parts(n, h, args, jobs, split_depth):
    """Run --part k/jobs for k = 0..jobs-1 concurrently; combine the results.

    The combined run is a complete search iff every part completed; it is
    reported with "part": "0/1" semantics (all parts together).
    """
    procs = []
    for k in range(jobs):
        cmd = [binary(), "-n", str(n), "--min-hits", str(h), *map(str, args),
               "--part", f"{k}/{jobs}", "--split-depth", str(split_depth)]
        procs.append(subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
    parts, certs = [], []
    for pr in procs:
        so, se = pr.communicate()
        if pr.returncode != 0:
            raise RuntimeError(f"part exited {pr.returncode}: {se}")
        for line in so.splitlines():
            if line.startswith("RESULT "):
                parts.append(json.loads(line[7:]))
            elif line.startswith("CERT "):
                certs.append(json.loads(line[5:]))
    # review F3: exactly one result per part, labelled 0/K..K-1/K, all splitting the same level-D node set
    assert len(parts) == jobs, f"expected {jobs} part results, got {len(parts)}"
    assert sorted(p["part"] for p in parts) == sorted(f"{k}/{jobs}" for k in range(jobs)), [p["part"] for p in parts]
    assert len({p["split_nodes"] for p in parts}) == 1, [p["split_nodes"] for p in parts]
    res = dict(parts[0])
    res["count"] = sum(p["count"] for p in parts)
    res["nodes"] = sum(p["nodes"] for p in parts)
    res["leaves"] = sum(p["leaves"] for p in parts)
    res["probe_removed"] = sum(p["probe_removed"] for p in parts)
    res["seconds"] = max(p["seconds"] for p in parts)
    res["cpu_seconds"] = round(sum(p["seconds"] for p in parts), 3)
    res["count_complete"] = all(p["count_complete"] for p in parts)
    if any(p["status"] == "SAT" for p in parts):
        res["status"] = "SAT"
    elif all(p["status"] == "UNSAT" for p in parts):
        res["status"] = "UNSAT"
    else:
        res["status"] = "UNKNOWN"
    res["part"] = "0/1"
    res["parts"] = [{k: p[k] for k in ("part", "status", "count", "nodes", "seconds", "split_nodes",
                                         "count_complete")} for p in parts]
    res["jobs"] = jobs
    return res, certs


def sweep(lo, hi, solver_args, h, time_limit, ledger, out, jobs=1, split_depth=4, step=1):
    src_sha = hashlib.sha256(open(SRC, "rb").read()).hexdigest()
    bin_path = binary()
    bin_sha = hashlib.sha256(open(bin_path, "rb").read()).hexdigest()
    commit = git_commit()
    for n in range(lo, hi + 1, step):
        args = list(solver_args)
        if time_limit:
            args += ["--time-limit", str(time_limit)]
        t = time.time()
        if jobs > 1:
            res, certs = run_parts(n, h, args, jobs, split_depth)
        else:
            res, certs = run(n, h, *args)
        wall = time.time() - t
        status = res["status"]
        if certs:
            ok, why = verifier()(certs[0]["n"], [list(p) for p in certs[0]["classes"]], min_hits=h)
            if not ok:
                status = "ERROR"
        restricted = bool(res["excluded"]) or res["min_modulus"] != 2 or res["part"] != "0/1" \
            or res["max_modulus"] < (n - 1) // (h - 1)
        if status == "UNSAT" and (restricted or not res["count_complete"]):
            status = "UNKNOWN"
        note = (f"dlx.c engine={res['engine']} full exhaustive search; nodes={res['nodes']}"
                if status == "UNSAT" else
                f"dlx.c engine={res['engine']} {res['status']}; nodes={res['nodes']}")
        if jobs > 1:
            note += f"; {jobs} parallel parts (--part k/{jobs} --split-depth {split_depth}), all combined"
        if res["sym"]:
            note += f"; reflection symmetry breaking on pair ({res['sym_point']},{n + 1 - res['sym_point']})"
        if res["probe"]:
            note += f"; probe levels<{res['probe']} len<={res['probe_len']} removed={res['probe_removed']}"
        if status == "UNKNOWN" and not res["count_complete"]:
            note += f"; stopped by time limit {time_limit}s"
        entry = {
            "n": n, "min_hits": h, "solver": "dlx.c/" + res["engine"], "status": status,
            "seconds": res["seconds"], "threads": jobs,
            "params": {"argv": [str(a) for a in args], "result": res, "wall_seconds": round(wall, 3),
                       "dlx_c_sha256": src_sha, "binary_sha256": bin_sha, "cflags": CFLAGS,
                       "git_commit": commit, "host": platform.node(), "machine": platform.machine(),
                       "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
            "note": note,
        }
        if certs:
            entry["params"]["certificate"] = certs[0]
        line = json.dumps(entry, sort_keys=True)
        print(f"n={n} H={h} status={status} count={res['count']} nodes={res['nodes']} "
              f"secs={res['seconds']}", flush=True)
        if out:
            with open(out, "a") as f:
                f.write(line + "\n")
        if ledger:
            with open(LEDGER, "a") as f:
                f.write(line + "\n")
        if status == "UNKNOWN" and time_limit:
            print("stopping sweep at first UNKNOWN", flush=True)
            break


def main():
    global QUICK
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", help="comma separated test names")
    ap.add_argument("--sweep", nargs=2, type=int, metavar=("LO", "HI"))
    ap.add_argument("--min-hits", type=int, default=3)
    ap.add_argument("--time-limit", type=float, default=0)
    ap.add_argument("--ledger", action="store_true", help="append sweep results to results/P04/ledger.jsonl")
    ap.add_argument("--out", help="also append sweep ledger lines to this file")
    ap.add_argument("--jobs", type=int, default=1, help="sweep: run K parts of each n in parallel")
    ap.add_argument("--split-depth", type=int, default=4, help="sweep: split level for --jobs")
    ap.add_argument("--step", type=int, default=1, help="sweep: n step")
    ap.add_argument("solver_args", nargs="*", help="extra dlx arguments (after --)")
    a = ap.parse_args()
    QUICK = a.quick
    if a.sweep:
        sweep(a.sweep[0], a.sweep[1], a.solver_args, a.min_hits, a.time_limit, a.ledger, a.out,
              jobs=a.jobs, split_depth=a.split_depth, step=a.step)
        return 0
    tests = [(k, v) for k, v in globals().items() if k.startswith("test_") and callable(v)]
    if a.only:
        want = set(a.only.split(","))
        tests = [(k, v) for k, v in tests if k in want or k[5:] in want]
    failed = 0
    for name, fn in tests:
        t = time.time()
        try:
            fn()
            print(f"PASS {name} ({time.time() - t:.1f}s)", flush=True)
        except AssertionError as e:
            failed += 1
            print(f"FAIL {name}: {str(e)[:2000]}", flush=True)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
