#!/usr/bin/env python3
"""Tests for src/p02/regular.py and src/p02/known.py (plain unittest; no pytest needed).

    python3 tests/p02/test_known.py            # full run (~5 s)
    python3 tests/p02/test_known.py -v         # verbose

What is tested:
  * an independent exact checker, written below from the definition and sharing no code
    with src/p02: known positives, negatives and mutations;
  * every object in src/p02/known.py: every sextuple, every almost-septuple (exactly
    20 of 21 conditions, with the failing pair being (x, y)), every quadruple with
    multiple extensions, and the classical tuples.  Each is checked by this file's
    checker and by known.verify_object;
  * regular.py: {1,3,8} -> 120; {1,3,8,120} -> 777480/8288641 (and 0); Euler
    quintuples; seed 1's 196/45; the regular quintuples of seeds 2 and 3; the structure
    of Gibbs's sextuple; the square identities behind d_+- and e_+-; the closed forms
    for e_+ + e_- and e_+ e_-; the quintuple regularity relation and its S5 symmetry;
    and the sympy derivations, including the classification of the family's triples
    (skipped if sympy is missing);
  * the 2-descent criterion (x extends {a,b,c} iff the point lies in S + 2E), checked in
    both directions on the seed curves, and against an independent implementation of
    the descent map at every 2-torsion point (0 counted as a square);
  * regressions for the adversarial review of 2026-09-24 (findings F1-F10): coset
    search over ALL torsion points (torsion_points and coset_extensions on curves with
    torsion Z/2 x Z/2k, k = 1..4, compared with exact enumerations; E_T(3/2) with
    910/1083), zero-square flag, e_+ = e_- = 0 at d = -1/a on T(t), recorded saturation
    bound, septuple candidates from pairs of sextuples, degenerate almost-septuples and
    unknown kinds, DOSSIER provenance against the dossier file, strict Q() parsing.
    Each of these tests was checked to fail when its bug is re-introduced (mutation run
    of 2026-09-24, not part of this file);
  * the DERIVED_HERE sextuple family T(t): its identities at many t, the order-6 point
    S, the 3-cycle of regular extensions, and sextuples generated from stored points;
  * PARI (skipped without cypari2): the integral monic model; the coset searches behind
    the RECONSTRUCTED_HERE extension lists (small box); the family's ellrank claims;
  * the repository verifiers, if present: verifiers/p02_verify.py (A) in a subprocess and
    verifiers/p02_verify.c (B), compiled into a temporary directory with
    ``gcc -O2 -std=c99 ... -lgmp`` (B is skipped if it does not compile).  Every
    known sextuple is ACCEPTed under --strict, every almost-septuple is REJECTed on
    exactly the pair (6, 7), and mutated sextuples are REJECTed.
"""
import contextlib
import importlib.util
import io
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from fractions import Fraction as Fr
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from src.p02 import known as K  # noqa: E402
from src.p02 import regular as R  # noqa: E402

RNG_SEED = 20260924
VERIFIER = REPO / "verifiers" / "p02_verify.py"


# ----------------------------------------------------------------------------
# independent checker (definition only; shares no code with src/p02)
# ----------------------------------------------------------------------------
def is_rat_square(v):
    v = Fr(v)
    if v < 0:
        return False
    n, d = v.numerator, v.denominator
    return isqrt(n) ** 2 == n and isqrt(d) ** 2 == d


def failing_pairs(xs):
    xs = [Fr(x) for x in xs]
    return [(i, j) for i in range(len(xs)) for j in range(i + 1, len(xs))
            if not is_rat_square(xs[i] * xs[j] + 1)]


def check(xs):
    xs = [Fr(x) for x in xs]
    return all(x != 0 for x in xs) and len(set(xs)) == len(xs) and not failing_pairs(xs)


def S(*xs):
    return [Fr(x) for x in xs]


GIBBS = S("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16")
SEED1 = S("243/560", "1147/5040", "1100/63", "7820/567", "95/112")
SEED1_X = S("38269/6480", "196/45")
SEED2 = S("7657/420", "480/91", "441/260", "425/1092", "191840/273")
SEED2_X = S("13/105", "43953/39605")
SEED3 = S("518/45", "7344/185", "4004/1665", "25900/690561", "216/185")
SEED3_X = S("100/333", "166600/37")

# Triples whose curve y^2 = (ax+1)(bx+1)(cx+1) has torsion Z/2 x Z/2k (PARI elltors), all
# genuine Diophantine triples (no product -1):
#   Z/2 x Z/4: from the random search of tests/p02/test_extend.py (rank 1);
#   Z/2 x Z/8: derived here (2026-09-24).  On the monic model X(2S) + bc = (a-b-c)^2/4, and the
#   halves of T1 = (-bc, 0) are the points with X = -bc +- sqrt(bc (a-b)(a-c)).  So 2S halves T1
#   (S has order 8 and 4S = T1, i.e. x(4S) = -1/a) iff (a-b-c)^4 = 16 bc (a-b)(a-c).  With c = 1
#   this quartic is rational (u = a-b-1 = w^2-1, b = (w^2-1)(w-1)^2/(4w)); scaling (a, b, 1) by
#   lam with lam^2 a + 1 a square (conic) and testing the other two products gave, at
#   w = -4/3, m = -5/12, the triple below (rank 0; S has order 8 and 4S = (-1/a, 0)).
T_Z2Z4 = S("-49/32", "57/224", "2/7")
T_Z2Z8 = S("-85/84", "49/60", "-36/35")
TORSION_TRIPLES = [(tuple(SEED1[:3]), 4), (tuple(T_Z2Z4), 8), (tuple(S("-7/6", "-15/14", "16/21")), 12),
                   (tuple(T_Z2Z8), 16)]            # (triple, |E(Q)_tors|); the third is T(3/2)


class TestIndependentChecker(unittest.TestCase):
    def test_squares(self):
        self.assertTrue(is_rat_square(Fr(9, 4)))
        self.assertTrue(is_rat_square(0))
        self.assertFalse(is_rat_square(Fr(-4)))
        self.assertFalse(is_rat_square(Fr(2, 9)))
        self.assertFalse(is_rat_square(Fr(9, 2)))
        self.assertEqual(R.rational_sqrt(Fr(49, 36)), Fr(7, 6))
        self.assertIsNone(R.rational_sqrt(Fr(-49, 36)))

    def test_positive_negative_mutation(self):
        self.assertTrue(check(GIBBS))
        self.assertTrue(check([1, 3, 8, 120, Fr(777480, 8288641)]))
        self.assertFalse(check(GIBBS[:5] + [GIBBS[5] + Fr(1, 10 ** 9)]))
        self.assertFalse(check(GIBBS + [GIBBS[0]]))            # repeated value
        self.assertFalse(check(GIBBS[:5] + [Fr(0)]))           # zero
        self.assertFalse(check(GIBBS[:5] + [Fr(22, 384)]))     # 22/384 == 11/192
        self.assertFalse(check(SEED1 + SEED1_X))               # 20/21 only
        self.assertEqual(failing_pairs(SEED1 + SEED1_X), [(5, 6)])


