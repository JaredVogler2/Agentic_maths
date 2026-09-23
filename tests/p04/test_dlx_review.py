#!/usr/bin/env python3
"""Adversarial review tests for src/p04/dlx.c (see research/P04_DLX_REVIEW.md).

The H = 3 results for n = 101..112 rest only on the "fast mode"

    dlx --engine inc --sym --probe 99 --probe-len 2 --order 2 [--part k/K --split-depth 4]

so these tests attack exactly that code path.  Nothing here is imported from
tests/p04/test_dlx.py or from any solver; the model below is rebuilt from the
problem statement.

    python3 tests/p04/test_dlx_review.py              # kill suite (~2 min)
    python3 tests/p04/test_dlx_review.py --quick      # kill suite, smaller ranges (~30 s)
    python3 tests/p04/test_dlx_review.py --full       # + frontier samples n=101..112, H=3
                                                      #   n<=90 fast/plain, ledger provenance,
                                                      #   sanitizer build (~8 min)
    python3 tests/p04/test_dlx_review.py --mutants    # mutation testing (quick kill suite):
                                                      #   every mutant of dlx.c must be killed
    python3 tests/p04/test_dlx_review.py --mutants --kill-matrix   # every test on every mutant
    python3 tests/p04/test_dlx_review.py --only rows_formula,parts

Scratch files (compiled binaries, mutants) go to /tmp/p04_dlx_review
(override with P04_DLX_REVIEW_TMP).  Needs gcc and Python >= 3.10.

What is tested (kill suite)
  rows_formula      RESULT "rows" equals an independent count of the classes
                    with >= H hits (H = 2..5, n = 1..80).
  h2_counts         H = 2 cover counts of the fast mode (and variants: every
                    --order, --probe-len 1/2/3/inf, --probe 3, all engines)
                    equal data/p04/bruteforce_counts.json (n <= 28), the
                    independent enumeration below (n <= 24) and plain dlx.
  sym_every_point   for every admissible mirror pair (p, n+1-p): count is
                    exact, the enumerated covers are exactly the covers with
                    R*(p) (class through p contains q, or mod(p) < mod(q)),
                    each once, and covers + mirrors = all covers.
  replica_tree      an independent Python replica of the fast-mode search
                    (MRV, --order tie-breaks, --sym, --probe fixpoint with
                    --probe-len, --part) gives the same count, leaves, nodes,
                    nodes per level, probe_removed, probe_fail, split_nodes,
                    sym_point as the C inc engine (H = 2 and H = 3).
  engines_tree      dlx / bits / inc engines give the same tree in fast mode
                    (three separate implementations of probe and sym).
  parts             --part k/K partitions the covers (counts, leaves, certs)
                    and the tree (sum of part nodes = nodes + (K-1) * nodes
                    above the split level), for many K and split depths.
  trace_soundness   an instrumented copy of dlx.c prints every row deleted by
                    --probe and by --sym; no deleted row belongs to any cover
                    with R*(p) that extends the node's partial cover.
  relaxed_probe     the same check for H = 3 / H = 4 instances that do have
                    covers (instrumented copy in which equal moduli do not
                    conflict; the probe code itself is unchanged), plus exact
                    counts against an independent enumeration.
  h3_invariants     the instrumented copy checks, at every node of H = 3 runs,
                    that the incremental counters, the available-row bitset,
                    the uncovered-point set and the sym restriction agree with
                    a from-scratch recomputation from the path.
  endsearch_nodes   plain dlx / inc node counts (H = 3, n = 71..) equal the
                    independent endsearch counts minus 1.
Full mode adds
  replica_h3_large  replica == C on the whole fast-mode tree, H = 3, n = 65..84.
  frontier_samples  n = 101, 104, 107, 110, 112: the upper tree (levels < 4) and
                    ~44 random level-4 subtrees per n are identical in C and in
                    the replica (edges, probe deletions, probe failures).
  h3_fast_vs_plain  H = 3, n = 1..90: fast mode and plain dlx both UNSAT;
                    fast-mode node counts equal those in the ledger.
  ledger_provenance ledger lines n >= 101: source/binary hashes, flags, parts.
  sanitizer         -fsanitize=address,undefined build on many small cases.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(REPO, "src", "p04", "dlx.c")
BRUTE = os.path.join(REPO, "data", "p04", "bruteforce_counts.json")
LEDGER = os.path.join(REPO, "results", "P04", "ledger.jsonl")
ENDSEARCH = os.path.join(REPO, "results", "P04", "sweeps", "live", "endsearch_H3_count_71_160.txt")
CFLAGS = ["-O3", "-march=native"]          # the flags of tests/p04/test_dlx.py (checked below)
WARN = ["-Wall", "-Wextra", "-Werror"]
PROD = ["--engine", "inc", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"]
SCRATCH = os.environ.get("P04_DLX_REVIEW_TMP") or "/tmp/p04_dlx_review"

QUICK = False
FULL = False
STATE = {"src": SRC, "bin": None, "variants": {}}


# ----------------------------------------------------------------------------
# build / run
# ----------------------------------------------------------------------------
def _scratch(*parts):
    d = os.path.join(SCRATCH, *parts)
    os.makedirs(d, exist_ok=True)
    return d


def compile_c(src_text_or_path, out, extra=(), warn=True):
    if os.path.exists(src_text_or_path) and src_text_or_path.endswith(".c"):
        src = src_text_or_path
    else:
        src = out + ".c"
        with open(src, "w") as f:
            f.write(src_text_or_path)
    cmd = ["gcc", *CFLAGS, *(WARN if warn else []), *extra, "-o", out, src]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"compile failed: {' '.join(cmd)}\n{p.stderr[:3000]}")
    return out


def binary():
    if STATE["bin"] is None:
        d = tempfile.mkdtemp(prefix="bin_", dir=_scratch())
        STATE["bin"] = compile_c(STATE["src"], os.path.join(d, "dlx"))
    return STATE["bin"]


def run(n, h, *args, bin=None, check=True, env=None, timeout=600):
    """Run dlx; return (RESULT dict, CERT list, other stdout lines)."""
    cmd = [bin or binary(), "-n", str(n), "--min-hits", str(h), *map(str, args)]
    p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
    if check and p.returncode != 0:
        raise AssertionError(f"{cmd} exited {p.returncode}: {p.stderr[:2000]}")
    res, certs, other = None, [], []
    for line in p.stdout.splitlines():
        if line.startswith("RESULT "):
            res = json.loads(line[7:])
        elif line.startswith("CERT "):
            certs.append(json.loads(line[5:]))
        else:
            other.append(line)
    if check and res is None:
        raise AssertionError(f"{cmd}: no RESULT line; stderr={p.stderr[:2000]}")
    return res, certs, other


def depth_stats(other):
    out = {}
    for line in other:
        if line.startswith("DEPTH "):
            _, d, k = line.split()
            out[int(d)] = int(k)
    return out


# ----------------------------------------------------------------------------
# independent model (from the problem statement only)
# ----------------------------------------------------------------------------
def classes(n, h, minmod=2):
    """Congruence classes with >= h hits in [1,n], as (least element, modulus, points).

    Ordered by modulus, then least element (the documented row order of dlx.c,
    which only matters for --part and for comparing trees)."""
    out = []
    for m in range(minmod, n + 1):
        for a in range(1, m + 1):
            pts = list(range(a, n + 1, m))
            if len(pts) >= h:
                out.append((a, m, pts))
    return out


class Model:
    def __init__(self, n, h):
        self.n, self.h = n, h
        self.rows = classes(n, h)
        self.nr = len(self.rows)
        self.mod = [m for _, m, _ in self.rows]
        self.pmask = [sum(1 << x for x in pts) for _, _, pts in self.rows]
        self.col = [0] * (n + 2)
        for r, (_, _, pts) in enumerate(self.rows):
            for x in pts:
                self.col[x] |= 1 << r
        self.conf = []
        for r in range(self.nr):
            k = 0
            for s in range(self.nr):
                if self.mod[s] == self.mod[r] or (self.pmask[s] & self.pmask[r]):
                    k |= 1 << s
            self.conf.append(k)
        self.lt = {}
        self.gt = {}
        for m in range(0, n + 2):
            self.lt[m] = sum(1 << r for r in range(self.nr) if self.mod[r] < m)
            self.gt[m] = sum(1 << r for r in range(self.nr) if self.mod[r] > m)
        self.full = sum(1 << x for x in range(1, n + 1))
        self.key = {(a, m): r for r, (a, m, _) in enumerate(self.rows)}

    def row_of(self, a, m):
        a0 = ((a - 1) % m) + 1
        return self.key[(a0, m)]


def all_covers(M, distinct=True):
    """Every cover (frozenset of row indices), by smallest-uncovered-point recursion.

    distinct=False allows repeated moduli (the relaxed problem used by relaxed_probe)."""
    out = []
    through = [[r for r in range(M.nr) if M.pmask[r] >> x & 1] for x in range(M.n + 2)]

    def rec(covered, used, chosen):
        if covered == M.full:
            out.append(frozenset(chosen))
            return
        x = 1
        while covered >> x & 1:
            x += 1
        for r in through[x]:
            if (distinct and M.mod[r] in used) or (M.pmask[r] & covered):
                continue
            if distinct:
                used.add(M.mod[r])
            chosen.append(r)
            rec(covered | M.pmask[r], used, chosen)
            chosen.pop()
            used.discard(M.mod[r])

    rec(0, set(), [])
    return out


def cover_rows_from_cert(M, cert):
    return frozenset(M.row_of(a, m) for a, m in cert["classes"])


def mirror(M, cover):
    n = M.n
    out = []
    for r in cover:
        pts = M.rows[r][2]
        img = sorted(n + 1 - x for x in pts)
        out.append(M.key[(img[0], M.mod[r])])
    return frozenset(out)


def rstar(M, cover, p):
    """The --sym restriction for the pair (p, q = n+1-p)."""
    q = M.n + 1 - p
    rp = next(r for r in cover if M.pmask[r] >> p & 1)
    rq = next(r for r in cover if M.pmask[r] >> q & 1)
    return rp == rq or M.mod[rp] < M.mod[rq]


def col_order(n, order):
    if order == 0:
        return list(range(1, n + 1))
    if order == 3:
        return list(range(n, 0, -1))
    if order == 1:
        seq = []
        for d in range(n):
            for x in (1 + d, n - d):
                if 1 <= x <= n and x not in seq:
                    seq.append(x)
        return seq[:n]
    if order == 2:
        mid = (n + 1) // 2
        seq = []
        for d in range(n):
            for x in (mid - d, mid + 1 + d):
                if 1 <= x <= n:
                    seq.append(x)
        return seq
    raise ValueError(order)


def iterbits(v):
    while v:
        low = v & -v
        yield low.bit_length() - 1
        v ^= low


class Replica:
    """Independent re-implementation of the dlx.c fast-mode search tree.

    State at a node: A = available rows (bitmask), Up = uncovered points.
    Probe (at levels < probe): repeat passes over the uncovered points in list
    order; a point with 0 rows fails the node; a point x with at most probe_len
    rows (and whose row count changed since x was last examined in this call)
    deletes every available row outside x that conflicts with every available
    row through x.  MRV: first point (list order) with fewest available rows;
    children in increasing row index.  --sym as in DLX_README.md.
    """

    def __init__(self, n, h, sym=False, sym_point=0, probe=0, probe_len=None, order=0,
                 part=(0, 1), split_depth=4, model=None):
        self.M = model or Model(n, h)
        self.n, self.h = n, h
        self.sym, self.sym_p = sym, sym_point
        self.probe_d = probe
        self.probe_len = probe_len if probe_len is not None else 1 << 30
        self.order = col_order(n, order)
        self.part_k, self.part_K = part
        self.split_depth = split_depth
        self.count = self.leaves = self.nodes = 0
        self.probe_removed = self.probe_fail = 0
        self.split_counter = 0
        self.depth_nodes = {}
        self.max_depth = 0
        self.leaf_covers = []
        self.own = None                     # optional set of owned split indices
        self.sub = {}                       # idx -> (edges, probe_removed, probe_fail, leaves)

    def cnt(self, A, x):
        return (A & self.M.col[x]).bit_count()

    def probe(self, A, Up):
        M = self.M
        seen = {}
        while True:
            changed = False
            for x in self.order:
                if not Up >> x & 1:
                    continue
                c = self.cnt(A, x)
                if c == 0:
                    self.probe_fail += 1
                    return None
                if c > self.probe_len or seen.get(x) == c:
                    continue
                seen[x] = c
                X = A & ~M.col[x]
                for s in iterbits(A & M.col[x]):
                    X &= M.conf[s]
                    if not X:
                        break
                if not X:
                    continue
                self.probe_removed += X.bit_count()
                A &= ~X
                changed = True
            if not changed:
                return A

    def run(self):
        M, n = self.M, self.n
        if self.sym and n < 2 and self.sym_p == 0:
            self.sym = False
        if self.sym:
            if self.sym_p == 0:
                best = 1 << 30
                for x in self.order:
                    if M.col[x].bit_count() < best and 2 * x != n + 1:
                        best = M.col[x].bit_count()
                        self.sym_p = x
                if self.sym_p == 0:
                    self.sym_p = 1
            self.sym_q = n + 1 - self.sym_p
        A = (1 << M.nr) - 1
        self.path = []
        self.state = (0, -1, -1)            # (p_has_q, p_row, q_row)
        self.search(0, A, M.full)
        return self

    def search(self, level, A, Up):
        if self.own is not None and level == self.split_depth:
            idx = self.split_counter
            self.split_counter += 1
            if idx not in self.own:
                return
            before = (self.nodes, self.probe_removed, self.probe_fail, self.leaves)
            self.body(level, A, Up)
            self.sub[idx] = tuple(a - b for a, b in zip(
                (self.nodes, self.probe_removed, self.probe_fail, self.leaves), before))
            return
        if self.part_K > 1 and level == self.split_depth:
            idx = self.split_counter
            self.split_counter += 1
            if idx % self.part_K != self.part_k:
                return
        self.body(level, A, Up)

    def body(self, level, A, Up):
        M = self.M
        if Up == 0:
            if self.part_K > 1 and level < self.split_depth and self.part_k != 0:
                return
            self.count += (1 if self.state[0] else 2) if self.sym else 1
            self.leaves += 1
            self.leaf_covers.append(frozenset(self.path))
            return
        if level < self.probe_d:
            A = self.probe(A, Up)
            if A is None:
                return
        best, bx = 1 << 30, None
        for x in self.order:
            if Up >> x & 1:
                c = self.cnt(A, x)
                if c < best:
                    best, bx = c, x
                    if c == 0:
                        break
        if best == 0:
            return
        self.max_depth = max(self.max_depth, level)
        for r in iterbits(A & M.col[bx]):
            self.nodes += 1
            self.depth_nodes[level] = self.depth_nodes.get(level, 0) + 1
            A2 = A & ~M.conf[r]
            Up2 = Up & ~M.pmask[r]
            saved = self.state
            if self.sym:
                phq, pr, qr = saved
                hasp = M.pmask[r] >> self.sym_p & 1
                hasq = M.pmask[r] >> self.sym_q & 1
                if hasp:
                    pr, phq = r, hasq
                if hasq:
                    qr = r
                if hasp and not hasq and saved[2] < 0:
                    A2 &= ~(M.col[self.sym_q] & M.lt[M.mod[r]])
                elif hasq and not hasp and saved[1] < 0:
                    A2 &= ~(M.col[self.sym_p] & M.gt[M.mod[r]])
                self.state = (phq, pr, qr)
            self.path.append(r)
            self.search(level + 1, A2, Up2)
            self.path.pop()
            self.state = saved


def replica_args(sym=False, sym_point=0, probe=0, probe_len=None, order=0, part=(0, 1), split_depth=4,
                 engine="inc"):
    a = ["--engine", engine, "--order", order]
    if sym:
        a.append("--sym")
    if sym_point:
        a += ["--sym-point", sym_point]
    if probe:
        a += ["--probe", probe]
    if probe_len is not None:
        a += ["--probe-len", probe_len]
    if part[1] > 1:
        a += ["--part", f"{part[0]}/{part[1]}", "--split-depth", split_depth]
    return a


def compare_with_replica(n, h, model=None, **kw):
    rep = Replica(n, h, model=model, **kw).run()
    res, _, other = run(n, h, *replica_args(**kw), "--depth-stats")
    ds = {d: k for d, k in depth_stats(other).items() if k}
    got = (res["count"], res["leaves"], res["nodes"], res["probe_removed"], res["probe_fail"],
           res["split_nodes"], res["max_depth"], ds, res["sym_point"] if res["sym"] else 0)
    want = (rep.count, rep.leaves, rep.nodes, rep.probe_removed, rep.probe_fail,
            rep.split_counter, rep.max_depth, rep.depth_nodes, rep.sym_p if rep.sym else 0)
    assert got == want, (n, h, kw, "C:", got, "replica:", want)
    return rep, res


# ----------------------------------------------------------------------------
# reference data
# ----------------------------------------------------------------------------
def brute_counts():
    data = json.load(open(BRUTE))
    out = {}
    for key, tab in data["tables"].items():
        for r in tab:
            if r.get("finished") and r.get("count") is not None:
                prev = out.get((r["H"], r["n"]))
                assert prev is None or prev == r["count"], (key, r)
                out[(r["H"], r["n"])] = r["count"]
    return out


# H=2 counts n=29..32 from DLX_README.md (produced by dlx.c itself; used only
# for plain-vs-fast consistency, not as independent truth)
README_H2 = {29: 1770, 30: 2164, 31: 5554, 32: 9244}

_COVERS = {}


def covers_of(n, h):
    if (n, h) not in _COVERS:
        M = Model(n, h)
        _COVERS[(n, h)] = (M, all_covers(M))
    return _COVERS[(n, h)]


# ----------------------------------------------------------------------------
# kill suite
# ----------------------------------------------------------------------------
def test_rows_formula():
    """RESULT rows / max_modulus equal an independent count of admissible classes."""
    for h in (2, 3, 4, 5):
        for n in range(1, 81):
            # --part K-1/K with a huge K and split depth 0: only the build runs
            res, _, _ = run(n, h, "--part", "999999/1000000", "--split-depth", "0")
            want = len(classes(n, h))
            assert res["rows"] == want, (n, h, res["rows"], want)
            maxm = max([m for _, m, _ in classes(n, h)], default=None)
            if maxm is not None:
                assert res["max_modulus"] >= maxm, (n, h, res["max_modulus"], maxm)
    # the production fast mode on H=3 builds the same rows
    for n in (50, 77, 101, 112):
        res, _, _ = run(n, 3, *PROD, "--part", "999999/1000000", "--split-depth", "0")
        assert res["rows"] == len(classes(n, 3)), (n, res["rows"])


def test_h2_counts():
    """H=2 counts: fast mode and variants vs bruteforce json / enumeration / plain dlx."""
    bc = brute_counts()
    nmax = 26 if QUICK else 32
    variants = [PROD,
                ["--engine", "inc", "--sym", "--probe", "99", "--probe-len", "1", "--order", "2"],
                ["--engine", "inc", "--sym", "--probe", "99", "--probe-len", "3", "--order", "0"],
                ["--engine", "inc", "--sym", "--probe", "99", "--order", "1"],
                ["--engine", "inc", "--sym", "--probe", "3", "--probe-len", "2", "--order", "3"],
                ["--engine", "inc", "--probe", "99", "--probe-len", "2", "--order", "2"],
                ["--engine", "bits", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"],
                ["--engine", "dlx", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"]]
    for n in range(1, nmax + 1):
        plain, _, _ = run(n, 2, "--engine", "dlx")
        truth = plain["count"]
        if (2, n) in bc:
            assert truth == bc[(2, n)], (n, truth, bc[(2, n)])
        if n in README_H2:
            assert truth == README_H2[n], (n, truth)
        if n <= (20 if QUICK else 24):
            assert truth == len(covers_of(n, 2)[1]), (n, truth)
        for v in variants:
            res, _, _ = run(n, 2, *v)
            assert res["count_complete"] and res["count"] == truth, (n, v, res["count"], truth)
            assert res["status"] == ("SAT" if truth else "UNSAT"), (n, v, res["status"])


def test_sym_every_point():
    """Every mirror pair: exact count, exactly the R*(p) covers, each once."""
    ns = [11, 17, 18, 19, 20] if QUICK else [11, 17, 18, 19, 20, 21, 22, 23]
    for n in ns:
        M, covs = covers_of(n, 2)
        allc = set(covs)
        assert len(allc) == len(covs)
        for p in range(1, n + 1):
            if 2 * p == n + 1:
                continue
            want = {c for c in allc if rstar(M, c, p)}
            n_type1 = sum(1 for c in want if next(r for r in c if M.pmask[r] >> p & 1)
                          == next(r for r in c if M.pmask[r] >> (n + 1 - p) & 1))
            for eng in ("inc", "dlx", "bits"):
                res, certs, _ = run(n, 2, "--engine", eng, "--sym", "--sym-point", p, "--probe", "99",
                                    "--probe-len", "2", "--order", "2", "--all-certs")
                got = [cover_rows_from_cert(M, c) for c in certs]
                assert len(got) == len(set(got)) == res["leaves"], (n, p, eng)
                assert set(got) == want, (n, p, eng, len(got), len(want))
                assert res["count"] == len(allc), (n, p, eng, res["count"], len(allc))
                assert res["count"] == 2 * len(want) - n_type1, (n, p, eng)
                closure = set(got) | {mirror(M, c) for c in got}
                assert closure == allc, (n, p, eng)


def test_replica_tree():
    """C inc engine == independent Python replica: identical trees and counters."""
    h2 = range(1, 21) if QUICK else range(1, 25)
    h3 = list(range(1, 41, 3)) + [45, 50] if QUICK else list(range(1, 56)) + [60, 64]
    configs = [dict(sym=True, probe=99, probe_len=2, order=2),         # production
               dict(sym=True, probe=99, probe_len=1, order=0),
               dict(sym=True, probe=99, order=1),
               dict(probe=99, probe_len=3, order=3),
               dict(sym=True, probe=3, probe_len=2, order=2),
               dict(sym=True, order=2),
               dict(order=0)]
    for h, ns in ((2, h2), (3, h3)):
        for n in ns:
            M = Model(n, h)
            for kw in (configs if (h == 2 or n % 5 == 0) else configs[:1]):
                compare_with_replica(n, h, model=M, **kw)
    # sym-point variants and parts, production options
    for n in ((18, 22) if QUICK else (18, 22, 24)):
        M = Model(n, 2)
        for p in (1, 2, n // 3, n):
            if 2 * p != n + 1:
                compare_with_replica(n, 2, model=M, sym=True, sym_point=p, probe=99, probe_len=2, order=2)
        for K, D in ((2, 1), (3, 2), (5, 4), (4, 6)):
            for k in range(K):
                compare_with_replica(n, 2, model=M, sym=True, probe=99, probe_len=2, order=2,
                                     part=(k, K), split_depth=D)
    for n in (45, 60):
        M = Model(n, 3)
        for K, D in ((3, 2), (3, 4)):
            for k in range(K):
                compare_with_replica(n, 3, model=M, sym=True, probe=99, probe_len=2, order=2,
                                     part=(k, K), split_depth=D)


def test_engines_tree():
    """dlx / bits / inc: same tree in fast mode (three separate probe+sym implementations)."""
    cases = [(2, n) for n in (17, 20, 23, 26)] + [(3, n) for n in ((45, 60, 66) if QUICK else (45, 60, 66, 72, 78))]
    for h, n in cases:
        for extra in (PROD[2:], ["--sym", "--probe", "99", "--order", "0"],
                      ["--probe", "99", "--probe-len", "2", "--order", "2"], ["--sym", "--order", "2"]):
            vals = {}
            for e in ("dlx", "bits", "inc"):
                res, _, other = run(n, h, "--engine", e, *extra, "--depth-stats")
                vals[e] = (res["count"], res["nodes"], res["leaves"], res["max_depth"], res["sym_point"],
                           tuple(sorted(depth_stats(other).items())))
            assert len(set(vals.values())) == 1, (h, n, extra, vals)


def _upper_nodes(n, h, args, D):
    """Edges above split level D (nodes at levels 1..D), and the number of level-D nodes."""
    res, _, _ = run(n, h, *args, "--part", "999999999/1000000000", "--split-depth", D)
    return res["nodes"], res["split_nodes"]


def test_parts():
    """--part k/K partitions covers and tree, with probe and sym, many K and D."""
    ns2 = (20, 22, 24, 26) if QUICK else range(20, 31)
    KD = [(2, 0), (2, 1), (3, 2), (4, 3), (5, 4), (7, 4), (3, 6), (2, 8)]
    for n in ns2:
        full, fcerts, _ = run(n, 2, *PROD, "--all-certs")
        fset = [tuple(sorted(map(tuple, c["classes"]))) for c in fcerts]
        for K, D in KD:
            tot = leaves = nodes = 0
            certs = []
            splits = set()
            for k in range(K):
                res, cs, _ = run(n, 2, *PROD, "--part", f"{k}/{K}", "--split-depth", D, "--all-certs")
                assert res["count_complete"]
                tot += res["count"]
                leaves += res["leaves"]
                nodes += res["nodes"]
                splits.add(res["split_nodes"])
                certs += [tuple(sorted(map(tuple, c["classes"]))) for c in cs]
            assert tot == full["count"] and leaves == full["leaves"], (n, K, D, tot, full["count"])
            assert sorted(certs) == sorted(fset), (n, K, D)
            assert len(splits) == 1, (n, K, D, splits)
            up, sn = _upper_nodes(n, 2, PROD, D)
            assert splits == {sn}, (n, K, D, splits, sn)
            assert nodes == full["nodes"] + (K - 1) * up, (n, K, D, nodes, full["nodes"], up)
    # H = 3 (count 0): the tree identity is the only check that parts cover everything
    for n in ((60, 70) if QUICK else (60, 70, 80)):
        full, _, _ = run(n, 3, *PROD)
        for K, D in ((2, 4), (3, 4), (3, 2), (5, 5)):
            nodes = 0
            splits = set()
            for k in range(K):
                res, _, _ = run(n, 3, *PROD, "--part", f"{k}/{K}", "--split-depth", D)
                assert res["status"] == "UNSAT" and res["count_complete"]
                nodes += res["nodes"]
                splits.add(res["split_nodes"])
            up, sn = _upper_nodes(n, 3, PROD, D)
            assert splits == {sn} and nodes == full["nodes"] + (K - 1) * up, (n, K, D, nodes, full["nodes"], up)


# ---- instrumented copy of dlx.c ---------------------------------------------
INSTR_HELPERS = r'''
/* ===== review instrumentation (tests/p04/test_dlx_review.py) ===== */
static int rv_depth = 0;
static void rv_die(const char *what, int a, int b) {
    printf("INVFAIL %s %d %d\n", what, a, b); fflush(stdout); exit(3);
}
#ifdef RV_TRACE_ON
static void rv_trace(char kind, const uint64_t *X, int plen, int x) {
    int any = 0;
    for (int w = 0; w < W; w++) any |= (X[w] != 0);
    if (!any) return;                   /* nothing deleted (possible for --sym) */
    printf("DEL %c %d |", kind, x);
    for (int i = 0; i < plen; i++) printf(" %d", path[i]);
    printf(" |");
    for (int w = 0; w < W; w++) { uint64_t b = X[w]; while (b) { int r = (w << 6) + __builtin_ctzll(b); b &= b - 1; printf(" %d", r); } }
    printf("\n");
}
#define RV_TRACE(k, X, plen, x) rv_trace(k, X, plen, x)
#else
#define RV_TRACE(k, X, plen, x) ((void)0)
#endif
static int rv_has(int r, int x) { return x >= row_a[r] && (x - row_a[r]) % row_m[r] == 0; }
static void rv_build_check(void) {
#ifdef RV_CHECK_ON
    for (int r = 0; r < nrows; r++) {
        for (int x = 1; x <= n; x++) {
            if (bit_get(BCOL + (size_t)x * W, r) != rv_has(r, x)) rv_die("BCOL", r, x);
            if (bit_get(BP + (size_t)r * WP, x) != rv_has(r, x)) rv_die("BP", r, x);
        }
        for (int s = 0; s < nrows; s++) {
            int c = row_m[r] == row_m[s];
            for (int x = row_a[s]; x <= n && !c; x += row_m[s]) c = rv_has(r, x);
            if (bit_get(BK + (size_t)r * W, s) != c) rv_die("BK", r, s);
        }
        for (int m = 0; m <= n + 1; m++) {
            if (bit_get(BLT + (size_t)m * W, r) != (row_m[r] < m)) rv_die("BLT", r, m);
            if (bit_get(BGT + (size_t)m * W, r) != (row_m[r] > m)) rv_die("BGT", r, m);
        }
    }
#endif
}
static void rv_check(const uint64_t *A, const int *cnt, const uint64_t *Up, int depth) {
    static unsigned char *cov = NULL, *used = NULL;
    if (!cov) { cov = xcalloc((size_t)n + 2, 1); used = xcalloc((size_t)n + 2, 1); }
    memset(cov, 0, (size_t)n + 2); memset(used, 0, (size_t)n + 2);
    int prow = -1, qrow = -1;
    for (int i = 0; i < depth; i++) {
        int r = path[i];
        if (used[row_m[r]]) rv_die("modulus repeated on path", r, i);
        used[row_m[r]] = 1;
        for (int x = row_a[r]; x <= n; x += row_m[r]) { if (cov[x]) rv_die("overlap on path", r, x); cov[x] = 1; }
        if (opt_sym && rv_has(r, sym_p)) prow = r;
        if (opt_sym && rv_has(r, sym_q)) qrow = r;
    }
    for (int x = 1; x <= n; x++) if (bit_get(Up, x) != !cov[x]) rv_die("Up", x, depth);
    for (int x = 1; x <= n; x++) if (!cov[x]) {
        int c = 0;
        for (int r = 0; r < nrows; r++) if (bit_get(A, r) && rv_has(r, x)) c++;
        if (c != cnt[x]) rv_die("cnt", x, c);
    }
    for (int r = 0; r < nrows; r++) if (bit_get(A, r)) {
        if (used[row_m[r]]) rv_die("available row with used modulus", r, depth);
        for (int x = row_a[r]; x <= n; x += row_m[r]) if (cov[x]) rv_die("available row meets covered point", r, x);
        if (opt_sym && prow >= 0 && qrow < 0 && rv_has(r, sym_q) && row_m[r] <= row_m[prow]) rv_die("sym p<q", r, prow);
        if (opt_sym && qrow >= 0 && prow < 0 && rv_has(r, sym_p) && row_m[r] >= row_m[qrow]) rv_die("sym q>p", r, qrow);
    }
    if (opt_sym) {
        if (prow != bs_p_row || qrow != bs_q_row) rv_die("sym rows", prow, bs_p_row);
        if (prow >= 0 && bs_p_has_q != rv_has(prow, sym_q)) rv_die("p_has_q", prow, bs_p_has_q);
    }
}
#ifdef RV_CHECK_ON
#define RV_CHECK(A, cnt, Up, depth) rv_check(A, cnt, Up, depth)
#else
#define RV_CHECK(A, cnt, Up, depth) ((void)0)
#endif
'''

INSTR_PATCHES = [
    # helpers before inc_probe
    ("static int inc_probe(uint64_t *A, int *cnt, const uint64_t *Up) {",
     INSTR_HELPERS + "\nstatic int inc_probe(uint64_t *A, int *cnt, const uint64_t *Up) {"),
    # every probe deletion
    ("            inc_remove(A, cnt, X);\n            changed = 1;",
     "            RV_TRACE('P', X, rv_depth, x);\n            inc_remove(A, cnt, X);\n            changed = 1;"),
    # every node: invariants, and the depth for the trace
    ("    if (level < opt_probe && !inc_probe(A, cnt, Up)) return;",
     "    rv_depth = depth; RV_CHECK(A, cnt, Up, depth);\n    if (level < opt_probe && !inc_probe(A, cnt, Up)) return;"),
    # sym deletions (inc engine)
    ("                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cq[v] & lt[v];\n                    inc_remove(A2, cnt2, Dl);",
     "                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cq[v] & lt[v];\n"
     "                    RV_TRACE('S', Dl, depth + 1, sym_q);\n                    inc_remove(A2, cnt2, Dl);"),
    ("                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cp[v] & gt[v];\n                    inc_remove(A2, cnt2, Dl);",
     "                    for (int v = 0; v < W; v++) Dl[v] = A2[v] & cp[v] & gt[v];\n"
     "                    RV_TRACE('S', Dl, depth + 1, sym_p);\n                    inc_remove(A2, cnt2, Dl);"),
    # table check after the inc build
    ("    probe_seen = xcalloc((size_t)n + 2, sizeof(int));\n}",
     "    probe_seen = xcalloc((size_t)n + 2, sizeof(int));\n}\nstatic void rv_build_check(void);"),
    ("    if (opt_engine == 2) inc_build();",
     "    if (opt_engine == 2) { inc_build(); rv_build_check(); }"),
]


class Skip(Exception):
    pass


def instrumented(kind):
    """Build (once per source) the instrumented copy: kind in {'trace', 'check'}."""
    key = (STATE["src"], kind)
    if key in STATE["variants"]:
        return STATE["variants"][key]
    text = open(STATE["src"]).read()
    for old, new in INSTR_PATCHES:
        if text.count(old) != 1:
            raise Skip(f"instrumentation target not found once: {old[:60]!r}")
        text = text.replace(old, new)
    # rv_build_check needs its definition before use: it is defined with the helpers,
    # which come after inc_build; the forward declaration above handles the order.
    if kind == "relax":
        old = "int conf = (row_m[s2] == row_m[r]);"
        if text.count(old) != 1:
            raise Skip("relaxation target not found once")
        text = text.replace(old, "int conf = 0; (void)0;")
    d = tempfile.mkdtemp(prefix=f"instr_{kind}_", dir=_scratch())
    flags = {"trace": ["-DRV_CHECK_ON", "-DRV_TRACE_ON"], "check": ["-DRV_CHECK_ON"],
             "relax": ["-DRV_TRACE_ON"]}[kind]
    out = compile_c(text, os.path.join(d, "dlx_" + kind), extra=flags, warn=False)
    STATE["variants"][key] = out
    return out


def _check_trace(n, p, args, M, covs):
    res, _, other = run(n, 2, *args, bin=instrumented("trace"))
    inv = [l for l in other if l.startswith("INVFAIL")]
    assert not inv, (n, args, inv[:3])
    if res["sym"]:
        assert p is None or p == res["sym_point"], (n, p, res["sym_point"])
        p = res["sym_point"]                   # the default mirror point when none is given
    ev = 0
    for line in other:
        if not line.startswith("DEL "):
            continue
        head, part, dele = line.split("|")
        partial = frozenset(int(t) for t in part.split())
        deleted = {int(t) for t in dele.split()}
        assert deleted, line
        for c in covs:
            if partial <= c and (p is None or rstar(M, c, p)):
                bad = deleted & c
                assert not bad, (n, args, "deleted rows", sorted(bad), "belong to cover", sorted(c),
                                 "extending", sorted(partial), line[:200])
        ev += 1
    return res, ev


def test_trace_soundness():
    """No row deleted by --probe / --sym is in any R*-cover extending the node's partial cover."""
    ns = (11, 17, 19, 20, 22, 23) if QUICK else (11, 17, 18, 19, 20, 21, 22, 23, 24, 25)
    total = 0
    for n in ns:
        M, covs = covers_of(n, 2)
        for pl in ("1", "2", "3", "1000"):
            _, e = _check_trace(n, None, ["--engine", "inc", "--probe", "99", "--probe-len", pl, "--order", "2"], M, covs)
            total += e
        for p in range(1, n + 1):
            if 2 * p == n + 1:
                continue
            res, e = _check_trace(n, p, ["--engine", "inc", "--sym", "--sym-point", p, "--probe", "99",
                                         "--probe-len", "2", "--order", "2"], M, covs)
            assert res["count"] == len(covs), (n, p, res["count"], len(covs))
            total += e
        res, e = _check_trace(n, None, PROD, M, covs)     # default sym point
        total += e
    assert total > 1000, total                             # the check is not vacuous


