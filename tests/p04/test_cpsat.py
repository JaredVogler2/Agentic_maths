#!/usr/bin/env python3
"""Tests for src/p04/candidates.py and src/p04/cpsat_solver.py.

Run:  python3 tests/p04/test_cpsat.py            (unittest; pytest also works if installed)
      python3 -m unittest tests.p04.test_cpsat

All solver runs here write to a temporary ledger / candidate directory, never to
results/P04/.  The cross-check uses an independent definition-level DFS counter
(`dfs_covers` below) that shares no code with the solver or candidates module.
"""
import functools
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from ortools.sat.python import cp_model  # noqa: E402

from src.p04 import candidates as C  # noqa: E402
from src.p04 import cpsat_solver as S  # noqa: E402


# ---------------------------------------------------------------------------
# independent reference: definition-level DFS
# ---------------------------------------------------------------------------
def dfs_covers(n, H, limit=None):
    return [list(s) for s in _dfs_covers_cached(n, H, limit)]


@functools.lru_cache(maxsize=None)
def _dfs_covers_cached(n, H, limit=None):
    """All H-covers of [1, n], as sorted lists of (a, m) with a = least element in [1, n].

    Definition-level: the smallest uncovered x must be covered by some congruence
    x == r (mod m), m >= 2; that congruence covers *every* y in [1, n] with
    y == x (mod m); reject it if any such y is already covered, if m is used, or if
    it has < H points.  Each cover is produced exactly once (canonical order)."""
    covered = [False] * (n + 1)
    used = set()
    chosen = []
    out = []

    def rec():
        if limit is not None and len(out) >= limit:
            return
        x = next((i for i in range(1, n + 1) if not covered[i]), None)
        if x is None:
            out.append(sorted(chosen, key=lambda t: (t[1], t[0])))
            return
        for m in range(2, n + 1):
            if m in used:
                continue
            pts = [yv for yv in range(1, n + 1) if (yv - x) % m == 0]
            if len(pts) < H or any(covered[p] for p in pts):
                continue
            for p in pts:
                covered[p] = True
            used.add(m)
            chosen.append((pts[0], m))
            rec()
            chosen.pop()
            used.discard(m)
            for p in pts:
                covered[p] = False

    rec()
    return tuple(tuple(s) for s in out)


def mod_vector(n, sol):
    mod = [0] * (n + 1)
    for a, m in sol:
        for x in range(a, n + 1, m):
            mod[x] = m
    return mod[1:]