# ----------------------------------------------------------------------------
# regular.py
# ----------------------------------------------------------------------------
def random_pair(rng):
    """A random Diophantine pair {a, b} with b = (r^2 - 1)/a (b != 0, a != b)."""
    while True:
        a = Fr(rng.choice([-1, 1]) * rng.randint(1, 40), rng.randint(1, 40))
        r = Fr(rng.randint(-60, 60), rng.randint(1, 30))
        b = (r * r - 1) / a
        if b != 0 and b != a:
            return a, b


def random_quadruples(rng, n):
    """Regular quadruples from random pairs, plus every 4-subset of the known sextuples (irregular ones included)."""
    out = []
    while len(out) < n:
        a, b = random_pair(rng)
        c = R.pair_ext(a, b)[rng.randint(0, 1)]
        if c in (0, a, b):
            continue
        d = R.triple_ext(a, b, c)[rng.randint(0, 1)]
        if d in (0, a, b, c) or a * b * c * d == 1:
            continue
        out.append((a, b, c, d))
    for s in K.known_sextuples():
        for q in combinations(s.elements, 4):
            if q[0] * q[1] * q[2] * q[3] != 1:
                out.append(q)
    return out


class TestRegular(unittest.TestCase):
    def test_fermat_euler(self):
        self.assertEqual(R.pair_ext(1, 3), [8, 0])
        self.assertEqual(R.triple_ext(1, 3, 8), [120, 0])
        self.assertEqual(R.euler_quadruple(1, 3), [1, 3, 8, 120])
        self.assertEqual(R.quad_ext(1, 3, 8, 120), [Fr(777480, 8288641), 0])
        self.assertEqual(R.euler_quintuple(1, 3), [1, 3, 8, 120, Fr(777480, 8288641)])
        self.assertEqual((2879) ** 2, 8288641)  # (abcd - 1)^2 with abcd = 2880
        self.assertTrue(R.is_regular_quadruple(1, 3, 8, 120))
        self.assertTrue(check(R.euler_quintuple(1, 3)))

    def test_euler_quintuples_random(self):
        rng = random.Random(RNG_SEED)
        done = 0
        while done < 40:
            a, b = random_pair(rng)
            try:
                q = R.euler_quintuple(a, b)
            except ValueError:
                continue
            if len(set(q)) == 5 and 0 not in q:
                self.assertTrue(check(q), q)
                self.assertTrue(R.is_regular_quadruple(*q[:4]))
                done += 1

    def test_triple_ext_identities(self):
        rng = random.Random(RNG_SEED + 1)
        for _ in range(60):
            a, b = random_pair(rng)
            c = R.pair_ext(a, b)[0]
            if c in (0, a, b):
                continue
            r, s, t = (R.rational_sqrt(x * y + 1) for x, y in ((a, b), (a, c), (b, c)))
            for sign, d in zip((1, -1), R.triple_ext(a, b, c)):
                self.assertEqual(a * d + 1, (a * t + sign * r * s) ** 2)
                self.assertEqual(b * d + 1, (b * s + sign * r * t) ** 2)
                self.assertEqual(c * d + 1, (c * r + sign * s * t) ** 2)
                self.assertTrue(R.is_regular_quadruple(a, b, c, d))

    def test_quad_ext_identities_and_closed_forms(self):
        rng = random.Random(RNG_SEED + 2)
        quads = random_quadruples(rng, 40)
        self.assertGreater(len(quads), 300)
        for q in quads:
            self.assertTrue(check(q), q)
            a, b, c, d = q
            p = a * b * c * d
            ep, em = R.quad_ext(*q)
            root = {frozenset((i, j)): R.rational_sqrt(q[i] * q[j] + 1)
                    for i, j in combinations(range(4), 2)}
            for sign, e in ((1, ep), (-1, em)):
                for i in range(4):
                    o = [j for j in range(4) if j != i]
                    lhs = (p - 1) ** 2 * (q[i] * e + 1)
                    rhs = (q[i] * root[frozenset((o[0], o[1]))] * root[frozenset((o[0], o[2]))]
                           * root[frozenset((o[1], o[2]))]
                           + sign * root[frozenset((i, o[0]))] * root[frozenset((i, o[1]))]
                           * root[frozenset((i, o[2]))]) ** 2
                    self.assertEqual(lhs, rhs)
                if e != 0 and e not in q:
                    self.assertTrue(check(list(q) + [e]))
                self.assertTrue(R.regular_quintuple_relation(a, b, c, d, e))
            sm, pr = R.quad_ext_sum_product(*q)
            self.assertEqual(sm, ep + em)
            self.assertEqual(pr, ep * em)
            self.assertEqual(ep * em + 1, R.sextuple_discriminant(*q) / (p - 1) ** 2)
            # regularity of the quadruple is pairing-independent
            regs = {R.is_regular_quadruple(*[q[k] for k in perm]) for perm in
                    ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))}
            self.assertEqual(len(regs), 1, q)
            if R.is_regular_quadruple(*q):
                self.assertEqual(ep * em, 0)

    def test_regular_quintuple_symmetry(self):
        """If e is regular over {a,b,c,d}, the relation holds for every ordering of the five."""
        quints = [[1, 3, 8, 120, Fr(777480, 8288641)],
                  SEED1[:4] + [Fr(196, 45)],
                  SEED2[:4] + [Fr(43953, 39605)],
                  [SEED2[0], SEED2[2], SEED2[3], SEED2[4], Fr(13, 105)],
                  [SEED3[0], SEED3[2], SEED3[3], SEED3[4], Fr(166600, 37)],
                  [GIBBS[0], GIBBS[1], GIBBS[2], GIBBS[3], GIBBS[5]]]
        for qq in quints:
            self.assertTrue(check(qq))
            for perm in permutations(range(5)):
                x = [qq[k] for k in perm]
                self.assertTrue(R.regular_quintuple_relation(*x))
                self.assertTrue(R.is_regular_quintuple(*x))

    def test_brief_observations(self):
        # seed 1: 196/45 is the regular extension of its first four elements
        self.assertIn(Fr(196, 45), R.quad_ext(*SEED1[:4]))
        self.assertIn(Fr(38269, 6480), R.triple_ext(SEED1[0], SEED1[1], SEED1[3]))
        self.assertIn(Fr(38269, 6480), R.triple_ext(SEED1[1], SEED1[2], SEED1[4]))
        # seed 2 contains two regular quintuples
        self.assertTrue(R.is_regular_quintuple(*SEED2[:4], Fr(43953, 39605)))
        self.assertTrue(R.is_regular_quintuple(SEED2[0], SEED2[2], SEED2[3], SEED2[4], Fr(13, 105)))
        # seed 3
        self.assertTrue(R.is_regular_quintuple(SEED3[0], SEED3[2], SEED3[3], SEED3[4], Fr(166600, 37)))
        self.assertIn(Fr(100, 333), R.triple_ext(SEED3[0], SEED3[1], SEED3[4]))
        # the seeds' own quintuples are NOT regular (a5 is not e_+- of a1..a4)
        self.assertFalse(R.is_regular_quintuple(*SEED1))
        self.assertFalse(R.is_regular_quintuple(*SEED2))

    def test_gibbs_structure(self):
        a1, a2, a3, a4, a5, a6 = GIBBS
        self.assertTrue(check(GIBBS))
        self.assertIn(a6, R.quad_ext(a1, a2, a3, a4))                  # regular quintuple
        self.assertIn(a5, R.triple_ext(a1, a2, a4))                    # regular quadruple 1
        self.assertIn(a5, R.triple_ext(a3, a4, a6))                    # regular quadruple 2
        sub = R.regular_substructure(GIBBS)
        self.assertEqual(sub["regular_quintuples"], [(0, 1, 2, 3, 5)])
        self.assertEqual(sorted(sub["regular_quadruples"]), [(0, 1, 3, 4), (2, 3, 4, 5)])
        # the other regular extension of {a1..a4} is not a5
        self.assertEqual(R.quad_ext(a1, a2, a3, a4), [a6, Fr(37642320, 51652969)])

    def test_quad_ext_errors(self):
        with self.assertRaises(ValueError):
            R.quad_ext(1, 1, 1, 1)
        with self.assertRaises(ValueError):
            R.triple_ext(1, 2, 3)   # 1*2+1 = 3 is not a square

    @unittest.skipUnless(importlib.util.find_spec("sympy"), "sympy missing")
    def test_symbolic(self):
        res = R.symbolic_checks()
        self.assertTrue(all(res.values()), res)
        self.assertEqual(len(res), 8)

    def test_order_of_S_on_regular_triples(self):
        """y(3S) = (C+3A)^2 - (A^2+1) on E_abc for random regular triples (exact group law)."""
        rng = random.Random(RNG_SEED + 3)
        n = 0
        while n < 60:
            a, b = random_pair(rng)
            c = R.pair_ext(a, b)[rng.randint(0, 1)]
            if c in (0, a, b):
                continue
            E = R.InducedCurve(a, b, c)
            A, C = a * b * c, a + b + c
            S2 = E.mul(2, E.S)
            S3 = E.mul(3, E.S)
            self.assertEqual(S2[0], 1 / A)
            self.assertEqual(S3, (4 * A + 2 * C, (C + 3 * A) ** 2 - (A * A + 1)))
            order6 = E.mul(6, E.S) is None
            self.assertEqual(order6, (C + 3 * A) ** 2 == A * A + 1)
            n += 1

    def test_order8_condition(self):
        """The derivation behind T_Z2Z8 (exact group law, any triple): X(2S) + bc = (a-b-c)^2/4
        on the monic model (X = abc x), and 4S = (-1/a, 0) iff (a-b-c)^4 = 16 bc (a-b)(a-c)."""
        rng = random.Random(RNG_SEED + 8)
        trips = [tuple(T_Z2Z8), tuple(SEED1[:3]), tuple(GIBBS[:3])]
        while len(trips) < 40:
            a, b = random_pair(rng)
            c = R.pair_ext(a, b)[rng.randint(0, 1)]
            if c not in (0, a, b):
                trips.append((a, b, c))
        hits = 0
        for a, b, c in trips:
            E = R.InducedCurve(a, b, c)
            S2 = E.mul(2, E.S)
            self.assertEqual(a * b * c * S2[0] + b * c, (a - b - c) ** 2 / 4)
            S4 = E.mul(4, E.S)
            cond = (a - b - c) ** 4 == 16 * b * c * (a - b) * (a - c)
            self.assertEqual(S4 == (-1 / a, Fr(0)), cond, (a, b, c))
            hits += cond
        self.assertEqual(hits, 1)                                  # only T_Z2Z8
        E = R.InducedCurve(*T_Z2Z8)
        self.assertIsNone(E.mul(8, E.S))
        self.assertEqual([E.mul(k, E.S)[0] for k in (1, 2, 3, 4)], S("0", "20/17", "20/21", "84/85"))
        self.assertTrue(check(T_Z2Z8 + [Fr(20, 21)]))              # x(3S) extends the triple


