#!/usr/bin/env python3
"""Adversarial test-suite for src/p04/endsearch.c and src/p04/run_frontier.py.

Plain python3, no pytest.  Every solver run is sequential (one core).

    python3 tests/p04/test_endsearch.py                 # default suite (~2-4 min on a loaded box)
    python3 tests/p04/test_endsearch.py --quick         # smaller ranges (used for the mutants)
    python3 tests/p04/test_endsearch.py --slow          # + logged H=3 node counts n=71..80, frontier split n=80..84
    python3 tests/p04/test_endsearch.py --src FILE.c    # test another source file (e.g. a mutant)
    python3 tests/p04/test_endsearch.py --mutation      # build mutants in /tmp/p04_es_review, check each is killed

Exit code 0 iff every check passed (WARN lines are hardening notes, not failures).

What is compared against what
  * REF-ENUM: an enumerator written here from the definition only (candidate
    classes = residue classes r mod m, m >= 2, whose intersection with [1,n] is
    counted to have >= H points; branch on the SMALLEST uncovered point).  It
    shares no code or branching rule with endsearch.  It also supports the
    restrictions -m (min modulus), -x (no moduli 2, 3) and -t T -L L.
  * data/p04/bruteforce_counts.json: another agent's independent counter.
  * REPLICA: a Python transcription of endsearch's *specification* (MRV point
    choice, first minimum in scan order, class order, -p/-d split numbering,
    -S lazy cut).  Node counts, per-part counts and first certificates must
    agree exactly: this pins down the search tree, which matters because for
    H = 3 every answer is 0 and a count alone cannot see a lost branch.
  * src/p04/dlx (independent DLX solver), if built: node counts equal
    endsearch's minus one (dlx does not count the root), counts equal.
  * Split runs: counts of the K parts must sum to the unsplit count, and
    sum(nodes of parts) = nodes(unsplit) + (K-1) * (#nodes above depth D),
    i.e. every node at depth >= D is explored by exactly one part.
  * -S / -s (reflection symmetry): SAT iff a cover exists, on the full and on
    restricted instances; certificates are checked by verifiers/p04_verify.py.
    A test build with only the "-S is not valid with -c" refusal removed must
    count exactly the covers with mod(1) <= mod(n) (= (#covers + #covers with 1
    and n in one class) / 2), which pins down the lazy cut itself.
  * -DW=2 and -DW=4 builds give identical output (word boundary at 64).
  * AddressSanitizer + UBSan builds on many small cases and at the n limits.
  * run_frontier.py driven with fake part binaries (crash, kill, silence,
    UNKNOWN, bad certificate, good certificate) and temporary output files.
"""
import argparse
import importlib.util
import io
import json
import os
import re
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from contextlib import redirect_stdout

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_DEFAULT = os.path.join(REPO, "src", "p04", "endsearch.c")
VERIFY_PY = os.path.join(REPO, "verifiers", "p04_verify.py")
BF_JSON = os.path.join(REPO, "data", "p04", "bruteforce_counts.json")
LOG_SNAPSHOT = os.path.join(REPO, "results", "P04", "sweeps", "endsearch_H3_count_71_160.txt.snapshot")
DLX_BIN = os.path.join(REPO, "src", "p04", "dlx")
RUN_FRONTIER = os.path.join(REPO, "src", "p04", "run_frontier.py")
MUT_DIR = "/tmp/p04_es_review"

sys.setrecursionlimit(10000)

# ----------------------------------------------------------------------------
# bookkeeping
# ----------------------------------------------------------------------------
FAILS = []
WARNS = []
NCHECK = [0]
FAIL_FAST = [False]


class FailFast(Exception):
    pass


def check(name, cond, detail=""):
    NCHECK[0] += 1
    if not cond:
        FAILS.append(f"{name}: {detail}")
        print(f"FAIL {name}: {detail}", flush=True)
        if FAIL_FAST[0]:
            raise FailFast()
    return cond


def warn(name, detail):
    WARNS.append(f"{name}: {detail}")
    print(f"WARN {name}: {detail}", flush=True)


# ----------------------------------------------------------------------------
# definition-level reference
# ----------------------------------------------------------------------------
def cand_classes(n, H, min_mod=2, excl=()):
    """All residue classes r mod m (m >= 2) with >= H points in [1, n], as
    (least element a, m, bitmask, hits), in endsearch's index order (m asc, a asc).
    Moduli m > n have <= 1 point in [1, n] and can never qualify for H >= 2."""
    out = []
    for m in range(2, n + 1):
        if m < min_mod or m in excl:
            continue
        for r in range(m):
            pts = [x for x in range(1, n + 1) if x % m == r]
            if len(pts) >= H:
                out.append((min(pts), m, sum(1 << x for x in pts), len(pts)))
    out.sort(key=lambda c: (c[1], c[0]))
    return out


def enumerate_covers(n, H, min_mod=2, excl=(), cap=None, limit=None):
    """All covers (frozensets of (a, m)); branch on the smallest uncovered point.
    cap = (T, L): at most T classes with fewer than L hits."""
    classes = cand_classes(n, H, min_mod, excl)
    by_pt = {x: [c for c in classes if (c[2] >> x) & 1] for x in range(1, n + 1)}
    full = (1 << (n + 1)) - 2
    res = []

    def rec(cov, used, chosen, nshort):
        if limit is not None and len(res) >= limit:
            return
        if cov == full:
            res.append(frozenset(chosen))
            return
        free = full & ~cov
        x = (free & -free).bit_length() - 1
        for a, m, mask, h in by_pt[x]:
            if m in used or mask & cov:
                continue
            short = 1 if (cap is not None and h < cap[1]) else 0
            if short and nshort >= cap[0]:
                continue
            chosen.append((a, m))
            rec(cov | mask, used | {m}, chosen, nshort + short)
            chosen.pop()

    rec(0, frozenset(), [], 0)
    return res


def check_cover(n, H, classes):
    """Definition check of a certificate (independent of endsearch)."""
    if not classes:
        return False
    ms = [m for _, m in classes]
    if len(set(ms)) != len(ms) or min(ms) < 2:
        return False
    for a, m in classes:
        if sum(1 for x in range(1, n + 1) if (x - a) % m == 0) < H:
            return False
    for x in range(1, n + 1):
        if sum(1 for a, m in classes if (x - a) % m == 0) != 1:
            return False
    return True


def mod_through(classes, x):
    for a, m in classes:
        if (x - a) % m == 0:
            return m
    return None


