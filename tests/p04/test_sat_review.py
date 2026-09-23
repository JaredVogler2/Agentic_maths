#!/usr/bin/env python3
"""Adversarial review tests for src/p04/sat_solver.py (see research/P04_SAT_REVIEW.md).

Plain unittest:   python3 tests/p04/test_sat_review.py        (single thread, about 1-2 min)

What is checked (independently of the component's own tests/p04/test_sat.py):
  * ENCODING: the CNF produced by build_cnf() is compared, as a multiset of
    clauses, with a CNF re-derived here from the problem definition (candidate
    classes by brute force over residues, exactly-one per point, at-most-one per
    modulus, reflection lex-leader) for every configuration that backs a recorded
    UNSAT claim (H=3, n=1..84 plain; n=81..84 with --sym-depth 200); pysat.card
    encodings: projection semantics and top_id threading.
  * CHECKER (drat_fwd, the C source CHECKER_C): hand-made adversarial proofs
    (unit/reason deletion + RAT, wrong RAT pivot, early empty clause, fresh
    variables, malformed input), byte-level truncation and corruption, and a
    differential test of random proof mutations against the small reference
    checker REF below (written from the DRAT definition, no shared code); every
    proof and mutation is also run against satisfiable weakenings of the formula,
    where VERIFIED would be a soundness bug.  The garbage-collection path of the
    checker is exercised by recompiling it with a tiny GC threshold.
  * PIPELINE: the CNF file handed to the checker is exactly the generated CNF;
    end-to-end UNSAT runs (n=60, 70) reproduce the ledger's CNF and proof hashes;
    H=2 SAT models are accepted by verifiers/p04_verify.py run as a subprocess.
  * LEDGER: every n <= 84 has an H=3 UNSAT record whose DRAT proof the current
    checker VERIFIED and whose CNF hash is reproduced by the current encoder;
    for n <= 80 such a record exists without symmetry breaking or restrictions.
Scratch files go to $P04_SAT_SCRATCH (default /tmp/p04_sat_review/scratch) and a
temporary directory.  Nothing in the repository is written.
"""
import hashlib
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
os.environ.setdefault("P04_SAT_SCRATCH", "/tmp/p04_sat_review/scratch")
sys.path.insert(0, str(REPO / "src" / "p04"))

import sat_solver as S  # noqa: E402

LEDGER = REPO / "results" / "P04" / "ledger.jsonl"


# ---------------------------------------------------------------------------
# independent CNF derivation (pairwise encodings) from the definition
# ---------------------------------------------------------------------------

def indep_classes(n, H):
    """{(least element, m): points} for every residue class r mod m, m >= 2, with >= H points in [1, n]."""
    out = {}
    for m in range(2, n + 2):
        for r in range(m):
            pts = tuple(x for x in range(1, n + 1) if (x - r) % m == 0)
            if len(pts) >= H:
                out[(pts[0], m)] = pts
    return out