class TestDescent(unittest.TestCase):
    """x extends {a,b,c}  <=>  (x, y) in S + 2E(Q) on y^2 = (ax+1)(bx+1)(cx+1)."""

    def setUp(self):
        self.cases = []
        for quint, ext in ((SEED1, SEED1_X), (SEED2, SEED2_X), (SEED3, SEED3_X)):
            a, b, c = quint[:3]
            E = R.InducedCurve(a, b, c)
            pts = [E.point(x) for x in quint[3:] + ext]
            self.assertTrue(all(P is not None for P in pts))
            self.cases.append((E, pts))

    def test_forward(self):
        """S + 2R extends the triple for R an arbitrary sum of known points."""
        for E, pts in self.cases:
            n = 0
            for coeffs in [(1, 0, 0, 0), (1, 1, 0, 0), (1, -1, 0, 0), (2, 0, 1, 0), (0, 1, 1, 1)]:
                Rpt = None
                for m, P in zip(coeffs, pts):
                    Rpt = E.add(Rpt, E.mul(m, P))
                T = E.add(E.S, E.mul(2, Rpt))
                if T is None:
                    continue
                self.assertTrue(E.contains(T))
                self.assertTrue(E.extends_triple(T[0]))
                n += 1
            self.assertGreaterEqual(n, 4)

    def test_backward(self):
        """Points of the coset 2E(Q) (sum of two known points) fail; S itself extends (x = 0)."""
        for E, pts in self.cases:
            self.assertTrue(E.extends_triple(E.S[0]))
            for P, Qp in combinations(pts, 2):
                T = E.add(P, Qp)          # in 2S + 2E = 2E, a different coset from S + 2E
                if T is not None and T[1] != 0:
                    self.assertFalse(E.extends_triple(T[0]))
                T2 = E.add(E.add(P, Qp), E.neg(E.S))   # back in S + 2E
                if T2 is not None:
                    self.assertTrue(E.extends_triple(T2[0]))

    def test_descent_map_two_torsion(self):
        """Review F7: the criterion also holds at the 2-torsion x = -1/a, -1/b, -1/c (0 is a square).

        Independent check: the full 2-descent map phi on the monic model
        Y^2 = (X - e1)(X - e2)(X - e3), e = (-bc, -ac, -ab), X = abc x, with the usual
        rule at X = e_i (component i := product of the other two).  phi is injective on
        E(Q)/2E(Q) (Silverman X.1.4), so P in S + 2E iff phi(P) phi(S) is a square in
        every component.  This must agree with extends_triple(x(P)).
        """
        def same_class(u, v):
            return is_rat_square(Fr(u) * Fr(v))

        def phi(e, X):
            comps = []
            for i in range(3):
                if X == e[i]:
                    j, k = [m for m in range(3) if m != i]
                    comps.append((X - e[j]) * (X - e[k]))
                else:
                    comps.append(X - e[i])
            return comps

        triples = [K.family_triple(t) for t in (Fr(3, 2), Fr(4, 3), Fr(3), Fr(2), Fr(5, 7))]
        rng = random.Random(RNG_SEED + 7)
        while len(triples) < 40:
            a, b = random_pair(rng)
            c = R.pair_ext(a, b)[rng.randint(0, 1)]
            if c not in (0, a, b) and a * b != -1 and a * c != -1 and b * c != -1:
                triples.append((a, b, c))
        for s in K.known_sextuples()[:6]:
            triples += list(combinations(s.elements, 3))
        in_coset = 0
        for a, b, c in triples:
            A = a * b * c
            e = (-b * c, -a * c, -a * b)
            phiS = phi(e, Fr(0))
            E = R.InducedCurve(a, b, c)
            for v in (a, b, c):
                x = -1 / v
                self.assertEqual(E.f(x), 0)
                in_S2E = all(same_class(u, w) for u, w in zip(phi(e, A * x), phiS))
                self.assertEqual(in_S2E, E.extends_triple(x), (a, b, c, x))
                in_coset += in_S2E
            for x in (Fr(0),) + tuple(R.triple_ext(a, b, c)):     # non-torsion checks too
                if E.f(x) != 0 and E.point(x) is not None:
                    in_S2E = all(same_class(u, w) for u, w in zip(phi(e, A * x), phiS))
                    self.assertEqual(in_S2E, E.extends_triple(x))
        self.assertGreaterEqual(in_coset, 5)      # e.g. 3S = (-1/a, 0) on every family curve

    def test_monic_model_exact(self):
        a, b, c = SEED1[:3]
        ainvs, D, to_m, from_m = R.monic_model(a, b, c)
        self.assertTrue(all(Fr(v).denominator == 1 for v in ainvs))
        _, a2, _, a4, a6 = ainvs
        E = R.InducedCurve(a, b, c)
        for x in SEED1[3:] + SEED1_X + [0]:
            P = E.point(x)
            X, Y = to_m(P)
            self.assertEqual(Y * Y, X ** 3 + a2 * X * X + a4 * X + a6)
            self.assertEqual(from_m((X, Y)), P)
        self.assertEqual(to_m(E.S), (0, D ** 3 * a * b * c))

    @unittest.skipUnless(importlib.util.find_spec("cypari2"), "cypari2 missing")
    def test_monic_model_pari(self):
        import cypari2
        pari = cypari2.Pari()
        a, b, c = SEED2[:3]
        ainvs, D, to_m, _ = R.monic_model(a, b, c)
        E = pari.ellinit([str(v) for v in ainvs])
        Pm = to_m(R.InducedCurve(a, b, c).S)
        self.assertEqual(int(pari.ellisoncurve(E, [str(Pm[0]), str(Pm[1])])), 1)
        Ec = R.InducedCurve(a, b, c)
        P = Ec.point(SEED2[3])
        Qp = Ec.point(SEED2_X[0])
        mine = to_m(Ec.add(P, Qp))
        theirs = pari.elladd(E, [str(v) for v in to_m(P)], [str(v) for v in to_m(Qp)])
        self.assertEqual(Fr(str(theirs[0])), mine[0])
        self.assertEqual(Fr(str(theirs[1])), mine[1])


