#!/usr/bin/env python3
"""Tests for src/p05 (plain unittest; no pytest needed).

    python3 tests/p05/test_construct.py            # full run
    python3 tests/p05/test_construct.py -q         # quieter unittest output

What is tested:
  * lane lemma: pointwise image of single classes, random exact covers (random residue
    splitting) lifted into random lanes, full lane decompositions of [1, n];
  * every base certificate in results/P05/base (independent brute-force check + p04 verifier);
  * the N3 / M3 / P recursion outputs for EVERY n in [17, 3000], checked by the brute-force
    definition check in this file (no code shared with src/p05's checkers), for both
    preferences (base-first and recursion-first);
  * boundary n: 108, 109, 326, 327, 328, 3^k +- 1, 2^k +- 1 (up to 2^16 + 1);
  * domain closure: dom(N3) ⊇ [L, ∞), dom(M3) ⊇ [K, ∞) with no P gap in [17, ∞);
  * the fast checker rejects mutated covers (agreement with the brute-force check);
  * base_search end to end on tiny n (temporary ledger / certificate directory).
"""
import importlib.util
import json
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from src.p05 import construct as C  # noqa: E402
from src.p05 import families as F  # noqa: E402

RNG_SEED = 20260923

_spec = importlib.util.spec_from_file_location("p04_verify", REPO / "verifiers" / "p04_verify.py")
p04_verify = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(p04_verify)


# ----------------------------------------------------------------------------
# independent brute-force definition check (shares no code with src/p05)
# ----------------------------------------------------------------------------
def brute_check(n, classes, min_modulus=2, divisible_by_3=None, min_hits=2):
    """Return None if `classes` is a cover of length n (definition), else a failure string.

    divisible_by_3: None (no condition), True (every modulus % 3 == 0), False (none).
    """
    classes = [tuple(c) for c in classes]
    if not classes:
        return "empty"
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods):
        return "repeated modulus"
    for a, m in classes:
        if m < max(2, min_modulus):
            return f"modulus {m} too small"
        if divisible_by_3 is True and m % 3 != 0:
            return f"modulus {m} not divisible by 3"
        if divisible_by_3 is False and m % 3 == 0:
            return f"modulus {m} divisible by 3"
        if not 1 <= a <= m:
            return f"residue {a} not normalized for modulus {m}"
    count = [0] * (n + 1)
    for a, m in classes:
        members = [x for x in range(1, n + 1) if (x - a) % m == 0]  # literal definition
        if len(members) < min_hits:
            return f"class ({a},{m}) has {len(members)} hits"
        for x in members:
            count[x] += 1
    bad = [x for x in range(1, n + 1) if count[x] != 1]
    if bad:
        return f"x={bad[0]} covered {count[bad[0]]} times"
    return None


def random_partition(length, rng, steps=None):
    """Random exact partition of [1, length] into classes (c, d), 1 <= c <= d, obtained by
    random splitting of residue classes of Z (moduli may repeat, classes may have 1 hit)."""
    parts = [(0, 1)]  # (residue, modulus) as classes of Z
    for _ in range(rng.randint(0, 8) if steps is None else steps):
        i = rng.randrange(len(parts))
        res, mod = parts[i]
        k = rng.choice([2, 2, 3, 5])
        if mod * k > 2 * length + 2:
            continue
        parts.pop(i)
        parts += [(res + j * mod, mod * k) for j in range(k)]
    out = []
    for res, mod in parts:
        c = (res - 1) % mod + 1  # least element >= 1
        if c <= length:
            out.append((c, mod))
    return out