def indep_cnf(n, H, sym_depth):
    """Multiset of clauses over symbolic literals ('+'/'-', name); names are (a, m), 'z', ('e', i)."""
    cls = indep_classes(n, H)
    names = sorted(cls)
    cover = {x: [c for c in names if x in cls[c]] for x in range(1, n + 1)}
    exp = Counter()
    if any(not cover[x] for x in cover):
        exp[frozenset([("+", "z")])] += 1
        exp[frozenset([("-", "z")])] += 1
    edges = set()
    for x in range(1, n + 1):
        if cover[x]:
            exp[frozenset(("+", c) for c in cover[x])] += 1          # at least one class covers x
        for i, c in enumerate(cover[x]):
            for d in cover[x][i + 1:]:
                edges.add(frozenset([c, d]))                          # at most one class covers x
    for e in edges:
        exp[frozenset(("-", c) for c in e)] += 1
    for i, c in enumerate(names):
        for d in names[i + 1:]:
            if c[1] == d[1]:
                exp[frozenset([("-", c), ("-", d)])] += 1             # distinct moduli
    d = min(sym_depth, n // 2)
    for i in range(1, d + 1):                                          # (M(1..d)) <=lex (M(n..n+1-d))
        j = n + 1 - i
        guard = [] if i == 1 else [("-", ("e", i - 1))]
        for c in cover[i]:
            for dd in cover[j]:
                if c[1] > dd[1]:
                    exp[frozenset(guard + [("-", c), ("-", dd)])] += 1
        if i < d:
            for c in cover[i]:
                if c in cover[j]:
                    exp[frozenset(guard + [("-", c), ("+", ("e", i))])] += 1
    return exp, cls


def assert_cnf_matches_definition(tc, n, H, sym_depth):
    inst = S.build_cnf(n, H, sym_depth=sym_depth)
    K = inst.num_class_vars
    exp, cls = indep_cnf(n, H, sym_depth)
    name = {i + 1: (a, m) for i, (a, m, _) in enumerate(inst.classes)}
    tc.assertEqual(set(name.values()), set(cls), (n, H))
    for (a, m, el) in inst.classes:
        tc.assertEqual(tuple(el), cls[(a, m)], (n, H, a, m))
    unc = any(not any(x in p for p in cls.values()) for x in range(1, n + 1))
    aux_names = (["z"] if unc else []) + [("e", i) for i in range(1, min(sym_depth, n // 2))]
    tc.assertEqual(inst.nvars - K, len(aux_names), (n, H, sym_depth))
    for v, nm in zip(range(K + 1, inst.nvars + 1), aux_names):
        name[v] = nm
    got = Counter(frozenset(("+" if l > 0 else "-", name[abs(l)]) for l in c) for c in inst.clauses)
    tc.assertEqual(got, exp, (n, H, sym_depth))
    for c in inst.clauses:
        tc.assertTrue(c and len(set(c)) == len(c))


# ---------------------------------------------------------------------------
# reference DRAT checker (naive, from the definition; semantics of drat_fwd's docs)
# ---------------------------------------------------------------------------

class REF:
    """D = CNF (tautologies dropped) + accepted lemmas - honoured deletions.  A lemma is
    accepted if RUP w.r.t. D or RAT on its first literal as written.  Deleting a clause
    satisfied by the root-level UP closure, or one not in D, is ignored.  Proof steps are
    parsed lazily (like drat_fwd): a malformed step gives ERROR when it is reached.
    check() returns (verdict, failing lemma number or None)."""

    class Bad(Exception):
        pass

    @staticmethod
    def parse_cnf(path):
        out, cur = [], []
        for line in Path(path).read_text().splitlines():
            s = line.strip()
            if not s or s[0] in "cp":
                continue
            for t in s.split():
                v = int(t)
                if v == 0:
                    out.append(cur)
                    cur = []
                else:
                    cur.append(v)
        assert not cur
        return out

    @staticmethod
    def steps(data):
        binary = any(b == 97 or b > 127 or (b < 32 and b not in (9, 10, 13)) for b in data[:256])
        if binary:
            i = 0
            while i < len(data):
                ch = data[i]
                i += 1
                if ch in (10, 13, 32):
                    continue
                if ch not in (97, 100):
                    raise REF.Bad("byte")
                lits = []
                while True:
                    u, sh, nb = 0, 0, 0
                    while True:
                        if i >= len(data):
                            raise REF.Bad("truncated")
                        b = data[i]
                        i += 1
                        nb += 1
                        if nb > 9:
                            raise REF.Bad("varint")
                        u |= (b & 0x7F) << sh
                        sh += 7
                        if not b & 0x80:
                            break
                    if u == 0:
                        break
                    v = u >> 1
                    if v == 0 or v > 0x3FFFFFFF:
                        raise REF.Bad("literal")
                    lits.append(-v if u & 1 else v)
                yield ("a" if ch == 97 else "d", lits)
        else:
            kind, lits = "a", []
            for line in data.decode("latin-1").splitlines():
                s = line.strip()
                if not s or s.startswith("c"):
                    continue
                for t in s.split():
                    if t == "d" and not lits and kind == "a":
                        kind = "d"
                        continue
                    try:
                        v = int(t)
                    except ValueError:
                        raise REF.Bad("token")
                    if abs(v) > 0x3FFFFFFF:
                        raise REF.Bad("literal")
                    if v == 0:
                        yield (kind, lits)
                        kind, lits = "a", []
                    else:
                        lits.append(v)
            if lits or kind == "d":
                raise REF.Bad("unterminated")

    @staticmethod
    def norm(lits):
        s = set(lits)
        return None if any(-l in s for l in s) else frozenset(s)

    @staticmethod
    def check(cnf_clauses, data):
        cl, occ, index = [], {}, {}

        def add(c):
            index.setdefault(c, []).append(len(cl))
            for l in c:
                occ.setdefault(l, []).append(len(cl))
            cl.append(c)

        def up(a, queue):
            q = list(queue)
            while q:
                l = q.pop()
                for cid in occ.get(-l, ()):
                    c = cl[cid]
                    if c is None or any(x in a for x in c):
                        continue
                    free = [x for x in c if -x not in a]
                    if not free:
                        return True
                    if len(free) == 1:
                        a.add(free[0])
                        q.append(free[0])
            return False

        for c in cnf_clauses:
            c = REF.norm(c)
            if c is not None:
                if not c:
                    return ("VERIFIED", None)
                add(c)
        root = set()
        for c in list(cl):
            if any(x in root for x in c):
                continue
            free = [x for x in c if -x not in root]
            if not free:
                return ("VERIFIED", None)
            if len(free) == 1:
                root.add(free[0])
                if up(root, [free[0]]):
                    return ("VERIFIED", None)

        def rup(c):
            if any(l in root for l in c):
                return True
            negs = [-l for l in c if -l not in root]
            return up(set(root) | set(negs), negs)

        n_lemma = 0
        try:
            for kind, lits in REF.steps(data):
                if kind == "a":
                    n_lemma += 1
                    pivot = lits[0] if lits else None
                    c = REF.norm(lits)
                    if c is None:
                        continue
                    ok = rup(c)
                    if not ok and c:
                        ok = True
                        for eid in list(occ.get(-pivot, ())):
                            e = cl[eid]
                            if e is None:
                                continue
                            r = REF.norm(set(c) | (set(e) - {-pivot}))
                            if r is not None and not rup(r):
                                ok = False
                                break
                    if not ok:
                        return ("FAILED", n_lemma)
                    add(c)
                    if not any(l in root for l in c):
                        free = [l for l in c if -l not in root]
                        if not free:
                            return ("VERIFIED", None)
                        if len(free) == 1:
                            root.add(free[0])
                            if up(root, [free[0]]):
                                return ("VERIFIED", None)
                else:
                    c = REF.norm(lits)
                    if c is None or not index.get(c) or any(l in root for l in c):
                        continue
                    cl[index[c].pop()] = None
        except REF.Bad:
            return ("ERROR", None)
        return ("NOT VERIFIED", None)


def fwd(exe, cnf, proof):
    """Run a drat_fwd binary; returns (verdict, failing lemma number or None)."""
    p = subprocess.run([str(exe), str(cnf), str(proof)], capture_output=True, text=True, timeout=600)
    s = [l[2:].strip() for l in p.stdout.splitlines() if l.startswith("s ")]
    if not s:
        return ("CRASH", p.returncode)
    if s[0].startswith("FAILED"):
        return ("FAILED", int(s[0].split()[-1]))
    return (s[0], None)


def enc_bin(steps):
    out = bytearray()
    for k, lits in steps:
        b = S._binary_drat_add(lits)
        out += b if k == "a" else b"d" + b[1:]
    return bytes(out)


def enc_txt(steps):
    return "".join(("d " if k == "d" else "") + " ".join(map(str, list(l) + [0])) + "\n"
                   for k, l in steps).encode()


def mutations(steps, nvars, cnfcl, rng, count):
    """Random adversarial edits of a proof (list of (kind, lits))."""
    ops = ["del_lemma", "flip", "replace", "drop_lit", "bogus", "truncate", "swap", "reverse_block",
           "early_empty", "toggle", "drop_dels", "del_orig", "fresh_pair", "dup_early", "multi"]
    out = []
    for _ in range(count):
        s = [(k, list(l)) for k, l in steps]
        op = rng.choice(ops)

        def one(op, s):
            La = [i for i, (k, _) in enumerate(s) if k == "a"]
            if op == "del_lemma" and La:
                del s[rng.choice(La)]
            elif op in ("flip", "replace") and any(s[i][1] for i in La):
                i = rng.choice([i for i in La if s[i][1]])
                j = rng.randrange(len(s[i][1]))
                s[i][1][j] = -s[i][1][j] if op == "flip" else rng.choice([-1, 1]) * rng.randint(1, nvars + 3)
            elif op == "drop_lit" and any(len(s[i][1]) > 1 for i in La):
                i = rng.choice([i for i in La if len(s[i][1]) > 1])
                del s[i][1][rng.randrange(len(s[i][1]))]
            elif op == "bogus":
                s.insert(rng.randint(0, len(s)),
                         ("a", [rng.choice([-1, 1]) * rng.randint(1, nvars) for _ in range(rng.randint(1, 3))]))
            elif op == "truncate":
                del s[rng.randrange(len(s)):]
            elif op == "swap" and len(La) > 1:
                i, j = sorted(rng.sample(La, 2))
                s[i], s[j] = s[j], s[i]
            elif op == "reverse_block" and len(s) > 2:
                i = rng.randrange(len(s) - 1)
                j = rng.randint(i + 2, min(len(s), i + 12))
                s[i:j] = s[i:j][::-1]
            elif op == "early_empty":
                s.insert(rng.randint(0, max(0, len(s) - 1)), ("a", []))
            elif op == "toggle" and s:
                i = rng.randrange(len(s))
                s[i] = ("d" if s[i][0] == "a" else "a", s[i][1])
            elif op == "drop_dels":
                s[:] = [x for x in s if x[0] == "a"]
            elif op == "del_orig":
                s.insert(rng.randint(0, len(s)), ("d", list(rng.choice(cnfcl))))
            elif op == "fresh_pair":
                v = nvars + rng.randint(1, 5)
                i = rng.randint(0, len(s))
                s[i:i] = [("a", [v]), ("a", [-v])]
            elif op == "dup_early" and La:
                i = rng.choice(La)
                s.insert(rng.randint(0, i), ("a", list(s[i][1])))

        if op == "multi":
            for _ in range(rng.randint(2, 4)):
                one(rng.choice(["del_lemma", "flip", "replace", "drop_lit", "bogus", "swap", "toggle", "del_orig"]), s)
        else:
            one(op, s)
        out.append((op, s))
    return out


def write_cnf(path, nvars, clauses):
    Path(path).write_text(f"p cnf {nvars} {len(clauses)}\n" + "".join(" ".join(map(str, c + [0])) + "\n"
                                                                    for c in clauses))


# ---------------------------------------------------------------------------
# tests
# ---------------------------------------------------------------------------

class TestEncodingAgainstDefinition(unittest.TestCase):
    def test_candidates_match_definition_up_to_120(self):
        for H in (2, 3):
            for n in list(range(1, 60)) + [84, 97, 112, 120]:
                got = {(a, m): tuple(el) for a, m, el in S.enumerate_classes(n, H)}
                self.assertEqual(got, indep_classes(n, H), (n, H))

    def test_cnf_equals_definition_for_all_claimed_configs(self):
        for n in range(1, 85):                      # the unconditional n <= 80 and plain runs
            assert_cnf_matches_definition(self, n, 3, 0)
        for n in range(81, 85):                     # --cnc 3 --sym-depth 200 runs
            assert_cnf_matches_definition(self, n, 3, 200)
        for n in (56, 60, 61, 76):
            for d in (1, 2, 3, 28):
                assert_cnf_matches_definition(self, n, 3, d)
        for n in range(1, 31):
            assert_cnf_matches_definition(self, n, 2, 0)
            assert_cnf_matches_definition(self, n, 2, n)

    def test_points_with_one_or_no_candidate(self):
        # a point with a single candidate class must be forced by a unit clause in every encoding;
        # a point with none must make the CNF contain (z) and (-z).
        seen_single = 0
        for eo in S.EO_ENCODINGS:
            for n in (5, 6, 7, 9, 12, 20, 33):
                inst = S.build_cnf(n, 3, eo=eo, amo="pairwise")
                cov = {x: [i + 1 for i, (a, m, el) in enumerate(inst.classes) if x in el] for x in range(1, n + 1)}
                for x, L in cov.items():
                    if len(L) == 1:
                        seen_single += 1
                        self.assertIn([L[0]], inst.clauses, (eo, n, x))
                if any(not L for L in cov.values()):
                    self.assertTrue(inst.stats["uncovered_points"])
                    units = {c[0] for c in inst.clauses if len(c) == 1 and abs(c[0]) > inst.num_class_vars}
                    self.assertTrue(any(-u in units for u in units), (eo, n))
        self.assertGreater(seen_single, 0)

    def test_pysat_card_semantics_and_fresh_aux(self):
        from pysat.solvers import Minisat22
        for enc in S.EO_ENCODINGS[1:]:
            for kind in ("equals", "atmost"):
                for k in range(1, 7):
                    lits = [3 * i + 2 for i in range(k)]
                    top = 100
                    cl, nt = S._card(lits, kind, enc, top)
                    aux = {abs(l) for c in cl for l in c} - set(lits)
                    self.assertTrue(all(top < v <= nt for v in aux), (enc, kind, k))
                    for bits in itertools.product([0, 1], repeat=k):
                        with Minisat22(bootstrap_with=cl) as s:
                            r = s.solve(assumptions=[l if b else -l for l, b in zip(lits, bits)])
                        self.assertEqual(r, sum(bits) == 1 if kind == "equals" else sum(bits) <= 1,
                                         (enc, kind, k, bits))

    def test_top_id_threading_in_build_cnf(self):
        calls = []
        orig = S._card

        def spy(lits, kind, encoding, top):
            cl, nt = orig(lits, kind, encoding, top)
            calls.append((top, nt, cl, list(lits)))
            return cl, nt
        S._card = spy
        try:
            for eo in S.EO_ENCODINGS:
                for amo in S.AMO_ENCODINGS:
                    for n, H, sym in ((23, 2, 3), (31, 3, 4)):
                        calls.clear()
                        inst = S.build_cnf(n, H, eo, amo, sym)
                        K = inst.num_class_vars
                        prev = K
                        for top, nt, cl, lits in calls:
                            self.assertGreaterEqual(top, prev, (eo, amo))
                            self.assertTrue(all(0 < l <= K for l in map(abs, lits)))
                            aux = {abs(l) for c in cl for l in c} - {abs(l) for l in lits}
                            self.assertTrue(all(top < v <= nt for v in aux), (eo, amo, n))
                            prev = nt
                        self.assertGreaterEqual(inst.nvars, prev)
                        self.assertLessEqual(max(abs(l) for c in inst.clauses for l in c), inst.nvars)
        finally:
            S._card = orig

    def test_all_encoding_combinations_count_h2(self):
        for eo in S.EO_ENCODINGS:
            for amo in S.AMO_ENCODINGS:
                self.assertEqual(S.count_solutions(19, 2, "glucose4", eo, amo)[0], 18, (eo, amo))
                self.assertEqual(S.solve_instance(33, 3, eo=eo, amo=amo)["status"], "UNSAT", (eo, amo))


class TestSymmetry(unittest.TestCase):
    def test_orbits_h2_n25_28_and_counts_vs_bruteforce(self):
        ref = {r["n"]: r["count"] for r in
               json.loads((REPO / "data" / "p04" / "bruteforce_counts.json").read_text())["tables"]["2"]
               if r["finished"]}

        def reflect(n, cover):
            return tuple(sorted(((n + 1 - (a + ((n - a) // m) * m), m) for a, m in cover),
                                key=lambda c: (c[1], c[0])))
        for n in range(25, 29):
            tot, sols = S.count_solutions(n, 2, "cadical153")
            self.assertEqual(tot, ref[n], n)
            alls = {tuple(s) for s in sols}
            self.assertTrue(all(reflect(n, s) in alls for s in alls))
            orbits = (tot + sum(1 for s in alls if reflect(n, s) == s)) // 2
            for d in (1, 2, 4, n // 2, 200):
                cd, sd = S.count_solutions(n, 2, "cadical153", sym_depth=d)
                kept = {tuple(s) for s in sd}
                self.assertTrue(kept <= alls)
                self.assertTrue(all(s in kept or reflect(n, s) in kept for s in alls), (n, d))
                if d >= n // 2:
                    self.assertEqual(cd, orbits, (n, d))


class TestCheckerAdversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        cls.exe = S.checker_binary()
        # genuine proofs: CaDiCaL binary, Glucose text, cube-and-conquer + symmetry (stitched)
        cls.proofs = []
        for n, H, solver, sym, cnc in ((16, 2, "cadical153", 0, 0), (25, 3, "cadical153", 0, 0),
                                       (30, 3, "glucose4", 0, 0), (32, 3, "cadical153", 16, 3),
                                       (35, 3, "cadical195", 0, 0)):
            r = S.solve_instance(n, H, solver=solver, sym_depth=sym, cnc_depth=cnc, proof=True,
                                 proof_dir=cls.d / f"g{n}_{solver}")
            assert r["status"] == "UNSAT"
            cls.proofs.append(((n, H, sym), Path(r["cnf"]["path"]), Path(r["proof"]["path"])))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _chk(self, cnf_text, proof, binary=False, name="h"):
        c = self.d / f"{name}.cnf"
        c.write_text(cnf_text)
        p = self.d / (name + (".drat" if binary else ".txt"))
        (p.write_bytes if binary else p.write_text)(proof)
        return fwd(self.exe, c, p)

    def test_handmade(self):
        X = "p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n"   # UNSAT, refuted by (2) + UP
        F3 = "p cnf 3 8\n" + "".join(" ".join(str(s * v) for s, v in zip(sg, (1, 2, 3))) + " 0\n"
                                     for sg in itertools.product([1, -1], repeat=3))
        cases = [
            # deleting a root-satisfied unit/reason must not be honoured (otherwise RAT on the negation passes)
            ("p cnf 1 1\n1 0\n", "d 1 0\n-1 0\n", ("FAILED", 1)),
            ("p cnf 4 3\n1 0\n-1 2 0\n3 4 0\n", "d -1 2 0\n-2 0\n", ("FAILED", 1)),
            ("p cnf 4 3\n1 0\n-1 2 0\n3 4 0\n", "d -1 2 0\nd 1 0\n-2 0\n-1 0\n0\n", ("FAILED", 1)),
            # RAT is only tried on the first literal
            ("p cnf 5 2\n-1 2 0\n-1 -2 0\n", "1 5 0\n", ("FAILED", 1)),
            ("p cnf 5 2\n-1 2 0\n-1 -2 0\n", "5 1 0\n", ("NOT VERIFIED", None)),
            ("p cnf 5 2\n-1 2 0\n-1 -2 0\n", "5 1 0\n-5 0\n1 0\n0\n", ("FAILED", 2)),
            ("p cnf 2 2\n-1 2 0\n-1 -2 0\n", "1 0\n", ("FAILED", 1)),
            # genuine extended-resolution style RAT steps are accepted
            (X, "3 -1 -2 0\n-3 1 0\n-3 2 0\n2 0\n0\n", ("VERIFIED", None)),
            # empty clause claimed early; tautologies are not added
            (X, "0\n2 0\n", ("FAILED", 1)),
            ("p cnf 2 1\n1 2 0\n", "1 -1 0\n0\n", ("FAILED", 2)),
            (X, "2 2 2 0\n0\n", ("VERIFIED", None)),
            # deletions of absent clauses are ignored; honoured deletions are respected
            ("p cnf 2 1\n1 2 0\n", "d 7 8 0\nd 1 0\n0\n", ("FAILED", 1)),
            (X, "d -1 -2 0\n2 0\n1 0\n0\n", ("FAILED", 3)),
            ("p cnf 3 2\n1 2 0\n-1 2 0\n", "d -1 2 0\n-1 0\n-2 0\n0\n", ("FAILED", 1)),
            # fresh variables
            ("p cnf 2 1\n1 2 0\n", "9 0\n-9 0\n", ("FAILED", 2)),
            # malformed text after a non-refuting prefix
            (F3, "1 2 0\n1", ("ERROR", None)),
            (F3, "1 2 0\n1 0\n2 0\n0\n", ("VERIFIED", None)),
            ("p cnf 2 1\n1 2 0\n", "1073741824 0\n", ("ERROR", None)),
            # the header's clause count is not trusted (a missing clause can only weaken the formula)
            ("p cnf 2 9\n1 2 0\n", "0\n", ("FAILED", 1)),
            ("p cnf 1 2\n1 -1 0\n-1 1 0\n", "0\n", ("FAILED", 1)),
            ("p cnf 2 2\n1 2 0\n0\n", "", ("VERIFIED", None)),
        ]
        for i, (cnf, proof, want) in enumerate(cases):
            self.assertEqual(self._chk(cnf, proof, name=f"h{i}"), want, (i, cnf, proof))
            self.assertEqual(REF.check(REF.parse_cnf(self.d / f"h{i}.cnf"), proof.encode()), want, ("REF", i))
        e = lambda l: S._binary_drat_add([l])[1:-1]
        bcases = [
            (F3, b"a" + e(1) + e(2) + b"\x00x\x00", ("ERROR", None)),
            (F3, b"a" + e(1) + e(2), ("ERROR", None)),
            (F3, b"a\x01\x00a\x00", ("ERROR", None)),
            (F3, b"a" + b"\xff" * 10 + b"\x00", ("ERROR", None)),
            ("p cnf 1 1\n1 0\n", b"d" + e(1) + b"\x00a" + e(-1) + b"\x00a\x00", ("FAILED", 1)),
            (X, b"a" + e(2) + b"\x00d" + e(1) + e(2) + b"\x00a\x00", ("VERIFIED", None)),
        ]
        for i, (cnf, proof, want) in enumerate(bcases):
            self.assertEqual(self._chk(cnf, proof, binary=True, name=f"b{i}"), want, (i, proof))

    def test_every_byte_truncation_of_binary_proofs(self):
        for (n, H, sym), cnf, pf in self.proofs:
            data = pf.read_bytes()
            if data[:1] not in (b"a", b"d"):
                continue                           # text proof
            cnfcl = REF.parse_cnf(cnf)
            offsets = range(len(data) + 1) if len(data) < 700 else sorted(
                random.Random(n).sample(range(len(data) + 1), 400))
            for b in offsets:
                p = self.d / "trunc.drat"
                p.write_bytes(data[:b])
                got = fwd(self.exe, cnf, p)
                self.assertEqual(got, REF.check(cnfcl, data[:b]), (n, b))
                self.assertIn(got[0], ("VERIFIED", "NOT VERIFIED", "ERROR"), (n, b))
            self.assertEqual(fwd(self.exe, cnf, pf), ("VERIFIED", None))

    def test_random_byte_corruption_binary(self):
        rng = random.Random(5)
        for (n, H, sym), cnf, pf in self.proofs:
            data = pf.read_bytes()
            if data[:1] not in (b"a", b"d"):
                continue
            cnfcl = REF.parse_cnf(cnf)
            for t in range(40):
                b = bytearray(data)
                for _ in range(rng.randint(1, 3)):
                    b[rng.randrange(len(b))] = rng.randrange(256)
                p = self.d / "corrupt.drat"
                p.write_bytes(bytes(b))
                self.assertEqual(fwd(self.exe, cnf, p), REF.check(cnfcl, bytes(b)), (n, t))

    def test_differential_mutations_and_satisfiable_weakenings(self):
        from pysat.solvers import Minisat22
        rng = random.Random(2026)
        n_sat_runs = 0
        for (n, H, sym), cnf, pf in self.proofs:
            data = pf.read_bytes()
            steps = list(REF.steps(data))
            cnfcl = REF.parse_cnf(cnf)
            nvars = max(abs(l) for c in cnfcl for l in c)
            self.assertEqual(fwd(self.exe, cnf, pf)[0], "VERIFIED")
            self.assertEqual(REF.check(cnfcl, data)[0], "VERIFIED")
            # satisfiable weakenings: drop all (M) clauses; drop single clauses of the formula
            inst = S.build_cnf(n, H, sym_depth=sym)
            self.assertEqual([sorted(c) for c in inst.clauses], [sorted(c) for c in cnfcl])
            mod = {i + 1: m for i, (a, m, _) in enumerate(inst.classes)}
            K = inst.num_class_vars
            weak = [[c for c in cnfcl if not (len(c) == 2 and all(-K <= l < 0 for l in c)
                                             and mod[-c[0]] == mod[-c[1]])]]
            for i in random.Random(n).sample(range(len(cnfcl)), min(len(cnfcl), 60)):
                if len(weak) >= 4:
                    break
                w = cnfcl[:i] + cnfcl[i + 1:]
                with Minisat22(bootstrap_with=w) as s:
                    if s.solve():
                        weak.append(w)
            files = []
            for j, w in enumerate(weak):
                with Minisat22(bootstrap_with=w) as s:
                    self.assertTrue(s.solve())
                f = self.d / f"weak{n}_{j}.cnf"
                write_cnf(f, nvars, w)
                files.append((f, w))
            for op, s in [("genuine", steps)] + mutations(steps, nvars, cnfcl, rng, 40):
                for fmt, blob in (("bin", enc_bin(s)), ("txt", enc_txt(s))):
                    if fmt == "bin" and not s:
                        continue
                    p = self.d / "mut"
                    p.write_bytes(blob)
                    self.assertEqual(fwd(self.exe, cnf, p), REF.check(cnfcl, blob), (n, op, fmt))
                    for f, w in files:
                        got = fwd(self.exe, f, p)
                        n_sat_runs += 1
                        self.assertNotEqual(got[0], "VERIFIED", ("UNSOUND", n, op, fmt, f.name))
                        self.assertEqual(got, REF.check(w, blob), (n, op, fmt, f.name))
        self.assertGreater(n_sat_runs, 500)

    def test_gc_path(self):
        # recompile the checker with a tiny GC threshold; verdicts must not change
        src = S.CHECKER_C
        old = "if (arena_dead > (1u << 24) && arena_dead > arena_n / 2) gc();"
        self.assertEqual(src.count(old), 1)
        c = self.d / "gc.c"
        c.write_text(src.replace(old, "if (arena_dead > 16) gc();"))
        exe = self.d / "drat_gc"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(c)], check=True, capture_output=True)
        r = S.solve_instance(60, 3, proof=True, proof_dir=self.d / "gc60")
        self.assertEqual(fwd(exe, r["cnf"]["path"], r["proof"]["path"]), ("VERIFIED", None))
        rng = random.Random(9)
        for (n, H, sym), cnf, pf in self.proofs:
            steps = list(REF.steps(pf.read_bytes()))
            cnfcl = REF.parse_cnf(cnf)
            nv = max(abs(l) for c in cnfcl for l in c)
            for op, s in mutations(steps, nv, cnfcl, rng, 25):
                p = self.d / "gcm.txt"
                p.write_bytes(enc_txt(s))
                self.assertEqual(fwd(exe, cnf, p), fwd(self.exe, cnf, p), (n, op))


class TestPipeline(unittest.TestCase):
    def test_checked_cnf_is_the_generated_cnf(self):
        with tempfile.TemporaryDirectory() as d:
            for kw in (dict(n=40, H=3), dict(n=40, H=3, units=[7]), dict(n=36, H=3, sym_depth=18, cnc_depth=2)):
                r = S.solve_instance(check_proof=True, proof_dir=Path(d), **kw)
                self.assertEqual(r["status"], "UNSAT")
                self.assertEqual(r["proof_check"]["result"], "VERIFIED")
                inst = S.build_cnf(kw["n"], kw["H"], sym_depth=kw.get("sym_depth", 0))
                want = inst.clauses + [[u] for u in kw.get("units", [])]
                self.assertEqual(REF.parse_cnf(r["cnf"]["path"]), want)
                h = hashlib.sha256()
                for line in Path(r["cnf"]["path"]).read_text().splitlines():
                    if not line.startswith("c"):
                        h.update(line.encode() + b"\n")
                self.assertEqual(h.hexdigest(), r["cnf"]["sha256"])

    def test_e2e_unsat_reproduces_ledger_hashes(self):
        recs = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]
        with tempfile.TemporaryDirectory() as d:
            for n, solver in ((60, "cadical153"), (70, "cadical153"), (60, "glucose4")):
                r = S.solve_instance(n, 3, solver=solver, check_proof=True, proof_dir=Path(d), keep_proof=False)
                self.assertEqual((r["status"], r["proof_check"]["result"]), ("UNSAT", "VERIFIED"))
                led = [x["params"] for x in recs if x["n"] == n and x["min_hits"] == 3
                       and x["solver"] == f"sat_cnf_v1/{solver}"
                       and (x["params"].get("proof_check") or {}).get("result") == "VERIFIED"]
                self.assertTrue(led)
                self.assertTrue(any(p["cnf"]["sha256"] == r["cnf"]["sha256"] for p in led))
                if solver.startswith("cadical"):   # CaDiCaL is deterministic: identical proof bytes
                    self.assertTrue(any(p["proof"]["sha256"] == r["proof"]["sha256"] for p in led), n)

    def test_h2_models_accepted_by_cli_verifier(self):
        with tempfile.TemporaryDirectory() as d:
            for solver in ("cadical153", "glucose4"):
                for n in [11] + list(range(17, 41)):
                    r = S.solve_instance(n, 2, solver=solver)
                    self.assertEqual(r["status"], "SAT", (n, solver))
                    p = Path(d) / "c.json"
                    p.write_text(json.dumps(r["certificate"]))
                    out = subprocess.run([sys.executable, str(REPO / "verifiers" / "p04_verify.py"), str(p),
                                          "--min-hits", "2"], capture_output=True, text=True)
                    self.assertEqual(out.returncode, 0, (n, solver, out.stdout))
                    self.assertTrue(out.stdout.startswith("ACCEPT"))


class TestLedgerClaims(unittest.TestCase):
    def test_every_claimed_n_has_a_reproducible_verified_record(self):
        cur = hashlib.sha256(S.CHECKER_C.encode()).hexdigest()
        recs = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]
        best = {}
        for r in recs:
            if not str(r.get("solver", "")).startswith("sat_cnf_v1") or r["min_hits"] != 3 or r["n"] > 84:
                continue
            p = r["params"]
            pc = p.get("proof_check") or {}
            if r["status"] != "UNSAT" or pc.get("result") != "VERIFIED":
                continue
            self.assertEqual(pc.get("checker_source_sha256"), cur)
            e = p["encoding"]
            inst = S.build_cnf(r["n"], 3, e["eo"], e["amo"], e["sym_depth"], e["min_modulus"], e["exclude_moduli"])
            inst.clauses = inst.clauses + [[u] for u in e.get("units", [])]
            self.assertEqual(inst.sha256(), p["cnf"]["sha256"], r["n"])
            unconditional = (e["sym_depth"] == 0 and not e["exclude_moduli"] and e["min_modulus"] == 2
                             and not e.get("units"))
            best[r["n"]] = best.get(r["n"], False) or unconditional
        self.assertEqual(sorted(best), list(range(1, 85)))
        self.assertTrue(all(best[n] for n in range(1, 81)))
        self.assertFalse(any(best[n] for n in range(81, 85)))   # 81..84 rest on the reflection argument


if __name__ == "__main__":
    unittest.main(verbosity=2)
