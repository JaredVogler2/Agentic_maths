#!/usr/bin/env python3
"""Tests for src/p02/extend.py and src/p02/mw.py (plain unittest; no pytest needed).

    python3 tests/p02/test_extend.py          # full run (~30 s on a loaded 4-CPU VM)
    python3 tests/p02/test_extend.py -v       # verbose

Everything that needs PARI is skipped if cypari2 is missing.  Checks:
  * the 2-descent claim of mw.py, in both directions, on every point of a small box
    (all torsion translates included).  The curves cover rank 0..4 and torsion
    Z/2xZ/2, Z/2xZ/4, Z/2xZ/6 and Z/2xZ/8;
  * the enumerators: the ellipsoid visits every lattice point of the coset with
    v^T H v <= B, and the box visits exactly its lattice points.  Only
    lexicographically positive representatives are visited.  Radii inequalities;
    coords(P) is exact;
  * known extensions: Gibbs 2016 seed 1 -> exactly {38269/6480, 196/45}; seed 2 ->
    exactly {13/105, 43953/39605}; every 5-subset of the Gibbs 1999 sextuple -> contains
    the missing element; {1,3,8,120} -> 777480/8288641; {1,3,8} -> 120, and 0 is excluded;
    the quadruples of known.py with 6 and 5 quintuple extensions -> exactly those;
  * cross-checks: (i) a different triple of the same tuple (4 tuples); (ii) brute force
    over x = p/q with |p|, q <= N (5 triples, 1 quadruple); (iii) the regular extensions (4 tuples,
    also compared with src/p02/regular.py);
  * the zero-square flag and strict mode, the rank-uncertified path, deterministic MW data,
    JSON metadata, the CLI and the benchmark.
Every extension the engine reports is re-verified here with this file's checker, which
shares no code with src/p02.
"""
import json
import sys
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

_MW = {}


def get_mw(triple, **kw):
    key = (tuple(map(str, triple)), tuple(sorted(kw.items())))
    if key not in _MW:
        _MW[key] = MW.TripleMW(*triple, **kw)
    return _MW[key]


def check_result(tc, res):
    """Every reported extension verifies with the independent checker; heights in coverage."""
    for x, e in res.extensions.items():
        tc.assertTrue(is_dioph(res.elements + [x]), str(x))
        tc.assertNotEqual(x, 0)
        tc.assertNotIn(x, res.elements)
        tc.assertLessEqual(e.height, res.radius * (1 + 1e-12) if res.region == "ellipsoid"
                           else float("inf"))
        tc.assertAlmostEqual(e.height, res.mw.quad(e.v) if res.mw.r else 0.0, places=6)
        T = res.mw.point_of(e.v, e.t_index)
        tc.assertEqual(res.mw.x_of(T), x)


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

    def test_deterministic_mw_data(self):
        tri = SEED1[:2] + SEED1[3:4]
        m1 = MW.TripleMW(*tri)
        MW.TripleMW(*SEED2[:3])                    # unrelated PARI work in between
        m2 = MW.TripleMW(*tri)
        self.assertEqual([str(g) for g in m1.gens], [str(g) for g in m2.gens])
        self.assertEqual(m1.p_coords, m2.p_coords)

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
        for miss in range(6):
            S = [g for i, g in enumerate(GIBBS) if i != miss]
            res = X.extend(S, height=25)
            check_result(self, res)
            self.assertTrue(res.certified)
            self.assertIn(GIBBS[miss], res.extensions, (miss, sorted(map(str, res.extensions))))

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
        """known.py's reconstructions (coset boxes) agree with the certified engine."""
        from src.p02 import known as K
        for o in K.MULTI_EXTENSIONS:
            res = X.extend(list(o.elements), triple=(0, 1, 2), height=60)
            check_result(self, res)
            self.assertTrue(res.certified)
            self.assertEqual(set(res.extensions), set(o.extensions), o.name)
            self.assertTrue(X.regular_check(res)["agree"])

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
        mw0 = MW.TripleMW(*T_UNCERT, max_effort=0)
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

    def test_json_metadata(self):
        res = X.extend(SEED2, triple=(1, 2, 3), L=3)
        d = json.loads(json.dumps(res.as_json()))
        for key in ("triple_indices", "curve", "region", "bound", "radius", "radius_eig",
                    "points_examined", "assumptions", "coverage_statement", "extensions"):
            self.assertIn(key, d)
        c = d["curve"]
        for key in ("rank_lower", "rank_upper", "rank_certified", "generators", "torsion_structure",
                    "saturation_bound", "lambda_min", "height_matrix", "P_coords"):
            self.assertIn(key, c)
        self.assertEqual(c["rank_lower"], 4)
        self.assertEqual(len(c["generators"]), 4)
        self.assertEqual(d["bound"], [3, 3, 3, 3])
        self.assertEqual({e["x"] for e in d["extensions"]} & {"13/105", "43953/39605"},
                         {e["x"] for e in d["extensions"]})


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


@unittest.skipUnless(HAVE_PARI, "cypari2 missing")
class TestCLIAndBench(unittest.TestCase):
    def test_cli(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "r.json"
            p = subprocess.run([sys.executable, "-m", "src.p02.extend", "1", "3", "8", "--height", "20",
                                "--brute", "200", "--cross", "0,1,2", "--json", str(out)],
                               cwd=str(REPO), capture_output=True, text=True, timeout=300)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("120", p.stdout)
            d = json.loads(out.read_text())
            self.assertEqual([e["x"] for e in d["result"]["extensions"]], ["120", "777480/8288641"])
            self.assertTrue(d["brute_check"]["agree"])
            self.assertTrue(d["regular_check"]["agree"])
            self.assertTrue(d["cross_check"]["agree"])

    def test_bench_smoke(self):
        rows = X.bench(Ls=(2,), ranks=(4,))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["points"], 18)
        # box L=2 has sharp radius 17.87 > 15.63 = hhat(38269/6480): both seed extensions
        self.assertEqual(rows[0]["extensions"], ["196/45", "38269/6480"])
        self.assertEqual(rows[0]["ell_extensions"], rows[0]["extensions"])
        self.assertGreaterEqual(rows[0]["radius"], rows[0]["radius_eig"])


if __name__ == "__main__":
    unittest.main()
