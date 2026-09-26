#!/usr/bin/env python3
"""Tests for src/p06/gogmagog.py (P06 foundation: Gog / Magog trapezoids).

Run from the repository root (plain unittest; pytest also collects it):

    python3 tests/p06/test_gogmagog.py            # default run, about 1-2 minutes
    python3 tests/p06/test_gogmagog.py --quick    # smaller ranges
    python3 tests/p06/test_gogmagog.py --slow     # larger brute force / enumeration ranges
    python3 tests/p06/test_gogmagog.py -v TestCertificates

(--slow / --quick can also be given as P06_SLOW=1 / P06_QUICK=1 in the environment.)

What is tested
  1. Known objects quoted from the primary sources (Zeilberger 1996, Bettinelli 2016,
     Biane-Cheballah 2013) are accepted; hand-made violations of each condition are rejected.
  2. Published numbers: Zeilberger's 387 = #(5,3); A005130 (formula and OEIS data) for k = n;
     Catalan for k = 1; OEIS A006947 for k = 2, n = 2..21; #(n, n-1) = #(n, n); Zeilberger's
     constant-term formulas (GogTotal) / (MagogTotal) against the DPs for k <= 4, n <= 10.
  3. Enumerators vs DP counters vs definition-level validators (every enumerated object is
     valid, strictly increasing lexicographic order, count equals both DPs).
  4. Brute force: all arrays of the right shape with entries in 1..n, filtered by the
     validator, equal the enumerated set (tiny (n, k)).
  5. Projections: the distinct first-k-columns of all Gog triangles (checked against the
     monotone-triangle definition of Zeilberger's introduction) equal the Act II trapezoids;
     the same for Magog rows.  The Biane-Cheballah minimal completion equals the entrywise
     minimum of the fibre.  The left/right involution and the Magog -> Gelfand-Tsetlin map.
  6. Mutation tests: every +-1 / 0 / n+1 single-cell change of every object of several
     (n, k) is accepted iff it is in the enumerated set; structural mutants are rejected.
  7. Certificates: valid certificates (k = 1 identity; lexicographic rank matching) pass,
     with forward / inverse maps and set enumeration; a dozen corrupted variants fail; the CLI
     exit codes agree.
"""

import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))

from p06 import gogmagog as gm  # noqa: E402

SLOW = os.environ.get("P06_SLOW") == "1"
QUICK = os.environ.get("P06_QUICK") == "1"


# ---------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------

def all_arrays(lengths, lo, hi):
    """Every array with the given row lengths and entries in lo..hi (brute force)."""
    cells = sum(lengths)
    for flat in itertools.product(range(lo, hi + 1), repeat=cells):
        yield gm.unflatten(flat, lengths)


def mutate_cell(x, i, j, v):
    rows = [list(r) for r in x]
    rows[i][j] = v
    return tuple(tuple(r) for r in rows)


def k1_forward(n, k, g):
    """(n,1) Gog -> (n,1) Magog: the single column becomes the single row (identity map)."""
    assert k == 1
    return (tuple(r[0] for r in g),)


def k1_inverse(n, k, m):
    assert k == 1
    return tuple((v,) for v in m[0])


# ---------------------------------------------------------------------------------------
# 1. known objects from the primary sources
# ---------------------------------------------------------------------------------------

# Zeilberger, arXiv:math/9407211, Introduction.
Z_GOG5 = ((1, 2, 3, 4, 5), (1, 3, 4, 5), (2, 4, 5), (3, 5), (4,))
Z_GOG53 = ((1, 2, 3), (1, 3, 4), (2, 4, 5), (3, 5), (4,))
Z_MAGOG5 = ((1, 2, 3, 3, 5), (1, 2, 2, 3), (1, 2, 2), (1, 2), (1,))
Z_MAGOG53 = ((1, 2, 3, 3, 5), (1, 2, 2, 3), (1, 2, 2))
# Bettinelli, arXiv:1512.03305, Figure 1: g1 = (1,1,2,4,4,5,7,7), g2 = (2,2,4,5,6,7,8);
# m2 = (1,2,2,4,4,6,7,7), m1 = (1,1,2,4,4,5,7).  In Zeilberger's encoding (g_{r,j} = d_{j,r},
# m_{2,j} = c_{1,j}, m_{1,j} = c_{2,j}):
B_GOG82 = ((1, 2), (1, 2), (2, 4), (4, 5), (4, 6), (5, 7), (7, 8), (7,))
B_MAGOG82 = ((1, 2, 2, 4, 4, 6, 7, 7), (1, 1, 2, 4, 4, 5, 7))
# Biane-Cheballah, arXiv:1209.4799: (5) a Gog triangle; (7) a (5,2) left Gog trapezoid and
# (11) its canonical completion; (6) a (5,2) right Gog trapezoid (last 2 entries per row).
BC_GOG5 = ((1, 2, 3, 4, 5), (1, 3, 4, 5), (1, 4, 5), (2, 4), (3,))
BC_LEFT52 = ((1, 2), (1, 3), (2, 3), (2, 4), (4,))
BC_LEFT52_COMPLETION = ((1, 2, 3, 4, 5), (1, 3, 4, 5), (2, 3, 4), (2, 4), (4,))
BC_RIGHT52 = ((4, 5), (4, 5), (3, 4), (1, 3), (2,))