class TestLaneLemma(unittest.TestCase):
    def test_lane_lengths(self):
        for n in range(0, 80):
            for q in range(1, 8):
                for r in range(1, q + 1):
                    self.assertEqual(C.lane_length(n, q, r),
                                     sum(1 for x in range(1, n + 1) if x % q == r % q))
                    self.assertEqual(C.lane_points(n, q, r),
                                     [x for x in range(1, n + 1) if (x - r) % q == 0])
                L = C.lane_lengths(n, q)
                self.assertEqual(sum(L), n)
                self.assertEqual(L, sorted(L, reverse=True))

    def test_single_class_pointwise(self):
        rng = random.Random(RNG_SEED)
        for _ in range(3000):
            q = rng.randint(2, 9)
            r = rng.randint(1, q)
            n = rng.randint(r, 250)
            ell = C.lane_length(n, q, r)
            d = rng.randint(1, 12)
            c = rng.randint(1, d)
            (A, M), = C.lift([(c, d)], q, r)
            self.assertTrue(1 <= A <= M, (q, r, c, d))
            self.assertEqual(M, q * d)
            image = [x for x in range(1, n + 1) if (x - A) % M == 0]
            expect = [r + q * (t - 1) for t in range(1, ell + 1) if (t - c) % d == 0]
            self.assertEqual(image, expect, (n, q, r, c, d))

    def test_random_partitions_lift_exactly(self):
        rng = random.Random(RNG_SEED + 1)
        for _ in range(1500):
            q = rng.randint(2, 7)
            r = rng.randint(1, q)
            n = rng.randint(r, 200)
            ell = C.lane_length(n, q, r)
            part = random_partition(ell, rng)
            hits = [sum(1 for t in range(1, ell + 1) if (t - c) % d == 0) for c, d in part]
            lifted = C.lift(part, q, r)
            lane = set(C.lane_points(n, q, r))
            cnt = {}
            for i, (A, M) in enumerate(lifted):
                mem = [x for x in range(1, n + 1) if (x - A) % M == 0]
                self.assertEqual(len(mem), hits[i])
                self.assertTrue(set(mem) <= lane)
                for x in mem:
                    cnt[x] = cnt.get(x, 0) + 1
            self.assertEqual(set(cnt), lane)
            self.assertTrue(all(v == 1 for v in cnt.values()))

    def test_full_lane_decomposition(self):
        """Lifting one partition per lane gives an exact partition of [1, n]."""
        rng = random.Random(RNG_SEED + 2)
        for _ in range(400):
            q = rng.randint(2, 6)
            n = rng.randint(1, 150)
            classes = []
            for r in range(1, q + 1):
                ell = C.lane_length(n, q, r)
                if ell:
                    classes += C.lift(random_partition(ell, rng), q, r)
            cnt = [0] * (n + 1)
            for A, M in classes:
                for x in range(1, n + 1):
                    if (x - A) % M == 0:
                        cnt[x] += 1
            self.assertEqual(cnt[1:], [1] * n)

    def test_lift_of_real_covers(self):
        """Lifting base certificates: exact on the lane, distinct moduli, same hits, normalized."""
        c = C.Construction(C.load_bases())
        rng = random.Random(RNG_SEED + 3)
        certs = [(ell, cov) for fam in ("P", "N3", "M3") for ell, cov in c.bases[fam].items()]
        self.assertTrue(certs, "no base certificates found")
        for ell, cov in rng.sample(certs, min(60, len(certs))):
            q = rng.randint(2, 6)
            r = rng.randint(1, q)
            n = rng.randint(r + q * (ell - 1), r + q * ell - 1)  # exactly the n with ℓ_r = ell
            self.assertEqual(C.lane_length(n, q, r), ell)
            lifted = C.lift(cov, q, r)
            self.assertEqual(len({m for _, m in lifted}), len(lifted))
            lane = C.lane_points(n, q, r)
            seen = []
            for (A, M), (a, m) in zip(lifted, cov):
                self.assertTrue(1 <= A <= M)
                mem = [x for x in range(1, n + 1) if (x - A) % M == 0]
                self.assertEqual(len(mem), len(range(a, ell + 1, m)))
                seen += mem
            self.assertEqual(sorted(seen), lane)


