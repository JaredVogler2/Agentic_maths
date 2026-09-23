#!/usr/bin/env python3
"""Tests for src/p04/sat_solver.py (independent SAT/CNF formulation of P04).

Plain unittest (no pytest needed):   python3 tests/p04/test_sat.py
Single-threaded, ~1 minute.  Writes only to temporary directories (the ledger
used by the CLI tests is a temporary file; proofs go to a temporary dir).
"""
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src" / "p04"))

import sat_solver as S  # noqa: E402

# Known H = 2 cover counts (no symmetry breaking), agreed by bruteforce_count.py,
# cpsat_v1_enumerate and dlx.c/inc in results/P04/ledger.jsonl.
H2_COUNTS = {11: 2, 17: 4, 18: 6, 19: 18, 20: 14, 21: 26, 22: 84, 23: 88, 24: 46}
H2_UNSAT = set(range(3, 11)) | set(range(12, 17))


def brute_classes(n, H):
    """Definition-level enumeration: every congruence x == r (mod m), 2 <= m <= n+1,
    0 <= r < m, with >= H points in [1, n]; named by (least element, m)."""
    out = set()
    for m in range(2, n + 2):
        for r in range(m):
            pts = [x for x in range(1, n + 1) if (x - r) % m == 0]
            if len(pts) >= H:
                out.add((pts[0], m, tuple(pts)))
    return out