def reflect_solution(n, sol):
    out = []
    for a, m in sol:
        end = a + ((n - a) // m) * m
        out.append((n + 1 - end, m))
    return sorted(out, key=lambda t: (t[1], t[0]))


def enumerate_raw(n, mo, max_solutions=None):
    """Enumerate the solutions of the model *as built* (including symmetry constraints),
    bypassing enumerate_n's guard -- used only to test the symmetry encoding."""
    bm = S.build_model(n, mo)
    solver = cp_model.CpSolver()
    p = solver.parameters
    p.enumerate_all_solutions = True
    p.keep_all_feasible_solutions_in_presolve = True
    p.num_workers = 1
    p.symmetry_level = 0
    col = S._Collector(bm.y, bm.cands, max_solutions)
    code = solver.Solve(bm.model, col)
    assert code in (cp_model.OPTIMAL, cp_model.INFEASIBLE), solver.StatusName(code)
    return col.solutions


class TmpDirs:
    def __init__(self):
        self.td = tempfile.TemporaryDirectory(prefix="p04_cpsat_test_")
        self.ledger = Path(self.td.name) / "ledger.jsonl"
        self.cands = Path(self.td.name) / "cands"

    def close(self):
        self.td.cleanup()


# ---------------------------------------------------------------------------
# candidates
# ---------------------------------------------------------------------------
class TestCandidates(unittest.TestCase):
    def test_hits_formula(self):
        for n in range(1, 40):
            for m in range(1, 45):
                for a in range(1, m + 1):
                    brute = sum(1 for x in range(1, n + 1) if (x - a) % m == 0)
                    self.assertEqual(C.hits(a, m, n), brute, (a, m, n))
                    self.assertEqual(len(C.class_elements(a, m, n)), brute)

    def test_generate_complete_and_sound(self):
        for H in (2, 3, 4):
            for n in range(1, 45):
                got = C.generate_candidates(n, H)
                keys = [(c.a, c.m) for c in got]
                self.assertEqual(len(keys), len(set(keys)))
                self.assertEqual(keys, sorted(keys, key=lambda t: (t[1], t[0])))
                # brute force over residues r in [0, m) for every modulus 2..n
                ref = set()
                for m in range(2, n + 2):
                    for r in range(m):
                        pts = [x for x in range(1, n + 1) if x % m == r]
                        if len(pts) >= H:
                            ref.add((pts[0], m, tuple(pts)))
                self.assertEqual({(c.a, c.m, c.elems) for c in got}, ref, (n, H))
                for c in got:
                    self.assertTrue(1 <= c.a <= c.m and c.m >= 2)
                    self.assertGreaterEqual(c.hits, H)
                    self.assertEqual(c.elems, tuple(sorted(c.elems)))

    def test_filters(self):
        n = 40
        allc = C.generate_candidates(n, 3)
        self.assertEqual(max(c.m for c in allc), (n - 1) // 2)
        f = C.generate_candidates(n, 3, min_modulus=4)
        self.assertEqual(f, [c for c in allc if c.m >= 4])
        f = C.generate_candidates(n, 3, max_modulus=7)
        self.assertEqual(f, [c for c in allc if c.m <= 7])
        f = C.generate_candidates(n, 3, allowed_moduli=[5, 9, 100])
        self.assertEqual(f, [c for c in allc if c.m in (5, 9)])
        f = C.generate_candidates(n, 3, forbidden_moduli=[2, 3])
        self.assertEqual(f, [c for c in allc if c.m not in (2, 3)])
        self.assertEqual(C.generate_candidates(n, 3, min_modulus=1), allc)  # m = 1 never generated
        with self.assertRaises(ValueError):
            C.generate_candidates(n, 1)

    def test_reflection(self):
        for n in range(5, 40):
            cs = C.generate_candidates(n, 3)
            keys = {(c.a, c.m) for c in cs}
            for c in cs:
                r = C.reflect(c, n)
                self.assertEqual(r.m, c.m)
                self.assertEqual(r.hits, c.hits)
                self.assertEqual(set(r.elems), {n + 1 - x for x in c.elems})
                self.assertIn((r.a, r.m), keys)
                self.assertEqual(C.reflect(r, n), c)

    def test_prerequisites(self):
        self.assertEqual(S.small_lane_moduli(3), [2, 3])
        self.assertEqual(S.small_lane_moduli(5), [2, 3, 5])
        self.assertEqual(S.small_lane_prerequisites(80, 3), [26, 27, 40])
        self.assertEqual(S.small_lane_prerequisites(81, 3), [27, 40, 41])


# ---------------------------------------------------------------------------
# solver
# ---------------------------------------------------------------------------
class TestSolver(unittest.TestCase):
    def setUp(self):
        self.tmp = TmpDirs()

    def tearDown(self):
        self.tmp.close()

    def so(self, **kw):
        kw.setdefault("threads", 1)
        return S.SolverOptions(**kw)

    def test_dfs_reference_known_values(self):
        # sanity of the reference itself: statement data (task description / MPS 2009)
        self.assertIn(sorted([(3, 3), (4, 4), (2, 5), (5, 6), (1, 9)], key=lambda t: (t[1], t[0])),
                      dfs_covers(11, 2))
        self.assertIn(sorted([(3, 4), (4, 5), (6, 7), (8, 8), (1, 9), (2, 10), (5, 12)],
                             key=lambda t: (t[1], t[0])), dfs_covers(17, 2))
        for n in list(range(3, 11)) + list(range(12, 17)):
            self.assertEqual(dfs_covers(n, 2), [], n)

    def test_enumerate_counts_H2_match_dfs(self):
        counts = {}
        for n in range(3, 23):
            ref = dfs_covers(n, 2)
            r = S.enumerate_n(n, S.ModelOptions(min_hits=2), self.so(), ledger=self.tmp.ledger,
                              cand_dir=self.tmp.cands)
            self.assertTrue(r["complete"])
            self.assertEqual(r["count"], len(ref), n)
            self.assertEqual({tuple(s) for s in r["solutions"]}, {tuple(s) for s in ref}, n)
            self.assertEqual(r["status"], "SAT" if ref else "UNSAT")
            counts[n] = len(ref)
        # reflection maps covers to covers: the solution set is closed under reflection
        for n in (11, 17, 20, 22):
            sols = {tuple(s) for s in dfs_covers(n, 2)}
            for s in sols:
                self.assertIn(tuple(reflect_solution(n, s)), sols)
        # compare with the verifier agent's brute-force table when it exists
        bf = REPO / "data" / "p04" / "bruteforce_counts.json"
        if bf.exists():
            table = load_bruteforce_counts(bf)
            compared = 0
            for (H, n), cnt in table.items():
                if H == 2 and n in counts:
                    self.assertEqual(counts[n], cnt, f"bruteforce_counts.json disagrees at n={n}")
                    compared += 1
            self.assertGreater(compared, 0, "bruteforce_counts.json present but no H=2 rows parsed")

    def test_enumerate_H3_small_is_empty(self):
        for n in range(1, 31):
            self.assertEqual(dfs_covers(n, 3), [], n)
            r = S.enumerate_n(n, S.ModelOptions(min_hits=3), self.so(), ledger=self.tmp.ledger,
                              cand_dir=self.tmp.cands)
            self.assertEqual((r["status"], r["count"], r["complete"]), ("UNSAT", 0, True), n)

    def test_encodings_and_redundant_preserve_solution_sets(self):
        variants = [
            dict(cover_encoding="linear"),
            dict(modulus_encoding="linear"),
            dict(redundant=("hits", "count")),
            dict(redundant=("prefix", "suffix")),
            dict(redundant=("hits", "count", "prefix", "suffix"), cover_encoding="linear"),
            dict(strategy="start_order"),
            dict(redundant=("used", "starts")),
        ]
        for n in (11, 17, 19, 21):
            ref = {tuple(s) for s in dfs_covers(n, 2)}
            for v in variants:
                r = S.enumerate_n(n, S.ModelOptions(min_hits=2, **v), self.so(), ledger=self.tmp.ledger,
                                  cand_dir=self.tmp.cands)
                self.assertEqual({tuple(s) for s in r["solutions"]}, ref, (n, v))

    def test_symmetry_encoding_exact(self):
        """The lex-leader keeps exactly the covers with mod(1..d) <=_lex mod(n..n-d+1), and
        every cover or its reflection is kept (so SAT/UNSAT is preserved)."""
        for n in (11, 17, 18, 19, 20, 21):
            allsols = [tuple(s) for s in dfs_covers(n, 2)]
            for depth in (1, 2, 3, 5):
                kept = {tuple(s) for s in enumerate_raw(
                    n, S.ModelOptions(min_hits=2, symmetry=True, symmetry_depth=depth))}
                expect = set()
                for s in allsols:
                    v = mod_vector(n, s)
                    d = min(depth, n // 2)
                    if v[:d] <= v[::-1][:d]:
                        expect.add(s)
                self.assertEqual(kept, expect, (n, depth))
                for s in allsols:
                    self.assertTrue(s in kept or tuple(reflect_solution(n, s)) in kept, (n, depth, s))

    def test_symmetry_decision_agrees(self):
        for n in range(8, 31):
            base = S.solve_n(n, S.ModelOptions(min_hits=2), self.so(), ledger=self.tmp.ledger,
                             cand_dir=self.tmp.cands)
            sym = S.solve_n(n, S.ModelOptions(min_hits=2, symmetry=True, symmetry_depth=3), self.so(),
                            ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
            self.assertEqual(base["status"], sym["status"], n)
            self.assertEqual(base["status"] == "SAT", bool(dfs_covers(n, 2, limit=1)), n)

    def test_sat_writes_verified_certificate_and_ledger(self):
        r = S.solve_n(17, S.ModelOptions(min_hits=2), self.so(), ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
        self.assertEqual(r["status"], "SAT")
        self.assertTrue(r["verifier_output"].startswith("ACCEPT"))
        cert = json.loads(Path(r["certificate"]).read_text())
        self.assertEqual(cert["n"], 17)
        self.assertEqual(sorted(map(tuple, cert["classes"])), sorted(r["classes"]))
        lines = [json.loads(l) for l in self.tmp.ledger.read_text().splitlines()]
        self.assertEqual(set(lines[-1].keys()), {"n", "min_hits", "solver", "status", "seconds", "threads",
                                                 "params", "note"})
        self.assertEqual(lines[-1]["status"], "SAT")
        # H=3 at n=40: CP-SAT must prove infeasible
        r = S.solve_n(40, S.ModelOptions(min_hits=3), self.so(threads=2), ledger=self.tmp.ledger,
                      cand_dir=self.tmp.cands)
        self.assertEqual(r["status"], "UNSAT")

    def test_verifier_rejection_is_error(self):
        # mutate a valid certificate on disk and make sure the subprocess verifier rejects it
        path = S.write_certificate(11, [(3, 3), (4, 4), (2, 5), (5, 6), (1, 9)], 2, "test", self.tmp.cands)
        ok, out = S.verify_certificate_subprocess(path, 2)
        self.assertTrue(ok, out)
        ok, out = S.verify_certificate_subprocess(path, 3)
        self.assertFalse(ok)
        bad = S.write_certificate(11, [(3, 3), (4, 4), (2, 5), (5, 6), (1, 10)], 2, "mut", self.tmp.cands)
        ok, out = S.verify_certificate_subprocess(bad, 2)
        self.assertFalse(ok)

    def test_exclude_small_lanes_guard(self):
        mo = S.ModelOptions(min_hits=3, exclude_small_lanes=True)
        with self.assertRaises(RuntimeError):
            S.solve_n(30, mo, self.so(), ledger=self.tmp.ledger, cand_dir=self.tmp.cands, known_unsat=set())
        with self.assertRaises(ValueError):
            S.build_model(20, S.ModelOptions(min_hits=2, exclude_small_lanes=True))
        # an upward sweep from 1 establishes its own prerequisites
        res = S.sweep(1, 30, mo, self.so(), ledger=self.tmp.ledger, cand_dir=self.tmp.cands, printer=lambda r: None)
        self.assertTrue(all(r["status"] == "UNSAT" for r in res))
        bm = S.build_model(30, mo)
        self.assertTrue(all(c.m not in (2, 3) for c in bm.cands))
        # enumeration refuses restricted models
        with self.assertRaises(ValueError):
            S.enumerate_n(20, S.ModelOptions(min_hits=2, symmetry=True), self.so(), ledger=self.tmp.ledger)

    def test_lane_lemma_on_known_covers(self):
        """Empirical check of the lemma behind --exclude-small-lanes on all H=2 covers, n<=22:
        (i) |B| >= m/g  =>  a != b (mod g);  (ii) if modulus 2 is used (and H >= 2 = p), all other
        moduli are even and the other parity lane restricts to an H-cover of the lane length."""
        from math import gcd
        ver = S.verifier_module()
        seen_mod2 = 0
        for n in range(3, 23):
            for sol in dfs_covers(n, 2):
                for (a, m) in sol:
                    for (b, m2) in sol:
                        if (a, m) == (b, m2):
                            continue
                        g = gcd(m, m2)
                        size_b = len(range(b, n + 1, m2))
                        if size_b >= m // g:
                            self.assertNotEqual(a % g, b % g, (n, sol, (a, m), (b, m2)))
                if any(m == 2 for _, m in sol):
                    seen_mod2 += 1
                    a2 = next(a for a, m in sol if m == 2)
                    others = [(b, m2) for b, m2 in sol if m2 != 2]
                    self.assertTrue(all(m2 % 2 == 0 for _, m2 in others))
                    r = 3 - a2  # the other lane: {r, r+2, ...}
                    L = len(range(r, n + 1, 2))
                    lane = [((b - r) // 2 + 1, m2 // 2) for b, m2 in others]
                    ok, reasons = ver.verify(L, [list(t) for t in lane], 2)
                    self.assertTrue(ok, (n, sol, lane, reasons[:3]))
        self.assertGreater(seen_mod2, 0)

    def test_cubes_partition_solutions(self):
        for n in (17, 20, 22):
            allsols = {tuple(s) for s in dfs_covers(n, 2)}
            union = set()
            for m1 in range(2, n):
                sols = {tuple(s) for s in enumerate_raw(n, S.ModelOptions(min_hits=2, first_modulus=m1))}
                self.assertTrue(union.isdisjoint(sols))
                union |= sols
            self.assertEqual(union, allsols)
        r = S.solve_n(30, S.ModelOptions(min_hits=3, first_modulus=5), self.so(), ledger=self.tmp.ledger,
                      cand_dir=self.tmp.cands)
        self.assertEqual(r["status"], "UNKNOWN")  # a cube alone never yields UNSAT for n
        self.assertIn("PARTIAL", r["note"])


class TestDriver(unittest.TestCase):
    def setUp(self):
        self.tmp = TmpDirs()

    def tearDown(self):
        self.tmp.close()

    def test_split_agrees_with_reference(self):
        so = S.SolverOptions(threads=1)
        for n in range(8, 25):
            r = S.solve_n_split(n, S.ModelOptions(min_hits=2), so, jobs=1, ledger=self.tmp.ledger,
                                cand_dir=self.tmp.cands)
            self.assertEqual(r["status"], "SAT" if dfs_covers(n, 2, limit=1) else "UNSAT", n)
            if r["status"] == "SAT":
                self.assertTrue(r["verifier_output"].startswith("ACCEPT"))
        r = S.solve_n_split(45, S.ModelOptions(min_hits=3), so, jobs=2, ledger=self.tmp.ledger,
                            cand_dir=self.tmp.cands)
        self.assertEqual(r["status"], "UNSAT")
        self.assertEqual(r["stats"]["cubes"], len(S.first_modulus_cubes(45, S.ModelOptions(min_hits=3))))
        # a time-limited split that cannot finish is UNKNOWN, never UNSAT
        r = S.solve_n_split(60, S.ModelOptions(min_hits=3), S.SolverOptions(threads=1, time_limit=1e-4),
                            jobs=1, ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
        self.assertIn(r["status"], ("UNKNOWN", "UNSAT"))
        last = json.loads(self.tmp.ledger.read_text().splitlines()[-1])
        self.assertEqual(last["solver"], "cpsat_v1_split")

    def test_restricted_runs_are_marked_and_not_trusted(self):
        so = S.SolverOptions(threads=1)
        S.solve_n(20, S.ModelOptions(min_hits=2, min_modulus=4), so, ledger=self.tmp.ledger,
                  cand_dir=self.tmp.cands)
        S.solve_n(12, S.ModelOptions(min_hits=2), so, ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
        S.solve_n(30, S.ModelOptions(min_hits=3, first_modulus=4), so, ledger=self.tmp.ledger,
                  cand_dir=self.tmp.cands)
        S.enumerate_n(13, S.ModelOptions(min_hits=2), so, ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
        S.enumerate_n(14, S.ModelOptions(min_hits=2, max_modulus=5), so, ledger=self.tmp.ledger,
                      cand_dir=self.tmp.cands)
        S.solve_n(31, S.ModelOptions(min_hits=3), so, ledger=self.tmp.ledger, cand_dir=self.tmp.cands)
        recs = [json.loads(l) for l in self.tmp.ledger.read_text().splitlines()]
        self.assertEqual(recs[0]["solver"], "cpsat_v1_restricted")
        self.assertIn("RESTRICTED", recs[0]["note"])
        self.assertEqual(recs[4]["solver"], "cpsat_v1_enumerate_restricted")
        with open(self.tmp.ledger, "a") as fh:  # foreign solver lines are ignored
            fh.write(json.dumps({"n": 99, "min_hits": 2, "solver": "other", "status": "UNSAT"}) + "\n")
            fh.write("not json\n")
        self.assertEqual(S.ledger_unsat_set(self.tmp.ledger, 2), {12, 13})
        self.assertEqual(S.ledger_unsat_set(self.tmp.ledger, 3), {31})

    def test_resume_sweep(self):
        so = S.SolverOptions(threads=1)
        mo = S.ModelOptions(min_hits=3, exclude_small_lanes=True)
        S.sweep(1, 20, S.ModelOptions(min_hits=3), so, ledger=self.tmp.ledger, cand_dir=self.tmp.cands,
                printer=lambda r: None)
        res = S.sweep(15, 35, mo, so, ledger=self.tmp.ledger, cand_dir=self.tmp.cands, printer=lambda r: None,
                      resume=True)
        self.assertEqual([r["n"] for r in res], list(range(21, 36)))
        self.assertTrue(all(r["status"] == "UNSAT" for r in res))
        recs = [json.loads(l) for l in self.tmp.ledger.read_text().splitlines()]
        self.assertTrue(all(r["params"]["model"]["exclude_small_lanes"] for r in recs[-15:]))

    def test_param_merge(self):
        so = S.SolverOptions(threads=1, cpsat_params={"linearization_level": "2", "subsolvers": "no_lp",
                                                      "search_branching": "FIXED_SEARCH"})
        p = S.configure_solver(so, S.ModelOptions()).parameters
        self.assertEqual(p.linearization_level, 2)
        self.assertEqual(list(p.subsolvers), ["no_lp"])
        with self.assertRaises(ValueError):
            S.configure_solver(S.SolverOptions(cpsat_params={"no_such_param": "1"}), S.ModelOptions())
        # enumeration forces the completeness-preserving settings
        p = S.configure_solver(S.SolverOptions(threads=4), S.ModelOptions(), enumerate_all=True).parameters
        self.assertTrue(p.enumerate_all_solutions and p.keep_all_feasible_solutions_in_presolve)
        self.assertEqual((p.num_workers, p.symmetry_level), (1, 0))


def load_bruteforce_counts(path):
    """Tolerant loader for data/p04/bruteforce_counts.json -> {(H, n): count}."""
    data = json.loads(Path(path).read_text())
    out = {}

    def add(H, n, c):
        try:
            out[(int(H), int(n))] = int(c)
        except (TypeError, ValueError):
            pass

    def add_rec(rec, H_default=2):
        if not (isinstance(rec, dict) and "n" in rec and rec.get("count") is not None):
            return
        if rec.get("finished") is False or rec.get("complete") is False:
            return  # partial counts are not comparable
        add(rec.get("min_hits", rec.get("H", H_default)), rec["n"], rec["count"])

    if isinstance(data, dict) and isinstance(data.get("tables"), dict):
        # format written by tests/p04/bruteforce_count.py: {"tables": {"2": [{n, H, count, finished}, ...]}}
        for hk, recs in data["tables"].items():
            for rec in recs if isinstance(recs, list) else []:
                add_rec(rec, hk)
    elif isinstance(data, list):
        for rec in data:
            add_rec(rec)
    elif isinstance(data, dict):
        recs = data.get("records") or data.get("counts") or data
        if isinstance(recs, list):
            for rec in recs:
                if isinstance(rec, dict) and "n" in rec and "count" in rec:
                    add(rec.get("min_hits", rec.get("H", 2)), rec["n"], rec["count"])
        elif isinstance(recs, dict):
            for hk, table in recs.items():
                hk_digits = "".join(ch for ch in str(hk) if ch.isdigit())
                if isinstance(table, dict) and hk_digits:
                    for nk, c in table.items():
                        if isinstance(c, dict):
                            c = c.get("count")
                        add(hk_digits, nk, c)
    return out


if __name__ == "__main__":
    unittest.main(verbosity=2)