def test_h3_invariants():
    """Instrumented copy: all node invariants hold in H=3 fast-mode runs (and H=2)."""
    b = instrumented("check")
    ns = list(range(1, 51)) + [55, 60] if QUICK else list(range(1, 71)) + [75, 80]
    for n in ns:
        res, _, other = run(n, 3, *PROD, bin=b)
        assert res["status"] == "UNSAT" and not [l for l in other if l.startswith("INVFAIL")], (n, other[:3])
    for n in range(2, 25):
        for extra in (PROD, ["--engine", "inc", "--sym", "--sym-point", "1", "--order", "0"]):
            res, _, other = run(n, 2, *extra, bin=b)
            assert not [l for l in other if l.startswith("INVFAIL")], (n, other[:3])
    for K in (2, 3):
        for k in range(K):
            res, _, other = run(70, 3, *PROD, "--part", f"{k}/{K}", "--split-depth", 3, bin=b)
            assert res["status"] == "UNSAT" and not [l for l in other if l.startswith("INVFAIL")]


def test_relaxed_probe():
    """--probe on H=3/H=4 instances that HAVE covers: the relaxed problem with repeated
    moduli allowed (instrumented copy: equal moduli do not conflict).  The probe code of
    the inc engine is unchanged; counts must equal an independent enumeration and no
    deleted row may lie in a cover extending the node's partial cover.  (For the real
    H=3 problem every such check is vacuous: there are no covers.)"""
    cases = [(3, n) for n in ((12, 18, 24, 30, 36) if QUICK else range(3, 41))] + \
            [(4, n) for n in ((16, 24, 32, 40) if QUICK else range(4, 49))] + \
            [(2, n) for n in ((10, 14, 16) if QUICK else range(2, 19))]
    b = instrumented("relax")
    total_ev = total_cov = 0
    for h, n in cases:
        M = Model(n, h)
        covs = all_covers(M, distinct=False)
        total_cov += len(covs)
        for args in (["--engine", "inc", "--probe", "99", "--probe-len", "2", "--order", "2"],
                     ["--engine", "inc", "--probe", "99", "--probe-len", "1", "--order", "0"],
                     ["--engine", "inc", "--probe", "99", "--order", "2"],
                     ["--engine", "inc", "--order", "2"]):
            res, _, other = run(n, h, *args, bin=b)
            assert res["count"] == len(covs), (h, n, args, res["count"], len(covs))
            for line in other:
                if not line.startswith("DEL "):
                    continue
                _, part, dele = line.split("|")
                partial = frozenset(int(t) for t in part.split())
                deleted = {int(t) for t in dele.split()}
                for c in covs:
                    if partial <= c:
                        assert not (deleted & c), (h, n, args, sorted(partial), sorted(deleted & c))
                total_ev += 1
    assert total_cov > (500 if QUICK else 5000) and total_ev > (500 if QUICK else 5000), (total_cov, total_ev)