class TestKnownObjects(unittest.TestCase):
    def test_zeilberger_examples(self):
        self.assertTrue(gm.is_gog_triangle(Z_GOG5, 5))
        self.assertTrue(gm.is_gog_trapezoid(Z_GOG5, 5, 5))
        self.assertTrue(gm.is_gog_trapezoid(Z_GOG53, 5, 3))
        self.assertEqual(gm.gog_truncate(Z_GOG5, 3), Z_GOG53)
        self.assertTrue(gm.is_magog_triangle(Z_MAGOG5, 5))
        self.assertTrue(gm.is_magog_trapezoid(Z_MAGOG53, 5, 3))
        self.assertEqual(gm.magog_truncate(Z_MAGOG5, 3), Z_MAGOG53)

    def test_bettinelli_examples(self):
        self.assertTrue(gm.is_gog_trapezoid(B_GOG82, 8, 2))
        self.assertTrue(gm.is_magog_trapezoid(B_MAGOG82, 8, 2))
        # Bettinelli's definitions, coded literally, agree with ours on all (n, 2), n <= 7
        for n in range(3, 8):
            for x in gm.iter_gog_trapezoids(n, 2):
                g1 = [r[0] for r in x]
                g2 = [r[1] for r in x if len(r) == 2]
                self.assertTrue(all(g1[j] <= g1[j + 1] for j in range(n - 1)))
                self.assertTrue(all(g2[j] <= g2[j + 1] for j in range(n - 2)))
                self.assertTrue(all(g1[j] < g2[j] < (j + 1) + 2 for j in range(n - 1)))
                self.assertTrue(all(g1[j + 1] <= g2[j] for j in range(n - 1)))
            for x in gm.iter_magog_trapezoids(n, 2):
                m2, m1 = x[0], x[1]
                self.assertTrue(all(m1[j] <= m2[j] <= j + 1 for j in range(n - 1)))
                self.assertTrue(m2[n - 1] <= n)

    def test_biane_cheballah_examples(self):
        self.assertTrue(gm.is_gog_triangle(BC_GOG5, 5))
        self.assertTrue(gm.is_gog_trapezoid(BC_LEFT52, 5, 2))
        self.assertEqual(gm.gog_min_completion(BC_LEFT52, 5, 2), BC_LEFT52_COMPLETION)
        self.assertTrue(gm.is_gog_triangle(BC_LEFT52_COMPLETION, 5))
        img = gm.gog_left_to_right(BC_RIGHT52, 5)
        self.assertEqual(img, ((1, 2), (1, 2), (2, 3), (3, 5), (4,)))
        self.assertTrue(gm.is_gog_trapezoid(img, 5, 2))

    def test_hand_made_negatives(self):
        # (name, family, n, k, object, tag that must appear among the reported violations)
        cases = [
            ("first row", "gog", 5, 2, ((1, 3), (1, 3), (2, 3), (2, 4), (4,)), "(iv)"),
            ("strict rows", "gog", 5, 2, ((1, 2), (2, 2), (2, 3), (2, 4), (4,)), "(i)"),
            ("columns", "gog", 5, 2, ((1, 2), (1, 3), (2, 3), (1, 4), (4,)), "(ii)"),
            ("diagonal", "gog", 6, 2, ((1, 2), (1, 2), (3, 4), (3, 5), (4, 6), (5,)), "(iii)"),
            ("bound", "gog", 5, 2, ((1, 2), (1, 3), (2, 5), (2, 5), (4,)), "(v)"),
            ("missing row", "gog", 5, 2, ((1, 2), (1, 3), (2, 3), (2, 4)), "rows"),
            ("row length", "gog", 5, 2, ((1, 2), (1, 3), (2, 3), (2, 4), (4, 5)), "length"),
            ("float", "gog", 5, 2, ((1, 2), (1, 3), (2, 3), (2, 4), (4.0,)), "not an int"),
            ("bool", "gog", 5, 2, ((True, 2), (1, 3), (2, 3), (2, 4), (4,)), "not an int"),
            ("bound", "magog", 5, 3, ((1, 2, 4, 4, 5), (1, 2, 2, 3), (1, 2, 2)), "(i)"),
            ("positive", "magog", 5, 3, ((0, 2, 3, 3, 5), (0, 2, 2, 3), (0, 2, 2)), "(i)"),
            ("columns", "magog", 5, 3, ((1, 2, 3, 3, 5), (1, 2, 3, 4), (1, 2, 2)), "(ii)"),
            ("rows", "magog", 5, 3, ((1, 2, 3, 3, 5), (1, 2, 1, 3), (1, 1, 1)), "(iii)"),
            ("missing row", "magog", 5, 3, ((1, 2, 3, 3, 5), (1, 2, 2, 3)), "rows"),
            ("row length", "magog", 5, 3, ((1, 2, 3, 3, 5), (1, 2, 2, 3), (1, 2, 2, 2)), "length"),
            ("string", "magog", 5, 3, ((1, 2, 3, 3, 5), (1, 2, 2, 3), (1, 2, "2")), "not an int"),
        ]
        for name, fam, n, k, x, tag in cases:
            errs = gm.errors(fam, x, n, k)
            self.assertFalse(gm.is_valid(fam, x, n, k), (fam, name))
            self.assertTrue(any(tag in e for e in errs), (fam, name, errs))
        # the "diagonal" Gog case violates (iii) only
        self.assertEqual(len(gm.gog_trapezoid_errors(cases[3][4], 6, 2)), 1)
        self.assertEqual(len(gm.gog_trapezoid_errors(cases[4][4], 5, 2)), 1)
        # triangle-level negatives
        self.assertFalse(gm.is_gog_triangle(((1, 2, 3), (2, 3), (1,)), 3))  # interlacing
        self.assertFalse(gm.is_gog_triangle(((1, 2, 4), (1, 3), (2,)), 3))  # first row
        self.assertFalse(gm.is_gog_triangle(((1, 2, 3), (2, 2), (2,)), 3))  # strictness

    def test_shapes(self):
        self.assertEqual(gm.gog_shape(5, 3), (3, 3, 3, 2, 1))
        self.assertEqual(gm.magog_shape(5, 3), (5, 4, 3))
        self.assertEqual(gm.num_cells("gog", 5, 3), gm.num_cells("magog", 5, 3))
        for n in range(1, 12):
            for k in range(1, n + 1):
                self.assertEqual(gm.num_cells("gog", n, k), gm.num_cells("magog", n, k))
        with self.assertRaises(ValueError):
            gm.gog_shape(3, 4)
        with self.assertRaises(ValueError):
            gm.magog_shape(3, 0)


