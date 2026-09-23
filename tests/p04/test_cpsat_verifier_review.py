#!/usr/bin/env python3
"""Adversarial review tests: P04 CP-SAT model (src/p04/candidates.py, src/p04/cpsat_solver.py)
and the two certificate verifiers (verifiers/p04_verify.py, verifiers/p04_verify.c).

Review write-up: research/P04_CPSAT_VERIFIER_REVIEW.md

Run (plain unittest, single core, about 2-3 minutes on a loaded 4-CPU box):

    python3 tests/p04/test_cpsat_verifier_review.py            # all tests
    python3 tests/p04/test_cpsat_verifier_review.py -k Verif   # verifier part only
    P04_REVIEW_STRICT=1 python3 tests/p04/test_cpsat_verifier_review.py
        # known (non-soundness) defects run as ordinary FAILING tests instead of
        # expectedFailure (see TestKnownDefects)

Everything written by these tests goes to /tmp/p04_cv_review/ (temporary ledgers,
candidate dirs, hostile certificates, C mutant binaries).  Nothing under results/ is
touched: every solver call passes ledger=None or a temporary ledger.

Independence: the references below (candidate brute force, bitmask exact-cover
enumerator, relaxed-cover enumerator, certificate reference check) are written from
the problem definition and share no code with src/p04 or verifiers/.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from ortools.sat.python import cp_model  # noqa: E402
from ortools.sat import cp_model_pb2  # noqa: E402
from google.protobuf import text_format  # noqa: E402

from src.p04 import candidates as C  # noqa: E402
from src.p04 import cpsat_solver as S  # noqa: E402

SCRATCH = Path("/tmp/p04_cv_review")
SCRATCH.mkdir(parents=True, exist_ok=True)
DATA = REPO / "tests" / "p04" / "data"
PY_VERIFIER = REPO / "verifiers" / "p04_verify.py"
C_SOURCE = REPO / "verifiers" / "p04_verify.c"
STRICT = os.environ.get("P04_REVIEW_STRICT") == "1"

INT64_MAX = (1 << 63) - 1
INT64_MIN = -(1 << 63)
N11 = [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]   # H=2 cover of [1,11] from the statement


def known_defect(f):
    """Known, documented defect that does NOT affect any recorded UNSAT claim.  Runs as
    expectedFailure by default (an unexpected success = the defect was fixed), as an
    ordinary failing test with P04_REVIEW_STRICT=1."""
    return f if STRICT else unittest.expectedFailure(f)


# =============================================================================
# independent references (definition level)
# =============================================================================
def ref_classes(n, H, forbid=()):
    """{(least element, m): frozenset(points)} for every congruence class mod m (2 <= m <= n)
    meeting [1, n] in >= H points, found by looping over residues r = 0..m-1."""
    out = {}
    for m in range(2, n + 1):
        if m in forbid:
            continue
        for r in range(m):
            pts = [x for x in range(1, n + 1) if x % m == r]
            if len(pts) >= H:
                out[(pts[0], m)] = frozenset(pts)
    return out


def ref_covers(n, H, distinct=True, limit=None):
    """All exact covers of [1, n] by classes with >= H points (distinct moduli if `distinct`),
    as sorted tuples of (least element, m).  Bitmask DFS on the least uncovered point."""
    by_point = collections.defaultdict(list)
    for (a, m), pts in sorted(ref_classes(n, H).items()):
        mask = 0
        for x in pts:
            mask |= 1 << x
        for x in pts:
            by_point[x].append((a, m, mask))
    full = ((1 << (n + 1)) - 1) ^ 1
    sols, chosen = [], []

    def rec(cov, used):
        if limit is not None and len(sols) >= limit:
            return
        if cov == full:
            sols.append(tuple(sorted(chosen, key=lambda t: (t[1], t[0]))))
            return
        free = full & ~cov
        x = (free & -free).bit_length() - 1
        for a, m, mask in by_point[x]:
            if mask & cov or (distinct and (used >> m) & 1):
                continue
            chosen.append((a, m))
            rec(cov | mask, used | (1 << m))
            chosen.pop()

    rec(0, 0)
    return sols


def mod_vector(n, sol):
    mod = [0] * (n + 1)
    for a, m in sol:
        for x in range(a, n + 1, m):
            mod[x] = m
    return mod[1:]


def reflect(n, sol):
    return tuple(sorted(((n + 1 - (a + ((n - a) // m) * m), m) for a, m in sol), key=lambda t: (t[1], t[0])))


def model_pb(model):
    pb = cp_model_pb2.CpModelProto()
    text_format.Parse(str(model.Proto()), pb)
    return pb


def enumerate_built(bm, max_solutions=None):
    """Enumerate the solutions of a model exactly as built (symmetry_level 0, complete)."""
    solver = cp_model.CpSolver()
    p = solver.parameters
    p.enumerate_all_solutions = True
    p.keep_all_feasible_solutions_in_presolve = True
    p.num_workers = 1
    p.symmetry_level = 0
    col = S._Collector(bm.y, bm.cands, max_solutions)
    code = solver.Solve(bm.model, col)
    assert code in (cp_model.OPTIMAL, cp_model.INFEASIBLE), solver.StatusName(code)
    return {tuple(s) for s in col.solutions}


def solve_status(bm):
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    return solver.StatusName(solver.Solve(bm.model))


def tmpdir():
    return Path(tempfile.mkdtemp(prefix="t_", dir=SCRATCH))


# =============================================================================
# (a) candidates
# =============================================================================
class TestCandidatesReview(unittest.TestCase):
    def test_generate_candidates_equals_residue_bruteforce(self):
        for H in (2, 3, 4):
            for n in range(1, 101):
                got = {(c.a, c.m): frozenset(c.elems) for c in C.generate_candidates(n, H)}
                self.assertEqual(got, ref_classes(n, H), (n, H))
                self.assertEqual(len(got), len(C.generate_candidates(n, H)))

    def test_boundaries(self):
        keys = lambda n, H=3: {(c.a, c.m) for c in C.generate_candidates(n, H)}  # noqa: E731
        # a + (H-1) m == n is a candidate, == n + 1 is not
        self.assertIn((2, 4), keys(10))          # 2, 6, 10
        self.assertNotIn((3, 4), keys(10))       # 3, 7 only
        # a == m (least element equals the modulus: residue 0)
        self.assertIn((3, 3), keys(9))           # 3, 6, 9
        self.assertNotIn((3, 3), keys(8))
        # largest modulus m = (n-1)/(H-1) when integral, and floor otherwise
        self.assertIn((1, 3), keys(7))
        self.assertEqual(max(m for _, m in keys(7)), 3)
        self.assertEqual(max(m for _, m in keys(8)), 3)
        self.assertEqual(max(m for _, m in keys(41)), 20)
        self.assertIn((1, 20), keys(41))
        self.assertEqual(max(m for _, m in keys(31, 4)), 10)
        # nothing for n < 1 + 2(H-1)... i.e. n <= 4 (H = 3), n <= 2 (H = 2)
        for n in range(1, 5):
            self.assertEqual(keys(n), set())
        self.assertEqual(keys(5), {(1, 2)})
        self.assertEqual(keys(2, 2), set())
        self.assertEqual(keys(3, 2), {(1, 2)})
        # m = 1 is never generated, whatever min_modulus says
        self.assertTrue(all(m >= 2 for _, m in {(c.a, c.m) for c in C.generate_candidates(30, 3, min_modulus=0)}))

    def test_small_lane_prerequisites_are_the_lane_lengths(self):
        for n in range(1, 201):
            need = set()
            for p in (2, 3):
                if not any(c.m == p for c in C.generate_candidates(n, 3)):
                    continue
                for r in range(1, p + 1):
                    need.add(sum(1 for x in range(1, n + 1) if x % p == r % p))
            self.assertEqual(S.small_lane_prerequisites(n, 3), sorted(need), n)
            self.assertTrue(all(L < n for L in need), n)


# =============================================================================
# (a) model structure: exactly-once rows, at-most-one per modulus, nothing else
# =============================================================================
class TestModelStructureReview(unittest.TestCase):
    def _structure(self, n, mo):
        bm = S.build_model(n, mo)
        pb = model_pb(bm.model)
        key = {}
        for i, v in enumerate(pb.variables):
            if v.name.startswith("y_"):
                _, a, m = v.name.split("_")
                key[i] = (int(a), int(m))
        rows, amo, other = [], [], []
        for c in pb.constraints:
            k = c.WhichOneof("constraint")
            if k == "exactly_one":
                rows.append(frozenset(key[l] for l in c.exactly_one.literals))
            elif k == "bool_or" and not c.bool_or.literals and not c.enforcement_literal:
                rows.append(frozenset())       # the empty clause emitted for an uncoverable x
            elif k == "at_most_one":
                amo.append(frozenset(key[l] for l in c.at_most_one.literals))
            else:
                other.append(k)
        return bm, key, rows, amo, other

    def test_base_model_is_exactly_the_definition(self):
        for H in (2, 3):
            for n in list(range(1, 46)) + [64, 80]:
                bm, key, rows, amo, other = self._structure(n, S.ModelOptions(min_hits=H))
                ref = ref_classes(n, H)
                self.assertEqual(sorted(key.values()), sorted(ref), (n, H))
                expect_rows = sorted((frozenset(k for k, p in ref.items() if x in p) for x in range(1, n + 1)),
                                     key=sorted)
                self.assertEqual(sorted(rows, key=sorted), expect_rows, (n, H))
                groups = collections.defaultdict(set)
                for k in ref:
                    groups[k[1]].add(k)
                self.assertEqual(sorted(amo, key=sorted),
                                 sorted((frozenset(g) for g in groups.values() if len(g) > 1), key=sorted), (n, H))
                self.assertEqual(other, [], (n, H))

    def test_exclude_small_lanes_only_removes_moduli_2_and_3(self):
        for n in (9, 20, 41, 80):
            bm, key, rows, amo, other = self._structure(n, S.ModelOptions(min_hits=3, exclude_small_lanes=True))
            ref = ref_classes(n, 3, forbid=(2, 3))
            self.assertEqual(sorted(key.values()), sorted(ref), n)
            self.assertEqual(len(rows), n)
            self.assertEqual(other, [])

    def test_uncoverable_point_makes_model_infeasible(self):
        cases = [(n, S.ModelOptions(min_hits=3)) for n in range(1, 6)]           # no / too few classes
        cases += [(9, S.ModelOptions(min_hits=3, exclude_small_lanes=True))]      # only (1,4) survives
        cases += [(13, S.ModelOptions(min_hits=3, min_modulus=6))]                # only (1,6) survives
        cases += [(11, S.ModelOptions(min_hits=2, max_modulus=2)),               # 2 classes, fine...
                  (11, S.ModelOptions(min_hits=2, first_modulus=11))]             # (1,11) has 1 point: no class
        for n, mo in cases:
            bm = S.build_model(n, mo)
            if n == 11 and mo.max_modulus == 2:
                self.assertEqual(solve_status(bm), "INFEASIBLE")  # duplicate modulus 2 needed
                continue
            if mo.first_modulus is None:
                self.assertTrue(bm.info["uncoverable_points"], (n, mo))
            self.assertEqual(solve_status(bm), "INFEASIBLE", (n, mo))
            self.assertEqual(enumerate_built(bm), set(), (n, mo))
        # points really are dropped from nothing: every row of a coverable model is non-empty
        bm, key, rows, amo, other = self._structure(13, S.ModelOptions(min_hits=3, min_modulus=6))
        self.assertEqual(sum(1 for r in rows if not r), 13 - 3)

    def test_only_infeasible_is_reported_unsat(self):
        unsat_codes = [k for k, v in S.STATUS_MAP.items() if v == "UNSAT"]
        self.assertEqual(unsat_codes, [cp_model.INFEASIBLE])
        for code in (cp_model.UNKNOWN, cp_model.MODEL_INVALID, cp_model.FEASIBLE, cp_model.OPTIMAL, 12345):
            self.assertNotEqual(S.STATUS_MAP.get(code, "ERROR"), "UNSAT")

    def test_split_never_unsat_unless_every_cube_infeasible(self):
        d = tmpdir()
        ledger = d / "ledger.jsonl"
        n, mo = 40, S.ModelOptions(min_hits=3)
        cubes = S.first_modulus_cubes(n, mo)
        self.assertEqual(cubes, sorted({m for (a, m) in ref_classes(n, 3) if a == 1}))
        real_core = S._solve_core

        class LostCube(Exception):
            pass
        for bad in ("UNKNOWN", "ERROR", "missing"):
            victim = cubes[len(cubes) // 2]

            def fake(n_, mo_, so_, _bad=bad, _v=victim):
                c = real_core(n_, mo_, so_)
                if mo_.first_modulus == _v:
                    if _bad == "missing":
                        raise LostCube  # simulate a cube that never reports
                    c = dict(c, status=_bad)
                return c
            S._solve_core = fake
            try:
                try:
                    r = S.solve_n_split(n, mo, S.SolverOptions(threads=1), jobs=1, ledger=ledger, cand_dir=d)
                except LostCube:
                    r = None
            finally:
                S._solve_core = real_core
            if r is not None:
                self.assertNotEqual(r["status"], "UNSAT", bad)
        self.assertEqual(S.ledger_unsat_set(ledger, 3), set())
        # a single cube is never an UNSAT line for n
        r = S.solve_n(n, S.ModelOptions(min_hits=3, first_modulus=cubes[0]), S.SolverOptions(threads=1),
                      ledger=ledger, cand_dir=d)
        self.assertEqual(r["status"], "UNKNOWN")
        self.assertEqual(S.ledger_unsat_set(ledger, 3), set())
        # the full split is UNSAT (all cubes refuted), and is trusted
        r = S.solve_n_split(n, mo, S.SolverOptions(threads=1), jobs=1, ledger=ledger, cand_dir=d)
        self.assertEqual(r["status"], "UNSAT")
        self.assertEqual(S.ledger_unsat_set(ledger, 3), {40})
        shutil.rmtree(d, ignore_errors=True)

    def test_time_limited_runs_are_not_unsat(self):
        d = tmpdir()
        for so in (S.SolverOptions(threads=1, time_limit=1e-3),):
            r = S.solve_n(74, S.ModelOptions(min_hits=3), so, ledger=d / "l.jsonl", cand_dir=d)
            self.assertTrue(r["status"] == "UNKNOWN" or r["cpsat_status"] == "INFEASIBLE", r)
            r = S.enumerate_n(74, S.ModelOptions(min_hits=3), so, ledger=d / "l.jsonl", cand_dir=d)
            self.assertTrue(r["status"] == "UNKNOWN" or r["cpsat_status"] == "INFEASIBLE", r)
        # enumeration stopped by --max-solutions is never 'complete'
        r = S.enumerate_n(22, S.ModelOptions(min_hits=2), S.SolverOptions(threads=1), ledger=d / "l.jsonl",
                          cand_dir=d, max_solutions=5)
        self.assertEqual((r["count"], r["complete"], r["status"]), (5, False, "SAT"))
        shutil.rmtree(d, ignore_errors=True)


# =============================================================================
# (a) symmetry (reflection lex-leader)
# =============================================================================
class TestSymmetryReview(unittest.TestCase):
    def test_lex_leader_keeps_exactly_the_lex_minimal_side(self):
        for n in (22, 23, 24):
            allsols = set(ref_covers(n, 2))
            for depth in (1, 2, 4, 1000):
                kept = enumerate_built(S.build_model(n, S.ModelOptions(min_hits=2, symmetry=True,
                                                                        symmetry_depth=depth)))
                d = max(1, min(depth, n // 2))
                expect = {s for s in allsols if mod_vector(n, s)[:d] <= mod_vector(n, s)[::-1][:d]}
                self.assertEqual(kept, expect, (n, depth))
                for s in allsols:           # every cover or its mirror image survives
                    self.assertTrue(s in kept or reflect(n, s) in kept, (n, depth, s))

    def test_symmetry_combined_with_cubes_and_redundant(self):
        for n in (17, 19, 22):
            allsols = set(ref_covers(n, 2))
            sym = {s for s in allsols if mod_vector(n, s)[0] <= mod_vector(n, s)[-1]}
            union = set()
            for m1 in range(2, n):
                union |= enumerate_built(S.build_model(n, S.ModelOptions(
                    min_hits=2, symmetry=True, first_modulus=m1, redundant=("hits", "used", "starts"))))
            self.assertEqual(union, sym, n)

    def test_symmetry_decisions_with_cpsat_internal_symmetry(self):
        # lex-leader on top of CP-SAT's own presolve symmetry detection (default symmetry_level)
        for n in list(range(12, 17)) + list(range(23, 29)):
            r = S.solve_n(n, S.ModelOptions(min_hits=2, symmetry=True), S.SolverOptions(threads=1),
                          ledger=None, cand_dir=SCRATCH / "cands")
            self.assertEqual(r["status"], "SAT" if ref_covers(n, 2, limit=1) else "UNSAT", n)


# =============================================================================
# (a) --exclude-small-lanes: lemma and guard
# =============================================================================
class TestLaneLemmaReview(unittest.TestCase):
    def test_gcd_lemma_on_relaxed_H3_covers(self):
        """In ANY exact cover of [1,n] by classes with >= 3 points (moduli may even repeat), if a
        class has modulus p in {2,3} then every other modulus is a multiple of p."""
        seen = collections.Counter()
        for n in range(6, 29):
            for s in ref_covers(n, 3, distinct=False):
                ms = [m for _, m in s]
                for p in (2, 3):
                    if p in ms:
                        seen[p] += 1
                        self.assertTrue(all(m % p == 0 for m in ms), (n, s, p))
        self.assertGreater(seen[2], 10)
        self.assertGreater(seen[3], 10)

    def test_lemma_needs_H_ge_p(self):
        # for H = 2, modulus 3 coexists with moduli 4, 5 (the n = 11 statement example), so the
        # p = 3 exclusion would be unsound for H = 2; the code refuses it
        self.assertIn(tuple(sorted(map(tuple, N11), key=lambda t: (t[1], t[0]))), set(ref_covers(11, 2)))
        with self.assertRaises(ValueError):
            S.build_model(11, S.ModelOptions(min_hits=2, exclude_small_lanes=True))

    def test_lane_restriction_is_an_H_cover(self):
        """If p in {2,3} is used by a relaxed H=3 cover, each other lane restricted and rescaled is an
        exact cover of [1, L] by classes with >= 3 points (the reduction used by the lemma)."""
        for n in range(6, 29):
            for s in ref_covers(n, 3, distinct=False):
                for p in (2, 3):
                    ps = [a for a, m in s if m == p]
                    if len(ps) != 1:
                        continue
                    for r in range(1, p + 1):
                        if r == ps[0]:
                            continue
                        L = len(range(r, n + 1, p))
                        lane = [((b - r) // p + 1, m // p) for b, m in s if m != p and (b - r) % p == 0]
                        cov = collections.Counter(x for a, m in lane for x in range(a, L + 1, m))
                        self.assertEqual(sorted(cov), list(range(1, L + 1)), (n, s, p, r))
                        self.assertTrue(all(v == 1 for v in cov.values()))
                        self.assertTrue(all(len(range(a, L + 1, m)) >= 3 and m >= 1 for a, m in lane))

    def test_guard_refuses_without_prerequisites(self):
        d = tmpdir()
        mo = S.ModelOptions(min_hits=3, exclude_small_lanes=True)
        need = S.small_lane_prerequisites(50, 3)
        for known in (None, set(), set(need[:-1]), set(range(1, 17))):
            with self.assertRaises(RuntimeError):
                S.solve_n(50, mo, S.SolverOptions(threads=1), ledger=d / "l.jsonl", cand_dir=d, known_unsat=known)
            with self.assertRaises(RuntimeError):
                S.solve_n_split(50, mo, S.SolverOptions(threads=1), ledger=d / "l.jsonl", cand_dir=d,
                                known_unsat=known)
        with self.assertRaises(ValueError):
            S.enumerate_n(30, mo, S.SolverOptions(threads=1), ledger=None)
        self.assertFalse((d / "l.jsonl").exists())
        # a sweep that cannot establish the prerequisites falls back to the unconditional model
        res = S.sweep(40, 41, mo, S.SolverOptions(threads=1), ledger=d / "l.jsonl", cand_dir=d,
                      printer=lambda *_: None)
        recs = [json.loads(l) for l in (d / "l.jsonl").read_text().splitlines()]
        self.assertEqual([r["status"] for r in res], ["UNSAT", "UNSAT"])
        for rec in recs:
            self.assertFalse(rec["params"]["model"]["exclude_small_lanes"], rec)
            self.assertIn("DROPPED", rec["note"])
        # restricted / cube / incomplete lines never supply prerequisites
        led = d / "l2.jsonl"
        S.solve_n(20, S.ModelOptions(min_hits=3, min_modulus=3), S.SolverOptions(threads=1), ledger=led, cand_dir=d)
        S.solve_n(21, S.ModelOptions(min_hits=3, max_modulus=9), S.SolverOptions(threads=1), ledger=led, cand_dir=d)
        S.solve_n(22, S.ModelOptions(min_hits=3, first_modulus=2), S.SolverOptions(threads=1), ledger=led, cand_dir=d)
        S.enumerate_n(23, S.ModelOptions(min_hits=3), S.SolverOptions(threads=1, time_limit=1e-9), ledger=led,
                      cand_dir=d)
        got = S.ledger_unsat_set(led, 3)
        self.assertFalse(got & {20, 21, 22}, got)
        self.assertTrue(23 not in got or json.loads(led.read_text().splitlines()[-1])["params"]["complete"])
        shutil.rmtree(d, ignore_errors=True)

    def test_recorded_conditional_lines_are_backed_by_unconditional_ones(self):
        """Ledger audit: every cpsat_v1 H=3 UNSAT that used --exclude-small-lanes lists exactly the
        lane prerequisites of the current code, and each prerequisite has an UNCONDITIONAL cpsat
        UNSAT line (no lane exclusion, no symmetry, no assumptions, no restriction)."""
        path = REPO / "results" / "P04" / "ledger.jsonl"
        if not path.exists():
            self.skipTest("no ledger")
        recs = []
        for line in path.read_text().splitlines():
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        cp = [r for r in recs if isinstance(r, dict) and r.get("min_hits") == 3 and r.get("status") == "UNSAT"
              and r.get("solver") in ("cpsat_v1", "cpsat_v1_split")]
        def model(r):
            return r["params"]["model"]
        plain = {r["n"] for r in cp
                 if not model(r).get("exclude_small_lanes") and not model(r).get("symmetry")
                 and model(r).get("first_modulus") is None and model(r).get("max_modulus") is None
                 and model(r).get("min_modulus", 2) <= 2 and "ASSUMPTION" not in r["note"]}
        conditional = 0
        for r in cp:
            if model(r).get("exclude_small_lanes"):
                conditional += 1
                pre = r["params"].get("small_lane_prerequisites")
                self.assertEqual(pre, S.small_lane_prerequisites(r["n"], 3), r["n"])
                self.assertTrue(set(pre) <= plain, (r["n"], sorted(set(pre) - plain)))
        self.assertGreater(conditional, 0)


# =============================================================================
# (a) enumeration counts
# =============================================================================
class TestEnumerateReview(unittest.TestCase):
    def test_H2_counts_and_solution_sets_n_le_24(self):
        bf = {}
        path = REPO / "data" / "p04" / "bruteforce_counts.json"
        if path.exists():
            for rec in json.loads(path.read_text())["tables"]["2"]:
                if rec.get("finished"):
                    bf[rec["n"]] = rec["count"]
        for n in range(1, 25):
            ref = ref_covers(n, 2)
            self.assertEqual(len(ref), len(set(ref)))
            r = S.enumerate_n(n, S.ModelOptions(min_hits=2), S.SolverOptions(threads=1), ledger=None,
                              cand_dir=SCRATCH / "cands")
            self.assertTrue(r["complete"], n)
            self.assertEqual(r["count"], len(ref), n)
            self.assertEqual({tuple(s) for s in r["solutions"]}, set(ref), n)
            self.assertEqual(r["status"], "SAT" if ref else "UNSAT", n)
            if n in bf:
                self.assertEqual(bf[n], len(ref), n)
        self.assertGreaterEqual(len([n for n in bf if n <= 24]), 20)

    def test_H3_enumeration_empty_n_le_36(self):
        for n in range(1, 37):
            self.assertEqual(ref_covers(n, 3), [], n)
            r = S.enumerate_n(n, S.ModelOptions(min_hits=3), S.SolverOptions(threads=1), ledger=None,
                              cand_dir=SCRATCH / "cands")
            self.assertEqual((r["status"], r["count"], r["complete"]), ("UNSAT", 0, True), n)

    def test_every_redundant_kind_preserves_solution_sets(self):
        for n in (21, 22):
            ref = set(ref_covers(n, 2))
            for red in [(k,) for k in S.REDUNDANT_KINDS] + [S.REDUNDANT_KINDS]:
                got = enumerate_built(S.build_model(n, S.ModelOptions(min_hits=2, redundant=red)))
                self.assertEqual(got, ref, (n, red))


# =============================================================================
# known defects (no effect on any recorded claim; see the review)
# =============================================================================
class TestKnownDefects(unittest.TestCase):
    # D1 was fixed (ledger_unsat_set now skips ASSUMPTION lines): this is now an ordinary regression test.
    def test_resume_does_not_launder_assume_unsat_upto(self):
        """D1: an UNSAT obtained with --exclude-small-lanes on top of an unchecked
        --assume-unsat-upto K is later returned by ledger_unsat_set() (and so used by --resume
        as an established prerequisite, and skipped as done) although its note says ASSUMPTION.
        Proposed patch: skip lines whose note contains 'ASSUMPTION' in ledger_unsat_set."""
        d = tmpdir()
        led = d / "l.jsonl"
        mo = S.ModelOptions(min_hits=3, exclude_small_lanes=True)
        # nothing below 30 is established in this ledger; K = 29 is only asserted
        r = S.sweep(30, 30, mo, S.SolverOptions(threads=1), ledger=led, cand_dir=d, assume_unsat_upto=29,
                    printer=lambda *_: None)
        self.assertEqual(r[0]["status"], "UNSAT")
        self.assertIn("ASSUMPTION", json.loads(led.read_text().splitlines()[-1])["note"])
        try:
            self.assertNotIn(30, S.ledger_unsat_set(led, 3))
        finally:
            shutil.rmtree(d, ignore_errors=True)


# =============================================================================
# (b) verifiers
# =============================================================================
CAT = {0: "ACCEPT", 1: "REJECT", 2: "MALFORMED"}


def reference_accepts(cert, H):
    """Definition check on a parsed certificate (exact Python integers)."""
    n, classes = cert["n"], cert["classes"]
    if n < 1 or not classes:
        return False
    if len({m for _, m in classes}) != len(classes) or any(m < 2 for _, m in classes):
        return False
    cnt = collections.Counter()
    for a, m in classes:
        pts = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(pts) < H:
            return False
        cnt.update(pts)
    return all(cnt[x] == 1 for x in range(1, n + 1))


def hostile_corpus():
    """[(name, raw bytes, {H: expected C category}, {H: Python accepts?} or None)].
    py expectation None: the Python verifier is not run (it would loop up to n ~ 1e9 / 2^63).
    By default Python must accept exactly when C's category is ACCEPT; `py_accept` overrides
    that for documented parser differences (Python's json module is more permissive)."""
    out = []

    def sem(name, cert, Hs=(0, 1, 2, 3), raw=None):
        """Well-formed, 64-bit certificate: expected category from the reference."""
        exp = {H: ("ACCEPT" if reference_accepts(cert, H) else "REJECT") for H in Hs}
        out.append((name, (raw or json.dumps(cert)).encode(), exp, {H: c == "ACCEPT" for H, c in exp.items()}))

    def mal(name, raw, Hs=(1, 2, 3), py_ok=True, py_accept=()):
        exp = {H: "MALFORMED" for H in Hs}
        py = {H: H in py_accept for H in Hs} if py_ok else None
        out.append((name, raw.encode() if isinstance(raw, str) else raw, exp, py))

    # residue normalisation: every representative of every class, including 0, m, -m, and int64 extremes
    for tag, f in [("neg", lambda a, m: a - 7 * m), ("big", lambda a, m: a + 5 * m), ("zero", lambda a, m: a % m),
                   ("minus_m", lambda a, m: (a % m) - m), ("i64max", lambda a, m: a + m * ((INT64_MAX - a) // m)),
                   ("i64min", lambda a, m: a - m * ((a - INT64_MIN) // m))]:
        cert = {"n": 11, "classes": [[f(a, m), m] for a, m in N11]}
        assert all(INT64_MIN <= a <= INT64_MAX for a, _ in cert["classes"])
        sem(f"pos_residue_{tag}", cert)
    sem("pos_residue_minus_zero", {"n": 11, "classes": N11},
        raw='{"n": 11, "classes": [[-0, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}')
    # the residue-0 class written as [0,3], [3,3], [-3,3] each has least member 3
    for a in (0, 3, -3, 9, -300):
        sem(f"pos_class_mod3_written_{a}", {"n": 11, "classes": [[a, 3]] + N11[1:]})
    # single violations at the ends of the interval (visible with H <= 1)
    sem("neg_overlap_only_at_1", {"n": 11, "classes": N11 + [[1, 13]]})
    sem("neg_overlap_only_at_n", {"n": 11, "classes": N11 + [[11, 13]]})
    sem("neg_overlap_only_at_n_neg_residue", {"n": 11, "classes": N11 + [[-2, 13]]})
    sem("neg_uncovered_only_1", {"n": 11, "classes": N11[:-1] + [[10, 12]]})
    sem("neg_uncovered_only_n", {"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 12], [1, 9]]})
    # duplicate moduli
    sem("neg_dup_mod_same_class_two_forms", {"n": 6, "classes": [[1, 2], [-1, 2]]})
    sem("neg_dup_mod_diff_residues", {"n": 6, "classes": [[1, 2], [0, 2]]})
    sem("neg_dup_mod_diff_residues_far", {"n": 4, "classes": [[1, 4], [2, 4], [3, 4], [4, 4]]})
    # modulus 1, 0, negative, huge
    sem("neg_m1_n1", {"n": 1, "classes": [[0, 1]]})
    sem("neg_m1_plus_cover", {"n": 11, "classes": N11 + [[5, 1]]})
    sem("neg_m_minus2", {"n": 6, "classes": [[1, 2], [0, -2]]})
    sem("neg_huge_m_huge_a", {"n": 1, "classes": [[INT64_MAX, INT64_MAX]]})
    sem("neg_huge_m_min_a", {"n": 1, "classes": [[INT64_MIN, INT64_MAX]]})
    sem("pos_H1_single_huge_modulus", {"n": 1, "classes": [[1, INT64_MAX]]}, Hs=(0, 1, 2))
    sem("pos_H1_two_classes", {"n": 2, "classes": [[1, 2], [2 - INT64_MAX, INT64_MAX]]}, Hs=(0, 1, 2))
    sem("neg_H1_int64min_class_misses", {"n": 2, "classes": [[1, 2], [INT64_MIN, INT64_MAX]]}, Hs=(0, 1, 2))
    # n edge cases
    sem("neg_n0_nonempty_H0", {"n": 0, "classes": [[1, 2]]}, Hs=(0, 1))
    sem("neg_n_negative_H0", {"n": -3, "classes": [[1, 2]]}, Hs=(0, 1))
    sem("neg_empty_classes_H0", {"n": 1, "classes": []}, Hs=(0, 1))
    # hit-count boundary: min hits exactly 2 -> accept at H<=2, reject at H=3
    sem("pos_exact_H_boundary", {"n": 17, "classes": [[3, 4], [4, 5], [6, 7], [8, 8], [1, 9], [2, 10], [5, 12]]})
    # JSON-level
    sem("pos_escaped_keys", {"n": 11, "classes": N11},
        raw='{"\\u006e": 11, "cl\\u0061sses": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}')
    sem("pos_whitespace_crlf", {"n": 11, "classes": N11},
        raw='\r\n\t {\r\n "n"\t:\r\n11 ,\n"classes":[ [3,3],[4 ,4],[2,5] ,[5,6],[1,9] ] }\r\n\t')
    # documented-difference class: Python's json keeps the LAST duplicate key (C refuses)
    mal("mal_dup_key_via_escape", '{"n": 5, "\\u006e": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]]}',
        py_accept=(1, 2))
    mal("mal_n_plus_sign", '{"n": +11, "classes": [[3, 3]]}')
    mal("mal_residue_hex", '{"n": 11, "classes": [[0x3, 3]]}')
    mal("mal_n_infinity", '{"n": Infinity, "classes": [[3, 3]]}')
    mal("mal_modulus_neg_exponent", '{"n": 11, "classes": [[3, 30e-1], [4, 4], [2, 5], [5, 6], [1, 9]]}')
    mal("mal_n_int64_plus_1", '{"n": 9223372036854775808, "classes": [[1, 2]]}', py_ok=False)
    mal("mal_n_above_max_n", '{"n": 1000000001, "classes": [[1, 2]]}', py_ok=False)
    mal("mal_empty_object", "{}")
    mal("mal_classes_null", '{"n": 11, "classes": null}')
    mal("mal_classes_string", '{"n": 11, "classes": "33"}')
    mal("mal_pair_nested", '{"n": 11, "classes": [[[3], 3]]}')
    mal("mal_nul_byte", b'{"n": 11,\x00 "classes": [[3, 3]]}')
    # NEW difference (not in the manifest): Python accepts a lone surrogate escape in an ignored key
    mal("mal_lone_surrogate_key", '{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]], "\\ud800": 1}',
        py_accept=(1, 2))
    return out


def run_c(binary, path, H, timeout=10):
    try:
        res = subprocess.run([str(binary), "--min-hits", str(H), str(path)], capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", ""
    return CAT.get(res.returncode, f"CRASH({res.returncode})"), res.stdout.decode("utf-8", "replace")


def run_py(path, H):
    res = subprocess.run([sys.executable, str(PY_VERIFIER), "--min-hits", str(H), str(path)],
                         capture_output=True, timeout=120)
    out = (res.stdout + res.stderr).decode("utf-8", "replace")
    return res.returncode, out


def build_c(dst, source_text, flags=("-O2",)):
    src = dst.with_suffix(".c")
    src.write_text(source_text)
    res = subprocess.run(["gcc", *flags, "-std=c99", "-w", "-o", str(dst), str(src)], capture_output=True, text=True)
    return res.returncode == 0, res.stderr


# (name, exact substring of verifiers/p04_verify.c, replacement)
C_MUTANTS = [
    ("no_negative_residue_fix", "if (rem < 0) rem += cl[k].m;", "/* mutant */"),
    ("residue0_first_is_0", "cl[k].first = (rem == 0) ? cl[k].m : rem;", "cl[k].first = rem;"),
    ("walk_stops_before_n", "while (x <= n) {", "while (x < n) {"),
    ("dup_scan_skips_first_pair", "for (k = 1; k < r; k++) {\n        if (mods[k].m == mods[k - 1].m) {",
     "for (k = 2; k < r; k++) {\n        if (mods[k].m == mods[k - 1].m) {"),
    ("hits_threshold_off_by_one", "if (cl[k].hits < H) {", "if (cl[k].hits < H - 1) {"),
    ("overlap_not_reported", "if (reported < MAX_REPORT) {\n                    /* find an earlier class",
     "if (0) {\n                    /* find an earlier class"),
    ("modulus_1_allowed", "if (cl[k].m < 2) {\n            reason(", "if (cl[k].m < 1) {\n            reason("),
    ("no_duplicate_key_check", "if (v->keylens[i] == keylen && memcmp(v->keys[i], key, keylen) == 0) {",
     "if (0) {"),
    ("fraction_is_integer", "v->is_integer = 0;\n        p->pos++;\n        if (p->pos >= p->len || !is_digit(p->s[p->pos])) perr(p, \"digit expected after '.'\");",
     "p->pos++;\n        if (p->pos >= p->len || !is_digit(p->s[p->pos])) perr(p, \"digit expected after '.'\");"),
    ("int64_max_rejected", "if (overflow || mag > (neg ? limit_neg : limit_pos)) {",
     "if (overflow || mag >= (neg ? limit_neg : limit_pos)) {"),
    ("overlap_points_not_hits", "                covered++;\n            }\n            h++;",
     "                covered++;\n                h++;\n            }"),
    ("uncovered_scan_misses_n", "for (x = 1; x <= n; x++) {\n            if (!BIT_GET(bits, x)) {",
     "for (x = 1; x < n; x++) {\n            if (!BIT_GET(bits, x)) {"),
    ("n0_allowed", "if (n < 1) {\n        reason(", "if (n < 0) {\n        reason("),
    ("accept_despite_reasons", "    if (g_reject) {\n        if (g_quiet) printf(\"REJECT\\n\");\n        return EXIT_REJECT;\n    }\n    printf(\"ACCEPT",
     "    if (0) {\n        if (g_quiet) printf(\"REJECT\\n\");\n        return EXIT_REJECT;\n    }\n    printf(\"ACCEPT"),
]

# (name, exact substring of verifiers/p04_verify.py, replacement)
PY_MUTANTS = [
    ("exactly_one_becomes_at_most_one", "if len(sat) != 1:", "if len(sat) > 1:"),
    ("no_duplicate_moduli", "if len(set(moduli)) != len(moduli):", "if False:"),
    ("hits_off_by_one", "if h < min_hits:", "if h < min_hits - 1:"),
    ("modulus_1_allowed", "if m < min_modulus:", "if m < 1:"),
    ("n0_accepted", "or n < 1:", "or n < 0:"),
]


class TestVerifiersReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = SCRATCH / "verifiers"
        cls.dir.mkdir(parents=True, exist_ok=True)
        cls.binary = cls.dir / "p04_verify_ref"
        ok, err = build_c(cls.binary, C_SOURCE.read_text())
        assert ok, err
        cls.hostile = []
        hd = cls.dir / "hostile"
        hd.mkdir(exist_ok=True)
        for name, raw, exp, py in hostile_corpus():
            p = hd / f"{name}.json"
            p.write_bytes(raw)
            cls.hostile.append((p, exp, py))
        man = json.loads((DATA / "manifest.json").read_text())
        cls.corpus = []
        for e in man["files"]:
            exp = {int(h): c for h, c in e["expect"].items()}
            py = None if e["file"] == "bad_n_overflow.json" else {H: c == "ACCEPT" for H, c in exp.items()}
            cls.corpus.append((DATA / e["file"], exp, py))
        cls.known_diff = {e["file"]: e["expect"] for e in man["known_differences"]}

    def test_hostile_certificates_both_verifiers(self):
        failures = []
        for p, exp, py in self.hostile:
            for H, want in exp.items():
                got, out = run_c(self.binary, p, H)
                if got != want:
                    failures.append(("C", p.name, H, got, want, out[:200]))
                if py is not None:
                    rc, out = run_py(p, H)
                    acc = rc == 0 and out.startswith("ACCEPT")
                    if acc != py[H] or rc not in (0, 1) or (rc == 0) != out.startswith("ACCEPT"):
                        failures.append(("PY", p.name, H, rc, py[H], out[-200:]))
        self.assertEqual(failures, [])

    def test_python_verifier_malformed_input_never_accepts(self):
        """The Python verifier ends with a traceback (exit 1, the REJECT code) on malformed input.
        It never prints ACCEPT or exits 0 there, and cpsat_solver.verify_certificate_subprocess
        treats it as a rejection -> it cannot turn into a false SAT."""
        tracebacks = 0
        for p, exp, py in self.hostile + self.corpus:
            if py is None or any(py.values()) or not all(v == "MALFORMED" for v in exp.values()):
                continue
            rc, out = run_py(p, 3)
            self.assertNotEqual(rc, 0, p.name)
            self.assertNotIn("ACCEPT", out.splitlines()[0] if out else "", p.name)
            tracebacks += "Traceback" in out
            ok, _ = S.verify_certificate_subprocess(p, 3)
            self.assertFalse(ok, p.name)
        self.assertGreater(tracebacks, 5)

    def test_corpus_both_verifiers_agree(self):
        dis = []
        for p, exp, py in self.corpus:
            for H, want in exp.items():
                got, _ = run_c(self.binary, p, H)
                self.assertEqual(got, want, (p.name, H))
                if py is not None:
                    rc, out = run_py(p, H)
                    if (rc == 0) != (got == "ACCEPT"):
                        dis.append((p.name, H))
        self.assertEqual(dis, [])
        # the documented differences: Python more permissive, C says MALFORMED; never at H = 3
        for name, e in self.known_diff.items():
            p = DATA / name
            got, _ = run_c(self.binary, p, e["H"])
            rc, out = run_py(p, e["H"])
            self.assertEqual((got, "ACCEPT" if rc == 0 else "NOT"), (e["c"], e["py"]), name)
            self.assertEqual(run_c(self.binary, p, 3)[0] == "ACCEPT", run_py(p, 3)[0] == 0, name)

    def test_c_mutants_are_killed(self):
        src = C_SOURCE.read_text()
        cases = [(p, H, want) for p, exp, _ in self.corpus + self.hostile for H, want in exp.items()]
        survivors, built = [], 0
        for name, old, new in C_MUTANTS:
            self.assertEqual(src.count(old), 1, f"mutant {name}: anchor not unique/absent")
            binary = self.dir / f"mut_{name}"
            ok, err = build_c(binary, src.replace(old, new))
            self.assertTrue(ok, (name, err[:500]))
            built += 1
            killed_by = None
            for p, H, want in cases:
                got, _ = run_c(binary, p, H, timeout=5)
                if got != want:
                    killed_by = (p.name, H, got, want)
                    break
            if killed_by is None:
                survivors.append(name)
        self.assertGreaterEqual(built, 6)
        self.assertEqual(survivors, [])

    def test_python_mutants_are_killed(self):
        import importlib.util
        src = PY_VERIFIER.read_text()
        certs = []
        for p, exp, py in self.corpus + self.hostile:
            if py is None or all(v == "MALFORMED" for v in exp.values()):
                continue
            try:
                cert = json.loads(p.read_bytes())
            except ValueError:
                continue
            if isinstance(cert, dict) and isinstance(cert.get("n"), int) and cert.get("n") < 10 ** 4:
                certs.append((p.name, cert, exp))
        survivors = []
        for name, old, new in PY_MUTANTS:
            self.assertEqual(src.count(old), 1, name)
            path = self.dir / f"pymut_{name}.py"
            path.write_text(src.replace(old, new))
            spec = importlib.util.spec_from_file_location(f"pymut_{name}", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            killed = False
            for fname, cert, exp in certs:
                for H, want in exp.items():
                    try:
                        ok, _ = mod.verify(cert["n"], [list(c) for c in cert["classes"]], H)
                    except Exception:
                        ok = False
                    if ok != (want == "ACCEPT"):
                        killed = True
                        break
                if killed:
                    break
            if not killed:
                survivors.append(name)
        self.assertEqual(survivors, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