# ----------------------------------------------------------------------------
# known.py
# ----------------------------------------------------------------------------
class TestKnown(unittest.TestCase):
    def test_every_object_verifies(self):
        for o in K.KNOWN:
            self.assertEqual(K.verify_object(o), [], o.name)
            self.assertIn(o.provenance, K.PROVENANCES)
            for v in o.extension_provenance.values():
                self.assertIn(v, K.PROVENANCES)
            if o.extension_provenance:     # one tag per extension, keyed by its reduced spelling
                self.assertEqual(set(o.extension_provenance), {K.fmt(x) for x in o.extensions}, o.name)
            if o.sextuple_pair_provenance:
                self.assertEqual(len(o.sextuple_pair_provenance), len(o.sextuple_pairs), o.name)
                for v in o.sextuple_pair_provenance:
                    self.assertIn(v, K.PROVENANCES)
            self.assertTrue(check(o.elements), o.name)
            everything = list(o.elements) + list(o.extensions)
            self.assertFalse(any(x * y == -1 for x, y in combinations(everything, 2)),
                             "zero square (a_i a_j = -1) in " + o.name)
            if o.kind in ("quadruple", "quintuple", "sextuple"):
                self.assertEqual(len(o.elements), {"quadruple": 4, "quintuple": 5, "sextuple": 6}[o.kind])

    def test_sextuples(self):
        sx = K.known_sextuples()
        self.assertGreaterEqual(len(sx), 21)
        keys = set()
        for s in sx:
            self.assertEqual(len(s.elements), 6)
            self.assertTrue(check(s.elements), s.source)
            self.assertTrue(check([-x for x in s.elements]))    # negation symmetry
            for i in range(6):                                   # mutations
                bad = list(s.elements)
                bad[i] = bad[i] + Fr(1, 10 ** 9)
                self.assertFalse(check(bad))
            keys.add(frozenset(s.elements))
        self.assertEqual(len(keys), len(sx))
        self.assertIn(frozenset(GIBBS), keys)
        for quint, ext in ((SEED1, SEED1_X), (SEED2, SEED2_X), (SEED3, SEED3_X)):
            for x in ext:
                self.assertIn(frozenset(quint + [x]), keys)

    def test_almost_septuples(self):
        ass = K.known_almost_septuples()
        self.assertEqual(len(ass), 5)
        for a in ass:
            seven = list(a.seven())
            self.assertEqual(len(set(seven)), 7)
            self.assertNotIn(Fr(0), seven)
            self.assertTrue(check(a.quintuple))
            self.assertTrue(check(list(a.quintuple) + [a.x]))
            self.assertTrue(check(list(a.quintuple) + [a.y]))
            self.assertEqual(failing_pairs(seven), [(5, 6)])     # exactly 20 of 21
            self.assertFalse(is_rat_square(a.x * a.y + 1))
        found = {(frozenset(a.quintuple), frozenset((a.x, a.y))) for a in ass}
        self.assertIn((frozenset(SEED1), frozenset(SEED1_X)), found)
        self.assertIn((frozenset(SEED2), frozenset(SEED2_X)), found)
        self.assertIn((frozenset(SEED3), frozenset(SEED3_X)), found)
        dkp = list(K.DKP_2018_QUADRUPLE.elements)
        self.assertIn((frozenset(dkp + [Fr(551, 3080)]), frozenset(S("17577/1760", "10989/280"))), found)
        self.assertIn((frozenset(dkp + [Fr(10989, 280)]), frozenset(S("551/3080", "19035/9856"))), found)
        # the recorded failing values x*y+1
        vals = {frozenset((a.x, a.y)): a.x * a.y + 1 for a in ass}
        self.assertEqual(vals[frozenset(SEED1_X)], Fr(1948081, 72900))
        self.assertEqual(vals[frozenset(SEED2_X)], Fr(225234, 198025))

    def test_multi_extension_objects(self):
        for o in K.MULTI_EXTENSIONS:
            base = list(o.elements)
            self.assertTrue(check(base))
            for x in o.extensions:
                self.assertTrue(check(base + [x]), (o.name, x))
            pairs = {frozenset((x, y)) for x, y in combinations(o.extensions, 2)
                     if is_rat_square(x * y + 1)}
            self.assertEqual(pairs, {frozenset(p) for p in o.sextuple_pairs}, o.name)
            for e in R.quad_ext(*base):                # both regular extensions are listed
                self.assertIn(e, o.extensions)
        g = K.GIBBS_2016_QUADRUPLE_SIX
        self.assertEqual(len(g.extensions), 6)
        self.assertIn(Fr(96849, 350), R.triple_ext(g.elements[0], g.elements[2], g.elements[3]))
        self.assertEqual(len(K.DKP_2018_QUADRUPLE.sextuple_pairs), 3)

    def test_classical(self):
        self.assertTrue(check(K.DIOPHANTUS_QUADRUPLE.elements))
        self.assertEqual(list(K.FERMAT_QUADRUPLE.elements), R.euler_quadruple(1, 3))
        self.assertEqual(list(K.EULER_QUINTUPLE.elements), R.euler_quintuple(1, 3))

    def test_dossier_provenance(self):
        """Review F4: every number of a DOSSIER-tagged object occurs in the dossier file."""
        text = (REPO / K.DOSSIER_PATH).read_text(encoding="utf-8")

        def occurs(x):
            return re.search(r"(?<![0-9/])%s(?![0-9/])" % re.escape(K.fmt(x)), text) is not None

        tagged = 0
        for o in K.KNOWN:
            nums = list(o.elements) if o.provenance == K.DOSSIER else []
            nums += [x for x in o.extensions             # an extension's own tag, else the object's
                     if o.extension_provenance.get(K.fmt(x), o.provenance) == K.DOSSIER]
            for x in nums:
                self.assertTrue(occurs(x), "%s tagged DOSSIER but %s is not in %s" % (o.name, K.fmt(x), K.DOSSIER_PATH))
                tagged += 1
        self.assertEqual(tagged, 14)                         # seeds 1 and 2: 5 + 2 numbers each
        self.assertFalse(occurs(Fr(777480, 8288641)))        # the Euler quintuple is not in the dossier
        self.assertEqual(K.EULER_QUINTUPLE.provenance, K.BRIEF)

    def test_q_parser_strict(self):
        """Review F10(a): Q() accepts only ASCII [+-]?[0-9]+(/[0-9]+)? with a nonzero denominator."""
        self.assertEqual(K.Q("3/4"), Fr(3, 4))
        self.assertEqual(K.Q(" -6/8 "), Fr(-3, 4))
        self.assertEqual(K.Q("+7"), Fr(7))
        self.assertEqual(K.Q(5), Fr(5))
        self.assertEqual(K.Q(Fr(2, 4)), Fr(1, 2))
        for bad in ["٣/4", "3_000/4", "1.5", "0x10", "1/2/3", "+3/-4", "1/0", "", "/3", "3/",
                    "1e3", "３/4", "3 /4"]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                K.Q(bad)
        for bad in [True, 1.5, None, b"3/4", [3, 4]]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                K.Q(bad)

    def test_verify_object_rejects_degenerate_almost_septuples(self):
        """Review F3: x == y (any spelling), x in the base, x = 0 and wrong sizes are rejected."""
        o = K.GIBBS_2016_SEED1
        x, y = o.extensions
        self.assertEqual(K.verify_object(o), [])
        for ext in [(x, x), (y, Fr(392, 90)), (x, o.elements[0]), (Fr(0), y), (x,), (x, y, y)]:
            probs = K.verify_object(replace(o, extensions=tuple(Fr(v) for v in ext)))
            self.assertNotEqual(probs, [], ext)
        probs = K.verify_object(replace(o, extensions=(x, x)))
        self.assertTrue(any("x == y" in p for p in probs), probs)
        self.assertNotEqual(K.almost_septuple_problems(o.elements[:4], x, y), [])   # 4-element base
        self.assertEqual(K.almost_septuple_problems(o.elements, y, x), [])
        # main()'s count of verified almost-septuples uses the same test
        a = K.AlmostSeptuple(tuple(sorted(o.elements)), x, x, "degenerate", K.DOSSIER)
        self.assertNotEqual(K.almost_septuple_problems(a.quintuple, a.x, a.y), [])
        # multi_extension objects: repeated extension, pair (x, x), pair outside the list
        m = K.GIBBS_2016_QUADRUPLE_SIX
        e0 = m.extensions[0]
        self.assertNotEqual(K.verify_object(replace(m, sextuple_pairs=((e0, e0),))), [])
        self.assertNotEqual(K.verify_object(replace(m, extensions=m.extensions + (e0,))), [])
        self.assertNotEqual(K.verify_object(replace(m, sextuple_pairs=((e0, Fr(1, 7)),))), [])
        # unknown kind or provenance tag: a reported problem, not an exception
        self.assertIn("unknown kind 'septuple'", K.verify_object(replace(K.FERMAT_QUADRUPLE, kind="septuple")))
        self.assertIn("unknown provenance tag 'PAPER'", K.verify_object(replace(K.FERMAT_QUADRUPLE, provenance="PAPER")))

    def test_septuple_candidates_from_sextuples(self):
        """Review F2: a compatible pair of sextuples is reported, not silently dropped.

        The two 'sextuples' below are synthetic (not Diophantine); only the pairing
        logic is tested: they share {10,...,14} and 8*3 + 1 = 25 is a square.
        """
        s1 = K.Sextuple(tuple(map(Fr, (8, 10, 11, 12, 13, 14))), "fake1", "TEST")
        s2 = K.Sextuple(tuple(map(Fr, (3, 10, 11, 12, 13, 14))), "fake2", "TEST")
        s3 = K.Sextuple(tuple(map(Fr, (5, 10, 11, 12, 13, 14))), "fake3", "TEST")  # 5*8+1 = 41, 5*3+1 = 16
        self.assertEqual(K.almost_septuples_from_sextuples([s1, s2]), [])
        sep = K.septuples_from_sextuples([s1, s2])
        self.assertEqual(len(sep), 1)
        self.assertEqual((sep[0].x, sep[0].y), (3, 8))
        self.assertEqual(sorted(sep[0].seven()), [3, 8, 10, 11, 12, 13, 14])
        self.assertEqual(len(K.sextuple_pairs([s1, s2, s3])), 3)
        self.assertEqual({(p.x, p.y) for p in K.septuples_from_sextuples([s1, s2, s3])}, {(3, 8), (3, 5)})
        self.assertEqual({(p.x, p.y) for p in K.almost_septuples_from_sextuples([s1, s2, s3])}, {(5, 8)})
        # the real corpus: every pair is an almost-septuple, none is a septuple
        sx = K.known_sextuples()
        self.assertEqual(K.septuples_from_sextuples(sx), [])
        self.assertEqual(len(K.sextuple_pairs(sx)), len(K.almost_septuples_from_sextuples(sx)))

    def test_main_exit_codes(self):
        """main() returns 0 on the real data, and 2 with a SEPTUPLE CANDIDATE line when two
        sextuples of the corpus form a septuple (simulated: the corpus and the tuple checker
        are patched, since no real septuple is known)."""
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(K.main([]), 0)
        self.assertIn("septuple candidates (pairs of known sextuples sharing five elements, "
                      "x*y+1 a square): 0", buf.getvalue())
        fake = [K.Sextuple(tuple(map(Fr, (8, 10, 11, 12, 13, 14))), "fake1", "TEST"),
                K.Sextuple(tuple(map(Fr, (3, 10, 11, 12, 13, 14))), "fake2", "TEST")]
        saved = (K.known_sextuples, K.is_diophantine_tuple)
        real_check = K.is_diophantine_tuple
        fake_sets = {frozenset(s.elements) for s in fake} | {frozenset((3, 8, 10, 11, 12, 13, 14))}
        K.known_sextuples = lambda *args, **kw: list(fake)
        K.is_diophantine_tuple = lambda xs: frozenset(Fr(v) for v in xs) in fake_sets or real_check(xs)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = K.main([])
        finally:
            K.known_sextuples, K.is_diophantine_tuple = saved
        self.assertEqual(rc, 2, buf.getvalue())
        self.assertIn("SEPTUPLE CANDIDATE {10, 11, 12, 13, 14, 3, 8}", buf.getvalue())


