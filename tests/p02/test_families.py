#!/usr/bin/env python3
"""Tests for src/p02/families.py: every claim of research/P02_FAMILIES.md, re-derived where feasible.

    python3 tests/p02/test_families.py        # ~40 s (PARI, sympy and verifier tests skip if missing)
    python3 tests/p02/test_families.py -v
    P02_SLOW=1 python3 tests/p02/test_families.py   # + the 5100-value divisibility certificate (~3 min)

Independence.  The P4 relations, the walk and the seed-1 relations are re-checked here with this
file's own square test, its own d/e formulas and its own symmetric-function form of F_4 and F_5 (no
call into regular.py or families.py for the check itself).  The P4 identities are checked in exact
arithmetic at random rational points (independently of the sympy proofs in families.py), the
genus bound is recomputed from the stored curve with PARI, and both repository verifiers are run
on every certificate of results/P02/families/.
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from src.p02 import families as FM  # noqa: E402

RNG_SEED = 20260925
RESULTS = REPO / "results" / "P02" / "families"
VERIFIER_A = REPO / "verifiers" / "p02_verify.py"
VERIFIER_B_SRC = REPO / "verifiers" / "p02_verify.c"

try:
    import cypari2  # noqa: F401
    HAVE_PARI = True
except ImportError:  # pragma: no cover
    HAVE_PARI = False
try:
    import sympy  # noqa: F401
    HAVE_SYMPY = True
except ImportError:  # pragma: no cover
    HAVE_SYMPY = False


# ----------------------------------------------------------------------------
# independent helpers (definitions only)
# ----------------------------------------------------------------------------
def sqrt_or_none(v):
    v = Fr(v)
    if v < 0:
        return None
    n, d = v.numerator, v.denominator
    rn, rd = isqrt(n), isqrt(d)
    return Fr(rn, rd) if rn * rn == n and rd * rd == d else None


def is_sq(v):
    return sqrt_or_none(v) is not None


def dioph(xs):
    xs = [Fr(x) for x in xs]
    return (all(x != 0 for x in xs) and len(set(xs)) == len(xs)
            and all(is_sq(u * w + 1) for u, w in combinations(xs, 2)))


def esym(vals):
    e = [Fr(1)] + [Fr(0)] * len(vals)
    for v in vals:
        for k in range(len(vals), 0, -1):
            e[k] += e[k - 1] * v
    return e + [Fr(0)] * 6


def Fk(vals):
    """(s1 - s5)^2 - 4(s2 + s4 + 1): zero iff the 3/4/5-set is a regular triple/quadruple/quintuple."""
    e = esym([Fr(v) for v in vals])
    return (e[1] - e[5]) ** 2 - 4 * (e[2] + e[4] + 1)


def d_pm(a, b, c):
    r, s, t = sqrt_or_none(a * b + 1), sqrt_or_none(a * c + 1), sqrt_or_none(b * c + 1)
    base = a + b + c + 2 * a * b * c
    return {base + 2 * r * s * t, base - 2 * r * s * t}


def e_pm(a, b, c, d):
    p = a * b * c * d
    rt = Fr(1)
    for u, w in combinations((a, b, c, d), 2):
        rt *= sqrt_or_none(u * w + 1)
    num = (a + b + c + d) * (p + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d)
    return {(num + 2 * rt) / (p - 1) ** 2, (num - 2 * rt) / (p - 1) ** 2}


def p4_ok(els):
    p, q, vm1, v0, v1, v2 = els
    return (dioph(els) and Fk([p, q, vm1, v0]) == 0 and Fk([p, q, v0, v1]) == 0
            and Fk([p, q, v1, v2]) == 0 and Fk([q, vm1, v0, v1, v2]) == 0)


def load_census():
    path = RESULTS / "p4_census.json"
    if not path.exists():
        return None
    with open(path) as fh:
        return json.load(fh)


# ----------------------------------------------------------------------------
class TestWalk(unittest.TestCase):
    def test_walk_is_d_chain(self):
        rng = random.Random(RNG_SEED)
        done = 0
        while done < 25:
            p = Fr(rng.randint(-40, 40), rng.randint(1, 30))
            rho = Fr(rng.randint(-40, 40), rng.randint(1, 30))
            if p == 0 or rho * rho == 1:
                continue
            q = (rho * rho - 1) / p
            if q == p:
                continue
            m = Fr(rng.randint(-20, 20), rng.randint(1, 15))
            # conic q a^2 - p b^2 = q - p through (1,1): a = 1 + t, b = 1 + m t
            den = q - p * m * m
            if den == 0:
                continue
            t = 2 * (p * m - q) / den
            a0, b0 = 1 + t, 1 + m * t
            w = FM.walk(p, rho, a0, b0, -2, 2)
            for n in range(-2, 2):
                u, v = w[n], w[n + 1]
                if 0 in (u, v) or u == v:
                    continue
                self.assertTrue(is_sq(p * u + 1) and is_sq(q * u + 1))
                self.assertIn(v, d_pm(p, q, u))
                self.assertTrue(is_sq(u * v + 1))
                self.assertEqual(Fk([p, q, u, v]), 0)
            for n in (-1, 0, 1):
                self.assertEqual(w[n - 1] + w[n + 1], 2 * (p + q) + (4 * rho * rho - 2) * w[n])
            done += 1

    def test_period_three_at_rho_half(self):
        # rho = -1/2: M has order 3 up to sign, so v2 = v-1 (the degenerate fibre of the note)
        p, rho = Fr(2, 9), Fr(-1, 2)
        q = (rho * rho - 1) / p
        res = FM.walk_from_elements(Fr(2, 9), q, Fr(-35, 72), Fr(-11, 8))
        self.assertIsNotNone(res)
        r, a0, b0 = res
        w = FM.walk(p, r, a0, b0, -1, 2)
        self.assertEqual(w[2], w[-1])


class TestP4(unittest.TestCase):
    SEEDS = {
        "seed1": ((Fr(95, 112), Fr(196, 45)), (Fr(1100, 63), Fr(243, 560), Fr(1147, 5040), Fr(7820, 567))),
        "seed2": ((Fr(480, 91), Fr(441, 260)), (Fr(191840, 273), Fr(7657, 420), Fr(13, 105), Fr(425, 1092))),
    }

    def test_seeds_contain_p4(self):
        for name, ((p, q), walk_) in self.SEEDS.items():
            self.assertTrue(p4_ok((p, q) + walk_), name)
            # and R5 with p instead of q fails (the hub of the R5 is q)
            self.assertNotEqual(Fk([p] + list(walk_)), 0)

    def test_seed_coordinates(self):
        for name, (r, u) in FM.SEED_POINTS.items():
            d = FM.p4_from_ru(r, u)
            (p, q), walk_ = self.SEEDS[name]
            self.assertEqual(set(d.elements), {p, q} | set(walk_))
            self.assertTrue(p4_ok(d.elements))
            self.assertTrue(is_sq(d.h1) and is_sq(d.h2))

    def test_identities_at_random_points(self):
        rng = random.Random(RNG_SEED + 1)
        for _ in range(60):
            r = Fr(rng.randint(-30, 30), rng.randint(1, 20))
            u = Fr(rng.randint(-30, 30), rng.randint(1, 20))
            if u == 0 or r * r == 1 or r == 0 or r + u == 0 or 2 * r ** 3 - r + u == 0:
                continue
            p = FM.p4_p(r, u)
            if p == 0:
                continue
            S = FM.p4_S(r, u)
            c2, c1, c0 = FM.p4_coeffs(p, r)
            self.assertEqual(c2 * S * S + c1 * S + c0, 0)
            q = (r * r - 1) / p
            P01 = (S - p - q) ** 2 / (4 * r * r) - 1
            D2 = S * S - 4 * P01
            den = 4 * u * u * (r * r - 1) ** 2 * (r + u) ** 2 * (2 * r ** 3 - r + u) ** 2
            self.assertEqual(D2 * den, FM.p4_h1(r, u) * FM.p4_h2(r, u))
            # disc_S f = 16 p^2 r^2 (r^2-1)(r^2+pr-1)^2 [(r^2-1)p^2 + 2 r^3 p + r^2 (r^2-1)] and the conic
            disc = c1 * c1 - 4 * c2 * c0
            quart = (r * r - 1) * p * p + 2 * r ** 3 * p + r * r * (r * r - 1)
            self.assertEqual(disc, 16 * p * p * r * r * (r * r - 1) * (r * r + p * r - 1) ** 2 * quart)
            w1 = (u + r * r * (1 - 2 * r * r) / u) / 2
            self.assertEqual(w1 * w1, (r * r - 1) * quart)
            # the octic: F5(q, v-1, v0, v1, v2) = 0 once v0 + v1 = S (checked in Q(sqrt(D2)) via S, P01)
            L = 4 * r * r - 2
            sumE = 4 * (p + q) + (4 * r * r - 3) * S
            prodE = 4 * (p + q) ** 2 + 2 * (p + q) * (L - 1) * S + (L + 1) ** 2 * P01 - L * S * S
            abc = q * P01
            lhs = abc * prodE + 2 * abc + q + S - sumE
            rhs = 4 * (q * q * P01 + q * S + 1) * (P01 + 1) * (prodE + 1)
            self.assertEqual(lhs * lhs, rhs)

    def test_census_points(self):
        cen = load_census()
        if cen is None:
            self.skipTest("no census file")
        els_all = FM.distinct_p4_sextuples(cen)
        self.assertGreaterEqual(len(els_all), 20)
        for h in cen["hits"]:
            r, u = Fr(h["rho"]), Fr(h["u"])
            els = tuple(Fr(x) for x in h["elements"])
            self.assertTrue(p4_ok(els))
            self.assertTrue(is_sq(FM.p4_h1(r, u)) and is_sq(FM.p4_h2(r, u)))
            self.assertEqual(FM.p4_from_ru(r, u).elements, els)
            # (p v0 + 1) h2 is a square (the gamma identity)
            self.assertTrue(is_sq((els[0] * els[3] + 1) * FM.p4_h2(r, u)))
        # negation symmetry (rho, u) -> (-rho, -u) maps the census to itself
        pts = {(Fr(h["rho"]), Fr(h["u"])) for h in cen["hits"]}
        for (r, u) in pts:
            self.assertIn((-r, -u), pts)

    def test_mutation_breaks_p4(self):
        (p, q), walk_ = self.SEEDS["seed1"]
        els = [p, q] + list(walk_)
        for i in range(6):
            bad = list(els)
            bad[i] += Fr(1, 7)
            self.assertFalse(p4_ok(tuple(bad)))
            self.assertFalse(FM.is_p4_sextuple(bad))

    @unittest.skipUnless(HAVE_SYMPY, "sympy missing")
    def test_symbolic(self):
        res = FM.p4_symbolic_checks()
        self.assertTrue(all(res.values()), res)

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_k3_invariants(self):
        pari = cypari2.Pari()
        pari("fh1 = 16*r^10 - 16*r^9 - 12*r^8 + (48*u + 16)*r^7 + (16*u^2 - 40*u)*r^6 + (-16*u^2 - 40*u - 4)*r^5"
             " + (12*u^2 + 36*u + 1)*r^4 + (8*u^3 + 4*u^2 + 8*u)*r^3 + (-4*u^3 - 14*u^2 - 8*u)*r^2 + (u^4 + 4*u^2)")
        rr = Fr(7, 3)
        for k in range(5):
            self.assertEqual(Fr(str(pari("polcoef(subst(fh1, r, 7/3), %d, u)" % k))), FM.p4_h1_coeff(rr, k))
        pari("qa = polcoef(fh1,3,u); qb = polcoef(fh1,2,u); qc = polcoef(fh1,1,u); qd = polcoef(fh1,0,u)")
        pari("a2 = qb; a4 = qa*qc - 4*qd; a6 = qc^2 + qa^2*qd - 4*qb*qd")
        pari("b2 = 4*a2; b4 = 2*a4; b6 = 4*a6; b8 = 4*a2*a6 - a4^2")
        pari("c4 = b2^2 - 24*b4; c6 = -b2^3 + 36*b2*b4 - 216*b6")
        pari("D = -b2^2*b8 - 8*b4^3 - 27*b6^2 + 9*b2*b4*b6")
        v = lambda name, f: int(pari("valuation(%s, %s)" % (name, f)))
        # non-minimal at rho = 1 (4, 6, 12), after reduction degrees 8, 12, 20 -> chi = 2 (K3), I4 at infinity
        self.assertEqual((v("c4", "r-1"), v("c6", "r-1"), v("D", "r-1")), (4, 6, 12))
        self.assertEqual(int(pari("poldegree(c4)")) - 4, 8)
        self.assertEqual(int(pari("poldegree(c6)")) - 6, 12)
        self.assertEqual(int(pari("poldegree(D)")) - 12, 20)
        self.assertEqual((v("D", "r"), v("c4", "r")), (4, 0))          # I4
        self.assertEqual((v("D", "r+1"), v("c4", "r+1"), v("c6", "r+1")), (4, 2, 2))   # IV
        self.assertEqual((v("D", "2*r+1"), v("c4", "2*r+1"), v("c6", "2*r+1")), (4, 2, 2))  # IV
        self.assertEqual((v("D", "2*r^2-1"), v("c4", "2*r^2-1")), (2, 0))   # 2 x I2
        self.assertEqual(v("D", "12*r^4 - 8*r^3 - 4*r + 3"), 1)            # 4 x I1

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_second_B_factor(self):
        """B' = B(-theta, -rho, p), not B(theta, -rho, p) (referee F5): at random (rho, p) the P4 relation
        N5 (this file's own walk and F_5 in GP) is divisible by B and by B(-theta, -rho, p) but not by
        B(theta, -rho, p).  (theta, rho) -> (-theta, -rho) leaves the walk unchanged, so B and B' carry the
        same configurations; seed 2 lies on B at (theta, rho) = (1380/791, -41/13)."""
        pari = cypari2.Pari()
        with open(FM.P4_B_FILE) as fh:
            pari("tB = %s" % fh.read().strip())
        pari("tF(L) = {my(P = prod(i = 1, #L, 1 + L[i]*'W)); my(e = vector(6, k, polcoef(P, k-1, 'W)));"
             " (e[2] - e[6])^2 - 4*(e[3] + e[5] + 1);}")
        pari("tN5(r0, p0) = {my(q0 = (r0^2-1)/p0, M = [r0, p0; q0, r0], Mi = [r0, -p0; -q0, r0],"
             " b2 = (q0 - p0)/(q0*'th^2 - p0));"
             " my(X(n) = my(v = [('th); 1]); if (n >= 0, v = M^n * v, v = Mi^(-n) * v); v[1,1]);"
             " my(vv(n) = (X(n)^2 * b2 - 1)/p0);"
             " numerator(tF([q0, vv(-1), vv(0), vv(1), vv(2)]));}")
        for r0, p0 in (("-15/19", "4/5"), ("10/19", "-13/10"), ("7/3", "5/2")):
            N = pari("tN5(%s, %s)" % (r0, p0))
            self.assertEqual(int(pari.poldegree(N, "th")), 16)
            for expr, divides in (("substvec(tB, [r, p], [%s, %s])", True),
                                  ("substvec(tB, [th, r, p], [-th, -(%s), %s])", True),
                                  ("substvec(tB, [r, p], [-(%s), %s])", False)):
                cand = pari(expr % (r0, p0))
                self.assertEqual(int(pari.poldegree(cand, "th")), 4)
                self.assertEqual(pari.divrem(N, cand, "th")[1] == 0, divides, (r0, p0, expr))
        on_B = lambda th, r, p: pari("substvec(tB, [th, r, p], [%s, %s, %s])" % (th, r, p)) == 0  # noqa: E731
        self.assertTrue(on_B("-655/952", "13/6", "95/112"))          # seed 1
        self.assertTrue(on_B("1380/791", "-41/13", "480/91"))        # seed 2, rho < 0
        self.assertFalse(on_B("-1380/791", "41/13", "480/91"))       # rho > 0: seed 2 is on B' instead
        self.assertEqual(FM.walk_from_elements(Fr(480, 91), Fr(441, 260), Fr(7657, 420), Fr(13, 105))[0],
                         Fr(41, 13))                                   # the walk convention takes rho > 0


class TestSeed1(unittest.TestCase):
    def test_seed1_config(self):
        c = FM.seed1_config(Fr(13, 6), Fr(95, 112), Fr(-655, 952))
        p, q, vm1, v0, v1, v2, y = c
        self.assertEqual(set(c), {Fr(95, 112), Fr(196, 45), Fr(1100, 63), Fr(243, 560), Fr(1147, 5040),
                                  Fr(7820, 567), Fr(38269, 6480)})
        # the six relations, independently
        self.assertEqual(Fk([p, q, vm1, v0]), 0)
        self.assertEqual(Fk([p, q, v0, v1]), 0)
        self.assertEqual(Fk([p, q, v1, v2]), 0)
        self.assertEqual(Fk([q, vm1, v0, v1, v2]), 0)
        self.assertEqual(Fk([v0, v1, v2, y]), 0)
        self.assertEqual(Fk([v1, vm1, p, y]), 0)
        self.assertTrue(FM.seed1_relations_hold(c))
        st = FM.almost_septuple_status([p, vm1, v0, v1, v2], q, y)
        self.assertEqual(st["kind"], "almost")
        self.assertEqual(st["fails"], [(5, 6)])

    def test_points_file(self):
        path = RESULTS / "seed1_curve_points.json"
        if not path.exists():
            self.skipTest("no seed-1 points file")
        with open(path) as fh:
            d = json.load(fh)
        self.assertGreaterEqual(d["height"], 300)
        almost = []
        for pt in d["points"]:
            for c in pt.get("configs", []):
                els = [Fr(x) for x in c["elements"]]
                if c["status"] == "almost":
                    almost.append(els)
                    self.assertTrue(dioph(els[:1] + els[2:]))        # everything but q with y
                    self.assertTrue(FM.seed1_relations_hold(els))
                else:
                    self.assertFalse(dioph(els))                     # degenerate: repeated / zero
        # only seed 1 in the box
        self.assertEqual(len(almost), 1)
        self.assertIn(Fr(38269, 6480), almost[0])

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_curve_checks_and_genus_bound(self):
        res = FM.seed1_curve_checks()
        for k in ("B_divides_F5", "Rm_divides_resultant", "seed_on_B", "seed_on_Rm", "seed_on_curve",
                  "g_irreducible"):
            self.assertTrue(res[k], k)
        self.assertEqual(res["g_degrees"], (24, 10))
        self.assertEqual(res["simple_branch_points"], 49)
        self.assertEqual(res["genus_lower_bound"], 16)
        # the printed factorisation of the first version was Res_p(g, g_p) = -lc_p(g) disc_p(g)
        # (referee F11); the true discriminant gives the same 49 simple branch points
        self.assertTrue(res["resultant_is_minus_lc_times_disc"])
        self.assertEqual(res["simple_branch_points_from_disc"], 49)

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_discriminant_factorisation(self):
        """disc_p g itself (not the resultant): the multiplicities quoted in the note, section 4.2."""
        pari = cypari2.Pari()
        with open(FM.SEED1_G_FILE) as fh:
            g = pari(fh.read())
        D = pari.poldisc(g, "p")
        fa = pari.factor(D)
        mult = {str(fa[0][i]): int(fa[1][i]) for i in range(len(fa[0])) if pari.poldegree(fa[0][i], "r") <= 3}
        self.assertEqual(mult, {"r - 1": 42, "r": 12, "r + 1": 58, "2*r - 1": 4, "2*r + 1": 23,
                                "4*r^2 + r - 1": 2, "16*r^2 - 4*r - 5": 2, "4*r^3 - 7*r - 5": 4,
                                "16*r^3 - 24*r^2 - 3*r + 7": 2})
        big = sorted((int(pari.poldegree(fa[0][i], "r")), int(fa[1][i])) for i in range(len(fa[0]))
                     if pari.poldegree(fa[0][i], "r") > 3)
        self.assertEqual(big, [(7, 2), (49, 1), (56, 2)])

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_small_points_independently(self):
        pari = cypari2.Pari()
        with open(FM.SEED1_G_FILE) as fh:
            g = pari(fh.read())
        found = set()
        for d in range(1, 13):
            for n in range(-12, 13):
                from math import gcd
                if gcd(n, d) != 1:
                    continue
                for pr in pari.nfroots(None, pari.subst(g, "r", pari("%d/%d" % (n, d)))):
                    found.add((Fr(n, d), Fr(str(pr))))
        self.assertEqual(found, {(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(-1), Fr(0)), (Fr(1, 4), Fr(0)),
                                 (Fr(1, 2), Fr(0)), (Fr(-1, 2), Fr(0)), (Fr(3, 4), Fr(7, 4)),
                                 (Fr(1, 2), Fr(3, 4)), (Fr(-3, 2), Fr(-5, 4))})

    @unittest.skipUnless(HAVE_PARI and os.environ.get("P02_SLOW"), "set P02_SLOW=1 (about 3 min)")
    def test_divisibility_certificate(self):
        res = FM.seed1_curve_checks(n_certificate=5100)
        self.assertTrue(res["certificate_proves_divisibility"], res)


class TestSeed2(unittest.TestCase):
    def test_seed2_extension(self):
        K = FM.p4_from_ru(*FM.SEED_POINTS["seed2"]).elements
        ext = FM.seed2_extensions(K)
        good = [e for e in ext if e["almost"]]
        self.assertEqual([e["y"] for e in good], ["43953/39605"])
        self.assertFalse(good[0]["septuple"])
        p, q, vm1, v0, v1, v2 = K
        y = Fr(43953, 39605)
        self.assertIn(y, e_pm(v0, p, q, v2))
        self.assertTrue(is_sq(y * vm1 + 1))
        self.assertFalse(is_sq(y * v1 + 1))

    def test_census_closure(self):
        cen = load_census()
        if cen is None:
            self.skipTest("no census file")
        hits = []
        for K in FM.distinct_p4_sextuples(cen):
            for z, bad, why in FM.closure_extensions(K, 1):
                hits.append((K, z, bad))
                self.assertEqual(len(bad), 1)          # never a septuple
        found = {z for _, z, _ in hits}
        # only the two seeds (and their negatives) appear
        self.assertTrue(found <= {Fr(38269, 6480), Fr(-38269, 6480), Fr(43953, 39605), Fr(-43953, 39605)}, found)


class TestVerifiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="p02fam_")
        cls.cbin = None
        if shutil.which("gcc"):
            out = os.path.join(cls.tmp, "p02_verify")
            r = subprocess.run(["gcc", "-O2", "-std=c99", "-o", out, str(VERIFIER_B_SRC), "-lgmp"],
                               capture_output=True)
            if r.returncode == 0:
                cls.cbin = out

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _run(self, cert_path, size, strict):
        cmds = [[sys.executable, str(VERIFIER_A)]]
        if self.cbin:
            cmds.append([self.cbin])
        outs = []
        for cmd in cmds:
            args = cmd + ["--stream", "--size", str(size)] + (["--strict"] if strict else []) + [cert_path]
            pr = subprocess.run(args, capture_output=True, text=True)
            outs.append([json.loads(l[len("P02_SUMMARY "):]) for l in pr.stdout.splitlines()
                         if l.startswith("P02_SUMMARY ")])
        return outs

    def test_all_certificates(self):
        certs = FM.build_certificates(load_census())
        self.assertGreaterEqual(len(certs["5"]), 100)       # the period-3 family at >= 100 specialisations
        self.assertGreaterEqual(len(certs["7"]), 4)         # seeds 1, 2 and DKP a, b rebuilt
        for size, lst in certs.items():
            if not lst:
                continue
            path = os.path.join(self.tmp, "c%s.jsonl" % size)
            with open(path, "w") as fh:
                for c in lst:
                    fh.write(json.dumps(c) + "\n")
            outs = self._run(path, int(size), strict=True)
            for o in outs:
                self.assertEqual(len(o), len(lst))
                for v in o:
                    if size in ("5", "6"):
                        self.assertEqual(v["verdict"], "ACCEPT")
                    else:
                        self.assertEqual(v["verdict"], "REJECT")
                        self.assertEqual(v["nonsquare_list"], [[6, 7]])
                        self.assertEqual(v["zero_square_pairs"], 0)
            if len(outs) == 2:
                self.assertEqual([v["verdict"] for v in outs[0]], [v["verdict"] for v in outs[1]])


# ----------------------------------------------------------------------------
# apex-root coordinates, twin-d quintuples, the DKP surfaces
# ----------------------------------------------------------------------------
def rand_q(rng, lo=-30, hi=30, dmax=20):
    while True:
        v = Fr(rng.randint(lo, hi), rng.randint(1, dmax))
        if v != 0:
            return v


class TestApexRoots(unittest.TestCase):
    def test_identities_exact(self):
        # a^2 F3, a^2 F4, a^6 F5 of apex partners x = (X^2-1)/a are the stated products (exact, random)
        rng = random.Random(RNG_SEED + 10)
        for _ in range(60):
            a, X, Y, Z, W = (rand_q(rng) for _ in range(5))
            x, y, z, w = ((T * T - 1) / a for T in (X, Y, Z, W))
            self.assertEqual(a * a * Fk([a, x, y]), (Y * Y - (X + a) ** 2) * (Y * Y - (X - a) ** 2))
            m = lambda sg: X * X + Y * Y + Z * Z - 2 * sg * X * Y * Z - 1 - a * a
            self.assertEqual(a * a * Fk([a, x, y, z]), m(1) * m(-1))
            P = (X * X - 1) * (Y * Y - 1) * (Z * Z - 1) * (W * W - 1)
            q = lambda sg: P + a * a * (a * a + 2 - X * X - Y * Y - Z * Z - W * W - 2 * sg * X * Y * Z * W)
            self.assertEqual(a ** 6 * Fk([a, x, y, z, w]), q(1) * q(-1))
            self.assertEqual(FM.apex_r4(a, X, Y, Z), m(1))
            self.assertEqual(FM.apex_r5(a, X, Y, Z, W, -1), q(-1))

    @unittest.skipUnless(HAVE_SYMPY, "sympy missing")
    def test_symbolic(self):
        self.assertTrue(all(FM.apex_symbolic_checks().values()))
        self.assertTrue(all(FM.twind_symbolic_checks().values()))


KNOWN_DKP = {
    "DKP a": ([Fr(11825, 2016), Fr(51200, 693), Fr(9163, 92160), Fr(497, 990), Fr(551, 3080)],
              Fr(17577, 1760), Fr(10989, 280)),
    "DKP b": ([Fr(11825, 2016), Fr(51200, 693), Fr(9163, 92160), Fr(497, 990), Fr(10989, 280)],
              Fr(551, 3080), Fr(19035, 9856)),
}


class TestTwinD(unittest.TestCase):
    def test_random_points(self):
        # (m, n, lambda) -> twin-d quintuple: R4{a,b,e,f} and R4{a,c,e,f}; ef+1 and bc+1 formulas
        rng = random.Random(RNG_SEED + 11)
        done = 0
        while done < 40:
            m, n, lam = rand_q(rng, 2, 40, 17), rand_q(rng, 2, 40, 17), rand_q(rng)
            if m * m == 1 or n * n == 1 or m == n:
                continue
            a, s = FM.twind_point(m, n, lam)
            if a == 0:
                continue
            a_, b, c, e, f = FM.twind_quintuple(a, m, n, s)
            if 0 in (b, c, e, f):
                continue
            self.assertEqual(Fk([a, b, e, f]), 0)
            self.assertEqual(Fk([a, c, e, f]), 0)
            self.assertEqual(a * a * (e * f + 1), s * s)
            self.assertEqual(a * a * (b * c + 1), FM.twind_t2(a, m, n))
            self.assertEqual(set(d_pm_nonsq(a, e, f)), {b, c})
            done += 1

    def test_dkp_markov_points(self):
        for kind, (m, n, lam) in FM.DKP_MARKOV.items():
            a, s = FM.twind_point(m, n, lam)
            build = FM.dkpa_configurations if kind == "DKP a" else FM.dkpb_configurations
            recs = build(a, m, n, s)
            self.assertEqual(len(recs), 1)
            Q, x, y = KNOWN_DKP[kind]
            self.assertEqual(set(recs[0]["Q"]), set(Q))
            self.assertEqual((recs[0]["x"], recs[0]["y"]), (x, y))
            self.assertEqual(recs[0]["fails"], [(5, 6)])
            self.assertTrue(dioph(Q + [x]) and dioph(Q + [y]) and not is_sq(x * y + 1))
            # the Markov coordinates are the apex roots of e and f: DKP a (apex b1): e = e3, f = x;
            # DKP b (apex b4): e = y = e1, f = b1
            e, f = (Fr(551, 3080), x) if kind == "DKP a" else (y, Fr(11825, 2016))
            self.assertEqual((sqrt_or_none(a * e + 1), sqrt_or_none(a * f + 1)), (m, n))

    def test_dkp_relations_independent(self):
        # the five relations of each DKP type, with this file's own F_k
        b1, b2, b3, b4 = Fr(11825, 2016), Fr(51200, 693), Fr(9163, 92160), Fr(497, 990)
        e1, e2, e3, e4 = Fr(19035, 9856), Fr(10989, 280), Fr(551, 3080), Fr(17577, 1760)
        rel_a = [[b1, b2, b3, b4, e4], [b1, b2, e3, e4], [b1, b3, e3, e4], [b1, b2, b3, e3, e2], [b2, b4, e3, e2]]
        rel_b = [[b1, b2, b3, e2, e3], [b2, b4, e2, e3], [b2, b3, b4, e2, e1], [b1, b3, b4, e1], [b1, b4, e2, e1]]
        for rel in rel_a + rel_b:
            self.assertEqual(Fk(rel), 0)

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_fibre_polynomials(self):
        pari = FM.dkp_pari()
        for kind, (m, n, lam) in FM.DKP_MARKOV.items():
            N = FM.dkp_fibre_polynomial(kind, m, n, pari)
            self.assertEqual(pari.subst(N, "L", pari(FM.fmt(lam))), 0)
            recs = FM.dkp_fibre_configurations(kind, m, n, pari)
            self.assertEqual(sorted(r["fails"] for r in recs), [[(5, 6)], [(5, 6)]])   # the object and its negative
        # generic factorisation: DKP a 8 x 20; DKP b 4 x 22 + 4 x 24 (+ spurious lambda^12 and a square^8)
        N = FM.dkp_fibre_polynomial("DKP a", Fr(22, 10), Fr(27, 4), pari)
        f = pari.factor(N)
        self.assertEqual(sorted(int(pari.poldegree(f[0][i])) for i in range(len(f[0]))), [20] * 8)
        N = FM.dkp_fibre_polynomial("DKP b", Fr(22, 10), Fr(27, 4), pari)
        f = pari.factor(N)
        degs = sorted((int(pari.poldegree(f[0][i])), int(f[1][i])) for i in range(len(f[0])))
        self.assertEqual(degs, sorted([(1, 12), (2, 8)] + [(22, 1)] * 4 + [(24, 1)] * 4))

    @unittest.skipUnless(HAVE_PARI and shutil.which("Singular"), "cypari2 or Singular missing")
    def test_slice_genus_bounds(self):
        # the curves cut out by fixing m (resp. n) at the value of DKP a / DKP b: the factor through the
        # known point has these bidegrees and genus bounds modulo 1000003 (section 8.5 of the note)
        expect = {("DKP a", "m"): ((20, 22), 29), ("DKP a", "n"): ((20, 22), 30),
                  ("DKP b", "m"): ((24, 26), 36), ("DKP b", "n"): ((24, 28), 43)}
        for (kind, fixed), (bideg, g) in expect.items():
            r = FM.dkp_slice_genus_bound(kind, fixed)
            self.assertEqual([v for k, v in r.items() if k.startswith("bidegree")][0], bideg)
            self.assertEqual(max(v["genus_at_least"] for k, v in r.items() if k.startswith("projection")), g)

    def test_search_files(self):
        for kind, path in FM.DKP_SEARCH_FILES.items():
            if not os.path.exists(path):
                continue
            with open(path) as fh:
                st = json.load(fh)
            self.assertEqual(st["kind"], kind)
            self.assertGreaterEqual(st["done_height"], 10)
            for h in st["hits"]:
                els = [Fr(z) for z in h["Q"]] + [Fr(h["x"]), Fr(h["y"])]
                fails = [[i, j] for i, j in combinations(range(7), 2) if not is_sq(els[i] * els[j] + 1)]
                self.assertEqual(fails, [list(p) for p in h["fails"]])


def d_pm_nonsq(a, b, c):
    """d+- of a triple, computed from the sum and product (no square roots needed)."""
    s = 2 * (a + b + c + 2 * a * b * c)
    p = (a + b + c) ** 2 - 4 * (a * b + a * c + b * c + 1)
    r = sqrt_or_none(s * s - 4 * p)
    return [(s + r) / 2, (s - r) / 2]


# ----------------------------------------------------------------------------
# R-chains and period-3 walks
# ----------------------------------------------------------------------------
def group_add(T, P, Q):
    """Chord-tangent law on y^2 = (ax+1)(bx+1)(cx+1) (independent implementation)."""
    a, b, c = T
    A, B, C = a * b * c, a * b + a * c + b * c, a + b + c
    if P is None:
        return Q
    if Q is None:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2:
        if y1 + y2 == 0:
            return None
        lam = (3 * A * x1 * x1 + 2 * B * x1 + C) / (2 * y1)
    else:
        lam = (y2 - y1) / (x2 - x1)
    x3 = (lam * lam - B) / A - x1 - x2
    return (x3, -(y1 + lam * (x3 - x1)))


class TestChain(unittest.TestCase):
    TRIPLES = [(Fr(1), Fr(3), Fr(8)), (Fr(11825, 2016), Fr(51200, 693), Fr(9163, 92160)),
               (Fr(518, 45), Fr(7344, 185), Fr(4004, 1665)), (Fr(243, 560), Fr(1147, 5040), Fr(1100, 63))]

    def test_recurrence_and_group_law(self):
        from src.p02.regular import sextuple_discriminant
        for T in self.TRIPLES:
            ch = FM.chain(T, -3, 4)
            a, b, c = T
            r, s, t = (sqrt_or_none(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
            R = (1 / (a * b * c), r * s * t / (a * b * c))
            P, xs = (Fr(0), Fr(1)), []
            for k in range(1, 4):
                P = group_add(T, P, R)
                xs.append(P[0] if P else None)
            self.assertTrue(xs == [ch[1], ch[2], ch[3]] or xs == [ch[-1], ch[-2], ch[-3]])
            A = a * b * c
            for k in range(-2, 4):
                if ch[k] == 0:
                    continue
                self.assertEqual(ch[k - 1] * ch[k + 1] + 1, sextuple_discriminant(a, b, c, ch[k]) / (A * ch[k] - 1) ** 2)
                if ch[k + 1] != 0:
                    # consecutive chain elements extend T to a regular quintuple
                    self.assertEqual(Fk([a, b, c, ch[k], ch[k + 1]]), 0)

    @unittest.skipUnless(HAVE_PARI, "cypari2 missing")
    def test_chain_symbolic(self):
        res = FM.chain_symbolic()
        self.assertTrue(res["c2_closed_form"] and res["c1c3_identity"])
        self.assertEqual(res["G_c2_numerator_degrees"], (10, 6, 6))
        self.assertTrue(res["G_c2_numerator_irreducible"])

    def test_small_chain_search(self):
        res = FM.chain_search(3)
        self.assertGreater(res["tested"], 500)
        self.assertEqual(res["hits"], [])


class TestPeriod3(unittest.TestCase):
    def test_family(self):
        rng = random.Random(RNG_SEED + 12)
        done = 0
        while done < 30:
            p, mm = rand_q(rng), rand_q(rng)
            try:
                els = FM.period3_quintuple(p, mm)
            except (ValueError, ZeroDivisionError):
                continue
            if len(set(els)) < 5 or 0 in els:
                continue
            p_, q, v0, v1, v2 = els
            self.assertEqual(p_ * q, Fr(-3, 4))
            self.assertTrue(dioph(els))
            for u, v in ((v0, v1), (v1, v2), (v2, v0)):
                self.assertEqual(Fk([p_, q, u, v]), 0)
            done += 1


class TestClasses(unittest.TestCase):
    # DKP a and DKP b in their own labels: vertices 0..4 = Q (b1, b2, b3, b4, e3 resp. e2), 5 = x, 6 = y
    DKPA = [(0, 1, 2, 3, 5), (0, 1, 2, 4, 6), (0, 1, 4, 5), (0, 2, 4, 5), (1, 3, 4, 6)]
    DKPB = [(0, 1, 2, 4, 5), (1, 2, 3, 4, 6), (0, 2, 3, 6), (0, 3, 4, 6), (1, 3, 4, 5)]

    def test_builds_of_known_patterns(self):
        # class 175 (the chain class) has a rational build with one equation
        chain_class = [(0, 1, 2, 3, 5), (0, 1, 2, 3, 6), (0, 1, 2, 4, 5), (0, 1, 2, 6), (0, 1, 3, 4, 6)]
        b = FM.rational_builds(chain_class)
        self.assertEqual(min(b), 3)
        self.assertEqual(FM.common_apexes(chain_class), [0, 1])
        # DKP a (canonical labels): no build with one equation (3 free vertices), but one with two
        # equations (4 free vertices).  The first version said "no rational build" (cap 3); the
        # referee refuted it (research/P02_FAMILIES_REFEREE.md, F31).
        dkpa = [(0, 1, 2, 3, 5), (0, 1, 2, 4, 6), (0, 1, 3, 6), (0, 2, 3, 6), (1, 3, 4, 5)]
        self.assertEqual(FM.rational_builds(dkpa, max_free=3), {})
        self.assertEqual(min(FM.rational_builds(dkpa)), 4)
        self.assertEqual(FM.common_apexes(dkpa), [])

    def _check_build(self, pattern, build, n_free):
        """Replay a build with this file's own bookkeeping: every relation is used exactly once (as a
        determination or an equation), determined vertices only use built vertices, and there are
        n_free free vertices with at most two imposed squares each."""
        built, used, free = set(), [], 0
        for st in build:
            if st[0] == "free":
                self.assertNotIn(st[1], built)
                self.assertLessEqual(len(st[2]), 2)                    # a conic through 0: rational
                self.assertTrue(set(st[2]) <= built)
                self.assertTrue(all({st[1], w} != {5, 6} for w in st[2]))   # never the missing pair
                built.add(st[1])
                free += 1
            elif st[0] == "det":
                z, h = st[1], tuple(st[2])
                self.assertIn(z, h)
                self.assertTrue(set(h) - {z} <= built)
                built.add(z)
                used.append(h)
            else:
                h = tuple(st[1])
                self.assertTrue(set(h) <= built)
                used.append(h)
        self.assertEqual(built, set(range(7)))
        self.assertEqual(sorted(used), sorted(tuple(sorted(h)) for h in pattern))
        self.assertEqual(free, n_free)

    def test_dkp_builds_with_two_equations(self):
        """The builds of research/P02_FAMILIES.md section 10 for DKP a and DKP b (4 free vertices)."""
        for pat in (self.DKPA, self.DKPB):
            self.assertEqual(FM.rational_builds(pat, max_free=3), {})
            b = FM.rational_builds(pat)
            self.assertEqual(sorted(b), [4])
            self._check_build(pat, b[4], 4)
            self.assertEqual(sum(1 for st in b[4] if st[0] == "eq"), 2)
        ba = FM.rational_builds(self.DKPA)[4]
        # free b1, b2, b3, e3; x = d(b1, b3, e3); eq R4{b1,b2,e3,x}; b4, y = e(...); eq R4{b2,b4,e3,y}
        self.assertEqual([st[1] for st in ba if st[0] == "free"], [0, 1, 2, 4])
        self.assertEqual([tuple(st[1]) for st in ba if st[0] == "eq"], [(0, 1, 4, 5), (1, 3, 4, 6)])
        bb = FM.rational_builds(self.DKPB)[4]
        self.assertEqual([st[1] for st in bb if st[0] == "free"], [0, 1, 2, 3])
        self.assertEqual([tuple(st[1]) for st in bb if st[0] == "eq"], [(1, 2, 3, 4, 6), (0, 1, 2, 4, 5)])

    def test_dkp_a_build_is_rational_on_the_known_point(self):
        """Along the DKP-a build, the determined vertices are the regular extensions of the free ones:
        at DKP a, x = d(b1, b3, e3), b4 = e(b1, b2, b3, x), y = e(b1, b2, b3, e3), and the two equations
        R4{b1,b2,e3,x}, R4{b2,b4,e3,y} hold (own d/e formulas)."""
        b1, b2, b3, b4, e3 = (Fr(11825, 2016), Fr(51200, 693), Fr(9163, 92160), Fr(497, 990), Fr(551, 3080))
        x, y = Fr(17577, 1760), Fr(10989, 280)
        self.assertIn(x, d_pm(b1, b3, e3))
        self.assertEqual(Fk([b1, b2, e3, x]), 0)
        self.assertIn(b4, e_pm(b1, b2, b3, x))
        self.assertIn(y, e_pm(b1, b2, b3, e3))
        self.assertEqual(Fk([b2, b4, e3, y]), 0)

    CLASS42 = [(0, 1, 2), (0, 1, 2, 3, 5), (0, 1, 2, 4, 6), (0, 1, 3, 4, 5), (0, 2, 3, 4, 6)]

    def test_trivial_build(self):
        """Every class has the trivial build with all seven vertices free (five equations), so only the
        minimum number of equations is meaningful ("no rational build" is never true as such)."""
        trivial = [("free", z, ()) for z in range(7)] + [("eq", h) for h in self.CLASS42]
        self._check_build(self.CLASS42, trivial, 7)
        self.assertEqual(FM.rational_builds(self.CLASS42), {})          # none with <= 2 equations

    @unittest.skipUnless(os.environ.get("P02_SLOW"), "set P02_SLOW=1 (about 10 s)")
    def test_three_equations_for_class_42(self):
        self.assertEqual(min(FM.rational_builds(self.CLASS42, max_free=5)), 5)

    def test_class_table_file(self):
        if not os.path.exists(FM.CLASSES_FILE):
            self.skipTest("no class table")
        with open(FM.CLASSES_FILE) as fh:
            table = json.load(fh)
        self.assertEqual(len(table), 181)
        self.assertEqual(sum(1 for t in table if t["apexes"]), 64)
        self.assertTrue(all(t["rational_build_max_free"] == 4 for t in table))
        self.assertEqual(sum(1 for t in table if t["rational_build_free"] == 3), 20)
        self.assertEqual(sum(1 for t in table if t["rational_build_free"] == 4), 146)
        self.assertEqual(sum(1 for t in table if t["rational_build_free"] is not None and t["rational_build_free"] < 3), 0)
        none = [i for i, t in enumerate(table) if t["rational_build_free"] is None]
        self.assertEqual(none, [42, 109, 115, 116, 118, 120, 123, 125, 126, 168, 171, 174, 178, 179, 180])
        self.assertEqual(FM.build_summary(table),
                         {"1 equation": 20, "2 equations": 146, "none with <= 2 equations": 15})
        # DKP a and DKP b are among the 146 (compared through the canonical form of structure.py)
        from src.p02 import structure as S
        canon = {tuple(tuple(h) for h in S.pattern_canonical(t["pattern"])): t for t in table}
        for pat in (self.DKPA, self.DKPB):
            row = canon[tuple(S.pattern_canonical(pat))]
            self.assertEqual(row["rational_build_free"], 4)
            self._check_build(row["pattern"], row["rational_build"], 4)


if __name__ == "__main__":
    unittest.main()