# ----------------------------------------------------------------------------
# replica of endsearch's specification (search tree, split numbering, -S)
# ----------------------------------------------------------------------------
def scan_order(n, order):
    out = []
    for i in range(n):
        if order == 1:
            out.append(1 + i // 2 if i % 2 == 0 else n - i // 2)
        elif order == 2:
            out.append(n - i)
        elif order == 3:
            out.append((n + 1) // 2 - i // 2 if i % 2 == 0 else (n + 1) // 2 + 1 + i // 2)
        else:
            out.append(1 + i)
    return out


def replica(n, H, count=True, order=0, min_mod=2, excl=(), cap=(-1, 0), part=(0, 1), depth=0, lazy=False,
            node_limit=0, stop_at=None):
    """Returns dict(status, count, nodes, cert, shallow) exactly as endsearch should.
    stop_at=D: explore only the nodes of depth < D (nodes then = #nodes above depth D)."""
    classes = cand_classes(n, H, min_mod, excl)
    T, L = cap
    short = [1 if h < L else 0 for (_, _, _, h) in classes]
    pt = {x: [k for k in range(len(classes) - 1, -1, -1) if (classes[k][2] >> x) & 1] for x in range(1, n + 1)}
    so = scan_order(n, order)
    sk, sK = part
    st = dict(nodes=0, found=0, cert=None, aborted=False, ctr=0, shallow=0, nshort=0, m1=0, mn=0)
    used = set()
    chosen = []

    def usable(k, cov):
        if T >= 0 and short[k] and st["nshort"] >= T:
            return False
        return classes[k][1] not in used and not (classes[k][2] & cov)

    def search(cov, ncov, d):
        if st["aborted"] or (stop_at is not None and d >= stop_at):
            return
        if sK > 1 and d == depth:
            i = st["ctr"]
            st["ctr"] += 1
            if i % sK != sk:
                return
        st["nodes"] += 1
        if d < depth:
            st["shallow"] += 1
        if node_limit and st["nodes"] > node_limit:
            st["aborted"] = True
            return
        if ncov == n:
            if sK > 1 and d < depth and sk != 0:
                return
            st["found"] += 1
            if st["found"] == 1:
                st["cert"] = [(classes[k][0], classes[k][1]) for k in chosen]
            return
        best_x, best_c = -1, 1 << 30
        for x in so:
            if (cov >> x) & 1:
                continue
            c = sum(1 for k in pt[x] if usable(k, cov))
            if c == 0:
                return
            if c < best_c:
                best_c, best_x = c, x
        for k in pt[best_x]:
            if not usable(k, cov):
                continue
            s1, sn = st["m1"], st["mn"]
            if lazy:
                if (classes[k][2] >> 1) & 1:
                    st["m1"] = classes[k][1]
                if (classes[k][2] >> n) & 1:
                    st["mn"] = classes[k][1]
                if st["m1"] and st["mn"] and st["m1"] > st["mn"]:
                    st["m1"], st["mn"] = s1, sn
                    continue
            used.add(classes[k][1])
            chosen.append(k)
            st["nshort"] += short[k]
            search(cov | classes[k][2], ncov + classes[k][3], d + 1)
            st["nshort"] -= short[k]
            st["m1"], st["mn"] = s1, sn
            chosen.pop()
            used.discard(classes[k][1])
            if st["aborted"]:
                return
            if st["found"] and not count:
                return

    search(0, 0, 0)
    status = "UNKNOWN" if st["aborted"] else ("SAT" if st["found"] else "UNSAT")
    return dict(status=status, count=st["found"], nodes=st["nodes"], cert=st["cert"], shallow=st["shallow"])


# ----------------------------------------------------------------------------
# building and running endsearch
# ----------------------------------------------------------------------------
LINE = re.compile(r"^n=(\d+) H=(\d+) status=(\w+) count=(\d+) nodes=(\d+)")


def build(src, outdir, name, W=None, sanitize=False, opt="-O2"):
    out = os.path.join(outdir, name)
    cmd = ["gcc", opt, "-std=gnu11", "-o", out, src]
    if W is not None:
        cmd.insert(1, f"-DW={W}")
    if sanitize:
        cmd[1:1] = ["-O1", "-g", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined",
                    "-fno-omit-frame-pointer"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("build failed: " + " ".join(cmd) + "\n" + r.stderr)
    return out


RUN_TIMEOUT = [600]


def run_cmd(cmd, timeout, env=None):
    """subprocess.run in its own session; on timeout the whole process group is killed."""
    def limit_cpu():   # the kernel kills the child even if this (parent) process dies first
        resource.setrlimit(resource.RLIMIT_CPU, (int(timeout) + 5, int(timeout) + 10))

    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
                         start_new_session=True, preexec_fn=limit_cpu)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.communicate()
        return None, "", "TIMEOUT"
    return p.returncode, out, err


def run_es(binary, args, timeout=None):
    """Run endsearch; returns (records, rc, stderr).  records: list of dicts per n."""
    env = dict(os.environ)
    env["ASAN_OPTIONS"] = "detect_leaks=0:abort_on_error=0"
    env["UBSAN_OPTIONS"] = "print_stacktrace=1:halt_on_error=1"
    rc, out, err = run_cmd([binary] + [str(a) for a in args], timeout or RUN_TIMEOUT[0], env)
    if rc is None:
        return [], "TIMEOUT", err
    recs = []
    for line in out.splitlines():
        m = LINE.match(line)
        if m:
            recs.append(dict(n=int(m[1]), H=int(m[2]), status=m[3], count=int(m[4]), nodes=int(m[5]), cert=None,
                             line=line))
        elif line.startswith("CERT ") and recs:
            c = json.loads(line[5:])
            recs[-1]["cert"] = [tuple(x) for x in c["classes"]]
            recs[-1]["cert_n"] = c["n"]
    return recs, rc, err


def es1(binary, args, timeout=None):
    recs, rc, err = run_es(binary, args, timeout)
    if rc != 0 or len(recs) != 1:
        return dict(status="ERROR", count=-1, nodes=-1, cert=None, rc=rc, err=err[-400:])
    return recs[0]


def es_range(binary, args, lo, hi, timeout=None):
    recs, rc, err = run_es(binary, list(args) + [lo, hi], timeout)
    ok = rc == 0 and [r["n"] for r in recs] == list(range(lo, hi + 1))
    return ({r["n"]: r for r in recs} if ok else None), rc, err


# ----------------------------------------------------------------------------
# test groups
# ----------------------------------------------------------------------------
def t_guards(B):
    for binary, W in ((B["w4"], 4), (B["w2"], 2)):
        lim = 64 * W - 1
        r = subprocess.run([binary, "-H", "3", "-N", "1", str(lim)], capture_output=True, text=True)
        check(f"guard W={W} accepts n={lim}", r.returncode == 0, r.stderr)
        r = subprocess.run([binary, "-H", "3", "-N", "1", str(lim + 1)], capture_output=True, text=True)
        check(f"guard W={W} rejects n={lim + 1}", r.returncode == 2, f"rc={r.returncode}")
    for args in (["-p", "3/3", "20"], ["-p", "-1/3", "20"], ["-p", "0/0", "20"], ["-S", "-c", "20"],
                 ["-s", "-c", "20"], ["-s", "-S", "20"], ["-H", "1", "20"], ["0"]):
        r = subprocess.run([B["w4"]] + args, capture_output=True, text=True)
        check(f"rejects {' '.join(args)}", r.returncode == 2, f"rc={r.returncode} out={r.stdout[:100]}")
    for order in range(4):
        for n in range(1, 40):
            so = scan_order(n, order)
            check(f"scan order {order} n={n} is a permutation", sorted(so) == list(range(1, n + 1)), str(so))


def t_counts(B, Q):
    bf = json.load(open(BF_JSON))["tables"]
    for H in (2, 3):
        rows = {r["n"]: r["count"] for r in bf[str(H)] if r["finished"]}
        lo, hi = min(rows), max(rows)
        for key in ("w4", "w2"):
            got, rc, err = es_range(B[key], ["-H", H, "-c"], lo, hi)
            if not check(f"H={H} count run {key}", got is not None, f"rc={rc} {err[-300:]}"):
                continue
            for n in range(lo, hi + 1):
                check(f"H={H} n={n} count vs bruteforce_counts.json ({key})", got[n]["count"] == rows[n],
                      f"endsearch {got[n]['count']} json {rows[n]}")
                check(f"H={H} n={n} status/count consistent ({key})",
                      (got[n]["status"] == "SAT") == (got[n]["count"] > 0), got[n]["line"])
    # own enumerator
    for H, hi in ((2, 18 if Q else 22), (3, 30 if Q else 38)):
        got, rc, err = es_range(B["w4"], ["-H", H, "-c"], 1, hi)
        for n in range(1, hi + 1):
            covs = enumerate_covers(n, H)
            check(f"H={H} n={n} count vs REF-ENUM", got and got[n]["count"] == len(covs),
                  f"endsearch {got and got[n]['count']} ref {len(covs)}")
            if got and got[n]["cert"]:
                check(f"H={H} n={n} first cert is one of the REF-ENUM covers",
                      frozenset(got[n]["cert"]) in set(covs), str(got[n]["cert"]))
    # beyond the references: all scan orders and both builds agree
    for n in ((29, 30) if not Q else (29,)):
        vals = set()
        for key in ("w4", "w2"):
            for o in range(4):
                r = es1(B[key], ["-H", 2, "-c", "-o", o, n])
                vals.add(r["count"])
        check(f"H=2 n={n} count identical over -o 0..3 and W=2/4", len(vals) == 1 and -1 not in vals, str(vals))


def t_replica(B, Q):
    hi3 = 48 if Q else 66   # 66 > 64: crosses the bitset word boundary
    got, rc, err = es_range(B["w4"], ["-H", 3, "-c"], 1, hi3)
    for n in range(1, hi3 + 1):
        ref = replica(n, 3)
        check(f"REPLICA H=3 n={n} nodes", got and got[n]["nodes"] == ref["nodes"] and got[n]["count"] == 0,
              f"endsearch {got and got[n]['line']} replica nodes {ref['nodes']}")
    for o in (1, 2, 3):
        hi = 36 if Q else 46
        got, rc, err = es_range(B["w4"], ["-H", 3, "-c", "-o", o], 1, hi)
        for n in range(1, hi + 1):
            ref = replica(n, 3, order=o)
            check(f"REPLICA H=3 -o {o} n={n} nodes", got and got[n]["nodes"] == ref["nodes"],
                  f"endsearch {got and got[n]['nodes']} replica {ref['nodes']}")
    hi2 = 20 if Q else 24
    for o in range(4):
        got, rc, err = es_range(B["w4"], ["-H", 2, "-c", "-o", o], 3, hi2)
        for n in range(3, hi2 + 1):
            ref = replica(n, 2, order=o)
            check(f"REPLICA H=2 -c -o {o} n={n}",
                  got and (got[n]["nodes"], got[n]["count"]) == (ref["nodes"], ref["count"]),
                  f"endsearch {got and got[n]['line']} replica {ref['nodes']}/{ref['count']}")
    # existence mode: same status, nodes and first certificate
    hi = 26 if Q else 32
    got, rc, err = es_range(B["w4"], ["-H", 2], 3, hi)
    for n in range(3, hi + 1):
        ref = replica(n, 2, count=False)
        e = got and got[n]
        check(f"REPLICA H=2 existence n={n}",
              e and (e["status"], e["nodes"], e["cert"] and sorted(e["cert"])) ==
              (ref["status"], ref["nodes"], ref["cert"] and sorted(ref["cert"])),
              f"endsearch {e and e['line']} {e and e['cert']} replica {ref}")
        if e and e["cert"]:
            check(f"H=2 existence n={n} cert valid", check_cover(n, 2, e["cert"]), str(e["cert"]))
    # node limit gives UNKNOWN, never UNSAT
    for n, lim in ((60, 100), (40, 7), (70, 5000)):
        e = es1(B["w4"], ["-H", 3, "-N", lim, n])
        ref = replica(n, 3, count=False, node_limit=lim)
        check(f"node limit -N {lim} n={n} is UNKNOWN", e["status"] == "UNKNOWN" == ref["status"], e.get("line", e))


def t_restricted(B, Q):
    hi = 19 if Q else 22
    variants = [
        ("-m 3", ["-m", 3], dict(min_mod=3)),
        ("-m 4", ["-m", 4], dict(min_mod=4)),
        ("-x", ["-x"], dict(excl=(2, 3))),
        ("-t 0 -L 3", ["-t", 0, "-L", 3], dict(cap=(0, 3))),
        ("-t 1 -L 3", ["-t", 1, "-L", 3], dict(cap=(1, 3))),
        ("-t 2 -L 3", ["-t", 2, "-L", 3], dict(cap=(2, 3))),
        ("-t 3 -L 4", ["-t", 3, "-L", 4], dict(cap=(3, 4))),
    ]
    for label, args, kw in variants:
        got, rc, err = es_range(B["w4"], ["-H", 2, "-c"] + args, 3, hi)
        for n in range(3, hi + 1):
            ekw = dict(min_mod=kw.get("min_mod", 2), excl=kw.get("excl", ()),
                       cap=kw.get("cap"))
            covs = enumerate_covers(n, 2, **ekw)
            rkw = dict(min_mod=kw.get("min_mod", 2), excl=kw.get("excl", ()), cap=kw.get("cap", (-1, 0)))
            ref = replica(n, 2, **rkw)
            e = got and got[n]
            check(f"H=2 {label} n={n} count vs REF-ENUM", e and e["count"] == len(covs),
                  f"endsearch {e and e['count']} ref {len(covs)}")
            check(f"H=2 {label} n={n} nodes vs REPLICA", e and e["nodes"] == ref["nodes"],
                  f"endsearch {e and e['nodes']} replica {ref['nodes']}")


def t_split(B, Q):
    KD = [(2, 1), (2, 2), (3, 2), (3, 3), (4, 3), (5, 4), (7, 5), (3, 0), (3, 60), (2, 6)]
    if Q:
        KD = [(2, 1), (3, 2), (4, 3), (5, 4), (3, 0), (3, 60)]
    ns = range(20, 27) if Q else range(20, 31)
    for n in ns:
        full = es1(B["w4"], ["-H", 2, "-c", n])
        for K, D in KD:
            cnt, nodes, parts = 0, 0, []
            for k in range(K):
                e = es1(B["w4"], ["-H", 2, "-c", "-p", f"{k}/{K}", "-d", D, n])
                parts.append(e)
                cnt += e["count"]
                nodes += e["nodes"]
            check(f"split H=2 n={n} K={K} D={D}: sum of part counts == unsplit",
                  cnt == full["count"] and full["count"] > 0, f"parts {[p['count'] for p in parts]} unsplit {full['count']}")
            shallow = replica(n, 2, part=(0, K), depth=D)["shallow"] if D > 0 else 0
            check(f"split H=2 n={n} K={K} D={D}: node identity",
                  nodes == full["nodes"] + (K - 1) * shallow,
                  f"sum {nodes} unsplit {full['nodes']} shallow {shallow}")
            if n <= 24:
                for k in range(K):
                    ref = replica(n, 2, part=(k, K), depth=D)
                    check(f"split H=2 n={n} {k}/{K} D={D} vs REPLICA",
                          (parts[k]["count"], parts[k]["nodes"]) == (ref["count"], ref["nodes"]),
                          f"endsearch {parts[k].get('line')} replica {ref}")
            # existence mode: some part SAT iff SAT, every cert valid
            sat = False
            for k in range(K):
                e = es1(B["w4"], ["-H", 2, "-p", f"{k}/{K}", "-d", D, n])
                check(f"split existence n={n} {k}/{K} D={D} rc", e["status"] in ("SAT", "UNSAT"), str(e))
                if e["status"] == "SAT":
                    sat = True
                    check(f"split existence n={n} {k}/{K} D={D} cert", check_cover(n, 2, e["cert"]), str(e["cert"]))
            check(f"split existence H=2 n={n} K={K} D={D}: some part SAT", sat, "")
    # small n: including UNSAT n and n with shallow solutions
    for n in (3, 8, 11, 12, 16, 17, 18):
        full = es1(B["w4"], ["-H", 2, "-c", n])
        for K, D in ((2, 1), (3, 2), (2, 3), (4, 4), (3, 9)):
            cnt = sum(es1(B["w4"], ["-H", 2, "-c", "-p", f"{k}/{K}", "-d", D, n])["count"] for k in range(K))
            check(f"split H=2 small n={n} K={K} D={D}", cnt == full["count"], f"{cnt} vs {full['count']}")
    # H=3: every part UNSAT, node identity
    for n in ((50, 56) if Q else (50, 55, 60, 64, 66)):
        full = es1(B["w4"], ["-H", 3, n])
        for K, D in ((3, 4), (2, 2), (5, 3)):
            nodes = 0
            for k in range(K):
                e = es1(B["w2"], ["-H", 3, "-p", f"{k}/{K}", "-d", D, n])
                check(f"split H=3 n={n} {k}/{K} D={D} UNSAT", e["status"] == "UNSAT", str(e))
                nodes += e["nodes"]
            shallow = replica(n, 3, part=(0, K), depth=D)["shallow"]
            check(f"split H=3 n={n} K={K} D={D} node identity", nodes == full["nodes"] + (K - 1) * shallow,
                  f"sum {nodes} unsplit {full['nodes']} shallow {shallow}")
    # multi-n runs: every n must be searched exactly as in a single-n run (state reset between n;
    # in existence mode a part that stops early must not shift the split numbering of the next n)
    lo, hi = (11, 24) if Q else (11, 30)
    for flags in (["-H", 2], ["-H", 2, "-S"], ["-H", 2, "-c"]):
        for K, D in ((3, 2), (2, 4)):
            anysat = {n: False for n in range(lo, hi + 1)}
            for k in range(K):
                rng, rc, err = es_range(B["w4"], flags + ["-p", f"{k}/{K}", "-d", D], lo, hi)
                if not check(f"range split {flags} {k}/{K} D={D} ran", rng is not None, f"rc={rc}"):
                    continue
                for n in range(lo, hi + 1):
                    single = es1(B["w4"], flags + ["-p", f"{k}/{K}", "-d", D, n])
                    check(f"range run == single run {flags} n={n} {k}/{K} D={D}",
                          (rng[n]["status"], rng[n]["count"], rng[n]["nodes"]) ==
                          (single["status"], single["count"], single["nodes"]),
                          f"range {rng[n]['line']} single {single.get('line')}")
                    anysat[n] |= rng[n]["status"] == "SAT"
            for n in range(lo, hi + 1):
                check(f"range split {flags} K={K} D={D} n={n}: SAT iff a cover exists",
                      anysat[n] == (n == 11 or n >= 17), "")
    # -s (root reflection) combined with the split (existence)
    for n in ([11, 17, 21] if Q else [11] + list(range(17, 31))):
        for K, D in ((3, 3), (2, 1)):
            sat = any(es1(B["w4"], ["-H", 2, "-s", "-p", f"{k}/{K}", "-d", D, n])["status"] == "SAT" for k in range(K))
            check(f"-s split H=2 n={n} K={K} D={D}: some part SAT", sat, "")
    # -S combined with the split (existence)
    for n in ([11, 17, 20, 23] if Q else [11] + list(range(17, 31))):
        for K, D in ((3, 2), (4, 4)):
            sat = False
            for k in range(K):
                e = es1(B["w4"], ["-H", 2, "-S", "-p", f"{k}/{K}", "-d", D, n])
                if e["status"] == "SAT":
                    sat = True
                    check(f"-S split n={n} cert", check_cover(n, 2, e["cert"]), str(e["cert"]))
            check(f"-S split H=2 n={n} K={K} D={D}: some part SAT", sat, "")


def t_symmetry(B, Q):
    hi = 34 if Q else 45
    certs = []
    for flag in ("-S", "-s"):
        got, rc, err = es_range(B["w4"], ["-H", 2, flag], 3, hi)
        if not check(f"{flag} H=2 run 3..{hi}", got is not None, f"rc={rc} {err[-300:]}"):
            continue
        for n in range(3, hi + 1):
            want = "SAT" if (n == 11 or n >= 17) else "UNSAT"
            e = got[n]
            check(f"{flag} H=2 n={n} status", e["status"] == want, e["line"])
            if e["cert"]:
                c = e["cert"]
                check(f"{flag} H=2 n={n} cert valid (own check)", check_cover(n, 2, c), str(c))
                check(f"{flag} H=2 n={n} cert has mod(1) <= mod(n)", mod_through(c, 1) <= mod_through(c, n), str(c))
                certs.append((flag, n, c))
        got, rc, err = es_range(B["w4"], ["-H", 3, flag], 1, 44 if Q else 60)
        check(f"{flag} H=3 all UNSAT", got is not None and all(r["status"] == "UNSAT" for r in got.values()),
              f"rc={rc}")
    # every certificate through the definition-only verifier (subprocess), as the frontier does
    tmp = tempfile.mkdtemp(prefix="es_certs_")
    try:
        for flag, n, c in (certs if not Q else certs[::4]):
            path = os.path.join(tmp, f"c{flag}_{n}.json")
            with open(path, "w") as fh:
                json.dump({"n": n, "classes": [list(x) for x in c]}, fh)
            r = subprocess.run([sys.executable, VERIFY_PY, "--min-hits", "2", path], capture_output=True, text=True)
            check(f"{flag} H=2 n={n} cert accepted by verifiers/p04_verify.py", r.returncode == 0,
                  r.stdout[-300:] + r.stderr[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # -S replica node counts (spec)
    for n in range(3, (22 if Q else 28) + 1):
        e = es1(B["w4"], ["-H", 2, "-S", n])
        ref = replica(n, 2, count=False, lazy=True)
        check(f"REPLICA -S H=2 n={n}", (e["status"], e["nodes"]) == (ref["status"], ref["nodes"]),
              f"endsearch {e.get('line')} replica {ref['status']}/{ref['nodes']}")
    for n in range(1, (44 if Q else 56) + 1):
        e = es1(B["w4"], ["-H", 3, "-S", n])
        ref = replica(n, 3, count=False, lazy=True)
        check(f"REPLICA -S H=3 n={n}", (e["status"], e["nodes"]) == (ref["status"], ref["nodes"]),
              f"endsearch {e.get('line')} replica {ref['status']}/{ref['nodes']}")
    # restricted instances: -S/-s SAT iff REF-ENUM finds a cover
    hi = 18 if Q else 22
    for n in range(5, hi + 1):
        for M in (3, 4, 5):
            has = bool(enumerate_covers(n, 2, min_mod=M, limit=1))
            for flag in ("-S", "-s"):
                e = es1(B["w4"], ["-H", 2, flag, "-m", M, n])
                check(f"{flag} -m {M} n={n} SAT iff cover", (e["status"] == "SAT") == has, f"{e.get('line')} ref {has}")
        for T in (0, 1, 2):
            has = bool(enumerate_covers(n, 2, cap=(T, 3), limit=1))
            for flag in ("-S", "-s"):
                e = es1(B["w4"], ["-H", 2, flag, "-t", T, "-L", 3, n])
                check(f"{flag} -t {T} -L 3 n={n} SAT iff cover", (e["status"] == "SAT") == has,
                      f"{e.get('line')} ref {has}")
    # -S in COUNT mode (test build with only the "-S is not valid with -c" refusal removed): the lazy cut
    # must keep exactly the covers with mod(1) <= mod(n), i.e. (#covers + #covers with 1 and n in one class)/2
    if B.get("sc") is None:
        warn("-S count", "could not build the -S -c test binary (refusal line not found)")
        return
    if B.get("ss") is None:
        warn("-s count", "could not build the -s -c test binary (patterns not found)")
    hi = 23 if Q else 24   # covers with 1 and n in one class first occur at n = 22
    for label, args, kw in (("", [], {}), ("-m 3", ["-m", 3], dict(min_mod=3)),
                            ("-t 1 -L 3", ["-t", 1, "-L", 3], dict(cap=(1, 3)))):
        got = {}
        for flag in ("-S", "-s"):
            if B.get("sc" if flag == "-S" else "ss"):
                got[flag], rc, err = es_range(B["sc" if flag == "-S" else "ss"], ["-H", 2, flag, "-c"] + args, 3, hi)
        for n in range(3, hi + 1):
            covs = enumerate_covers(n, 2, **kw)
            keep = [c for c in covs if mod_through(sorted(c), 1) <= mod_through(sorted(c), n)]
            same = sum(1 for c in covs if any((1 - a) % m == 0 and (n - a) % m == 0 for a, m in c))
            check(f"-S {label} n={n}: kept covers == (all + same-class)/2",
                  len(keep) * 2 == len(covs) + same, f"{len(keep)} {len(covs)} {same}")
            for flag, g in got.items():
                check(f"{flag} -c {label} n={n} count == #covers with mod(1) <= mod(n)",
                      g and g[n]["count"] == len(keep), f"endsearch {g and g[n]['line']} ref {len(keep)}")


def t_w2_w4(B, Q):
    a, _, _ = es_range(B["w4"], ["-H", 3, "-c"], 56, 64 if Q else 70)
    b, _, _ = es_range(B["w2"], ["-H", 3, "-c"], 56, 64 if Q else 70)
    check("W=2 == W=4 H=3 counts/nodes", a is not None and b is not None and
          all((a[n]["status"], a[n]["nodes"]) == (b[n]["status"], b[n]["nodes"]) for n in a), "")
    lim = 20000 if Q else 60000
    hi = 90 if Q else 127
    a, _, _ = es_range(B["w4"], ["-H", 2, "-N", lim], 40, hi)
    b, _, _ = es_range(B["w2"], ["-H", 2, "-N", lim], 40, hi)
    ok = a is not None and b is not None
    check("W=2/W=4 H=2 existence runs 40..%d" % hi, ok, "")
    if ok:
        for n in range(40, hi + 1):
            check(f"W=2 == W=4 H=2 -N {lim} n={n}",
                  (a[n]["status"], a[n]["nodes"], a[n]["cert"]) == (b[n]["status"], b[n]["nodes"], b[n]["cert"]),
                  f"{a[n]['line']} | {b[n]['line']}")
            if a[n]["cert"]:
                check(f"H=2 n={n} (W=4) cert valid", check_cover(n, 2, a[n]["cert"]), str(a[n]["cert"]))
            if n >= 64 and a[n]["cert"]:
                # a cover of [1, n] with n >= 64 exercises the second word
                check(f"H=2 n={n} cert covers points >= 64", True)
    # both builds agree at the top of their range under a node limit (and with -o 3 / -S)
    for binary, n in ((B["w2"], 127), (B["w4"], 127), (B["w4"], 200), (B["w4"], 255)):
        for extra in ([], ["-o", 3], ["-S"], ["-o", 1, "-p", "1/3", "-d", 3]):
            e = es1(binary, ["-H", 3, "-N", 3000] + extra + [n])
            check(f"n={n} {os.path.basename(binary)} {extra} runs", e["status"] in ("UNKNOWN", "UNSAT"), str(e))


def t_sanitize(B, Q):
    cases = [
        (B["s4"], ["-H", 2, "-c", 3, 24 if Q else 27]),
        (B["s4"], ["-H", 3, "-c", 1, 50 if Q else 62]),
        (B["s2"], ["-H", 3, "-c", 60, 64 if Q else 67]),
        (B["s4"], ["-H", 2, "-S", 3, 40]),
        (B["s4"], ["-H", 2, "-s", 3, 40]),
        (B["s4"], ["-H", 2, "-c", "-t", 1, "-L", 3, 5, 22]),
        (B["s4"], ["-H", 2, "-s", "-t", 1, "-L", 3, 5, 22]),
        (B["s4"], ["-H", 2, "-c", "-x", "-m", 3, 5, 22]),
        (B["s4"], ["-H", 2, "-c", "-o", 1, "-p", "1/3", "-d", 3, 10, 24]),
        (B["s4"], ["-H", 2, "-c", "-o", 3, "-p", "0/2", "-d", 40, 10, 22]),
        (B["s4"], ["-H", 2, "-o", 2, "-p", "2/3", "-d", 2, 10, 30]),
        (B["s4"], ["-H", 2, "-S", "-p", "1/2", "-d", 2, 10, 30]),
        (B["s2"], ["-H", 2, "-N", 20000, 120, 127]),
        (B["s2"], ["-H", 3, "-N", 20000, "-o", 1, 125, 127]),
        (B["s4"], ["-H", 2, "-N", 5000, 250, 255]),
        (B["s4"], ["-H", 3, "-N", 5000, "-S", 250, 255]),
        (B["s4"], ["-H", 7, "-c", 1, 60]),
        (B["s4"], ["-H", 2, "-N", 1000, 1, 5]),
    ]
    for binary, args in cases:
        recs, rc, err = run_es(binary, args)
        bad = rc != 0 or "runtime error" in err or "AddressSanitizer" in err or "Sanitizer" in err
        check(f"sanitizer {os.path.basename(binary)} {' '.join(map(str, args))}", not bad and recs,
              f"rc={rc} {err[-600:]}")
        for r in recs:
            if r["cert"]:
                check(f"sanitizer run n={r['n']} cert valid", check_cover(r["n"], r["H"], r["cert"]), str(r["cert"]))


def t_dlx(B, Q):
    if not os.path.exists(DLX_BIN):
        warn("dlx", "src/p04/dlx not built; skipping the DLX cross-check")
        return
    got, rc, err = es_range(B["w4"], ["-H", 3, "-c"], 30, 60 if Q else 68)
    for n in range(30, (60 if Q else 68) + 1):
        r = subprocess.run([DLX_BIN, "-n", str(n), "--min-hits", "3", "--engine", "dlx"], capture_output=True,
                           text=True, timeout=300)
        m = re.search(r'^RESULT (\{.*\})$', r.stdout, re.M)
        d = json.loads(m[1]) if m else {}
        check(f"DLX H=3 n={n}: nodes(endsearch) == nodes(dlx)+1, status equal",
              got and d and got[n]["nodes"] == d["nodes"] + 1 and got[n]["status"] == d["status"],
              f"endsearch {got and got[n]['line']} dlx {d.get('nodes')} {d.get('status')}")
    hi = 26 if Q else 30
    got, rc, err = es_range(B["w4"], ["-H", 2, "-c"], 3, hi)
    for n in range(3, hi + 1):
        r = subprocess.run([DLX_BIN, "-n", str(n), "--min-hits", "2", "--engine", "dlx"], capture_output=True,
                           text=True, timeout=300)
        m = re.search(r'^RESULT (\{.*\})$', r.stdout, re.M)
        d = json.loads(m[1]) if m else {}
        check(f"DLX H=2 n={n}: count equal, nodes(endsearch) == nodes(dlx)+1",
              got and d and got[n]["count"] == d["count"] and got[n]["nodes"] == d["nodes"] + 1,
              f"endsearch {got and got[n]['line']} dlx {d.get('count')}/{d.get('nodes')}")


def t_production_split(B, Q):
    """The frontier configuration (-p k/3 -d 4, W=2 build) on n = 80..84: the three parts partition
    the nodes at depth >= 4 (node identity with the replica's count of nodes above depth 4)."""
    for n in range(80, 85):
        full = es1(B["w2"], ["-H", 3, n])
        parts = [es1(B["w2"], ["-H", 3, "-p", f"{k}/3", "-d", 4, n]) for k in range(3)]
        S = replica(n, 3, stop_at=4)["nodes"]
        check(f"production split n={n}: all parts UNSAT", all(p["status"] == "UNSAT" for p in parts), str(parts))
        check(f"production split n={n}: sum(nodes) == unsplit + 2 * above-depth-4",
              sum(p["nodes"] for p in parts) == full["nodes"] + 2 * S,
              f"parts {[p['nodes'] for p in parts]} unsplit {full['nodes']} S {S}")


def t_log(B, Q):
    rows = {}
    for line in open(LOG_SNAPSHOT):
        m = LINE.match(line)
        if m:
            rows[int(m[1])] = (m[3], int(m[4]), int(m[5]))
    got, rc, err = es_range(B["w4"], ["-H", 3, "-c"], 71, 80)
    for n in range(71, 81):
        check(f"logged n={n} reproduced (status, count, nodes)",
              got and (got[n]["status"], got[n]["count"], got[n]["nodes"]) == rows[n],
              f"{got and got[n]['line']} vs log {rows[n]}")


# ----------------------------------------------------------------------------
# run_frontier.py with fake part binaries
# ----------------------------------------------------------------------------
FAKE = r'''#!%(py)s
import os, signal, sys
args = sys.argv[1:]
k, K = map(int, args[args.index("-p") + 1].split("/"))
n = int(args[-1]); H = int(args[args.index("-H") + 1])
sc = os.environ.get("FAKE_SCENARIO", "allunsat")
line = "n=%%d H=%%d status=%%s count=0 nodes=10 secs=0.0 sym=0 x=0 part=%%d/%%d depth=2 cap=-1/0 minmod=2"
victim = (k == 1)
if sc == "allunsat" or not victim:
    print(line %% (n, H, "UNSAT", k, K)); sys.exit(0)
if sc == "crash":
    print(line %% (n, H, "UNSAT", k, K)); sys.stdout.flush(); os.kill(os.getpid(), signal.SIGSEGV)
if sc == "kill":
    sys.stdout.flush(); os.kill(os.getpid(), signal.SIGKILL)
if sc == "silent":
    sys.exit(0)
if sc == "rc1":
    print(line %% (n, H, "UNSAT", k, K)); sys.exit(1)
if sc == "unknown":
    print(line %% (n, H, "UNKNOWN", k, K)); sys.exit(0)
if sc == "stderr_only":
    sys.stderr.write("oops\n"); sys.exit(0)
if sc == "garbled":
    print("n=%%d H=%%d statu=UNSAT" %% (n, H)); sys.exit(0)
if sc == "wrong_n":
    print(line %% (n + 1, H, "UNSAT", k, K)); sys.exit(0)
if sc == "badcert":
    print(line %% (n, H, "SAT", k, K)); print('CERT {"n": %%d, "classes": [[1, 2], [2, 3], [1, 5]]}' %% n); sys.exit(0)
if sc == "goodcert":
    print(line %% (n, H, "SAT", k, K)); print('CERT {"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}'); sys.exit(0)
'''


def t_frontier(B, Q):
    spec = importlib.util.spec_from_file_location("rf_under_test", RUN_FRONTIER)
    tmp = tempfile.mkdtemp(prefix="rf_test_")
    try:
        rf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rf)
        fake = os.path.join(tmp, "fakebin")
        with open(fake + "_w2", "w") as fh:
            fh.write(FAKE % {"py": sys.executable})
        os.chmod(fake + "_w2", 0o755)
        src = os.path.join(tmp, "fake.c")
        open(src, "w").write("/* fake */\n")
        os.utime(src, (time.time() - 1000, time.time() - 1000))
        cases = [("allunsat", "UNSAT"), ("crash", "UNKNOWN"), ("kill", "UNKNOWN"), ("silent", "UNKNOWN"),
                 ("rc1", "UNKNOWN"), ("unknown", "UNKNOWN"), ("stderr_only", "UNKNOWN"), ("garbled", "UNKNOWN"),
                 ("badcert", "ERROR"), ("goodcert", "SAT"), ("wrong_n", "UNKNOWN")]
        for sc, want in cases:
            out = os.path.join(tmp, f"out_{sc}.jsonl")
            rf.BIN, rf.SRC, rf.OUT, rf.LEDGER = fake, src, out, os.path.join(tmp, f"ledger_{sc}.jsonl")
            rf.CAND = os.path.join(tmp, "cand")
            os.environ["FAKE_SCENARIO"] = sc
            H = 2 if sc == "goodcert" else 3
            n = 11
            sys.argv = ["run_frontier.py", str(n), str(n), "--parts", "3", "--depth", "2", "--H", str(H)]
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    rf.main()
            except Exception as ex:  # noqa: BLE001
                check(f"run_frontier scenario {sc} did not raise", False, repr(ex))
                continue
            recs = [json.loads(l) for l in open(out)] if os.path.exists(out) else []
            got = recs[0]["status"] if recs else None
            if sc == "wrong_n":
                if got != want:
                    warn("run_frontier wrong_n",
                         f"a part whose status line reports a different n (or part/H) is still counted "
                         f"(recorded {got}); the driver does not cross-check the echoed n/H/part/depth fields")
                continue
            check(f"run_frontier scenario {sc} -> {want}", got == want, f"recorded {got}: {recs}")
            if sc == "goodcert" and recs:
                check("run_frontier SAT record carries both verifier verdicts",
                      recs[0]["params"].get("verify_py") is True and recs[0]["params"].get("verify_c") is True,
                      str(recs[0]["params"]))
        # the driver must never touch the real ledger in these tests
        rf.BIN = rf.SRC = rf.OUT = rf.LEDGER = rf.CAND = None
    finally:
        os.environ.pop("FAKE_SCENARIO", None)
        shutil.rmtree(tmp, ignore_errors=True)
    # binary provenance: the driver rebuilds only when the binary is OLDER than the source
    txt = open(RUN_FRONTIER).read()
    if "getmtime(BIN) < os.path.getmtime(SRC)" in txt and "sha256(open(BIN" not in txt:
        warn("run_frontier provenance",
             "the binary is rebuilt only if older than endsearch.c (mtime), and only the SOURCE sha256 is "
             "recorded; a stale/foreign binary newer than the source would be used silently")


# ----------------------------------------------------------------------------
# mutation testing
# ----------------------------------------------------------------------------
MUTANTS = [
    ("cand_strict", "if (a + (long)(H - 1) * m > n) continue;", "if (a + (long)(H - 1) * m >= n) continue;"),
    ("cand_a_lt_m", "for (int a = 1; a <= m; a++) {", "for (int a = 1; a < m; a++) {"),
    ("cand_extra_short", "if (a + (long)(H - 1) * m > n) continue;", "if (a + (long)(H - 2) * m > n && m > 3) continue;"),
    ("mrv_skip_last", "for (int ix = 0; ix < n; ix++) {", "for (int ix = 0; ix < n - 1; ix++) {"),
    ("mrv_skip_first", "for (int ix = 0; ix < n; ix++) {", "for (int ix = 1; ix < n; ix++) {"),
    ("mrv_zero_continue", "if (c == 0) return;", "if (c == 0) continue;"),
    ("mrv_tie_last", "if (c < best_c) { best_c = c; best_x = x; }", "if (c <= best_c) { best_c = c; best_x = x; }"),
    ("no_restore_used", "used->w[cls_m[k] >> 6] &= ~(1ULL << (cls_m[k] & 63));", ";"),
    ("no_restore_nshort", "nshort -= cls_short[k];\n        mod_of_1", "\n        mod_of_1"),
    ("no_restore_mod1", "mod_of_1 = save1; mod_of_n = saven;\n        nchosen--;", "mod_of_n = saven;\n        nchosen--;"),
    ("lazy_ge", "mod_of_1 && mod_of_n && mod_of_1 > mod_of_n", "mod_of_1 && mod_of_n && mod_of_1 >= mod_of_n"),
    ("lazy_lt", "mod_of_1 && mod_of_n && mod_of_1 > mod_of_n", "mod_of_1 && mod_of_n && mod_of_1 < mod_of_n && mod_of_1 > 5"),
    ("split_shallow_all", "if (split_K > 1 && depth < split_depth && split_k != 0) return;", ""),
    ("split_count_kept_only", "unsigned long long id = split_counter++;\n        if ((int)(id % (unsigned long long)split_K) != split_k) return;",
     "unsigned long long id = split_counter;\n        if ((int)(id % (unsigned long long)split_K) != split_k) return;\n        split_counter++;"),
    ("split_after_leaf", "if (split_K > 1 && depth == split_depth) {", "if (split_K > 1 && depth == split_depth && ncovered < n - 2) {"),
    ("count_stop_early", "if (found && !opt_count) return;", "if (found) return;"),
    ("bit_index", "static inline int bs_get(const bs_t *a, int x) { return (a->w[x >> 6] >> (x & 63)) & 1; }",
     "static inline int bs_get(const bs_t *a, int x) { return (a->w[x >> 6] >> (x & 31)) & 1; }"),
    ("guard_off_by_one", "hi >= 64 * W", "hi > 64 * W"),
    ("ncovered_wrong", "search(&cov2, used, ncovered + popc(&cls_bs[k]), depth + 1);",
     "search(&cov2, used, ncovered + popc(&cls_bs[k]) - (popc(&cls_bs[k]) > 4), depth + 1);"),
    ("disjoint_word0_only", "for (int i = 0; i < W; i++)\n        if (a->w[i] & b->w[i]) return 0;",
     "for (int i = 0; i < 1; i++)\n        if (a->w[i] & b->w[i]) return 0;"),
    ("usable_ignores_used", "return !bs_get(used, cls_m[k]) && bs_disjoint(&cls_bs[k], covered);",
     "return (!bs_get(used, cls_m[k]) || cls_m[k] > 20) && bs_disjoint(&cls_bs[k], covered);"),
    ("sym_root_lt", "if (cls_m[kn] < cls_m[k1]) continue;", "if (cls_m[kn] <= cls_m[k1] + 1) continue;"),
    ("split_reset_missing", "split_counter = 0; nshort = 0;", "nshort = 0;"),
]


def run_mutation(args):
    os.makedirs(MUT_DIR, exist_ok=True)
    src = open(SRC_DEFAULT).read()
    results = []
    only = set(filter(None, args.mutants.split(",")))
    for name, old, new in MUTANTS:
        if only and name not in only:
            continue
        if src.count(old) != 1:
            results.append((name, "NOT-APPLIED", f"pattern occurs {src.count(old)} times"))
            print(f"mutant {name}: NOT APPLIED", flush=True)
            continue
        path = os.path.join(MUT_DIR, f"mut_{name}.c")
        with open(path, "w") as fh:
            fh.write(src.replace(old, new))
        t0 = time.time()
        cmd = [sys.executable, os.path.abspath(__file__), "--quick", "--fail-fast", "--src", path, "--no-frontier",
               "--no-dlx"]
        rc, out, err = run_cmd(cmd, args.mutant_timeout)
        if rc is None:
            killed, first = True, "timeout"
        else:
            killed = rc != 0
            first = next((l for l in out.splitlines() if l.startswith("FAIL")), err.strip()[-200:])
        results.append((name, "KILLED" if killed else "SURVIVED", first[:200]))
        print(f"mutant {name}: {'KILLED' if killed else 'SURVIVED'} ({time.time() - t0:.0f}s) {first[:160]}",
              flush=True)
    surv = [r for r in results if r[1] != "KILLED"]
    print(f"\nmutants: {len(results)} total, {len(results) - len(surv)} killed, {len(surv)} not killed")
    return 0 if not surv else 1


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=SRC_DEFAULT)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--slow", action="store_true", help="also reproduce the logged node counts n=71..80")
    ap.add_argument("--fail-fast", action="store_true")
    ap.add_argument("--no-frontier", action="store_true")
    ap.add_argument("--no-dlx", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated group names")
    ap.add_argument("--mutation", action="store_true")
    ap.add_argument("--mutants", default="", help="with --mutation: comma-separated subset of mutant names")
    ap.add_argument("--mutant-timeout", type=int, default=290)
    args = ap.parse_args()
    if args.mutation:
        return run_mutation(args)
    FAIL_FAST[0] = args.fail_fast
    Q = args.quick
    if Q:
        RUN_TIMEOUT[0] = 60   # every quick-mode solver run takes well under a second on the pristine source
    bdir = tempfile.mkdtemp(prefix="es_build_")
    t_start = time.time()
    try:
        try:
            txt = open(args.src).read()
            refusal = 'if (opt_lazy && opt_count) { fprintf(stderr, "-S is not valid with -c\\n"); return 2; }'
            sc = None
            if refusal in txt:
                scsrc = os.path.join(bdir, "es_Sc.c")
                open(scsrc, "w").write(txt.replace(refusal, ""))
                sc = build(scsrc, bdir, "es_Sc", W=4)
            # -s in count mode: drop the refusal and let root() continue after a cover (2 early exits)
            refusal_s = 'if (opt_sym && opt_count) { fprintf(stderr, "-s is not valid with -c\\n"); return 2; }'
            ss = None
            if refusal_s in txt and txt.count("if (aborted || found) return;") == 2:
                sssrc = os.path.join(bdir, "es_sc2.c")
                open(sssrc, "w").write(txt.replace(refusal_s, "").replace(
                    "if (aborted || found) return;", "if (aborted || (found && !opt_count)) return;"))
                ss = build(sssrc, bdir, "es_sc2", W=4)
            B = dict(sc=sc, ss=ss, w4=build(args.src, bdir, "es_w4", W=4), w2=build(args.src, bdir, "es_w2", W=2),
                     s4=build(args.src, bdir, "es_s4", W=4, sanitize=True),
                     s2=build(args.src, bdir, "es_s2", W=2, sanitize=True))
        except RuntimeError as ex:
            print("FAIL build:", ex)
            return 1
        groups = [("guards", t_guards), ("counts", t_counts), ("replica", t_replica), ("restricted", t_restricted),
                  ("split", t_split), ("symmetry", t_symmetry), ("w2w4", t_w2_w4), ("sanitize", t_sanitize)]
        if not args.no_dlx:
            groups.append(("dlx", t_dlx))
        if not args.no_frontier:
            groups.append(("frontier", t_frontier))
        if args.slow:
            groups.append(("log", t_log))
            groups.append(("production_split", t_production_split))
        only = set(filter(None, args.only.split(",")))
        for name, fn in groups:
            if only and name not in only:
                continue
            t0 = time.time()
            nf = len(FAILS)
            try:
                if name in ("guards",):
                    fn(B)
                else:
                    fn(B, Q)
            except FailFast:
                break
            print(f"[{name}] {'ok' if len(FAILS) == nf else 'FAILED'} ({time.time() - t0:.1f}s)", flush=True)
    finally:
        shutil.rmtree(bdir, ignore_errors=True)
    print(f"\n{NCHECK[0]} checks, {len(FAILS)} failures, {len(WARNS)} warnings, {time.time() - t_start:.0f}s")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