# ---------------------------------------------------------------------------------------
# 2. published numbers
# ---------------------------------------------------------------------------------------

class TestPublishedCounts(unittest.TestCase):
    def test_zeilberger_387(self):
        self.assertEqual(gm.count_gog_dp(5, 3), 387)
        self.assertEqual(gm.count_magog_dp(5, 3), 387)
        self.assertEqual(gm.count_by_enumeration("gog", 5, 3), 387)
        self.assertEqual(gm.count_by_enumeration("magog", 5, 3), 387)

    def test_triangles_a005130(self):
        nmax = 11 if QUICK else 14
        for n in range(1, nmax + 1):
            self.assertEqual(gm.a005130(n), gm.A005130_OEIS[n])
            self.assertEqual(gm.count_gog_dp(n, n), gm.A005130_OEIS[n], n)
            self.assertEqual(gm.count_magog_dp(n, n), gm.A005130_OEIS[n], n)
        for n in range(len(gm.A005130_OEIS)):
            self.assertEqual(gm.a005130(n), gm.A005130_OEIS[n])

    def test_k1_catalan(self):
        for n in range(1, 16):
            self.assertEqual(gm.count_gog_dp(n, 1), gm.catalan(n))
            self.assertEqual(gm.count_magog_dp(n, 1), gm.catalan(n))

    def test_k2_oeis_a006947(self):
        for n in range(2, 22):
            self.assertEqual(gm.count_gog_dp(n, 2), gm.a006947_n2(n), n)
            self.assertEqual(gm.count_magog_dp(n, 2), gm.a006947_n2(n), n)

    def test_last_column_forced(self):
        for n in range(2, 12):
            self.assertEqual(gm.count_gog_dp(n, n - 1), gm.count_gog_dp(n, n))
            self.assertEqual(gm.count_magog_dp(n, n - 1), gm.count_magog_dp(n, n))

    def test_constant_term_formulas(self):
        # Zeilberger's (GogTotal) / (MagogTotal) constant-term formulas: a formula-based count
        # sharing no code with the DPs or the enumerators.
        kmax = 3 if QUICK else 4
        nmax = 8 if QUICK else 10
        for n in range(1, nmax + 1):
            for k in range(1, min(n, kmax) + 1):
                dp = gm.count_gog_dp(n, k)
                self.assertEqual(gm.count_gog_ct(n, k), dp, ("gog", n, k))
                self.assertEqual(gm.count_magog_ct(n, k), dp, ("magog", n, k))
        if not QUICK:
            for n in (5, 6, 7):
                self.assertEqual(gm.count_magog_ct(n, 5), gm.count_magog_dp(n, 5))
        # Phi_1 = 1 - 2x
        phi1 = gm.gog_phi_polynomial(1)
        self.assertEqual(list(phi1[:2]), [1, -2])
        self.assertTrue(all(c == 0 for c in phi1[2:]))

    def test_frozen_statement_table(self):
        # research/P06_FROZEN_STATEMENT.md section 6 (written by another P06 worker from separate
        # scratch code); skipped if the file or the table is absent.
        import re
        path = os.path.join(ROOT, "research", "P06_FROZEN_STATEMENT.md")
        if not os.path.exists(path):
            self.skipTest("no frozen statement")
        txt = open(path, encoding="utf-8").read()
        if "## 6. Count tables" not in txt:
            self.skipTest("no count table section")
        sec = txt[txt.index("## 6. Count tables"):]
        sec = sec[:sec.index("\n## ", 5)] if "\n## " in sec[5:] else sec
        cells = 0
        for line in sec.splitlines():
            m = re.match(r"\| (\d+) \|(.*)\|$", line.strip())
            if not m:
                continue
            n = int(m.group(1))
            for k, c in enumerate(m.group(2).split("|"), start=1):
                c = c.strip().strip("*")
                if c.isdigit():
                    self.assertEqual(int(c), gm.count_gog_dp(n, k), (n, k))
                    cells += 1
        if cells == 0:
            self.skipTest("table not parsed")

    def test_zeilberger_lemma1_dp(self):
        nmax = 10 if QUICK else 13
        for n in range(1, nmax + 1):
            for k in range(1, n + 1):
                self.assertEqual(gm.count_gog_dp(n, k), gm.count_magog_dp(n, k), (n, k))