def reflect(n, cover):
    res = []
    for a, m in cover:
        end = a + ((n - a) // m) * m
        res.append((n + 1 - end, m))
    return tuple(sorted(res, key=lambda c: (c[1], c[0])))


class TestClasses(unittest.TestCase):
    def test_enumeration_matches_definition(self):
        for H in (2, 3, 4):
            for n in range(1, 31):
                got = set(S.enumerate_classes(n, H)) if (n >= 1) else set()
                self.assertEqual(got, brute_classes(n, H), (n, H))

    def test_exclusions(self):
        cl = S.enumerate_classes(40, 3, min_modulus=4, exclude_moduli=[5, 7])
        ms = {m for _, m, _ in cl}
        self.assertTrue(ms and min(ms) >= 4 and 5 not in ms and 7 not in ms)

    def test_bad_H(self):
        with self.assertRaises(ValueError):
            S.enumerate_classes(10, 1)


class TestCNF(unittest.TestCase):
    def test_h2_pattern(self):
        for n in range(3, 31):
            r = S.solve_instance(n, 2)
            expect = "UNSAT" if n in H2_UNSAT else "SAT"
            self.assertEqual(r["status"], expect, n)
            if expect == "SAT":
                self.assertTrue(r["verified"])
                ok, _ = S.verify_classes(n, [tuple(c) for c in r["certificate"]["classes"]], 2)
                self.assertTrue(ok)

    def test_h2_counts_two_encodings_two_solvers(self):
        for n, c in H2_COUNTS.items():
            self.assertEqual(S.count_solutions(n, 2, "glucose4", "pairwise", "pairwise")[0], c, n)
        for n in (11, 17, 19, 22):
            self.assertEqual(S.count_solutions(n, 2, "cadical153", "seqcounter", "ladder")[0], H2_COUNTS[n], n)
            self.assertEqual(S.count_solutions(n, 2, "glucose4", "bitwise", "totalizer")[0], H2_COUNTS[n], n)

    def test_all_encodings_agree(self):
        for eo in S.EO_ENCODINGS:
            for n, H in ((11, 2), (16, 2), (17, 2), (40, 3), (52, 3)):
                amo = eo if eo != "pairwise" else "seqcounter"
                r = S.solve_instance(n, H, eo=eo, amo=amo)
                expect = "SAT" if (H == 2 and n not in H2_UNSAT) else "UNSAT"
                self.assertEqual(r["status"], expect, (eo, n, H))
            self.assertEqual(S.count_solutions(19, 2, "glucose4", eo, "pairwise")[0], 18, eo)

    def test_h3_small_unsat_two_solvers(self):
        for n in range(1, 51):
            for solver in ("cadical153", "glucose4"):
                if n > 40 and solver == "glucose4":
                    continue
                self.assertEqual(S.solve_instance(n, 3, solver=solver)["status"], "UNSAT", (n, solver))

    def test_h3_h4_small_bruteforce_agrees(self):
        # exhaustive exact-cover DFS straight from brute_classes (independent of the CNF)
        def exists(n, H):
            cls = sorted(brute_classes(n, H), key=lambda c: c[0])
            by_first = {}
            for a, m, pts in cls:
                for x in pts:
                    by_first.setdefault(x, []).append((a, m, pts))

            def dfs(covered, used):
                x = next((y for y in range(1, n + 1) if y not in covered), None)
                if x is None:
                    return True
                for a, m, pts in by_first.get(x, []):
                    if m in used or any(p in covered for p in pts):
                        continue
                    if dfs(covered | set(pts), used | {m}):
                        return True
                return False
            return dfs(frozenset(), frozenset())
        for H in (2, 3):
            for n in range(2, 27 if H == 2 else 34):
                expect = "SAT" if exists(n, H) else "UNSAT"
                self.assertEqual(S.solve_instance(n, H)["status"], expect, (n, H))

    def test_symmetry_keeps_one_per_orbit(self):
        for n in (11, 17, 19, 22, 23):
            total, sols = S.count_solutions(n, 2)
            allsols = {tuple(s) for s in sols}
            self.assertTrue(all(reflect(n, s) in allsols for s in allsols))  # reflection is a symmetry
            pal = sum(1 for s in allsols if reflect(n, s) == s)
            orbits = (total + pal) // 2
            for d in (1, 2, 3, n // 2):
                cd, sd = S.count_solutions(n, 2, sym_depth=d)
                kept = {tuple(s) for s in sd}
                self.assertTrue(kept <= allsols)
                self.assertTrue(all(s in kept or reflect(n, s) in kept for s in allsols), (n, d))
                self.assertGreaterEqual(cd, orbits)
                if d == n // 2:
                    self.assertEqual(cd, orbits, n)  # full lex-leader: exactly one per orbit

    def test_symmetry_same_status(self):
        for n in range(3, 31):
            a = S.solve_instance(n, 2)["status"]
            b = S.solve_instance(n, 2, sym_depth=n)["status"]
            self.assertEqual(a, b, n)

    def test_dimacs_roundtrip_and_hash(self):
        inst = S.build_cnf(30, 3, sym_depth=3)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.cnf"
            inst.write_dimacs(p)
            clauses, header, mapping = [], None, {}
            for line in p.read_text().splitlines():
                if line.startswith("c v "):
                    _, _, v, a, m = line.split()
                    mapping[int(v)] = (int(a), int(m))
                elif line.startswith("p cnf"):
                    header = tuple(map(int, line.split()[2:]))
                elif line and not line.startswith("c"):
                    lits = list(map(int, line.split()))
                    self.assertEqual(lits[-1], 0)
                    clauses.append(lits[:-1])
            self.assertEqual(header, (inst.nvars, len(inst.clauses)))
            self.assertEqual(clauses, inst.clauses)
            self.assertEqual(mapping, {i + 1: (a, m) for i, (a, m, _) in enumerate(inst.classes)})
        self.assertEqual(inst.sha256(), S.build_cnf(30, 3, sym_depth=3).sha256())

    def test_uncovered_point_is_unsat(self):
        # n = 2, H = 2: no class with 2 hits and m >= 2 contains ... (m=2 needs n>=3)
        r = S.solve_instance(2, 2)
        self.assertEqual(r["status"], "UNSAT")
        self.assertTrue(r["cnf"]["uncovered_points"])

    def test_limits_give_unknown(self):
        r = S.solve_instance(84, 3, conflict_limit=50)
        self.assertEqual(r["status"], "UNKNOWN")
        r = S.solve_with_limit(1.0, n=96, H=3)
        self.assertEqual(r["status"], "UNKNOWN")


class TestProofs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_real_proofs_verify(self):
        for solver in ("cadical153", "cadical195", "glucose4"):
            for n in (30, 50, 60):
                r = S.solve_instance(n, 3, solver=solver, check_proof=True, proof_dir=self.dir)
                self.assertEqual(r["status"], "UNSAT")
                self.assertGreater(r["proof"]["bytes"], 0)
                self.assertEqual(r["proof_check"]["result"], "VERIFIED", (solver, n, r["proof_check"]))

    def test_proof_with_symmetry_breaking_verifies(self):
        r = S.solve_instance(56, 3, sym_depth=28, check_proof=True, proof_dir=self.dir)
        self.assertEqual(r["proof_check"]["result"], "VERIFIED")

    def _write(self, name, text):
        p = self.dir / name
        p.write_text(text)
        return p

    def test_checker_rejects_bad_proofs(self):
        # an UNSAT instance and its genuine proof
        r = S.solve_instance(50, 3, solver="glucose4", check_proof=True, proof_dir=self.dir)
        cnf, proof = Path(r["cnf"]["path"]), Path(r["proof"]["path"])
        lines = proof.read_text().splitlines()
        # (a) truncated proof: never VERIFIED
        tp = self._write("trunc.txt", "\n".join(lines[: len(lines) // 2]) + "\n")
        self.assertNotEqual(S.check_drat(cnf, tp)["result"], "VERIFIED")
        # (b) bare empty clause: FAILED (formula is not refutable by unit propagation)
        ep = self._write("empty.txt", "0\n")
        self.assertEqual(S.check_drat(cnf, ep)["result"], "FAILED")
        # (c) genuine proof against a satisfiable weakening: never VERIFIED
        sat_inst = S.build_cnf(50, 2)   # H = 2, n = 50 is satisfiable ...
        # ... but make it share variable numbering size-wise; any proof must fail on it
        sp = self.dir / "sat.cnf"
        sat_inst.write_dimacs(sp)
        self.assertNotEqual(S.check_drat(sp, proof)["result"], "VERIFIED")
        self.assertNotEqual(S.check_drat(sp, ep)["result"], "VERIFIED")
        # (d) random lemma deletions / literal flips never turn a satisfiable
        #     formula into VERIFIED, and on the UNSAT formula a corrupted proof
        #     is either still valid or rejected (never crashes)
        rng = random.Random(4)
        for t in range(10):
            mut = list(lines)
            i = rng.randrange(len(mut))
            toks = mut[i].split()
            if toks[0] != "d" and len(toks) > 2:
                j = rng.randrange(len(toks) - 1)
                toks[j] = str(-int(toks[j]))
                mut[i] = " ".join(toks)
            else:
                del mut[i]
            mp = self._write(f"mut{t}.txt", "\n".join(mut) + "\n")
            self.assertIn(S.check_drat(cnf, mp)["result"], ("VERIFIED", "FAILED", "NOT VERIFIED"))
            self.assertNotEqual(S.check_drat(sp, mp)["result"], "VERIFIED")

    def test_checker_rat_semantics(self):
        f = self._write("rat.cnf", "p cnf 2 1\n1 2 0\n")
        ok = self._write("rat_ok.txt", "3 0\n")             # RAT: no clause contains -3
        self.assertEqual(S.check_drat(f, ok)["result"], "NOT VERIFIED")  # valid, but no refutation
        bad = self._write("rat_bad.txt", "3 0\n-3 0\n0\n")  # -3 is neither RUP nor RAT after (3)
        res = S.check_drat(f, bad)
        self.assertEqual(res["result"], "FAILED")
        self.assertIn("lemma 2", res.get("detail", ""))
        # a real UNSAT formula needing only RUP, plus a deletion of a root-satisfied clause
        g = self._write("xor.cnf", "p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n")
        pr = self._write("xor.txt", "2 0\nd 1 2 0\n0\n")
        self.assertEqual(S.check_drat(g, pr)["result"], "VERIFIED")

    def test_checker_binary_format(self):
        # hand-made binary DRAT for the xor formula: add (2), delete (1 2), add ()
        g = self._write("xor2.cnf", "p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n")
        enc = lambda lit: bytes([2 * abs(lit) + (1 if lit < 0 else 0)])  # small vars: 1-byte varints
        data = b"a" + enc(2) + b"\x00" + b"d" + enc(1) + enc(2) + b"\x00" + b"a\x00"
        p = self.dir / "xor2.drat"
        p.write_bytes(data)
        self.assertEqual(S.check_drat(g, p)["result"], "VERIFIED")
        # on the satisfiable formula (1 v 2) the lemma (-1) is neither RUP nor RAT
        f = self._write("one.cnf", "p cnf 2 1\n1 2 0\n")
        p.write_bytes(b"a" + enc(-1) + b"\x00" + b"a\x00")
        self.assertEqual(S.check_drat(f, p)["result"], "FAILED")
        p.write_bytes(b"a" + enc(1) + enc(2) + b"\x00")  # a copy of the clause: valid, no refutation
        self.assertEqual(S.check_drat(f, p)["result"], "NOT VERIFIED")


class TestCubes(unittest.TestCase):
    def test_cube_tree_partitions_solutions(self):
        # every cover contains exactly one leaf cube and no dead cube
        for n in (17, 19, 22):
            inst = S.build_cnf(n, 2)
            _, sols = S.count_solutions(n, 2)
            var = {(a, m): i + 1 for i, (a, m, _) in enumerate(inst.classes)}
            for depth in (1, 2, 3, 5):
                leaves, dead, internal = S.cube_tree(inst, depth)
                self.assertEqual(internal[-1], [])  # root last (post-order)
                for sol in sols:
                    vs = {var[c] for c in sol}
                    self.assertEqual(sum(1 for c in leaves if set(c) <= vs), 1, (n, depth, sol))
                    self.assertFalse(any(set(c) <= vs for c in dead))

    def test_cnc_agrees_with_plain(self):
        for n in range(3, 31):
            for d in (1, 3):
                r = S.solve_instance(n, 2, cnc_depth=d)
                self.assertEqual(r["status"], "UNSAT" if n in H2_UNSAT else "SAT", (n, d))
                if r["status"] == "SAT":
                    self.assertTrue(r["verified"])
        for n in range(5, 51, 5):
            self.assertEqual(S.solve_instance(n, 3, cnc_depth=3)["status"], "UNSAT", n)

    def test_cnc_proofs_verify(self):
        with tempfile.TemporaryDirectory() as d:
            for n, sym in ((12, 0), (16, 8), (48, 0), (60, 30)):
                H = 2 if n < 20 else 3
                r = S.solve_instance(n, H, sym_depth=sym, cnc_depth=3, check_proof=True, proof_dir=Path(d))
                self.assertEqual(r["status"], "UNSAT")
                self.assertEqual(r["proof_check"]["result"], "VERIFIED", (n, r["proof_check"]))
                self.assertGreater(r["proof"]["inserted_lemmas"], 0)
            # a proof with the stitched lemmas removed must not verify
            r = S.solve_instance(48, 3, cnc_depth=3, proof=True, proof_dir=Path(d))
            leaves, dead, internal = S.cube_tree(S.build_cnf(48, 3), 3)
            tail = sum(len(S._binary_drat_add([-v for v in c])) for c in dead + internal)
            data = Path(r["proof"]["path"]).read_bytes()
            bad = Path(d) / "no_tail.drat"
            bad.write_bytes(data[: len(data) - tail])  # drop the dead-cube and inner-node lemmas
            self.assertEqual(S.check_drat(r["cnf"]["path"], bad)["result"], "NOT VERIFIED")
            good = Path(d) / "tail_only.drat"
            good.write_bytes(data)
            self.assertEqual(S.check_drat(r["cnf"]["path"], good)["result"], "VERIFIED")
        with self.assertRaises(ValueError):
            S.solve_instance(30, 3, solver="glucose4", cnc_depth=2, proof=True)
        with self.assertRaises(ValueError):
            S.solve_instance(30, 3, eo="seqcounter", cnc_depth=2)

    def test_point1_cubes(self):
        r = S.solve_cubes(40, 3, jobs=1, check_proof=True, proof_dir=None, keep_proof=False)
        self.assertEqual(r["status"], "UNSAT")
        self.assertEqual(r["num_cubes"], len(r["cubes"]))
        self.assertEqual(r["proof_check"]["result"], "VERIFIED")
        r = S.solve_cubes(17, 2, jobs=1)
        self.assertEqual(r["status"], "SAT")
        self.assertTrue(r["verified"])


class TestCLI(unittest.TestCase):
    def test_cli_solve_and_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = Path(d) / "ledger.jsonl"
            cmd = [sys.executable, str(REPO / "src" / "p04" / "sat_solver.py"), "solve", "--n", "11", "17", "40",
                   "--H", "2", "--ledger", str(ledger)]
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            self.assertEqual(p.returncode, 0, p.stderr)
            cmd = [sys.executable, str(REPO / "src" / "p04" / "sat_solver.py"), "solve", "--n", "45",
                   "--H", "3", "--check-proof", "--time-limit", "120", "--ledger", str(ledger)]
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                               env=dict(os.environ, P04_SAT_SCRATCH=d))
            self.assertEqual(p.returncode, 0, p.stderr)
            recs = [json.loads(l) for l in ledger.read_text().splitlines()]
            self.assertEqual([r["n"] for r in recs], [11, 17, 40, 45])
            self.assertEqual([r["status"] for r in recs], ["SAT", "SAT", "SAT", "UNSAT"])
            for r in recs:
                for k in ("n", "min_hits", "solver", "status", "seconds", "threads", "params", "note"):
                    self.assertIn(k, r)
                self.assertTrue(r["solver"].startswith("sat_cnf_v1/"))
            for r in recs[:3]:
                c = r["params"]["certificate"]
                ok, _ = S.verify_classes(c["n"], [tuple(x) for x in c["classes"]], 2)
                self.assertTrue(ok and r["params"]["verified"])
            self.assertEqual(recs[3]["params"]["proof_check"]["result"], "VERIFIED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