class TestFamily(unittest.TestCase):
    def test_identities_many_t(self):
        ts = [Fr(p, q) for p in range(-12, 13) for q in range(1, 9)]
        n = 0
        for t in ts:
            if t in K.FAMILY_EXCLUDED_T:
                continue
            a, b, c = K.family_triple(t)
            self.assertTrue(check([a, b, c]), t)
            self.assertEqual(a * b + 1, t * t)
            self.assertEqual(c, a + b + 2 * t)
            A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
            self.assertEqual(C * C - 4 * B, 4)                  # regular triple
            self.assertEqual((C + 3 * A) ** 2, A * A + 1)
            E = R.InducedCurve(a, b, c)
            mult = [E.mul(k, E.S) for k in range(1, 7)]
            self.assertIsNone(mult[5])                          # 6S = O
            self.assertTrue(all(P is not None for P in mult[:5]))  # exact order 6
            self.assertEqual(mult[2], (-1 / a, 0))              # 3S = (-1/a, 0) is 2-torsion
            self.assertTrue(E.extends_triple(-1 / a))           # ... in S + 2E: zero square a*x+1 = 0
            self.assertEqual(R.quad_ext(a, b, c, -1 / a), [0, 0])  # review F8: then e_+ = e_- = 0
            # G(d) = ((C+3A)d - 1)^2 for arbitrary d (identity in d)
            for d in (Fr(1, 3), Fr(-7, 5), Fr(11, 2)):
                self.assertEqual(R.sextuple_discriminant(a, b, c, d), ((C + 3 * A) * d - 1) ** 2)
            # e_+ e_- = -1 exactly at d = 1/(C+3A) (closed form; no square roots needed)
            d0 = 1 / (C + 3 * A)
            if a * b * c * d0 != 1:
                self.assertEqual(R.quad_ext_sum_product(a, b, c, d0)[1], -1)
            n += 1
        self.assertGreater(n, 100)

    def test_stored_generators_give_sextuples(self):
        for t, G in K.FAMILY_GENERATORS.items():
            a, b, c = K.family_triple(t)
            E = R.InducedCurve(a, b, c)
            self.assertTrue(E.contains(G))
            ds = K.family_points(t, ks=(1, 2, 3, -2))
            self.assertEqual(len(ds), 4)
            for d in ds:
                s = K.family_sextuple(t, d)
                self.assertIsNotNone(s)
                self.assertTrue(check(s), (t, d))
                _, _, _, d_, e, f = s
                # 3-cycle: for z in {d, e, f}, the regular extensions of {a,b,c,z} are the other two
                self.assertEqual(set(R.quad_ext(a, b, c, d_)), {e, f})
                self.assertEqual(set(R.quad_ext(a, b, c, e)), {d_, f})
                self.assertEqual(set(R.quad_ext(a, b, c, f)), {d_, e})
                # e = x(T_d + S') with S' = 2S of order 3 (for one sign of T_d)
                S3 = E.mul(2, E.S)
                self.assertIsNone(E.mul(3, S3))
                Pd = E.point(d_)
                xs = {E.add(Pd, S3)[0], E.add(Pd, E.neg(S3))[0]}
                self.assertEqual(xs, {e, f})

    def test_family_members_listed(self):
        fam = [s for s in K.known_sextuples() if s.provenance == K.DERIVED_HERE]
        self.assertEqual(len(fam), 2 * len(K.FAMILY_GENERATORS))
        self.assertIn(frozenset(S("-7/6", "-15/14", "16/21", "-624/847", "910/1083", "1680/3481")),
                      {frozenset(s.elements) for s in fam})

    def test_family_rejects_bad_d(self):
        self.assertIsNone(K.family_sextuple(Fr(3, 2), Fr(1, 2)))   # 1/2 does not extend T(3/2)
        # Review F8: d = x(3S) = -1/a = 6/7 extends T(3/2) (zero square a*d = -1) but is rejected
        a, b, c = K.family_triple(Fr(3, 2))
        self.assertEqual(a * Fr(6, 7), -1)
        self.assertTrue(R.InducedCurve(a, b, c).extends_triple(Fr(6, 7)))
        self.assertNotEqual(Fr(6, 7), 1 / (a + b + c + 3 * a * b * c))
        self.assertIsNone(K.family_sextuple(Fr(3, 2), Fr(6, 7)))
        with self.assertRaises(ValueError):
            K.family_triple(Fr(1, 2))