# ---------------------------------------------------------------------------------------
# 3. enumerators vs counters vs validators
# ---------------------------------------------------------------------------------------

class TestEnumeration(unittest.TestCase):
    def _check_family(self, family, n, k, validate):
        prev = None
        c = 0
        for x in gm.iter_family(family, n, k):
            f = gm.flatten(x)
            if prev is not None:
                self.assertLess(prev, f)  # strictly increasing lex order => no repeats
            prev = f
            if validate:
                self.assertTrue(gm.is_valid(family, x, n, k), (family, n, k, x))
                self.assertIsInstance(x, tuple)
                self.assertTrue(all(isinstance(r, tuple) for r in x))
                self.assertTrue(all(1 <= v <= n for v in f))
            c += 1
        self.assertEqual(c, gm.count_dp(family, n, k), (family, n, k))
        return c

    def test_validated_enumeration(self):
        nmax = 5 if QUICK else 6
        for n in range(1, nmax + 1):
            for k in range(1, n + 1):
                for fam in gm.FAMILIES:
                    self._check_family(fam, n, k, validate=True)

    def test_unvalidated_enumeration(self):
        nmax = 6 if QUICK else (8 if SLOW else 7)
        for n in range(1, nmax + 1):
            for k in range(1, n + 1):
                if gm.count_gog_dp(n, k) > (3_000_000 if SLOW else 250_000):
                    continue
                for fam in gm.FAMILIES:
                    self._check_family(fam, n, k, validate=False)

    def test_triangle_wrappers(self):
        self.assertEqual(list(gm.iter_gog_triangles(4)), list(gm.iter_gog_trapezoids(4, 4)))
        self.assertEqual(list(gm.iter_magog_triangles(4)), list(gm.iter_magog_trapezoids(4, 4)))
        for x in gm.iter_gog_triangles(5):
            self.assertTrue(gm.is_gog_triangle(x, 5))
        self.assertEqual(sum(1 for _ in gm.iter_gog_triangles(6)), 7436)


# ---------------------------------------------------------------------------------------
# 4. brute force
# ---------------------------------------------------------------------------------------