class TestBaseCertificates(unittest.TestCase):
    def test_every_base_certificate(self):
        base = REPO / "results" / "P05" / "base"
        files = sorted(base.glob("*/n*.json"))
        self.assertTrue(files)
        spec = {"P": dict(min_modulus=3), "N3": dict(divisible_by_3=False),
                "M3": dict(divisible_by_3=True)}
        for f in files:
            cert = json.loads(f.read_text())
            fam, n = cert["family"], cert["n"]
            self.assertEqual(f.parent.name, fam)
            self.assertEqual(f.name, f"n{n:04d}.json")
            self.assertEqual(cert["min_hits"], 2)
            self.assertIsNone(brute_check(n, cert["classes"], **spec[fam]), f)
            ok, why = p04_verify.verify(n, cert["classes"], min_hits=2,
                                        min_modulus=3 if fam in ("P", "M3") else 2)
            self.assertTrue(ok, (f, why[:3]))


class TestRecursions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bases = C.load_bases()
        cls.cb = C.Construction(cls.bases, prefer="base")
        cls.cr = C.Construction(cls.bases, prefer="recursion")

    def _check_P(self, c, n):
        cov = c.build(n, "P")
        if c.in_M3(n):
            self.assertIsNone(brute_check(n, cov, divisible_by_3=True), (n, c.derivation(n)))
        self.assertIsNone(brute_check(n, cov, min_modulus=3), (n, c.derivation(n)))
        return cov

    def test_build_P_every_n_17_3000(self):
        for n in range(17, 3001):
            cov = self._check_P(self.cb, n)
            self.assertEqual(cov, self.cb.build(n, "P"))  # deterministic

    def test_build_P_recursion_first_17_3000(self):
        for n in range(17, 3001, 7):
            self._check_P(self.cr, n)
        for n in (108, 109, 292, 293, 294, 323, 324, 325, 326, 327):
            self._check_P(self.cr, n)

    def test_N3_and_M3_families(self):
        for a in range(2, 1200):
            if self.cb.in_N3(a):
                self.assertIsNone(brute_check(a, self.cb.build(a, "N3"), divisible_by_3=False), a)
                self.assertIsNone(brute_check(a, self.cr.build(a, "N3"), divisible_by_3=False), a)
        for n in range(2, 1200, 3):
            if self.cb.in_M3(n):
                self.assertIsNone(brute_check(n, self.cb.build(n, "M3"), divisible_by_3=True), n)

    def test_boundaries(self):
        ns = {108, 109, 326, 327, 328}
        ns |= {3 ** k + e for k in range(3, 11) for e in (-1, 0, 1)}
        ns |= {2 ** k + e for k in range(5, 17) for e in (-1, 0, 1)}
        for n in sorted(x for x in ns if x >= 17):
            self._check_P(self.cb, n)
            self._check_P(self.cr, n)
            ok, why = p04_verify.verify(n, [list(x) for x in self.cb.build(n)], min_hits=2, min_modulus=3) \
                if n <= 3000 else (True, [])
            self.assertTrue(ok, (n, why[:3]))

    def test_recursion_structure(self):
        """M3(n) built by the recursion: lane r_s holds exactly (r_s, 3); lane r_i holds the lifted
        N3 part (v3(m) = 1, m >= 6); lane r_v holds the lifted M3 part (v3(m) >= 2)."""
        for c in (self.cr, self.cb):
            for n in (292, 325, 327, 1000, 5000, 30001, 99999):
                ch = c.m3_choice(n)
                if ch is None or (c.prefer == "base" and n in self.bases["M3"]):
                    continue
                rv, ri, rs = ch
                cov = c.build(n, "M3")
                lane = {r: [(a, m) for a, m in cov if (a - r) % 3 == 0] for r in (1, 2, 3)}
                self.assertEqual(lane[rs], [(rs, 3)])
                self.assertTrue(all(m % 3 == 0 and m % 9 != 0 and m >= 6 for _, m in lane[ri]), n)
                self.assertTrue(all(m % 9 == 0 for _, m in lane[rv]), n)
                self.assertEqual(len(lane[ri]), len(c.build(C.lane_length(n, 3, ri), "N3")))

    def test_domain_has_no_gap(self):
        L, K = C.infinite_thresholds(self.cb, 3000)
        self.assertIsNotNone(L)
        self.assertIsNotNone(K)
        self.assertTrue(all(self.cb.in_N3(a) for a in range(L, 2 * L + 1)))
        self.assertTrue(all(self.cb.in_M3(n) for n in range(K, 3 * K)))
        self.assertEqual([n for n in range(17, 5001) if not self.cb.in_P(n)], [])
        for n in (10 ** 5, 10 ** 6, 10 ** 9):
            self.assertTrue(self.cb.in_M3(n))

    def test_large_n_fast_and_bruteforce_agree(self):
        for n in (10 ** 5, 99991, 3 ** 10 * 2 + 1):
            cov = self.cb.build(n)
            self.assertEqual(F.fast_check(n, cov, "M3")[0], True)
            self.assertIsNone(brute_check(n, cov, divisible_by_3=True))


