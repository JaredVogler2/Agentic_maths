#!/usr/bin/env python3
"""Tests for src/p02/extend.py and src/p02/mw.py (plain unittest; no pytest needed).

    python3 tests/p02/test_extend.py          # full run (~45 s on a loaded 4-CPU VM)
    python3 tests/p02/test_extend.py -v       # verbose
    python3 tests/p02/test_extend.py --mutants   # re-introduce each review-r2 bug in a temporary
                                                 # copy of src/p02: its tests must fail (~1 min)

Everything that needs PARI is skipped if cypari2 is missing.  Checks:
  * the 2-descent claim of mw.py, in both directions, on every point of a small box
    (all torsion translates included).  The curves cover rank 0..4 and torsion
    Z/2xZ/2, Z/2xZ/4, Z/2xZ/6 and Z/2xZ/8;
  * the enumerators: the ellipsoid visits every lattice point of the coset with
    v^T H v <= B, and the box visits exactly its lattice points.  Only
    lexicographically positive representatives are visited.  Radii inequalities;
    coords(P) is exact;
  * known extensions: Gibbs 2016 seed 1 -> exactly {38269/6480, 196/45}; seed 2 ->
    exactly {13/105, 43953/39605}; every 5-subset of the Gibbs 1999 sextuple -> exactly
    the missing element (radius 200); {1,3,8,120} -> 777480/8288641; {1,3,8} -> 120, and 0
    is excluded; the quadruples of known.py with 6 and 5 quintuple extensions -> exactly
    those, with the point counts quoted in EXTEND_README.md;
  * cross-checks: (i) a different triple of the same tuple (4 tuples); (ii) brute force
    over x = p/q with |p|, q <= N (5 triples, 1 quadruple); (iii) the regular extensions (4 tuples,
    also compared with src/p02/regular.py);
  * coverage metadata (review r2, F1-F3, F6, F9): no coverage claim (radius None,
    "NO COVERAGE CLAIM") for rank-uncertified runs, including r = 0, and for incomplete
    runs; the default triple is one whose rank certifies; the isogeny-class search
    certifies rank 1 on a curve where ellrank on E finds no point, and its a_p sanity
    check rejects non-isogenous curves; the phi-rank 2-saturation check (with a mutation
    test); strict JSON; input validation and CLI usage errors; the CLI's JSON file
    (cross run at the same check level, wall clock, atomic write);
  * the zero-square flag and strict mode, deterministic MW data, JSON metadata and
    provenance, the CLI and the benchmark.
Every extension the engine reports is re-verified here with this file's checker, which
shares no code with src/p02.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Fr
from itertools import combinations, product
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import importlib.util

HAVE_PARI = importlib.util.find_spec("cypari2") is not None and \
    importlib.util.find_spec("gmpy2") is not None

if HAVE_PARI:
    from src.p02 import extend as X  # noqa: E402
    from src.p02 import mw as MW  # noqa: E402


# ---------------------------------------------------------------- independent checker
def is_sq(q) -> bool:
    q = Fr(q)
    if q < 0:
        return False
    n, d = q.numerator, q.denominator
    return isqrt(n) ** 2 == n and isqrt(d) ** 2 == d


def is_dioph(xs) -> bool:
    xs = [Fr(x) for x in xs]
    return (all(x != 0 for x in xs) and len(set(xs)) == len(xs)
            and all(is_sq(u * w + 1) for u, w in combinations(xs, 2)))


def Q(*ss):
    return [Fr(s) for s in ss]


def strict_json(obj) -> str:
    """json.dumps that fails on inf/nan (strict JSON), round-tripped through a strict parser."""
    s = json.dumps(obj, allow_nan=False)

    def bad(c):
        raise ValueError("non-standard JSON constant %s" % c)
    json.loads(s, parse_constant=bad)
    return s


SEED1 = Q("243/560", "1147/5040", "1100/63", "7820/567", "95/112")
SEED1_EXT = set(Q("38269/6480", "196/45"))
SEED2 = Q("7657/420", "480/91", "441/260", "425/1092", "191840/273")
SEED2_EXT = set(Q("13/105", "43953/39605"))
GIBBS = Q("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16")
FERMAT = Q(1, 3, 8, 120)
EULER_EXT = Fr(777480, 8288641)
# triples with various torsion (found by a random search; PARI elltors)
T_Z2Z4 = Q("-49/32", "57/224", "2/7")        # rank 1
T_Z2Z6 = Q("-16/21", "15/14", "7/6")         # rank 1; -6/7 is a zero-square extension
T_Z2Z8 = Q("-4/3", "-7/12", "3/4")           # rank 0
T_UNCERT = Q("-56/125", "219786000/298149289", "15/7")  # ellrank effort 0: [1, 3], 1 point
T_RANK0 = Q("-3/2", "-5/6", "2/3")           # certified rank 0, torsion Z/2 x Z/4
# review r2, F1: T(2/23) of known.family_triple, torsion Z/2 x Z/6, ellrank [1, 1] with no
# point on E (effort <= 3); a generator (hhat 227.73) comes from isogenous curve #7
T_FAM = Q("521/92", "-2100/11983", "11799/2084")
T_FAM_EXT_H = 910.907                         # 4 hhat(G): the three x of v = +-2
# review r2, F3: no zero squares; (0,2,3) has effort-0 ellrank [3, 3] with only 2 points and
# never certifies, (1,2,3) has [3, 3] with 3 points
S_F3 = Q("-5/3", "11/60", "54400/149187", "-261927/994580",
         "-1584642556987258051985/622292541933746324268")

_MW = {}


def get_mw(triple, **kw):
    key = (tuple(map(str, triple)), tuple(sorted(kw.items())))
    if key not in _MW:
        _MW[key] = MW.TripleMW(*triple, **kw)
    return _MW[key]


def check_result(tc, res):
    """Every reported extension verifies with the independent checker; heights in the region;
    the coverage metadata is consistent with ``certified``; the JSON is strict."""
    for x, e in res.extensions.items():
        tc.assertTrue(is_dioph(res.elements + [x]), str(x))
        tc.assertNotEqual(x, 0)
        tc.assertNotIn(x, res.elements)
        if res.region == "ellipsoid":
            tc.assertLessEqual(e.height, res.region_radius * (1 + 1e-12))
        tc.assertAlmostEqual(e.height, res.mw.quad(e.v) if res.mw.r else 0.0, places=6)
        T = res.mw.point_of(e.v, e.t_index)
        tc.assertEqual(res.mw.x_of(T), x)
    tc.assertEqual(res.radius is not None, res.certified)
    tc.assertEqual(res.coverage_statement().startswith("NO COVERAGE CLAIM"), not res.certified)
    d = json.loads(strict_json(res.as_json(with_provenance=False)))
    tc.assertEqual(d["certified_radius"] is None, not res.certified)
    tc.assertEqual(res.mw.phi_rank, res.mw.r + 2)


# ================================================================= 2-descent claim
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestTwoDescentClaim(unittest.TestCase):
    CURVES = [SEED1[:2] + SEED1[3:4], Q(1, 3, 8), Q(3, 8, 120), T_Z2Z4, T_Z2Z6, T_Z2Z8]

    def test_claim_both_directions_on_box(self):
        """T in P + 2E(Q)  <=>  ax+1, bx+1, cx+1 squares, for all T = sum v_i G_i + t, |v_i| <= 1."""
        structures = set()
        for tri in self.CURVES:
            mw = get_mw(tri)
            structures.add(tuple(mw.torsion_structure))
            n_in = n_out = 0
            for v in product(range(-1, 2), repeat=mw.r):
                for ti in range(len(mw.torsion)):
                    T = mw.point_of(v, ti)
                    if len(T) == 1:
                        continue
                    x = mw.x_of(T)
                    in_coset = (all((vi - pi) % 2 == 0 for vi, pi in zip(v, mw.p_coords))
                                and ti in mw.coset_torsion)
                    squares = all(is_sq(y * x + 1) for y in tri)
                    self.assertEqual(in_coset, squares, (tri, v, ti, x))
                    n_in += in_coset
                    n_out += not in_coset
            self.assertGreater(n_in, 0, tri)
            self.assertGreater(n_out, 0, tri)
        self.assertEqual(structures, {(2, 2), (4, 2), (6, 2), (8, 2)})

    def test_model_and_P(self):
        for tri in self.CURVES:
            mw = get_mw(tri)
            a, b, c = tri
            self.assertEqual(mw.x_of(mw.P), 0)
            self.assertEqual(str(mw.point_of(mw.p_coords, mw.tP_index)), str(mw.P))
            # the model is Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab)
            D = mw.D
            e = [D * D * b * c, D * D * a * c, D * D * a * b]
            self.assertTrue(all(v.denominator == 1 for v in e))
            self.assertEqual(Fr(mw.ainvs[1]), sum(e))
            self.assertEqual(Fr(mw.ainvs[4]), e[0] * e[1] * e[2])
            self.assertEqual(mw.k, D * D * a * b * c)
            try:
                from src.p02 import regular as R
            except ImportError:  # pragma: no cover
                continue
            ainvs, D2, _, _ = R.monic_model(a, b, c)
            self.assertEqual([Fr(v) for v in ainvs], [Fr(v) for v in mw.ainvs])
            self.assertEqual(D2, D)

    def test_known_points_in_coset(self):
        """The points of the other seed elements and of the extensions lie in the coset."""
        mw = get_mw(SEED1[:2] + SEED1[3:4])
        for x in [SEED1[2], SEED1[4]] + sorted(SEED1_EXT):
            T = mw.point_from_x(x)
            v, ti = mw.coords(T)
            self.assertTrue(all((vi - pi) % 2 == 0 for vi, pi in zip(v, mw.p_coords)))
            self.assertIn(ti, mw.coset_torsion)


# ================================================================= enumeration
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestEnumeration(unittest.TestCase):
    def setUp(self):
        self.mw = get_mw(SEED1[:2] + SEED1[3:4])     # rank 4, P coords (0, 1, 0, -1)

    @staticmethod
    def lexpos(v):
        for vi in reversed(v):
            if vi:
                return vi > 0
        return True

    def naive(self, bound_box, keep, mw=None):
        mw = mw or self.mw
        out = set()
        for v in product(*[range(-L, L + 1) for L in bound_box]):
            if any((vi - pi) % 2 for vi, pi in zip(v, mw.p_coords)) or not self.lexpos(v):
                continue
            if keep(v):
                for ti in mw.coset_torsion:
                    out.add((v, ti))
        return out

    def test_ellipsoid_visits_every_point_of_height_le_B(self):
        cases = [(self.mw, 150.0, 100),                          # rank 4
                 (get_mw([SEED2[i] for i in (0, 1, 3)]), 45.0, 100),  # rank 6
                 (get_mw(Q(3, 8, 120)), 400.0, 20),              # rank 2
                 (get_mw(T_Z2Z6), 300.0, 10)]                    # rank 1, 3 torsion translates
        for mw, B, least in cases:
            seen = {}
            for T, v, ti in mw.enumerate_coset("ellipsoid", B):
                self.assertNotIn((v, ti), seen)
                seen[(v, ti)] = T
            box = mw.box_for_radius(B)
            truth = self.naive(box, lambda v: mw.quad(v) <= B, mw=mw)
            self.assertTrue(truth <= set(seen), truth - set(seen))
            self.assertTrue(all(mw.quad(v) <= B * (1 + 1e-6) for v, _ in seen))
            self.assertGreater(len(truth), least)
            for (v, ti), T in list(seen.items())[::37]:          # incremental points are exact
                self.assertEqual(str(T), str(mw.point_of(v, ti)))

    def test_box_visits_exactly_the_box(self):
        mw = self.mw
        got = [(v, ti) for _, v, ti in mw.enumerate_coset("box", 2)]
        self.assertEqual(len(got), len(set(got)))
        self.assertEqual(set(got), self.naive([2] * 4, lambda v: True))
        self.assertEqual(len(got), 18)        # 3*2*3*2 parity-matching v, halved by sign
        got = {(v, ti) for _, v, ti in mw.enumerate_coset("box", [1, 3, 2, 1])}
        self.assertEqual(got, self.naive([1, 3, 2, 1], lambda v: True))

    def test_radii(self):
        mw = self.mw
        for L in (1, 2, 5, 9):
            sharp, eig = mw.box_radius(L)
            self.assertEqual((sharp, eig), mw.box_radius(L, lattice_only=True))   # certified curve
            self.assertGreaterEqual(sharp, eig)
            self.assertAlmostEqual(eig / (1 - 1e-9), mw.lambda_min * (L + 1) ** 2, places=6)
            # box_for_radius rounds up at the exact boundary, so L or L + 1
            self.assertTrue(all(Li <= L + 1 for Li in mw.box_for_radius(sharp)))
            self.assertTrue(any(Li >= L for Li in mw.box_for_radius(sharp)))
        for B in (10.0, 55.5, 300.0):
            box = mw.box_for_radius(B)
            self.assertGreaterEqual(mw.box_radius(box)[0], B)
            self.assertTrue(all(x > 0 for x in mw.Hinv_diag))
            self.assertTrue(all(1 / h >= mw.lambda_min * (1 - 1e-9) for h in mw.Hinv_diag))

    def test_box_radius_gated_by_rank_certification(self):
        """Review r2 F1: box_radius is a coverage radius only for a certified rank."""
        unc = get_mw(T_UNCERT, max_effort=0, isogeny_search=False)          # r = 2 < 3
        self.assertFalse(unc.rank_certified)
        self.assertEqual(unc.box_radius(3), (0.0, 0.0))
        self.assertGreater(unc.box_radius(3, lattice_only=True)[0], 0.0)
        fam = get_mw(T_FAM, isogeny_search=False)                             # r = 0, rank 1
        self.assertEqual((fam.r, fam.rank_certified), (0, False))
        self.assertEqual(fam.box_radius(3), (0.0, 0.0))
        self.assertEqual(fam.box_radius(3, lattice_only=True), (float("inf"), float("inf")))
        z8 = get_mw(T_Z2Z8)                                                  # certified rank 0
        self.assertEqual((z8.r, z8.rank_certified), (0, True))
        self.assertEqual(z8.box_radius(3), (float("inf"), float("inf")))

    def test_deterministic_mw_data(self):
        tri = SEED1[:2] + SEED1[3:4]
        m1 = MW.TripleMW(*tri)
        MW.TripleMW(*SEED2[:3])                    # unrelated PARI work in between
        m1.pari.random()
        m2 = MW.TripleMW(*tri)
        self.assertEqual([str(g) for g in m1.gens], [str(g) for g in m2.gens])
        self.assertEqual(m1.p_coords, m2.p_coords)
        f1 = MW.TripleMW(*T_FAM, max_effort=1)     # isogeny search: deterministic as well
        m1.pari.random()
        f2 = MW.TripleMW(*T_FAM, max_effort=1)
        self.assertTrue(f1.rank_certified)
        self.assertEqual([str(g) for g in f1.gens], [str(g) for g in f2.gens])
        self.assertEqual(f1.isogeny_info, f2.isogeny_info)

    def test_fincke_pohst_form(self):
        import random
        rnd = random.Random(2)
        R = self.mw._gauss
        r = self.mw.r
        for _ in range(200):
            v = [rnd.randint(-9, 9) for _ in range(r)]
            q = sum(R[i][i] * (v[i] + sum(R[i][j] * v[j] for j in range(i + 1, r))) ** 2
                    for i in range(r))
            self.assertAlmostEqual(q, self.mw.quad(v), delta=1e-9 * max(1.0, q))
            self.assertAlmostEqual(self.mw.quad(v), self.mw.height(self.mw.point_of(v)),
                                   delta=1e-9 * max(1.0, q))

    def test_box_and_ellipsoid_agree(self):
        rb = X.extend(SEED1, triple=(0, 1, 3), L=3, mw=self.mw)
        re = X.extend(SEED1, triple=(0, 1, 3), height=rb.radius, mw=self.mw)
        self.assertEqual({x for x, e in rb.extensions.items() if e.height <= rb.radius},
                         set(re.extensions))
        self.assertEqual(set(rb.extensions), SEED1_EXT)
        self.assertLess(re.points, rb.points)


# ================================================================= rank certification
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestRankCertification(unittest.TestCase):
    def test_isogeny_search_certifies_rank1(self):
        """Review r2 F1: ellrank finds no point on E_{T(2/23)}; isogenous curve 7 does."""
        plain = get_mw(T_FAM, isogeny_search=False)
        self.assertEqual((plain.rank_lower, plain.rank_upper, plain.r), (1, 1, 0))
        self.assertIsNone(plain.isogeny_info)
        mw = get_mw(T_FAM)
        self.assertTrue(mw.rank_certified)
        self.assertEqual(mw.r, 1)
        self.assertTrue(any(s.startswith("isogenous curve") for s in mw.points_added), mw.points_added)
        self.assertEqual(mw.isogeny_info["status"], "ok")
        self.assertEqual(mw.isogeny_info["class_size"], 8)
        self.assertAlmostEqual(mw.H[0][0], 227.7266, places=3)
        self.assertEqual(mw.torsion_structure, [6, 2])
        # every curve of the class passed the a_p sanity check before its bound was used
        self.assertEqual(len(mw.isogeny_info["curves"]), 7)
        self.assertTrue(all(c["ap_check"] for c in mw.isogeny_info["curves"]))
        strict_json(mw.metadata())
        res = X.extend(T_FAM, height=1000, mw=mw)
        check_result(self, res)
        self.assertTrue(res.certified)
        exts = res.sorted_extensions()
        self.assertEqual(exts[0].x, Fr(-92, 521))
        self.assertEqual(len(exts), 4)
        for e in exts[1:]:                              # the extensions F1 found missing
            self.assertAlmostEqual(e.height, T_FAM_EXT_H, places=2)
            self.assertTrue(is_dioph(T_FAM + [e.x]))
            self.assertGreater(len(str(e.x.numerator)), 300)

    def test_same_ap_sanity_check(self):
        """_same_ap accepts E itself and the curves of ellisomat(E), and rejects a curve of
        another triple (a different isogeny class) and a quadratic twist of E."""
        mw = get_mw(T_FAM)
        pari = mw.pari
        self.assertTrue(mw._same_ap(mw.E))
        L = pari.ellisomat(mw.E)[0]
        for i in range(len(L)):
            self.assertTrue(mw._same_ap(pari.ellinit(L[i][0])), i)
        self.assertFalse(mw._same_ap(get_mw(T_Z2Z6).E))
        self.assertFalse(mw._same_ap(pari.ellinit(pari.elltwist(mw.E, 5))))

    def test_phi_rank_and_mutation(self):
        """phi-rank r + 2 on every test curve; it detects a basis of index 2 (not 3)."""
        for tri in TestTwoDescentClaim.CURVES + [T_FAM, T_RANK0]:
            mw = get_mw(tri)
            self.assertEqual(mw.phi_rank, mw.r + 2, tri)
        mw = get_mw(SEED1[:2] + SEED1[3:4])
        G = list(mw.gens)
        E, pari = mw.E, mw.pari
        self.assertEqual(mw.phi_rank_of(G), 6)
        self.assertEqual(mw.phi_rank_of([pari.ellmul(E, G[0], 2)] + G[1:]), 5)     # index 2
        self.assertEqual(mw.phi_rank_of([pari.ellmul(E, G[0], 3)] + G[1:]), 6)     # index 3: odd
        self.assertEqual(mw.phi_rank_of([pari.elladd(E, G[0], G[1])] + G[1:]), 6)  # unimodular
        self.assertEqual(mw.phi_rank_of([pari.elladd(E, G[0], G[1]), pari.ellsub(E, G[0], G[1])]
                                        + G[2:]), 5)                                 # index 2
        self.assertEqual(mw.phi_rank_of([]), 2)                                      # torsion only
        # phi(P) = (bc, ac, ab) mod squares, and phi(T) has a square product (= Y^2, or the
        # square of the replaced entry at 2-torsion points)
        a, b, c = mw.a, mw.b, mw.c
        for comp, y in zip(mw.phi(mw.P), (b * c, a * c, a * b)):
            self.assertTrue(is_sq(Fr(comp) * y))
        for T in G + mw.torsion[1:]:
            u, v, w = mw.phi(T)
            self.assertTrue(is_sq(u * v * w))


# ================================================================= known extensions
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestKnownExtensions(unittest.TestCase):
    def test_seed1_exact(self):
        res = X.extend(SEED1, height=60, check_triple="all")
        check_result(self, res)
        self.assertTrue(res.certified)
        self.assertEqual(set(res.extensions), SEED1_EXT)
        self.assertGreaterEqual(res.radius, max(e.height for e in res.extensions.values()))
        x, y = sorted(SEED1_EXT)
        self.assertFalse(is_sq(x * y + 1))                 # almost-septuple, not a septuple

    def test_seed1_box(self):
        res = X.extend(SEED1, triple=(0, 1, 3), L=4)
        check_result(self, res)
        self.assertEqual(set(res.extensions), SEED1_EXT)
        self.assertGreaterEqual(res.radius, max(e.height for e in res.extensions.values()))
        self.assertIsNotNone(res.radius_eig)

    def test_seed2_exact(self):
        res = X.extend(SEED2, height=60)
        check_result(self, res)
        self.assertTrue(res.certified)
        self.assertEqual(set(res.extensions), SEED2_EXT)

    def test_gibbs_five_subsets(self):
        """EXTEND_README: every 5-subset has exactly the missing element up to radius 200."""
        for miss in range(6):
            S = [g for i, g in enumerate(GIBBS) if i != miss]
            res = X.extend(S, height=200)
            check_result(self, res)
            self.assertTrue(res.certified)
            self.assertEqual(res.mw.r, 3)
            self.assertEqual(set(res.extensions), {GIBBS[miss]}, (miss, sorted(map(str, res.extensions))))

    def test_fermat_quadruple(self):
        res = X.extend(FERMAT, height=40)
        check_result(self, res)
        self.assertIn(EULER_EXT, res.extensions)
        rc = X.regular_check(res)
        self.assertTrue(rc["agree"], rc)
        self.assertEqual(rc["excluded"], ["0"])

    def test_triple_138(self):
        res = X.extend(Q(1, 3, 8), height=40, check_triple="all")
        check_result(self, res)
        self.assertIn(Fr(120), res.extensions)
        self.assertIn(EULER_EXT, res.extensions)
        self.assertNotIn(Fr(0), res.extensions)
        self.assertGreaterEqual(res.x_zero_seen, 1)            # T = P was visited, x = 0 dropped
        self.assertTrue(X.regular_check(res)["agree"])

    def test_known_py_multi_extension_quadruples(self):
        """known.py's reconstructions (coset boxes) agree with the certified engine; the
        radius-80 point counts are the ones in EXTEND_README.md (review r2, F4)."""
        from src.p02 import known as K
        counts = {}
        for o in K.MULTI_EXTENSIONS:
            for tri in ((0, 1, 2), (1, 2, 3)):
                res = X.extend(list(o.elements), triple=tri, height=80)
                check_result(self, res)
                self.assertTrue(res.certified)
                self.assertEqual(set(res.extensions), set(o.extensions), o.name)
                counts[(o.name.split()[0], tri)] = (res.mw.r, res.points)
            self.assertTrue(X.regular_check(res)["agree"])
        self.assertEqual(sorted(counts.values()), sorted([(5, 416), (7, 786), (4, 172), (5, 467)]),
                         counts)

    def test_zero_square_and_strict(self):
        res = X.extend(T_Z2Z6, height=30)
        check_result(self, res)
        x0 = Fr(-6, 7)
        self.assertIn(x0, res.extensions)
        self.assertTrue(res.extensions[x0].zero_square)
        self.assertLess(res.extensions[x0].height, 1e-9)      # a torsion point
        strict = X.extend(T_Z2Z6, height=30, strict=True)
        self.assertNotIn(x0, strict.extensions)
        self.assertEqual(set(strict.extensions),
                         {x for x, e in res.extensions.items() if not e.zero_square})

    def test_rank_uncertified_path(self):
        mw0 = get_mw(T_UNCERT, max_effort=0, isogeny_search=False)
        self.assertEqual((mw0.rank_lower, mw0.rank_upper), (1, 3))
        self.assertEqual(mw0.points_added, ["P"])
        self.assertEqual(mw0.r, 2)
        self.assertFalse(mw0.rank_certified)
        res = X.extend(T_UNCERT, height=40, mw=mw0)
        self.assertFalse(res.certified)
        self.assertTrue(any("UNCERTIFIED" in s for s in res.assumptions()))
        full = X.extend(T_UNCERT, height=40)                 # default effort certifies rank 3
        self.assertTrue(full.certified)
        self.assertEqual(full.mw.r, 3)
        self.assertTrue(set(res.extensions) <= set(full.extensions))
        # effort 0 plus the isogeny class also certifies rank 3
        iso = get_mw(T_UNCERT, max_effort=0)
        self.assertTrue(iso.rank_certified)
        self.assertEqual(iso.r, 3)
        self.assertTrue(any(s.startswith("isogenous curve") for s in iso.points_added))
        self.assertEqual(set(X.extend(T_UNCERT, height=40, mw=iso).extensions), set(full.extensions))

    def test_json_metadata(self):
        res = X.extend(SEED2, triple=(1, 2, 3), L=3)
        d = json.loads(strict_json(res.as_json()))
        for key in ("triple_indices", "triple_choice", "curve", "region", "requested_bound",
                    "region_radius", "region_radius_eig", "certified", "certified_radius",
                    "certified_radius_eig", "points_examined", "assumptions", "coverage_statement",
                    "extensions", "provenance", "complete", "check_triple", "max_points"):
            self.assertIn(key, d)
        c = d["curve"]
        for key in ("rank_lower", "rank_upper", "rank_certified", "generators", "torsion_structure",
                    "saturation_bound", "lambda_min", "height_matrix", "P_coords", "rand_seed",
                    "effort", "max_effort", "isogeny_search", "phi_rank", "extra_x"):
            self.assertIn(key, c)
        self.assertEqual(c["rank_lower"], 4)
        self.assertEqual(len(c["generators"]), 4)
        self.assertEqual((c["rand_seed"], c["max_effort"], c["phi_rank"]), (1, 3, 6))
        self.assertEqual(d["requested_bound"], [3, 3, 3, 3])
        self.assertTrue(d["certified"])
        self.assertEqual(d["certified_radius"], d["region_radius"])
        self.assertEqual({e["x"] for e in d["extensions"]} & {"13/105", "43953/39605"},
                         {e["x"] for e in d["extensions"]})
        p = d["provenance"]
        for key in ("source_commit", "engine_source_sha256", "argv", "versions", "host",
                    "start_time_utc", "engine_files_modified_since_commit"):
            self.assertIn(key, p)
        self.assertEqual(set(p["engine_source_sha256"]), {"extend.py", "mw.py"})
        self.assertTrue(all(len(h) == 64 for h in p["engine_source_sha256"].values()))
        for key in ("python", "pari", "cypari2", "gmpy2"):
            self.assertTrue(p["versions"][key], key)


# ================================================================= coverage metadata
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestCoverageMetadata(unittest.TestCase):
    def test_uncertified_rank0_makes_no_claim(self):
        """Review r2 F1: r = 0 with rank [1, 1] must not report radius inf."""
        mw0 = get_mw(T_FAM, isogeny_search=False)
        res = X.extend(T_FAM, height=50, mw=mw0)
        check_result(self, res)
        self.assertFalse(res.certified)
        self.assertIsNone(res.radius)
        self.assertIsNone(res.radius_eig)
        self.assertEqual(res.region_radius, float("inf"))          # the (trivial) lattice statement
        self.assertTrue(res.coverage_statement().startswith("NO COVERAGE CLAIM"))
        self.assertIn("rank not certified", res.coverage_statement())
        d = json.loads(strict_json(res.as_json(with_provenance=False)))
        self.assertIsNone(d["certified_radius"])
        self.assertEqual(d["region_radius"], "inf")
        self.assertEqual(set(res.extensions), {Fr(-92, 521)})
        box = X.extend(T_FAM, L=5, mw=mw0)
        self.assertIsNone(box.radius)
        self.assertIsNone(box.radius_eig)
        # the checks do not pass vacuously on an uncertified result
        bf = X.brute_force_check(res, 60)
        self.assertFalse(bf["agree"])
        self.assertFalse(bf["mismatch"])
        self.assertIn("reason", bf)
        rc = X.regular_check(res)
        self.assertFalse(rc["agree"])
        self.assertIn("reason", rc)
        # with the isogeny search the same triple certifies and finds the extensions of F1
        full = X.extend(T_FAM, height=1000, mw=get_mw(T_FAM))
        self.assertTrue(full.certified)
        self.assertTrue(set(res.extensions) < set(full.extensions))

    def test_incomplete_run_makes_no_claim(self):
        """Review r2 F2(a): max_points hit -> no radius, although the region radius is 60."""
        res = X.extend(SEED1, triple=(0, 1, 3), height=60, max_points=5)
        check_result(self, res)
        self.assertFalse(res.complete)
        self.assertFalse(res.certified)
        self.assertTrue(res.mw.rank_certified)
        self.assertIsNone(res.radius)
        self.assertEqual(res.region_radius, 60.0)
        self.assertEqual(res.points, 5)
        st = res.coverage_statement()
        self.assertTrue(st.startswith("NO COVERAGE CLAIM"), st)
        self.assertIn("enumeration incomplete", st)
        self.assertTrue(any("ENUMERATION INCOMPLETE" in s for s in res.assumptions()))
        full = X.extend(SEED1, triple=(0, 1, 3), height=60)
        self.assertTrue(full.certified)
        self.assertEqual(set(full.extensions), SEED1_EXT)
        self.assertTrue(all(e.height < 60 for e in full.extensions.values()))
        self.assertEqual(set(res.extensions), set())               # both would have been missed

    def test_uncertified_positive_rank_makes_no_claim(self):
        """Review r2 F2(b): r = 2 < 3 misses 30091700952368/15403252410875 (hhat 39.26 <= 40)."""
        mw0 = get_mw(T_UNCERT, max_effort=0, isogeny_search=False)
        res = X.extend(T_UNCERT, height=40, mw=mw0)
        check_result(self, res)
        self.assertIsNone(res.radius)
        self.assertEqual(res.region_radius, 40.0)
        self.assertTrue(res.coverage_statement().startswith("NO COVERAGE CLAIM"))
        full = X.extend(T_UNCERT, height=40)
        missed = Fr(30091700952368, 15403252410875)
        self.assertIn(missed, full.extensions)
        self.assertNotIn(missed, res.extensions)
        self.assertAlmostEqual(full.extensions[missed].height, 39.26, delta=0.01)
        self.assertTrue(is_dioph(T_UNCERT + [missed]))

    def test_certified_rank0_is_finite_and_strict_json(self):
        """Review r2 F9(b): a certified rank-0 run has radius inf in Python, "inf" in JSON."""
        res = X.extend(T_RANK0, height=10)
        check_result(self, res)
        self.assertTrue(res.certified)
        self.assertEqual((res.mw.r, res.mw.rank_upper), (0, 0))
        self.assertEqual(res.radius, float("inf"))
        self.assertIn("finite", res.coverage_statement())
        d = json.loads(strict_json(res.as_json()))
        self.assertEqual(d["certified_radius"], "inf")
        self.assertEqual(d["curve"]["lambda_min"], "inf")


# ================================================================= default triple
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestTripleChoice(unittest.TestCase):
    def test_prefers_triple_whose_points_were_found(self):
        """Review r2 F3: (0,2,3) and (1,2,3) both have effort-0 bounds [3, 3]; only (1,2,3)
        certifies, and it is now the default."""
        self.assertTrue(is_dioph(S_F3))
        self.assertFalse(any(u * w == -1 for u, w in combinations(S_F3, 2)))
        cands = X.triple_candidates(S_F3)
        order = [c["triple"] for c in cands]
        self.assertLess(order.index((1, 2, 3)), order.index((0, 2, 3)))
        self.assertEqual(X.choose_triple(S_F3), (1, 2, 3))
        res = X.extend(S_F3, height=50)
        check_result(self, res)
        self.assertEqual(res.triple, (1, 2, 3))
        self.assertTrue(res.certified)
        self.assertEqual(res.triple_choice["method"], "auto")
        # (0,2,3) stays at 2 points below the bound 3 (also with max_effort 3 and the isogeny
        # search, review r2 and EXTEND_README); cheap settings here
        bad = X.extend(S_F3, triple=(0, 2, 3), height=50, max_effort=1, isogeny_search=False)
        self.assertFalse(bad.certified)
        self.assertEqual((bad.mw.r, bad.mw.rank_upper), (2, 3))
        self.assertIsNone(bad.radius)

    def test_moves_past_an_uncertifiable_candidate(self):
        """Review r2 F3 (second example): T(2/23) + {-92/521}; (0,1,2) has the smallest
        bound (rank 1) but no point unless the isogeny class is searched."""
        S = T_FAM + [Fr(-92, 521)]
        self.assertTrue(is_dioph(S))
        idx, mw, ch = X.choose_triple_mw(S, isogeny_search=False)
        self.assertEqual(idx, (0, 1, 3))
        self.assertTrue(mw.rank_certified)
        self.assertEqual([t["triple"] for t in ch["tried"]], [[0, 1, 2], [0, 1, 3]])
        self.assertFalse(ch["tried"][0]["rank_certified"])
        self.assertIsNone(ch["warning"])
        res = X.extend(S, triple=idx, mw=mw, height=30)
        check_result(self, res)
        self.assertTrue(res.certified)
        idx, mw, ch = X.choose_triple_mw(S)                    # isogeny search on (default)
        self.assertEqual(idx, (0, 1, 2))
        self.assertTrue(mw.rank_certified)
        self.assertEqual(mw.r, 1)

    def test_fallback_when_nothing_certifies(self):
        res = X.extend(T_UNCERT, height=40, max_effort=0, isogeny_search=False)
        self.assertFalse(res.certified)
        self.assertIsNotNone(res.triple_choice["warning"])
        self.assertTrue(any(s.startswith("TRIPLE CHOICE") for s in res.assumptions()))
        self.assertTrue(res.coverage_statement().startswith("NO COVERAGE CLAIM"))

    def test_choice_is_deterministic(self):
        pari = MW.default_pari()
        picks = set()
        for seed in (3, 12345):
            pari.setrand(seed)
            pari.random()
            picks.add((X.choose_triple(SEED1), X.choose_triple(GIBBS[:5])))
        self.assertEqual(len(picks), 1)


# ================================================================= cross-checks
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestCrossChecks(unittest.TestCase):
    def test_different_triples(self):
        cases = [(SEED1, (0, 1, 3), (1, 2, 4), SEED1_EXT),
                 (SEED2, (1, 2, 3), (0, 3, 4), SEED2_EXT),
                 (FERMAT, (0, 1, 2), (1, 2, 3), {EULER_EXT}),
                 ([g for i, g in enumerate(GIBBS) if i != 4], (0, 1, 3), (1, 2, 3), {GIBBS[4]})]
        for S, t1, t2, must in cases:
            rep = X.cross_check(S, t1, t2, 60.0, 60.0)
            self.assertTrue(rep["agree"], rep)
            self.assertTrue({str(x) for x in must} <= set(rep["common"]), rep["common"])
            for r in rep["results"]:
                check_result(self, r)

    def test_brute_force(self):
        cases = [(Q(1, 3, 8), 2000), (Q(3, 8, 120), 3000), (T_Z2Z4, 2500), (T_Z2Z6, 1200),
                 (Q(2, 4, 12), 1000)]
        nonvacuous = 0
        for S, N in cases:
            res = X.extend(S, height=40)
            rep = X.brute_force_check(res, N)
            self.assertTrue(rep["agree"], rep)
            in_cov = [x for x in rep["brute"] if x not in dict(rep["brute_outside_coverage"])]
            nonvacuous += len(in_cov)
            for x in rep["brute"]:
                self.assertTrue(is_dioph(S + [Fr(x)]))
        self.assertGreaterEqual(nonvacuous, 6)

    def test_brute_force_quadruple(self):
        S = T_Z2Z6 + [Fr(-910, 1083)]
        self.assertTrue(is_dioph(S))
        res = X.extend(S, height=40)
        rep = X.brute_force_check(res, 3500)
        self.assertTrue(rep["agree"], rep)
        self.assertEqual(rep["brute"], ["-1680/3481", "624/847"])
        self.assertEqual(set(res.extensions), set(Q("-1680/3481", "624/847")))

    def test_regular_extensions(self):
        for S in (FERMAT, SEED1[:4], Q(1, 3, 8), T_Z2Z4):
            res = X.extend(S, height=45)
            rc = X.regular_check(res)
            self.assertTrue(rc["agree"], rc)
            self.assertIs(rc["regular_py"], True)
            self.assertGreaterEqual(len(rc["in_coverage"]), 1)
        self.assertIn(Fr(196, 45), X.regular_extensions_own(SEED1[:4]))


# ================================================================= robustness
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestRobustness(unittest.TestCase):
    def test_strict_needs_a_strict_input(self):
        """Review r2 F6: S = {1, -1, 24/25} has 1*(-1) + 1 = 0."""
        S = Q(1, -1, "24/25")
        self.assertTrue(is_dioph(S))
        with self.assertRaises(ValueError):
            X.extend(S, height=30, strict=True)
        with self.assertRaises(ValueError):
            X.brute_force_extensions(S, 50, strict=True)
        res = X.extend(S, height=30)                       # the literal convention is fine
        check_result(self, res)
        self.assertTrue(res.certified)
        self.assertEqual(set(res.extensions), set(Q("-24/25", "-577200/591361", "237336/931225")))
        self.assertTrue(X.brute_force_check(res, 60)["agree"])
        rc = X.regular_check(res)
        self.assertEqual(len(rc["regular"]), len(set(rc["regular"])))     # d+ = d- listed once

    def test_numpy_integer_box(self):
        """Review r2 F9(a)."""
        import numpy as np
        a = X.extend(FERMAT, L=np.int64(3))
        b = X.extend(FERMAT, L=3)
        self.assertEqual(a.bound, b.bound)
        self.assertEqual(set(a.extensions), set(b.extensions))
        self.assertEqual(a.points, b.points)
        with self.assertRaises(ValueError):
            X.extend(FERMAT, L=-1)
        with self.assertRaises(ValueError):
            X.extend(FERMAT, height=float("inf"))

    def test_identical_triples_rejected(self):
        """Review r2 F9(d): comparing a triple with itself would pass vacuously."""
        with self.assertRaises(ValueError):
            X.cross_check(Q(1, 3, 8), (0, 1, 2), (0, 1, 2), 20.0, 20.0)
        with self.assertRaises(ValueError):
            X.cross_check(FERMAT, (0, 1, 2), (2, 1, 0), 20.0, 20.0)
        r = X.extend(FERMAT, triple=(0, 1, 2), height=20)
        with self.assertRaises(ValueError):
            X.compare_results(r, r)

    def test_cli_usage_errors(self):
        """Review r2 F9(c): usage errors, not tracebacks."""
        for args in ([], ["1", "3"], ["1", "3", "x/y"], ["1", "3", "8", "--triple", "0,1,2", "--cross", "2,1,0"],
                     ["1", "3", "8", "--triple", "0,1,5"], ["1", "-1", "24/25", "--strict"]):
            p = subprocess.run([sys.executable, "-m", "src.p02.extend"] + args, cwd=str(REPO),
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(p.returncode, 2, (args, p.stderr[-300:]))
            self.assertIn("usage", p.stderr)
            self.assertNotIn("Traceback", p.stderr)


# ================================================================= CLI and bench
@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestCLIAndBench(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "r.json"
            args = ["1", "3", "8", "120", "--height", "20", "--brute", "200", "--cross", "1,2,3",
                    "--check-triple", "all", "--json", str(out)]
            p = subprocess.run([sys.executable, "-m", "src.p02.extend"] + args,
                               cwd=str(REPO), capture_output=True, text=True, timeout=300)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("777480/8288641", p.stdout)
            d = json.loads(strict_json(json.loads(out.read_text())))
            self.assertEqual(d["command_line"], "python3 -m src.p02.extend " + " ".join(args))
            self.assertEqual(d["result"]["triple_indices"], [0, 1, 2])
            self.assertEqual(d["cross_check"]["triple2"], [1, 2, 3])
            self.assertEqual([e["x"] for e in d["result"]["extensions"]], ["777480/8288641"])
            self.assertTrue(d["result"]["certified"])
            self.assertTrue(d["brute_check"]["agree"])
            self.assertTrue(d["regular_check"]["agree"])
            self.assertTrue(d["cross_check"]["agree"])
            self.assertIn("provenance", d["result"])
            # the cross run uses the same check level; the file records wall-clock and verdict
            self.assertEqual(d["cross_result"]["check_triple"], "all")
            self.assertTrue(d["cross_result"]["certified"])
            for r in (d["result"], d["cross_result"]):      # every point except O re-tested
                self.assertGreater(r["triple_condition_rechecks"], 0)
                self.assertGreaterEqual(r["triple_condition_rechecks"], r["points_examined"] - 1)
            self.assertIs(d["mismatch"], False)
            self.assertGreater(d["wall_clock"]["seconds"], 0)
            self.assertFalse(Path(str(out) + ".tmp").exists())

    def test_bench_smoke(self):
        rows = X.bench(Ls=(2,), ranks=(4,))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["points"], 18)
        # box L=2 has sharp radius 17.87 > 15.63 = hhat(38269/6480): both seed extensions
        self.assertEqual(rows[0]["extensions"], ["196/45", "38269/6480"])
        self.assertEqual(rows[0]["ell_extensions"], rows[0]["extensions"])
        self.assertGreaterEqual(rows[0]["radius"], rows[0]["radius_eig"])


# ================================================================= mutation check (--mutants)
# Each entry re-introduces one bug of review r2 (or disables one safeguard) in a temporary copy
# of src/p02: (name, file, old text, new text, tests that must fail[, (old, new) ...]).
MUTANTS = [
    ("F1_certified_if_r0", "extend.py",
     "        return self.mw.rank_certified and self.complete",
     "        return (self.mw.rank_certified or self.mw.r == 0) and self.complete",
     ["TestCoverageMetadata.test_uncertified_rank0_makes_no_claim"]),
    ("F1_box_radius_inf_before_gate", "mw.py",
     "        if not (self.rank_certified or lattice_only):\n            return 0.0, 0.0\n"
     "        if self.r == 0:\n            return float(\"inf\"), float(\"inf\")\n",
     "        if self.r == 0:\n            return float(\"inf\"), float(\"inf\")\n"
     "        if not (self.rank_certified or lattice_only):\n            return 0.0, 0.0\n",
     ["TestEnumeration.test_box_radius_gated_by_rank_certification"]),
    ("F2a_certified_ignores_complete", "extend.py",
     "        return self.mw.rank_certified and self.complete",
     "        return self.mw.rank_certified",
     ["TestCoverageMetadata.test_incomplete_run_makes_no_claim"]),
    ("F2b_certified_ignores_rank", "extend.py",
     "        return self.mw.rank_certified and self.complete",
     "        return self.complete",
     ["TestCoverageMetadata.test_uncertified_positive_rank_makes_no_claim",
      "TestCoverageMetadata.test_uncertified_rank0_makes_no_claim",
      "TestKnownExtensions.test_rank_uncertified_path",
      "TestTripleChoice.test_fallback_when_nothing_certifies"]),
    ("F2_statement_unconditional", "extend.py",
     "        if not self.certified:\n            why = []",
     "        if False:\n            why = []",
     ["TestCoverageMetadata.test_uncertified_positive_rank_makes_no_claim",
      "TestCoverageMetadata.test_incomplete_run_makes_no_claim"]),
    ("F3_key_on_lower_bound", "extend.py",
     '"key": (R, 0 if npts >= R else 1, idx)',
     '"key": (R, 0 if int(rk[0]) >= R else 1, idx)',
     ["TestTripleChoice.test_prefers_triple_whose_points_were_found"]),
    ("F3_first_candidate", "extend.py",
     "        if mw.rank_certified:\n            return idx, mw,",
     "        if True:\n            return idx, mw,",
     ["TestTripleChoice.test_moves_past_an_uncertifiable_candidate"]),
    ("F6_strict_input_unchecked", "extend.py",
     "    if strict and not _is_diophantine(xs, strict=True):",
     "    if False and strict and not _is_diophantine(xs, strict=True):",
     ["TestRobustness.test_strict_needs_a_strict_input"]),
    ("F9a_int_only", "extend.py",
     "        if not isinstance(L, numbers.Integral):\n            L = list(L)",
     "        if not isinstance(L, int):\n            L = list(L)",
     ["TestRobustness.test_numpy_integer_box"]),
    ("F9b_json_infinity", "mw.py",
     '        return "inf" if v > 0 else "-inf"',
     "        return v",
     ["TestCoverageMetadata.test_certified_rank0_is_finite_and_strict_json",
      "TestCoverageMetadata.test_uncertified_rank0_makes_no_claim"]),
    ("F9c_cli_traceback", "extend.py",
     "    if len(args.elements) < 3:\n"
     "        ap.error(\"need a Diophantine tuple of at least 3 elements (or --bench)\")\n",
     "",
     ["TestRobustness.test_cli_usage_errors"],
     ("    except ValueError as ex:\n        ap.error(str(ex))\n",
      "    except ValueError as ex:\n        raise\n")),
    ("F9d_identical_triples", "extend.py",
     "    if sorted(r1.triple) == sorted(r2.triple):",
     "    if False:",
     ["TestRobustness.test_identical_triples_rejected"],
     ("    if sorted(int(i) for i in triple1) == sorted(int(i) for i in triple2):",
      "    if False:")),
    ("isogeny_search_off", "mw.py",
     "                 isogeny_search: bool = True):",
     "                 isogeny_search: bool = False):",
     ["TestRankCertification.test_isogeny_search_certifies_rank1"]),
    ("isogeny_search_off_in_extend", "extend.py",
     "           mw: Optional[TripleMW] = None, rand_seed: int = 1, max_effort: int = 3,\n"
     "           isogeny_search: bool = True) -> ExtensionResult:",
     "           mw: Optional[TripleMW] = None, rand_seed: int = 1, max_effort: int = 3,\n"
     "           isogeny_search: bool = False) -> ExtensionResult:",
     ["TestTripleChoice.test_moves_past_an_uncertifiable_candidate"],
     ("rand_seed: int = 1, max_effort: int = 3, isogeny_search: bool = True\n",
      "rand_seed: int = 1, max_effort: int = 3, isogeny_search: bool = False\n")),
    ("ap_check_always_true", "mw.py",
     "        pari = self.pari\n        disc = abs(int(self.E[11])) * abs(int(E2[11]))",
     "        return True\n        pari = self.pari\n        disc = abs(int(self.E[11])) * abs(int(E2[11]))",
     ["TestRankCertification.test_same_ap_sanity_check"]),
    ("phi_2torsion_convention", "mw.py",
     "                d = Fraction((e[i] - e[j]) * (e[i] - e[l]))",
     "                d = Fraction(1)",
     ["TestRankCertification.test_phi_rank_and_mutation"]),
]


def run_mutants(only=()) -> int:
    """Copy src/p02 and this file to a temporary tree, apply each mutant, and check that its
    tests fail there; the same tests must pass on an unmutated copy.  Exit status 0 iff every
    mutant is killed.  A mutant whose text no longer occurs in the source is reported as
    NOT APPLICABLE (the source changed; update MUTANTS) and counts as a failure."""
    import shutil
    mutants = [m for m in MUTANTS if not only or m[0] in only]

    def tree(tmp, name):
        root = Path(tmp) / name
        shutil.copytree(REPO / "src" / "p02", root / "src" / "p02",
                        ignore=shutil.ignore_patterns("__pycache__"))
        (root / "tests" / "p02").mkdir(parents=True)
        shutil.copy(Path(__file__).resolve(), root / "tests" / "p02" / "test_extend.py")
        return root

    def run(root, tests):
        p = subprocess.run([sys.executable, "tests/p02/test_extend.py"] + tests, cwd=str(root),
                           capture_output=True, text=True, timeout=3600)
        failed = [t for t in tests if ("FAIL: %s " % t.split(".")[1]) in p.stderr
                  or ("ERROR: %s " % t.split(".")[1]) in p.stderr]
        return p.returncode, failed

    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        tests = sorted({t for m in mutants for t in m[4]})
        rc, failed = run(tree(tmp, "unmutated"), tests)
        print("unmutated copy: %d tests, exit %d, failing %s" % (len(tests), rc, failed), flush=True)
        ok &= rc == 0 and not failed
        for m in mutants:
            name, fname, old, new, tests = m[:5]
            root = tree(tmp, name)
            path = root / "src" / "p02" / fname
            s = path.read_text()
            if any(s.count(o) != 1 for o, _ in [(old, new)] + list(m[5:])):
                print("%-32s NOT APPLICABLE (source text changed)" % name, flush=True)
                ok = False
                continue
            for o, n in [(old, new)] + list(m[5:]):
                s = s.replace(o, n)
            path.write_text(s)
            rc, failed = run(root, tests)
            killed = rc != 0 and set(failed) == set(tests)
            ok &= killed
            print("%-32s %s (exit %d; failing %d of %d: %s)" % (
                name, "KILLED" if killed else "SURVIVED", rc, len(failed), len(tests), failed), flush=True)
    print("ALL MUTANTS KILLED" if ok else "NOT ALL MUTANTS KILLED", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    if "--mutants" in sys.argv[1:]:        # python3 tests/p02/test_extend.py --mutants [NAME ...]
        sys.exit(run_mutants([a for a in sys.argv[1:] if a != "--mutants"]))
    unittest.main()