class TestBruteForce(unittest.TestCase):
    def test_bruteforce_sets(self):
        limit = 300_000 if not SLOW else 2_500_000
        if QUICK:
            limit = 20_000
        done = []
        for n in range(1, 7):
            for k in range(1, n + 1):
                for fam in gm.FAMILIES:
                    shp = gm.shape(fam, n, k)
                    if n ** sum(shp) > limit:
                        continue
                    brute = {x for x in all_arrays(shp, 1, n) if gm.is_valid(fam, x, n, k)}
                    enum = set(gm.iter_family(fam, n, k))
                    self.assertEqual(brute, enum, (fam, n, k))
                    done.append((fam, n, k))
        if not QUICK:
            self.assertIn(("gog", 4, 3), done)
            self.assertIn(("magog", 4, 3), done)

    def test_entries_bounded(self):
        # Zeilberger: conditions (i)-(v) imply 1 <= d <= n; Magog entries are <= j <= n.  So
        # brute force over 1..n is complete.  Check the bound on one extra layer (0 and n+1)
        # for tiny cases.
        for n, k in [(2, 1), (2, 2), (3, 1), (3, 2)]:
            for fam in gm.FAMILIES:
                shp = gm.shape(fam, n, k)
                brute = {x for x in all_arrays(shp, 0, n + 1) if gm.is_valid(fam, x, n, k)}
                self.assertEqual(brute, set(gm.iter_family(fam, n, k)), (fam, n, k))


# ---------------------------------------------------------------------------------------
# 5. projections, completions, conversions
# ---------------------------------------------------------------------------------------

def proj_nmax():
    return 5 if QUICK else 6