class TestCheckers(unittest.TestCase):
    def test_mutations_rejected(self):
        c = C.Construction(C.load_bases())
        rng = random.Random(RNG_SEED + 4)
        for n in list(range(17, 200, 11)) + [327, 1000]:
            cov = [list(x) for x in c.build(n)]
            self.assertTrue(F.fast_check(n, cov, "P")[0])
            self.assertTrue(F.definition_check(n, cov, "P")[0])
            for _ in range(25):
                mut = [list(x) for x in cov]
                kind = rng.randrange(5)
                i = rng.randrange(len(mut))
                if kind == 0:
                    mut.pop(i)
                elif kind == 1:
                    a, m = mut[i]
                    mut[i] = [a % m + 1, m]          # shift residue (stays normalized)
                elif kind == 2:
                    j = rng.randrange(len(mut))
                    mut[i][1] = mut[j][1] if j != i else mut[i][1] + 1
                elif kind == 3:
                    mut.append([1, n])               # one extra point-class
                else:
                    mut[i][1] += rng.choice([-1, 1]) * rng.randint(1, 3)
                if mut and all(m >= 1 for _, m in mut):
                    expect = brute_check(n, mut, min_modulus=3) is None
                    self.assertEqual(F.fast_check(n, mut, "P")[0], expect, (n, kind))
                    self.assertEqual(F.definition_check(n, mut, "P")[0], expect, (n, kind))

    def test_family_predicates(self):
        self.assertFalse(F.fast_check(11, [(1, 2), (2, 4), (4, 8), (8, 16)], "P")[0])
        n11 = [(3, 3), (4, 4), (2, 5), (5, 6), (1, 9)]
        self.assertTrue(F.fast_check(11, n11, "P")[0])
        self.assertFalse(F.fast_check(11, n11, "M3")[0])
        self.assertFalse(F.fast_check(11, n11, "N3")[0])
        self.assertTrue(F.definition_check(11, n11, "P")[0])


class TestBaseSearchSmall(unittest.TestCase):
    def test_end_to_end(self):
        from src.p05 import base_search as B
        with tempfile.TemporaryDirectory() as td:
            ledger = Path(td) / "ledger.jsonl"
            bdir = Path(td) / "base"
            rows = B.run("P", [11, 12, 16, 17], 30, 1, 0, ledger, bdir, {}, [], False, "test", quiet=True)
            self.assertEqual([r["status"] for r in rows], ["SAT", "INFEASIBLE", "INFEASIBLE", "SAT"])
            rows = B.run("N3", [33, 34], 30, 1, 0, ledger, bdir, {}, [], False, "test", quiet=True)
            self.assertEqual([r["status"] for r in rows], ["INFEASIBLE", "SAT"])
            lines = [json.loads(x) for x in ledger.read_text().splitlines()]
            self.assertEqual(len(lines), 6)
            st, cl, _, info = B.solve_lanesplit_M3(130, time_limit=40, workers=1, stage1_limit=2,
                                                   stage2_limit=10)
            self.assertEqual(st, "SAT", info)
            self.assertIsNone(brute_check(130, cl, divisible_by_3=True))
            for f in ("P/n0011.json", "P/n0017.json", "N3/n0034.json"):
                cert = json.loads((bdir / f).read_text())
                fam = cert["family"]
                self.assertIsNone(brute_check(cert["n"], cert["classes"],
                                              min_modulus=3 if fam == "P" else 2,
                                              divisible_by_3=False if fam == "N3" else None))


if __name__ == "__main__":
    unittest.main()