# ----------------------------------------------------------------------------
# optional: PARI reproductions (skipped without cypari2)
# ----------------------------------------------------------------------------
@unittest.skipUnless(importlib.util.find_spec("cypari2"), "cypari2 missing")
class TestPariReproductions(unittest.TestCase):
    def test_coset_extensions_small_box(self):
        """Box |m_i| <= 2 already finds exactly the stored extensions (the CLI uses 4 and 5)."""
        pari = K.new_pari()
        for o in K.MULTI_EXTENSIONS:
            res = K.coset_extensions(o.elements, 2, pari=pari)
            self.assertEqual(set(res["extensions"]), set(o.extensions), o.name)
            self.assertEqual(res["rank_bounds"][0], res["rank_bounds"][1])
            self.assertTrue(res["rank_certified"])
            self.assertEqual(res["torsion"], [2, 2])
            self.assertEqual((res["torsion_size"], res["n_bases"]), (4, 1))     # 2*E_tors = {O}
            self.assertEqual(res["n_generators"], res["rank_bounds"][0])      # review F6
            self.assertEqual(res["saturation"], 100)
            self.assertEqual(res["points"], 5 ** res["n_generators"])
            self.assertEqual(res["zero_square"], [])
            for x in res["extensions"]:
                self.assertTrue(check(list(o.elements) + [x]))
        self.assertEqual(K.coset_extensions(K.GIBBS_2016_QUADRUPLE_SIX.elements, 1, pari=pari)["rank_bounds"], (5, 5))
        self.assertEqual(K.coset_extensions(K.DKP_2018_QUADRUPLE.elements, 1, pari=pari)["rank_bounds"], (4, 4))

    def test_coset_extensions_seed_quintuple(self):
        """Seed 1 through its first three elements: the box recovers both sextuple extensions."""
        res = K.coset_extensions(SEED1, 1, pari=K.new_pari())
        for x in SEED1_X:
            self.assertIn(x, res["extensions"])
        for x in res["extensions"]:
            self.assertTrue(check(SEED1 + [x]))

    def test_coset_extensions_all_torsion_points(self):
        """Review F1/F7: on E_T(t) (torsion Z/2 x Z/6) the box uses S, 3S and 5S as bases.

        The old code used only PARI's torsion GENERATORS and missed the coset of 3S, e.g.
        910/1083 (an element of the section-4 example sextuple) on E_T(3/2).  The result
        is compared with an independent enumeration in exact arithmetic (R.InducedCurve):
        the torsion is {k S + j T2} with T2 = (-1/b, 0), and the box is
        {S + 2T + 2 m G : |m| <= 1} for the stored generator G.  PARI's generator is +-G
        up to torsion (rank 1), which the sum over T absorbs, so the x-sets must agree.
        """
        pari = K.new_pari()
        for t in (Fr(3, 2), Fr(4, 3), Fr(3)):
            a, b, c = K.family_triple(t)
            res = K.coset_extensions([a, b, c], 1, pari=pari)
            self.assertEqual(res["torsion"], [6, 2])
            self.assertEqual((res["torsion_size"], res["n_bases"]), (12, 3))
            self.assertEqual(res["rank_bounds"], (1, 1))
            self.assertEqual(res["points"], 3 * 3)
            E = R.InducedCurve(a, b, c)
            T2 = (-1 / b, Fr(0))
            tors = [E.add(E.mul(k, E.S), E.mul(j, T2)) for k in range(6) for j in range(2)]
            self.assertEqual(len({P for P in tors}), 12)
            G = K.FAMILY_GENERATORS[t]
            mine = set()
            for T in tors:
                for m in (-1, 0, 1):
                    P = E.add(E.add(E.S, E.mul(2, T)), E.mul(2 * m, G))
                    if P is not None and P[0] != 0 and P[0] not in (a, b, c):
                        self.assertTrue(E.extends_triple(P[0]))
                        mine.add(P[0])
            self.assertEqual(set(res["extensions"]), mine, t)
            self.assertIn(-1 / a, res["extensions"])                 # x(3S): 2-torsion, in the coset
            self.assertEqual(res["zero_square"], [-1 / a])           # ... flagged ZERO_SQUARE
            d_cycle = set(res["extensions"]) - {-1 / a}              # {d, e_+, e_-} of one sextuple
            self.assertEqual(len(d_cycle), 3)
            d = sorted(d_cycle)[0]
            self.assertEqual(set(K.family_sextuple(t, d)[3:]), d_cycle)
        a, b, c = K.family_triple(Fr(3, 2))
        res = K.coset_extensions([a, b, c], 1, pari=pari)
        self.assertEqual(sorted(res["extensions"]), S("-624/847", "1680/3481", "910/1083", "6/7"))
        # the whole example sextuple of the statement, through its first three elements
        res = K.coset_extensions(S("-7/6", "-15/14", "16/21", "-624/847", "910/1083", "1680/3481"), 1, pari=pari)
        self.assertEqual(res["extensions"], {})       # box 1 finds no seventh element

    def test_torsion_points_every_structure(self):
        """Review F1: torsion_points returns the WHOLE group for Z/2 x Z/2k, k = 1..4.

        Compared with the group generated in exact arithmetic (R.InducedCurve) from PARI's
        elltors generators mapped back to y^2 = (ax+1)(bx+1)(cx+1).  For Z/2 x Z/6 and
        Z/2 x Z/8 the reference group is also built without PARI, from S (order 6 or 8)
        and a 2-torsion point outside <S>.
        """
        pari = K.new_pari()
        for (a, b, c), n in TORSION_TRIPLES:
            ainvs, _, to_m, from_m = R.monic_model(a, b, c)
            E = pari.ellinit([str(v) for v in ainvs])
            pts = K.torsion_points(pari, E)
            self.assertEqual(len(pts), n)
            got = {from_m((Fr(str(P[0])), Fr(str(P[1])))) if len(P) == 2 else None for P in pts}
            self.assertEqual(len(got), n)
            Ec = R.InducedCurve(a, b, c)
            gens = [from_m((Fr(str(g[0])), Fr(str(g[1])))) for g in pari.elltors(E)[2]]
            orders = [int(v) for v in pari.elltors(E)[1]]
            ref = {None}
            for g, d in zip(gens, orders):
                ref = {Ec.add(P, Ec.mul(k, g)) for P in ref for k in range(d)}
            self.assertEqual(got, ref, (a, b, c))
            self.assertEqual(len({Ec.mul(2, P) for P in got}), n // 4)       # |2 E(Q)_tors|
            for P in got:                                                   # a group of exponent n/2
                self.assertIsNone(Ec.mul(n // 2, P))
                self.assertTrue(all(Ec.add(P, Qp) in got for Qp in got))
            order_S = next((k for k in range(1, 13) if Ec.mul(k, Ec.S) is None), None)
            if order_S in (6, 8):                                          # PARI-free reference
                T = next((v, Fr(0)) for v in (-1 / a, -1 / b, -1 / c)
                         if (v, Fr(0)) != Ec.mul(order_S // 2, Ec.S))
                self.assertEqual(got, {Ec.add(Ec.mul(k, Ec.S), Ec.mul(j, T))
                                       for k in range(order_S) for j in range(2)})

    def test_coset_extensions_z2z4_z2z8(self):
        """Review F1: the coset search on curves with torsion Z/2 x Z/4 and Z/2 x Z/8.

        n_bases must be |E(Q)_tors|/4 (2 and 4; the pre-fix code used only the torsion
        generators, which gives 2 base points on Z/2 x Z/8).  The extension sets are compared
        with an exact enumeration of {S + 2T + 2 m G : T torsion, |m| <= box}.  On the
        Z/2 x Z/8 triple S itself has order 8 and the rank is 0, so the coset is
        {S, 3S, 5S, 7S} and the only extension is x(3S) = 20/21.
        """
        pari = K.new_pari()
        for (a, b, c), n in [tn for tn in TORSION_TRIPLES if tn[1] in (8, 16)]:
            ainvs, _, to_m, from_m = R.monic_model(a, b, c)
            E = pari.ellinit([str(v) for v in ainvs])
            Ec = R.InducedCurve(a, b, c)
            tors = {from_m((Fr(str(P[0])), Fr(str(P[1])))) if len(P) == 2 else None
                    for P in K.torsion_points(pari, E)}
            for box in (1, 2):
                res = K.coset_extensions([a, b, c], box, pari=pari)
                self.assertEqual((res["torsion_size"], res["n_bases"]), (n, n // 4))
                self.assertTrue(res["rank_certified"])
                r = res["rank_bounds"][0]
                self.assertEqual(res["n_generators"], r)
                self.assertEqual(res["points"], (n // 4) * (2 * box + 1) ** r)
                Gs = [from_m(G) for G in res["generators"]]
                mine = set()
                for T in tors:
                    for ms in product(range(-box, box + 1), repeat=r):
                        P = Ec.add(Ec.S, Ec.mul(2, T))
                        for m, G in zip(ms, Gs):
                            P = Ec.add(P, Ec.mul(2 * m, G))
                        if P is not None and P[0] != 0 and P[0] not in (a, b, c):
                            self.assertTrue(Ec.extends_triple(P[0]))
                            mine.add(P[0])
                self.assertEqual(set(res["extensions"]), mine, (a, b, c, box))
                for x in res["extensions"]:
                    self.assertTrue(check([a, b, c, x]))       # 0 counts as a square in check()
        res = K.coset_extensions(T_Z2Z8, 3, pari=pari)
        self.assertEqual((res["torsion"], res["rank_bounds"]), ([8, 2], (0, 0)))
        self.assertEqual(res["extensions"], {Fr(20, 21): 0})
        self.assertTrue(check(T_Z2Z8 + [Fr(20, 21)]))

    def test_family_ranks(self):
        ranks = K.family_ranks()
        for t, (lo, hi, tors) in ranks.items():
            self.assertEqual(tors, [6, 2], t)
            self.assertEqual((lo, hi), (1, 1) if t in K.FAMILY_GENERATORS else (0, 0), t)
        self.assertEqual(len(ranks), len(K.FAMILY_GENERATORS) + len(K.FAMILY_RANK0_EXAMPLES))


# ----------------------------------------------------------------------------
# optional: the repository verifiers (written by another agent), via subprocess
# ----------------------------------------------------------------------------
C_VERIFIER = REPO / "verifiers" / "p02_verify.c"


def _compile_c_verifier(tmpdir):
    """gcc -O2 -std=c99 -o TMP/p02_verify verifiers/p02_verify.c -lgmp; None if that fails."""
    if not C_VERIFIER.exists() or shutil.which("gcc") is None:
        return None
    out = Path(tmpdir) / "p02_verify"
    proc = subprocess.run(["gcc", "-O2", "-std=c99", "-o", str(out), str(C_VERIFIER), "-lgmp"],
                          capture_output=True)
    return out if proc.returncode == 0 else None


@unittest.skipUnless(VERIFIER.exists(), "verifiers/p02_verify.py not present")
class TestRepositoryVerifiers(unittest.TestCase):
    """Every known object through verifier A (Python) and, if it compiles, verifier B (C+GMP).

    Only the documented interface is used: ``--stream --quiet --size N [--strict] -`` and
    the per-certificate ``P02_SUMMARY {json}`` lines (fields verdict, nonsquare_list,
    zero_square_pairs).
    """

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p02_test_known_")
        cls.commands = {"A": [sys.executable, str(VERIFIER)]}
        c_bin = _compile_c_verifier(cls.tmp)
        if c_bin is not None:
            cls.commands["B"] = [str(c_bin)]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def summaries(self, name, tuples, size, extra=()):
        lines = "".join(json.dumps({"elements": [K.fmt(x) for x in t]}) + "\n" for t in tuples)
        proc = subprocess.run(self.commands[name] + ["--stream", "--quiet", "--size", str(size), *extra, "-"],
                              input=lines.encode(), capture_output=True, cwd=str(REPO), timeout=600)
        out = proc.stdout.decode()
        summ = [json.loads(ln.split(" ", 1)[1]) for ln in out.splitlines() if ln.startswith("P02_SUMMARY ")]
        self.assertEqual(len(summ), len(tuples), name + ": " + out[-2000:] + proc.stderr.decode())
        return proc.returncode, summ

    def test_both_verifiers_available(self):
        if "B" not in self.commands:
            self.skipTest("C verifier did not compile (gcc or libgmp-dev missing)")
        self.assertEqual(sorted(self.commands), ["A", "B"])

    def test_sextuples_accepted_strict(self):
        sx = [s.elements for s in K.known_sextuples()]
        for name in self.commands:
            code, summ = self.summaries(name, sx, 6, ("--strict",))
            self.assertEqual(code, 0, name)
            for s in summ:
                self.assertEqual((s["verdict"], s["zero_square_pairs"]), ("ACCEPT", 0), name)

    def test_smaller_objects_accepted_strict(self):
        objs = [o.elements for o in K.CLASSICAL]
        objs += [o.elements + (x,) for o in K.ALMOST_SEPTUPLES + K.MULTI_EXTENSIONS for x in o.extensions]
        objs += [o.elements for o in K.ALMOST_SEPTUPLES + K.MULTI_EXTENSIONS]
        for name in self.commands:
            code, summ = self.summaries(name, objs, "any", ("--strict",))
            self.assertEqual(code, 0, name)
            self.assertTrue(all(s["verdict"] == "ACCEPT" for s in summ), name)

    def test_almost_septuples_rejected_on_one_pair(self):
        ass = [a.seven() for a in K.known_almost_septuples()]
        for name in self.commands:
            code, summ = self.summaries(name, ass, 7)
            self.assertEqual(code, 1, name)
            for s in summ:
                self.assertEqual(s["verdict"], "REJECT", name)
                self.assertEqual(s["nonsquare_list"], [[6, 7]], name)   # 1-based: exactly (x, y)

    def test_mutated_sextuples_rejected(self):
        muts = []
        for s in K.known_sextuples():
            e = list(s.elements)
            e[5] = e[5] + Fr(1, 10 ** 6)
            muts.append(e)
        for name in self.commands:
            code, summ = self.summaries(name, muts, 6)
            self.assertEqual(code, 1, name)
            self.assertTrue(all(s["verdict"] == "REJECT" for s in summ), name)


if __name__ == "__main__":
    unittest.main()