class TestProjections(unittest.TestCase):
    def test_gog_projection_and_completion(self):
        for n in range(1, proj_nmax() + 1):
            tris = list(gm.iter_gog_triangles(n))
            self.assertEqual(len(tris), gm.a005130(n))
            for t in tris:
                self.assertTrue(gm.is_gog_triangle(t, n))
            for k in range(1, n + 1):
                fibres = {}
                for t in tris:
                    fibres.setdefault(gm.gog_truncate(t, k), []).append(t)
                self.assertEqual(set(fibres), set(gm.iter_gog_trapezoids(n, k)), (n, k))
                for x, fib in fibres.items():
                    comp = gm.gog_min_completion(x, n, k)
                    fibmin = tuple(tuple(min(t[r][j] for t in fib) for j in range(n - r))
                                   for r in range(n))
                    self.assertEqual(comp, fibmin, (n, k, x))
                    self.assertIn(comp, fib)

    def test_magog_projection_and_completion(self):
        for n in range(1, proj_nmax() + 1):
            tris = list(gm.iter_magog_triangles(n))
            self.assertEqual(len(tris), gm.a005130(n))
            for k in range(1, n + 1):
                fibres = {}
                for t in tris:
                    fibres.setdefault(gm.magog_truncate(t, k), []).append(t)
                self.assertEqual(set(fibres), set(gm.iter_magog_trapezoids(n, k)), (n, k))
                for x, fib in fibres.items():
                    comp = gm.magog_min_completion(x, n, k)
                    fibmin = tuple(tuple(min(t[r][j] for t in fib) for j in range(n - r))
                                   for r in range(n))
                    self.assertEqual(comp, fibmin)

    def test_left_right_involution(self):
        for n in range(1, proj_nmax() + 1):
            tris = list(gm.iter_gog_triangles(n))
            tset = set(tris)
            for t in tris:
                u = gm.gog_left_to_right(t, n)
                self.assertIn(u, tset)  # vertical symmetry of the ASM
                self.assertEqual(gm.gog_left_to_right(u, n), t)
            for k in range(1, n + 1):
                right = {tuple(row[-k:] for row in t) for t in tris}
                left = set(gm.iter_gog_trapezoids(n, k))
                self.assertEqual({gm.gog_left_to_right(x, n) for x in left}, right, (n, k))

    def test_magog_to_biane_cheballah_gt(self):
        # Biane-Cheballah: Magog triangle = Gelfand-Tsetlin triangle X_{i,j}, n >= i >= j >= 1,
        # X_{i+1,j} <= X_{i,j} <= X_{i+1,j+1}, X_{j,j} <= j, positive.  Enumerate those
        # directly (top row X_{n,.} weakly increasing in 1..n, then interlacing rows downwards)
        # and compare with the images of the Zeilberger-Magog triangles.
        for n in range(1, (4 if QUICK else 6) + 1):
            imgs = set()
            for t in gm.iter_magog_triangles(n):
                X = gm.magog_to_gt(t, n, n)
                self.assertEqual(len(X), n * (n + 1) // 2)
                imgs.add(tuple(sorted(X.items())))
            brute = set()
            for top in itertools.combinations_with_replacement(range(1, n + 1), n):
                if top[n - 1] > n:
                    continue
                rows = {n: top}

                def down(i):  # fill row i (length i) below row i+1
                    if i == 0:
                        X = {(r, j + 1): rows[r][j] for r in rows for j in range(r)}
                        brute.add(tuple(sorted(X.items())))
                        return
                    above = rows[i + 1]
                    for row in itertools.product(*[range(above[j], above[j + 1] + 1) for j in range(i)]):
                        if row[i - 1] > i:  # X_{i,i} <= i
                            continue
                        rows[i] = row
                        down(i - 1)
                    rows.pop(i, None)

                down(n - 1)
            self.assertEqual(len(brute), gm.a005130(n))
            self.assertEqual(imgs, brute, n)


# ---------------------------------------------------------------------------------------
# 6. mutation tests for the validators
# ---------------------------------------------------------------------------------------

def mutation_cases():
    if QUICK:
        return [(3, 2), (4, 2), (4, 3), (4, 4), (5, 2), (5, 3)]
    return [(1, 1), (2, 1), (2, 2), (3, 1), (3, 2), (3, 3), (4, 2), (4, 3), (4, 4), (5, 2), (5, 3),
            (5, 4), (5, 5), (6, 3)]


class TestMutations(unittest.TestCase):

    def test_cell_mutations(self):
        total = 0
        for n, k in mutation_cases():
            for fam in gm.FAMILIES:
                objs = list(gm.iter_family(fam, n, k))
                oset = set(objs)
                for x in objs:
                    for i, row in enumerate(x):
                        for j, v in enumerate(row):
                            for w in {v - 1, v + 1, 0, n + 1}:
                                y = mutate_cell(x, i, j, w)
                                self.assertEqual(gm.is_valid(fam, y, n, k), y in oset, (fam, n, k, x, y))
                                total += 1
        self.assertGreater(total, 1000)

    def test_structural_mutations(self):
        for n, k in mutation_cases():
            for fam in gm.FAMILIES:
                for x in itertools.islice(gm.iter_family(fam, n, k), 0, None, 7):
                    rows = [list(r) for r in x]
                    muts = [
                        tuple(tuple(r) for r in rows[:-1]),                   # drop a row
                        tuple(tuple(r) for r in rows) + ((1,),),              # extra row
                        tuple(tuple(r) + ((r[-1] + 1),) if i == 0 else tuple(r)
                              for i, r in enumerate(rows)),                   # longer row
                        tuple(tuple(r[:-1]) if i == 0 else tuple(r)
                              for i, r in enumerate(rows)),                   # shorter row
                        tuple(tuple(float(v) for v in r) for r in rows),      # floats
                        tuple(tuple(str(v) for v in r) for r in rows),        # strings
                        tuple(tuple(bool(v) if (i, j) == (0, 0) else v for j, v in enumerate(r))
                              for i, r in enumerate(rows)),                    # bool entry
                        "not an object",
                        None,
                    ]
                    for y in muts:
                        self.assertFalse(gm.is_valid(fam, y, n, k), (fam, n, k, y))
                    # list-of-lists input is accepted (JSON form) and canonicalises back
                    self.assertTrue(gm.is_valid(fam, gm.to_json(x), n, k))
                    self.assertEqual(gm.canonical(gm.to_json(x)), x)
                    # wrong (n, k) is rejected (shape differs, or first row/bounds differ)
                    for n2, k2 in [(n + 1, k), (n, k - 1) if k > 1 else (n + 1, k + 1)]:
                        self.assertFalse(gm.is_valid(fam, x, n2, k2), (fam, n, k, n2, k2))


# ---------------------------------------------------------------------------------------
# 7. encodings
# ---------------------------------------------------------------------------------------

class TestEncodings(unittest.TestCase):
    def test_roundtrips(self):
        for fam in gm.FAMILIES:
            for n, k in [(1, 1), (4, 2), (5, 3), (6, 6)]:
                arr = gm.packed_array(fam, n, k)
                self.assertEqual(arr.shape, (gm.count_dp(fam, n, k), gm.num_cells(fam, n, k)))
                for r, x in enumerate(gm.iter_family(fam, n, k)):
                    b = gm.pack(x)
                    self.assertEqual(gm.unpack(fam, b, n, k), x)
                    self.assertEqual(gm.unflatten(gm.flatten(x), gm.shape(fam, n, k)), x)
                    self.assertEqual(gm.canonical(json.loads(json.dumps(gm.to_json(x)))), x)
                    self.assertEqual(bytes(arr[r]), b)
                    if r % 13 == 0:
                        self.assertEqual(gm.rank_in_array(arr, x), r)
                bogus = tuple(tuple(n + 1 for _ in row) for row in x)
                self.assertEqual(gm.rank_in_array(arr, bogus), -1)
        self.assertIn("1 2 3", gm.format_obj(Z_GOG53))


# ---------------------------------------------------------------------------------------
# 8. bijection certificates
# ---------------------------------------------------------------------------------------

def rank_matching_pairs(n, k):
    return list(zip(gm.iter_gog_trapezoids(n, k), gm.iter_magog_trapezoids(n, k)))


class TestCertificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = cls.tmp.name
        # forward / inverse lookup module for the rank-matching certificate of (5, 3)
        cls.lookup_py = os.path.join(cls.dir, "lookup_map.py")
        with open(cls.lookup_py, "w") as f:
            f.write(
                "import sys\n"
                f"sys.path.insert(0, {os.path.join(ROOT, 'src')!r})\n"
                "from p06 import gogmagog as gm\n"
                "_F = {}\n_G = {}\n"
                "def _build(n, k):\n"
                "    if (n, k) not in _F:\n"
                "        pairs = list(zip(gm.iter_gog_trapezoids(n, k), gm.iter_magog_trapezoids(n, k)))\n"
                "        _F[(n, k)] = dict(pairs)\n"
                "        _G[(n, k)] = {m: g for g, m in pairs}\n"
                "def forward(n, k, g):\n    _build(n, k)\n    return _F[(n, k)][g]\n"
                "def inverse(n, k, m):\n    _build(n, k)\n    return _G[(n, k)][m]\n"
                "def bad_inverse(n, k, m):\n"
                "    _build(n, k)\n"
                "    g = _G[(n, k)][m]\n"
                "    return g if m != next(gm.iter_magog_trapezoids(n, k)) else next(iter(sorted(_F[(n, k)])[1:]))\n"
            )
        sys.path.insert(0, cls.dir)
        import lookup_map  # noqa: F401
        cls.lookup = lookup_map

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(cls.dir)
        cls.tmp.cleanup()

    def write_lines(self, name, header, records):
        path = os.path.join(self.dir, name)
        with open(path, "w") as f:
            if header is not None:
                f.write((header if isinstance(header, str) else json.dumps(header)) + "\n")
            for r in records:
                f.write((r if isinstance(r, str) else json.dumps(r)) + "\n")
        return path

    def base(self, n, k, pairs):
        header = {"format": gm.CERT_FORMAT, "n": n, "k": k, "count": len(pairs),
                  "direction": "gog->magog", "map": "test"}
        records = [{"gog": gm.to_json(g), "magog": gm.to_json(m)} for g, m in pairs]
        return header, records

    def test_k1_identity(self):
        for n in range(1, 9):
            pairs = [(g, k1_forward(n, 1, g)) for g in gm.iter_gog_trapezoids(n, 1)]
            path = os.path.join(self.dir, f"k1_{n}.jsonl")
            info = gm.write_certificate(path, n, 1, pairs, "identity (column <-> row)")
            rep = gm.check_certificate(path, forward=k1_forward, inverse=k1_inverse,
                                       enumerate_sets=True)
            self.assertTrue(rep["ok"], rep)
            self.assertEqual(rep["sha256"], info["sha256"])
            self.assertEqual(rep["valid_pairs"], gm.catalan(n))

    def test_rank_matching_and_mutants(self):
        n, k = 5, 3
        pairs = rank_matching_pairs(n, k)
        self.assertEqual(len(pairs), 387)
        header, recs = self.base(n, k, pairs)
        ok_path = self.write_lines("ok.jsonl", header, recs)
        rep = gm.check_certificate(ok_path, forward=self.lookup.forward,
                                   inverse=self.lookup.inverse, enumerate_sets=True)
        self.assertTrue(rep["ok"], rep)

        def expect_fail(name, header, recs, **kw):
            p = self.write_lines(name, header, recs)
            r = gm.check_certificate(p, **kw)
            self.assertFalse(r["ok"], name)
            self.assertTrue(r["errors"], name)
            return r

        h2 = dict(header, count=header["count"] - 1)
        expect_fail("drop.jsonl", h2, recs[:-1])                       # not surjective
        h3 = dict(header, count=header["count"] + 1)
        expect_fail("dup.jsonl", h3, recs + [recs[5]])                  # repeated pair
        expect_fail("badcount.jsonl", h2, recs)                          # header count wrong
        # replace one magog by another one already used: not injective
        recs_inj = [dict(r) for r in recs]
        recs_inj[10] = {"gog": recs[10]["gog"], "magog": recs[11]["magog"]}
        expect_fail("noninj.jsonl", header, recs_inj)
        # swap the magog sides of two pairs: still a bijection, but not the forward map
        recs_sw = [dict(r) for r in recs]
        recs_sw[3], recs_sw[4] = ({"gog": recs[3]["gog"], "magog": recs[4]["magog"]},
                                  {"gog": recs[4]["gog"], "magog": recs[3]["magog"]})
        p = self.write_lines("swap.jsonl", header, recs_sw)
        self.assertTrue(gm.check_certificate(p, enumerate_sets=True)["ok"])
        expect_fail("swap2.jsonl", header, recs_sw, forward=self.lookup.forward)
        expect_fail("swap3.jsonl", header, recs_sw, inverse=self.lookup.inverse)
        # invalid object (cell +1 making it invalid)
        recs_bad = [dict(r) for r in recs]
        g = [list(r) for r in recs[0]["gog"]]
        g[0][0] = 2
        recs_bad[0] = {"gog": g, "magog": recs[0]["magog"]}
        r = expect_fail("invalid.jsonl", header, recs_bad)
        self.assertTrue(any("invalid Gog" in e for e in r["errors"]))
        recs_badm = [dict(r) for r in recs]
        m = [list(r) for r in recs[0]["magog"]]
        m[0][-1] = n + 1
        recs_badm[0] = {"gog": recs[0]["gog"], "magog": m}
        expect_fail("invalidm.jsonl", header, recs_badm)
        # structural corruptions
        expect_fail("extrakey.jsonl", header, recs[:-1] + [dict(recs[-1], note=1)])
        expect_fail("notjson.jsonl", header, recs[:-1] + ["{not json"])
        expect_fail("swapsides.jsonl", header,
                    recs[:-1] + [{"gog": recs[-1]["magog"], "magog": recs[-1]["gog"]}])
        expect_fail("wrongn.jsonl", dict(header, n=6), recs)
        expect_fail("wrongk.jsonl", dict(header, k=2), recs)
        expect_fail("format.jsonl", dict(header, format="other"), recs)
        expect_fail("direction.jsonl", dict(header, direction="magog->gog"), recs)
        expect_fail("badheader.jsonl", "{oops", recs)
        expect_fail("empty.jsonl", None, [])
        expect_fail("badinverse.jsonl", header, recs, inverse=self.lookup.bad_inverse)

        def crashing(n, k, x):
            raise KeyError("boom")
        r = expect_fail("crash.jsonl", header, recs, forward=crashing)
        self.assertTrue(any("raised KeyError" in e for e in r["errors"]))

    def test_cli(self):
        n, k = 4, 3
        pairs = rank_matching_pairs(n, k)
        path = os.path.join(self.dir, "cli.jsonl")
        gm.write_certificate(path, n, k, pairs, "rank matching", meta={"note": "test"})
        script = os.path.join(ROOT, "src", "p06", "gogmagog.py")
        r = subprocess.run([sys.executable, script, "check-cert", path, "--enumerate",
                            "--forward", f"{self.lookup_py}:forward",
                            "--inverse", f"{self.lookup_py}:inverse"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(json.loads(r.stdout)["ok"])
        bad = os.path.join(self.dir, "cli_bad.jsonl")
        with open(path) as f, open(bad, "w") as g:
            lines = f.readlines()
            g.writelines(lines[:-1])
        r = subprocess.run([sys.executable, script, "check-cert", bad],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        # MODULE:FUNC form of the callable spec (module found via PYTHONPATH)
        env = dict(os.environ, PYTHONPATH=self.dir + os.pathsep + os.environ.get("PYTHONPATH", ""))
        r = subprocess.run([sys.executable, script, "check-cert", path,
                            "--forward", "lookup_map:forward", "--inverse", "lookup_map:inverse"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(json.loads(r.stdout)["inverse_checked"])
        r = subprocess.run([sys.executable, script, "dump", "magog", "4", "2"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        objs = [gm.canonical(json.loads(ln)) for ln in r.stdout.splitlines()]
        self.assertEqual(objs, list(gm.iter_magog_trapezoids(4, 2)))


def main():
    global SLOW, QUICK
    argv = [a for a in sys.argv if a not in ("--slow", "--quick")]
    if "--slow" in sys.argv:
        SLOW = True
    if "--quick" in sys.argv:
        QUICK = True
    unittest.main(argv=argv, verbosity=2)


if __name__ == "__main__":
    main()