def test_replica_h3_large():
    """Full mode: replica == C inc fast mode on whole H=3 trees, n = 65..84 (WP = 2 words)."""
    if not FULL:
        print("  (full mode only)")
        return
    for n in range(65, 85):
        compare_with_replica(n, 3, sym=True, probe=99, probe_len=2, order=2)


def test_frontier_samples():
    """Full mode: at the frontier sizes, the upper tree (levels < 4) and randomly chosen
    level-4 subtrees of the fast mode are identical in C and in the replica."""
    if not FULL:
        print("  (full mode only)")
        return
    import random
    rng = random.Random(20260923)
    for n in (101, 104, 107, 110, 112):
        M = Model(n, 3)
        D = 4
        upper = Replica(n, 3, model=M, sym=True, probe=99, probe_len=2, order=2,
                        part=(999999999, 1000000000), split_depth=D).run()
        res, _, _ = run(n, 3, *PROD, "--part", "999999999/1000000000", "--split-depth", D)
        got = (res["nodes"], res["split_nodes"], res["probe_removed"], res["probe_fail"], res["sym_point"])
        want = (upper.nodes, upper.split_counter, upper.probe_removed, upper.probe_fail, upper.sym_p)
        assert got == want, (n, "upper tree", got, want)
        S = res["split_nodes"]
        cand = sorted(set([0, 1, S // 2, S - 1] + rng.sample(range(S), 40)))
        cdata = {}
        for k in cand:
            r2, _, _ = run(n, 3, *PROD, "--part", f"{k}/{S}", "--split-depth", D)
            assert r2["status"] == "UNSAT" and r2["count_complete"]
            sub = (r2["nodes"] - res["nodes"], r2["probe_removed"] - res["probe_removed"],
                   r2["probe_fail"] - res["probe_fail"], r2["leaves"])
            if sub[0] <= 150000:
                cdata[k] = sub
        rep = Replica(n, 3, model=M, sym=True, probe=99, probe_len=2, order=2, split_depth=D)
        rep.own = set(cdata)
        rep.run()
        assert rep.split_counter == S, (n, rep.split_counter, S)
        for k, sub in cdata.items():
            assert rep.sub.get(k, (0, 0, 0, 0)) == sub, (n, k, rep.sub.get(k), sub)
        print(f"    n={n}: upper tree {res['nodes']} edges, {len(cdata)} subtrees "
              f"({sum(v[0] for v in cdata.values())} edges) identical")


def _endsearch_nodes():
    out = {}
    if not os.path.exists(ENDSEARCH):
        return out
    for line in open(ENDSEARCH):
        m = re.match(r"n=(\d+) H=3 status=(\w+) count=(\d+) nodes=(\d+) .*sym=0", line)
        if m:
            out[int(m.group(1))] = int(m.group(4))
    return out


def test_endsearch_nodes():
    """Plain dlx and plain inc node counts == endsearch (independent program) - 1."""
    es = _endsearch_nodes()
    if not es:
        print("  (skipped: endsearch file absent)")
        return
    ns = range(71, 77) if QUICK else range(71, 81)
    for n in ns:
        if n not in es:
            continue
        for e in ("dlx", "inc"):
            res, _, _ = run(n, 3, "--engine", e, "--order", "0")
            assert res["status"] == "UNSAT" and res["nodes"] == es[n] - 1, (n, e, res["nodes"], es[n])


# ----------------------------------------------------------------------------
# full mode
# ----------------------------------------------------------------------------
def _ledger_lines():
    out = []
    for line in open(LEDGER):
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def test_h3_fast_vs_plain():
    """H=3 n=1..90: fast mode and plain dlx UNSAT; fast nodes equal the ledger's."""
    if not FULL:
        print("  (full mode only)")
        return
    led = {}
    for d in _ledger_lines():
        p = d.get("params") or {}
        if d.get("min_hits") == 3 and d.get("solver") == "dlx.c/inc" and d.get("status") == "UNSAT" \
                and (p.get("result") or {}).get("part") == "0/1" and d.get("threads") == 1:
            led[d["n"]] = p["result"]["nodes"]
    for n in range(1, 91):
        f, fc, _ = run(n, 3, *PROD)
        assert f["status"] == "UNSAT" and f["count_complete"] and not fc, (n, f)
        if n in led:
            assert f["nodes"] == led[n], (n, f["nodes"], led[n])
        pl, pc, _ = run(n, 3, "--engine", "dlx")
        assert pl["status"] == "UNSAT" and pl["count_complete"] and not pc, (n, pl)
        assert pl["nodes"] >= f["nodes"], (n, pl["nodes"], f["nodes"])


def test_ledger_provenance():
    """Ledger lines n >= 101: hashes, flags, options, parts; upper tree reproduced."""
    if not FULL:
        print("  (full mode only)")
        return
    import importlib.util
    spec = importlib.util.spec_from_file_location("test_dlx", os.path.join(HERE, "test_dlx.py"))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    assert td.CFLAGS == CFLAGS, (td.CFLAGS, CFLAGS)
    src_sha = hashlib.sha256(open(SRC, "rb").read()).hexdigest()
    d = tempfile.mkdtemp(prefix="prov_", dir=_scratch())
    fresh = os.path.join(d, "dlx")
    subprocess.run(["gcc", *CFLAGS, "-Wall", "-Wextra", "-Werror", "-o", fresh, SRC], check=True)
    bin_sha = hashlib.sha256(open(fresh, "rb").read()).hexdigest()
    seen = set()
    for e in _ledger_lines():
        if e.get("min_hits") != 3 or not str(e.get("solver", "")).startswith("dlx.c") or e["n"] < 101:
            continue
        if e["status"] != "UNSAT":
            continue
        n = e["n"]
        p = e["params"]
        r = p["result"]
        assert e["solver"] == "dlx.c/inc", e["solver"]
        assert p["dlx_c_sha256"] == src_sha, (n, p["dlx_c_sha256"])
        assert p["binary_sha256"] == bin_sha, (n, p["binary_sha256"], bin_sha)
        assert p["cflags"] == CFLAGS, (n, p["cflags"])
        argv = p["argv"]
        assert argv[:len(PROD)] == PROD and all(a in ("--time-limit",) or re.match(r"^[\d.]+$", a)
                                                  for a in argv[len(PROD):]), (n, argv)
        assert r["engine"] == "inc" and r["sym"] and r["probe"] == 99 and r["probe_len"] == 2 and r["order"] == 2
        assert r["min_modulus"] == 2 and r["max_modulus"] == (n - 1) // 2 and r["excluded"] == [], (n, r)
        assert r["rows"] == len(classes(n, 3)), (n, r["rows"])
        assert r["count"] == 0 and r["count_complete"] and r["status"] == "UNSAT"
        parts = r["parts"]
        K = r["jobs"]
        assert K == e["threads"] == len(parts), (n, K, len(parts))
        assert sorted(q["part"] for q in parts) == [f"{k}/{K}" for k in range(K)], (n, parts)
        assert all(q["status"] == "UNSAT" and q["count_complete"] and q["count"] == 0 for q in parts), n
        assert sum(q["nodes"] for q in parts) == r["nodes"], n
        D = r["split_depth"]
        up, sn = _upper_nodes(n, 3, PROD, D)
        assert all(q["split_nodes"] == sn for q in parts), (n, sn, parts)
        assert all(q["nodes"] >= up for q in parts), (n, up)
        # default mirror point of a fresh binary
        res, _, _ = run(n, 3, *PROD, "--part", "999999/1000000", "--split-depth", "0")
        assert res["sym_point"] == r["sym_point"], (n, res["sym_point"], r["sym_point"])
        seen.add(n)
    assert set(range(101, 113)) <= seen, sorted(seen)


def test_sanitizer():
    """-fsanitize=address,undefined build: many small runs, results equal the -O3 build."""
    if not FULL:
        print("  (full mode only)")
        return
    d = tempfile.mkdtemp(prefix="asan_", dir=_scratch())
    out = os.path.join(d, "dlx_asan")
    subprocess.run(["gcc", "-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                    "-fno-sanitize-recover=all", "-Wall", "-Wextra", "-o", out, STATE["src"]], check=True)
    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0:abort_on_error=0", UBSAN_OPTIONS="halt_on_error=1:print_stacktrace=1")
    cases = []
    engines = [PROD, ["--engine", "dlx"], ["--engine", "dlx", "--sym", "--probe", "99", "--probe-len", "2", "--order", "2"],
               ["--engine", "bits", "--sym", "--probe", "99", "--order", "1"], ["--engine", "inc"],
               ["--engine", "dlx", "--mod-branch"], ["--engine", "inc", "--sym", "--sym-point", "1", "--probe", "3"]]
    for n in range(1, 27):
        for v in engines:
            if "--sym-point" in v and n == 1:
                continue                     # (1, n) is not a mirror pair for n = 1
            cases.append((n, 2, v + ["--all-certs"]))
    for n in list(range(1, 61)) + [70, 80]:
        for v in engines[:4]:
            cases.append((n, 3, v))
    for n in (20, 24, 26):
        for k in range(3):
            cases.append((n, 2, PROD + ["--part", f"{k}/3", "--split-depth", "3", "--all-certs"]))
    for n in (60, 75):
        for k in range(3):
            cases.append((n, 3, PROD + ["--part", f"{k}/3", "--split-depth", "4"]))
    cases.append((115, 3, PROD + ["--time-limit", "0.5"]))
    cases.append((101, 3, PROD + ["--part", "999999/1000000", "--split-depth", "4"]))
    for n, h, v in cases:
        cmd = [out, "-n", str(n), "--min-hits", str(h), *map(str, v)]
        p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=600)
        assert p.returncode == 0 and "runtime error" not in p.stderr and "Sanitizer" not in p.stderr, \
            (cmd, p.returncode, p.stderr[:3000])
        if "--time-limit" in v:
            continue
        a = json.loads([l for l in p.stdout.splitlines() if l.startswith("RESULT ")][0][7:])
        b, _, _ = run(n, h, *v)
        for key in ("status", "count", "nodes", "leaves", "probe_removed", "split_nodes"):
            assert a[key] == b[key], (cmd, key, a[key], b[key])
    # every bad option exits 2 cleanly
    for bad in (["-n", "0"], ["-n", "10", "--min-hits", "1"], ["-n", "10", "--part", "3/3"],
                ["-n", "11", "--sym", "--sym-point", "6"], ["-n", "10", "--sym", "--sym-point", "11"]):
        p = subprocess.run([out, *bad], capture_output=True, text=True, env=env)
        assert p.returncode == 2, (bad, p.returncode, p.stderr[:500])


KILL_SUITE = ["rows_formula", "h2_counts", "sym_every_point", "replica_tree", "engines_tree", "parts",
              "trace_soundness", "relaxed_probe", "h3_invariants", "endsearch_nodes"]
FULL_SUITE = ["replica_h3_large", "frontier_samples", "h3_fast_vs_plain", "ledger_provenance", "sanitizer"]


# ----------------------------------------------------------------------------
# mutation testing
# ----------------------------------------------------------------------------
# (name, description, [(old, new, occurrence index or None for "all", expected count), ...])
_INC_SPLIT = ("    if (part_K > 1 && level == split_depth) {\n        uint64_t idx = split_counter++;\n"
              "        if ((int)(idx % (uint64_t)part_K) != part_k) return;\n    }\n"
              "    uint64_t *A = AS + (size_t)level * W, *Up = US + (size_t)level * WP;\n    int *cnt")
_INC_HEAD = "    uint64_t *A = AS + (size_t)level * W, *Up = US + (size_t)level * WP;\n    int *cnt"
_INC_PROBE_LINE = "    if (level < opt_probe && !inc_probe(A, cnt, Up)) return;"
MUTANTS = [
    ("probe_union", "inc probe: union instead of intersection of the conflict sets",
     [("else { for (int v = 0; v < W; v++) { X[v] &= kk[v]; nz |= (X[v] != 0); } }",
       "else { for (int v = 0; v < W; v++) { X[v] |= kk[v] & A[v] & ~col[v]; nz |= (X[v] != 0); } }", 1, 2)]),
    ("probe_keep_col", "inc probe: does not exclude the rows through x",
     [("X[v] = A[v] & kk[v] & ~col[v];", "X[v] = A[v] & kk[v];", 1, 2)]),
    ("probe_one_extra", "inc probe: deletes one row too many (the last option of x when x has >= 2)",
     [("            if (!nz) continue;\n            for (int v = 0; v < W; v++) probe_removed",
       "            if (!nz) continue;\n            if (c >= 2) { for (int v = W - 1; v >= 0; v--) { uint64_t o = col[v] & A[v];"
       " if (o) { X[v] |= 1ull << (63 - __builtin_clzll(o)); break; } } }\n"
       "            for (int v = 0; v < W; v++) probe_removed", 0, 1)]),
    ("probe_seen_not_reset", "inc probe: probe_seen not reset per call (stale skips)",
     [("    for (int x = 0; x <= n; x++) probe_seen[x] = -1;\n", "", 0, 1)]),
    ("probe_counters_stale", "inc probe: deletes rows without updating the counters",
     [("            inc_remove(A, cnt, X);\n            changed = 1;",
       "            for (int v = 0; v < W; v++) A[v] &= ~X[v];\n            changed = 1;", 0, 1)]),
    ("probe_fail_ignored", "inc probe: a point with 0 rows does not stop the probe",
     [("            if (c == 0) { probe_fail++; return 0; }\n            if (c > opt_probe_len || probe_seen[x] == c) continue;",
       "            if (c == 0) { probe_fail++; continue; }\n            if (c > opt_probe_len || probe_seen[x] == c) continue;", 0, 1)]),
    ("probe_one_pass", "inc probe: a single pass, no fixpoint iteration",
     [("            inc_remove(A, cnt, X);\n            changed = 1;\n        }\n        if (!changed) return 1;",
       "            inc_remove(A, cnt, X);\n            changed = 1;\n        }\n        (void)changed; return 1;", 0, 1)]),
    ("sym_pair_off_by_one", "sym pair (p, n-p) instead of (p, n+1-p)",
     [("sym_q = n + 1 - sym_p;", "sym_q = n - sym_p; if (sym_q < 1) sym_q = 1;", 0, 1)]),
    ("sym_wrong_side", "inc sym: after p, hides rows through q with modulus > m (not < m)",
     [("*lt = BLT + (size_t)row_m[r] * W;", "*lt = BGT + (size_t)row_m[r] * W;", 1, 2)]),
    ("sym_restore_q", "inc: q row not restored on backtrack",
     [("bs_p_has_q = save_phq; bs_p_row = save_pr; bs_q_row = save_qr;",
       "bs_p_has_q = save_phq; bs_p_row = save_pr;", 1, 2)]),
    ("sym_restore_p", "inc: p row not restored on backtrack",
     [("bs_p_has_q = save_phq; bs_p_row = save_pr; bs_q_row = save_qr;",
       "bs_p_has_q = save_phq; bs_q_row = save_qr;", 1, 2)]),
    ("sym_weight", "inc: weights 1/2 swapped",
     [("uint64_t wgt = opt_sym ? (bs_p_has_q ? 1 : 2) : 1;", "uint64_t wgt = opt_sym ? (bs_p_has_q ? 2 : 1) : 1;", 1, 2)]),
    ("sym_p_has_q_lost", "inc: p_has_q never set",
     [("if (hasp) { bs_p_row = r; bs_p_has_q = hasq; }", "if (hasp) { bs_p_row = r; bs_p_has_q = 0; }", 1, 2)]),
    # Equivalent mutants found and replaced: skipping this restriction when p's class has
    # modulus 2 (nothing through q has modulus < 2) or modulus 3 (the only smaller modulus
    # is 2, and a class mod 2 always meets a class mod 3 in [1,n] when both have >= 2 hits).
    ("sym_skip_mod4", "inc sym: restriction not applied when p's class has modulus 4",
     [("                if (hasp && !hasq && save_qr < 0) {\n                    const uint64_t *cq",
       "                if (hasp && !hasq && save_qr < 0 && row_m[r] != 4) {\n                    const uint64_t *cq", 0, 1)]),
    ("sym_q_side_skip_mod5", "inc sym: after q, restriction on p not applied when q's class has modulus 5",
     [("                } else if (hasq && !hasp && save_pr < 0) {\n                    const uint64_t *cp = BCOL + (size_t)sym_p * W, *gt = BGT + (size_t)row_m[r] * W;\n                    for (int v = 0; v < W; v++) Dl[v] = A2[v]",
       "                } else if (hasq && !hasp && save_pr < 0 && row_m[r] != 5) {\n                    const uint64_t *cp = BCOL + (size_t)sym_p * W, *gt = BGT + (size_t)row_m[r] * W;\n                    for (int v = 0; v < W; v++) Dl[v] = A2[v]", 0, 1)]),
    ("cnt_copy_short", "inc: counter array copied without point n (restore bug)",
     [("memcpy(cnt2, cnt, sizeof(int) * (size_t)(n + 1));", "memcpy(cnt2, cnt, sizeof(int) * (size_t)n);", 0, 1)]),
    ("split_le", "split: covers at the split level itself counted by part 0 only",
     [("if (part_K > 1 && level < split_depth && part_k != 0) return;",
       "if (part_K > 1 && level <= split_depth && part_k != 0) return;", 2, 3)]),
    ("split_ge", "split: round-robin applied at every level >= split depth",
     [(_INC_SPLIT, _INC_SPLIT.replace("level == split_depth", "level >= split_depth"), 0, 1)]),
    ("split_after_probe", "split: round-robin test after the leaf test and the probe (leaves at the split level in every part)",
     [(_INC_SPLIT, _INC_HEAD, 0, 1),
      (_INC_PROBE_LINE, _INC_PROBE_LINE + "\n    if (part_K > 1 && level == split_depth) {\n        uint64_t idx = split_counter++;\n"
       "        if ((int)(idx % (uint64_t)part_K) != part_k) return;\n    }", 0, 1)]),
    ("bound_H3_only", "rows: a + (H-1)m < n for H >= 3 (drops the rows with a + (H-1)m = n)",
     [("a <= m && a + (H - 1) * m <= n; a++", "a <= m && a + (H - 1) * m <= n - (H > 2); a++", None, 2)]),
    ("bound_a_lt_m", "rows: a < m instead of a <= m",
     [("a <= m && a + (H - 1) * m <= n; a++", "a < m && a + (H - 1) * m <= n; a++", None, 2)]),
    ("maxmod_off", "largest modulus (n-2)/(H-1)",
     [("if (maxmod < 0) maxmod = (n - 1) / (H - 1);", "if (maxmod < 0) maxmod = (n - 2) / (H - 1);", 0, 1)]),
    ("conflict_no_modulus", "bitset conflict table ignores equal moduli >= 5",
     [("int conf = (row_m[s2] == row_m[r]);", "int conf = (row_m[s2] == row_m[r]) && row_m[r] < 5;", 0, 1)]),
    ("mrv_last_tie", "inc MRV: ties go to the last point in list order",
     [("        int c = cnt[x];\n        if (c < best) { best = c; bx = x; if (c == 0) break; }",
       "        int c = cnt[x];\n        if (c <= best) { best = c; bx = x; if (c == 0) break; }", 0, 1)]),
    ("order2_mid", "order 2: middle point n/2+1 for even n",
     [("int mid = (n + 1) / 2, lo = mid, hi = mid + 1;", "int mid = n / 2 + (n > 2), lo = mid, hi = mid + 1;", 0, 1)]),
    ("dlx_probe_unhide", "dlx engine: one probe-hidden row not restored on backtrack",
     [("    uncover(c);\n    while (phid-- > 0) unhide_row(hide_stack[--hide_top]);",
       "    uncover(c);\n    if (phid > 0) { phid--; hide_top--; }\n    while (phid-- > 0) unhide_row(hide_stack[--hide_top]);", 0, 1)]),
    ("dlx_sym_undo", "dlx engine: p row not reset by sym_undo",
     [("if (row_has_point(r, sym_p)) { p_row = -1; p_has_q = 0; }", "if (row_has_point(r, sym_p)) { p_has_q = 0; }", 0, 1)]),
]


def make_mutant(text, edits):
    for old, new, occ, expected in edits:
        c = text.count(old)
        if c != expected:
            raise RuntimeError(f"mutation target occurs {c} times, expected {expected}: {old[:70]!r}")
        if occ is None:
            text = text.replace(old, new)
        else:
            pos = -1
            for _ in range(occ + 1):
                pos = text.index(old, pos + 1)
            text = text[:pos] + new + text[pos + len(old):]
    return text


def run_tests(names, stop_at_first=False):
    failed = []
    for name in names:
        fn = globals()["test_" + name]
        t = time.time()
        try:
            fn()
            print(f"PASS {name} ({time.time() - t:.1f}s)", flush=True)
        except Skip as e:
            print(f"SKIP {name}: {e}", flush=True)
        except (AssertionError, RuntimeError, StopIteration, KeyError, IndexError, ValueError,
                subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            failed.append((name, f"{type(e).__name__}: {str(e)[:600]}"))
            print(f"FAIL {name} ({time.time() - t:.1f}s): {type(e).__name__}: {str(e)[:600]}", flush=True)
            if stop_at_first:
                break
    return failed


def mutation_testing(only=None, matrix=False):
    text = open(SRC).read()
    d = _scratch("mutants")
    report = []
    for name, desc, edits in MUTANTS:
        if only and name not in only:
            continue
        mtext = make_mutant(text, edits)
        path = os.path.join(d, name + ".c")
        with open(path, "w") as f:
            f.write(mtext)
        STATE["src"], STATE["bin"] = path, None
        try:
            compile_c(path, os.path.join(d, name))
            STATE["bin"] = os.path.join(d, name)
        except RuntimeError as e:
            report.append((name, "COMPILE-ERROR", str(e)[:300]))
            continue
        print(f"--- mutant {name}: {desc}", flush=True)
        t = time.time()
        failed = run_tests(KILL_SUITE, stop_at_first=not matrix)
        status = ("KILLED by " + ",".join(f[0] for f in failed)) if failed else "SURVIVED"
        report.append((name, status, f"{time.time() - t:.1f}s"))
    STATE["src"], STATE["bin"] = SRC, None
    print("\nMUTATION REPORT")
    for r in report:
        print("  %-26s %-40s %s" % r)
    survived = [r for r in report if not r[1].startswith("KILLED")]
    print(f"{len(report) - len(survived)}/{len(report)} mutants killed")
    return 1 if survived else 0


def main():
    global QUICK, FULL
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="smaller ranges")
    ap.add_argument("--full", action="store_true", help="also the heavy tests (H=3 n<=90, provenance, sanitizer)")
    ap.add_argument("--only", help="comma separated test names")
    ap.add_argument("--mutants", action="store_true", help="mutation testing (uses --quick ranges)")
    ap.add_argument("--mutant-names", help="comma separated subset of mutants")
    ap.add_argument("--kill-matrix", action="store_true", help="with --mutants: run every test on every mutant")
    a = ap.parse_args()
    QUICK, FULL = a.quick, a.full
    os.makedirs(SCRATCH, exist_ok=True)
    if a.mutants:
        QUICK = True
        return mutation_testing(set(a.mutant_names.split(",")) if a.mutant_names else None, matrix=a.kill_matrix)
    names = KILL_SUITE + (FULL_SUITE if FULL else [])
    if a.only:
        want = [s.strip() for s in a.only.split(",")]
        names = [s[5:] if s.startswith("test_") else s for s in want]
    failed = run_tests(names)
    print("ALL PASSED" if not failed else f"{len(failed)} FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
