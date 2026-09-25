#!/usr/bin/env python3
"""Tests for src/p02/generators.py (plain unittest; no pytest needed).

    python3 tests/p02/test_generators.py          # ~1-2 min on a loaded 4-CPU VM
    python3 tests/p02/test_generators.py -v

Everything that needs PARI (cypari2) is skipped if it is missing; the verifier tests need gcc
and GMP (verifier B is built on first use).  Checks:
  * helpers: canonical form and key, rationals by height, the triple list (compared with an
    independent brute force), the order-3 identity against the exact group law, the
    regular closure (Gibbs 1999), triple_from_points;
  * every generator reproduces known objects or a hand-verified example:
      - dkms: all 10 family sextuples of known.py (t = 3/2, 4/3, 3, 5/2, 4);
      - gibbs: Euler's quintuple {1, 3, 8, 120, 777480/8288641} as the base quintuple of
        {1, 3, 8}, with its certified extension census; in the coset variant, the Gibbs
        1999 sextuple from its triple {a1, a2, a3} (d = a4 a coset point, e = a6, f = a5 by
        the regular closure);
      - order3: the known family sextuple T(3/2) + {1680/3481, ...} from the regular hub of
        Kubert curve u = -1/7, and the hand-verified irregular hub {-39/2, -448/39, -3/104}
        (u = 2/3), re-checked here with this file's own exact checker;
  * every written record passes this file's independent checker and both verifiers;
  * determinism (two runs, identical files) and resume: interrupted by max_units, by a
    partial last line, by lost unit lines and a lost state file -> the same seed file as an
    uninterrupted run; parameter mismatch refused; budget 0 does nothing;
  * the verification gate: bad candidates are not written; the pair scan reports the known
    seed-1 almost-septuple (verified REJECT at (6, 7)); the septuple path writes a candidate
    file with both verifier outputs and stops;
  * the stored seed files in results/P02/seeds/ (if present): every line is a well-formed
    record whose key is canonical, and both verifiers accept every line.
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Fr
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

HAVE_PARI = importlib.util.find_spec("cypari2") is not None and \
    importlib.util.find_spec("gmpy2") is not None
HAVE_GCC = shutil.which("gcc") is not None

if HAVE_PARI:
    from src.p02 import generators as G  # noqa: E402
    from src.p02 import known as K  # noqa: E402

SEEDS = REPO / "results" / "P02" / "seeds"


# ---------------------------------------------------------------- independent checker
def sq(q):
    q = Fr(q)
    if q < 0:
        return None
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    return Fr(rn, rd) if rn * rn == n and rd * rd == d else None


def dioph(xs, strict=False):
    xs = [Fr(x) for x in xs]
    if 0 in xs or len(set(xs)) != len(xs):
        return False
    for u, v in combinations(xs, 2):
        r = sq(u * v + 1)
        if r is None or (strict and r == 0):
            return False
    return True


def canon(xs):
    xs = sorted(Fr(x) for x in xs)
    return min(tuple(xs), tuple(sorted(-x for x in xs)))


GIBBS = [Fr(s) for s in ("11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16")]
T32_SEXTUPLE = [Fr(s) for s in ("-7/6", "-15/14", "16/21", "-624/847", "910/1083", "1680/3481")]


def tmpdir():
    return tempfile.mkdtemp(prefix="p02_gen_test_")


def lines_of(path):
    return [json.loads(ln) for ln in Path(path).read_bytes().splitlines() if ln.strip()]


def strip_timing(unit):
    u = dict(unit)
    for k in ("seconds", "cpu_seconds", "mw_seconds", "commit_seconds", "commit_cpu_seconds", "run_id"):
        u.pop(k, None)
    s = json.dumps(u, sort_keys=True)
    for k in ('"seconds": ', '"mw_seconds": '):
        while k in s:                                  # nested timings
            i = s.index(k)
            j = i + len(k)
            while s[j] in "0123456789.e-":
                j += 1
            s = s[:i] + '"_t": 0' + s[j:]
    return s


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestHelpers(unittest.TestCase):
    def test_canonical_and_key(self):
        xs = [Fr(3, 2), Fr(-1, 4), Fr(5)]
        self.assertEqual(G.canonical(xs), canon(xs))
        self.assertEqual(G.canonical(xs), G.canonical([-x for x in xs]))
        self.assertEqual(G.key_of(xs), ",".join(G.fmt(x) for x in canon(xs)))
        self.assertEqual(G.key_of([Fr(2, 4), 1]), G.key_of([Fr(-1, 2), -1]))

    def test_rationals_by_height(self):
        got = list(G.rationals_by_height(6))
        want = {Fr(p, q) for q in range(1, 7) for p in range(-6, 7) if p and gcd(p, q) == 1}
        self.assertEqual(len(got), len(set(got)))
        self.assertEqual(set(got), want)
        hs = [G.naive_height(x) for x in got]
        self.assertEqual(hs, sorted(hs))
        pos = list(G.rationals_by_height(6, positive_only=True))
        self.assertEqual(pos, [x for x in got if x > 0])

    def test_triples_by_height_matches_brute_force(self):
        H = 7
        vals = sorted({Fr(p, q) for q in range(1, H + 1) for p in range(-H, H + 1) if p})
        brute = set()
        for a, b, c in combinations(vals, 3):
            if dioph([a, b, c]):
                brute.add(canon([a, b, c]))
        got = G.triples_by_height(H)
        self.assertEqual(len(got), len(set(got)))
        self.assertEqual(set(got), brute)
        keys = [(max(G.naive_height(x) for x in t), sum(G.naive_height(x) for x in t), t) for t in got]
        self.assertEqual(keys, sorted(keys))

    def test_order3_identity_vs_group_law(self):
        for t in (Fr(3, 2), Fr(4, 3), Fr(5, 7)):
            T = K.family_triple(t)
            self.assertTrue(G.order3_identity(*T))
            self.assertEqual(G.r_order(*T), 3)
        for T in ([Fr(1), Fr(3), Fr(8)], GIBBS[:3], [Fr(-39, 2), Fr(-448, 39), Fr(-3, 104)]):
            self.assertEqual(G.order3_identity(*T), G.r_order(*T) == 3)
        self.assertFalse(G.order3_identity(1, 3, 8))

    def test_regular_closure_gibbs1999(self):
        P = [GIBBS[i] for i in (0, 1, 2, 3, 5)]
        clo = dict(G.regular_closure(P))
        self.assertIn(GIBBS[4], clo)                     # a5 = d(a1, a2, a4)
        for f in clo:
            self.assertTrue(dioph(P + [f]))
        rel = G.relations_of(P, GIBBS[4])
        self.assertIn([0, 1, 3], rel["R4_triples"])

    def test_triple_from_points_roundtrip(self):
        # every triple arises from its own curve Y^2 = (X+bc)(X+ac)(X+ab), S = (0, abc), X(R) = 1
        a, b, c = Fr(1), Fr(3), Fr(8)
        e = [-b * c, -a * c, -a * b]
        got = G.triple_from_points(e, (Fr(0), a * b * c), Fr(1))
        self.assertEqual(sorted(got), [a, b, c])
        self.assertIsNone(G.triple_from_points(e, (Fr(0), a * b * c), Fr(2)))   # 2 not a square


@unittest.skipUnless(HAVE_PARI and HAVE_GCC, "cypari2/gmpy2 or gcc missing")
class TestReproduction(unittest.TestCase):
    def check_records(self, recs):
        for r in recs:
            xs = [Fr(x) for x in r["elements"]]
            self.assertEqual(len(xs), 6)
            self.assertTrue(dioph(xs), r["elements"])
            self.assertEqual(r["key"], ",".join(G.fmt(x) for x in canon(xs)))
            self.assertIn(r["verification"]["A"], ("ACCEPT", "ACCEPT_ZERO_SQUARE"))
            self.assertEqual(r["verification"]["A"], r["verification"]["B"])
            self.assertEqual(r["zero_square"], r["verification"]["A"] == "ACCEPT_ZERO_SQUARE")
            self.assertEqual(r["zero_square"], not dioph(xs, strict=True))

    def test_dkms_reproduces_all_known_family_sextuples(self):
        d = tmpdir()
        G.run("dkms", out_dir=d, params={"t_list": ["3/2", "4/3", "3", "5/2", "4", "2"],
                                         "height_max": 150.0}, verbose=False)
        recs = lines_of(Path(d) / "dkms.jsonl")
        self.check_records(recs)
        fam = {canon(s.elements) for s in K.known_sextuples() if s.source.startswith("family")}
        self.assertEqual(len(fam), 10)
        got = {canon([Fr(x) for x in r["elements"]]) for r in recs}
        self.assertEqual(got, fam)                       # exactly the 10 known ones
        self.assertTrue(all(r["known"] for r in recs))
        units = lines_of(Path(d) / "dkms.units.jsonl")
        self.assertEqual(units[-1]["mw"]["rank"], 0)       # t = 2: rank 0, certified
        self.assertTrue(units[-1]["mw"]["rank_certified"])

    def test_gibbs_regular_mode_euler_quintuple(self):
        d = tmpdir()
        G.run("gibbs", out_dir=d, params={"triples": [["1", "3", "8"]], "height": 60.0},
              verbose=False)
        units = lines_of(Path(d) / "gibbs.units.jsonl")
        qs = units[0]["quintuples"]
        euler = canon([Fr(1), Fr(3), Fr(8), Fr(120), Fr(777480, 8288641)])
        self.assertIn(euler, [canon([Fr(x) for x in q["quintuple"]]) for q in qs])
        self.assertIn(euler, [canon(o.elements) for o in K.KNOWN if o.kind == "quintuple"])
        q = [q for q in qs if canon([Fr(x) for x in q["quintuple"]]) == euler][0]
        self.assertTrue(q["engine"]["certified"])        # certified census up to B = 60
        self.assertEqual(q["engine"]["extensions"], [])
        self.assertEqual(q["closure"], [])

    def test_gibbs_coset_mode_reproduces_gibbs1999(self):
        from src.p02.mw import TripleMW
        a1, a2, a3, a4 = GIBBS[:4]
        mw = TripleMW(a1, a2, a3)
        h4 = mw.height(mw.point_from_x(a4))
        d = tmpdir()
        G.run("gibbs", out_dir=d, params={"triples": [[G.fmt(x) for x in (a1, a2, a3)]],
                                          "quad_mode": "coset", "quad_height": h4 + 1.0,
                                          "quad_per_triple": 50, "height": 20.0},
              verbose=False)
        recs = lines_of(Path(d) / "gibbs.jsonl")
        self.check_records(recs)
        hit = [r for r in recs if canon([Fr(x) for x in r["elements"]]) == canon(GIBBS)]
        self.assertEqual(len(hit), 1)
        prm = hit[0]["provenance"]["params"]
        sgn = 1 if Fr(prm["triple"][0]) in GIBBS else -1   # the triple is used in canonical form
        self.assertEqual(sgn * Fr(prm["d"]), a4)
        self.assertEqual(sgn * Fr(prm["e"]), GIBBS[5])
        self.assertEqual(sgn * Fr(prm["f"]), GIBBS[4])
        self.assertTrue(any(s.startswith("regular_closure") for s in prm["found_by"]))
        self.assertEqual(hit[0]["known"], "Gibbs 1999 sextuple")

    def test_gibbs_coset_irregular_mode(self):
        """Review F6: quad_mode "coset" can take d = d_+-(T) (here d = -48 for the triple
        {-6, -5/2, -1/2}, a quintuple the regular mode also builds); "coset_irregular" never
        takes d or e in d_+-(T) (e = -48 also occurs here, from the next coset point), so it
        repeats no quintuple of the regular mode.  The report classifies both."""
        T = [Fr(-6), Fr(-5, 2), Fr(-1, 2)]
        ds = G.RG.triple_ext(*T)
        runs = {}
        for mode in ("coset", "coset_irregular", "regular"):
            d = tmpdir()
            G.run("gibbs", out_dir=d, params={"triples": [[G.fmt(x) for x in T]], "quad_mode": mode,
                                              "height": 5.0}, verbose=False)
            units = lines_of(Path(d) / "gibbs.units.jsonl")
            qs = [[Fr(x) for x in q["quintuple"]] for q in units[0]["quintuples"]]
            self.assertTrue(qs, mode)
            runs[mode] = {canon(P) for P in qs}
            if mode == "coset":
                self.assertIn(Fr(-48), [P[3] for P in qs])
                self.assertIn("regular_over_T,strict", G.gibbs_quintuple_classes(units))
            if mode == "coset_irregular":                    # neither d nor e is d_+-(T)
                self.assertTrue(all(P[3] not in ds and P[4] not in ds for P in qs))
                self.assertEqual([k for k in G.gibbs_quintuple_classes(units)
                                  if k.startswith("regular")], [])
            if mode == "regular":
                self.assertTrue(all(P[3] in ds for P in qs))
        self.assertTrue(runs["coset"] & runs["regular"])     # the duplication the reviewer found
        self.assertFalse(runs["coset_irregular"] & runs["regular"])
        with self.assertRaises(ValueError):                   # refused before any work
            G.run("gibbs", out_dir=tmpdir(), params={"quad_mode": "no_such_mode"}, verbose=False)

    def test_order3_regular_hub_reproduces_family_sextuple(self):
        d = tmpdir()
        G.run("order3", out_dir=d, params={"u_list": ["-1/7"], "include_regular": True,
                                           "per_hub": 1, "max_hubs_per_curve": 8},
              verbose=False)
        recs = lines_of(Path(d) / "order3.jsonl")
        self.check_records(recs)
        hit = [r for r in recs if canon([Fr(x) for x in r["elements"]]) == canon(T32_SEXTUPLE)]
        self.assertEqual(len(hit), 1)
        self.assertTrue(hit[0]["provenance"]["params"]["hub_regular"])
        self.assertTrue(hit[0]["known"].startswith("family T(t=3/2)"))
        # without include_regular the regular hub is not used
        d2 = tmpdir()
        G.run("order3", out_dir=d2, params={"u_list": ["-1/7"], "per_hub": 1,
                                            "max_hubs_per_curve": 8}, verbose=False)
        recs2 = lines_of(Path(d2) / "order3.jsonl")
        self.assertTrue(recs2)
        self.assertTrue(all(not r["provenance"]["params"]["hub_regular"] for r in recs2))
        self.assertTrue(all(not r["known"] for r in recs2))

    def test_order3_irregular_hub_hand_verified(self):
        hub = [Fr(-39, 2), Fr(-448, 39), Fr(-3, 104)]
        # hand check: Diophantine, irregular, R = (1/abc, rst/abc) has order 3 (own group law)
        self.assertTrue(dioph(hub))
        a, b, c = hub
        r, s, t = sq(a * b + 1), sq(a * c + 1), sq(b * c + 1)
        self.assertEqual((r, s, t), (Fr(15), Fr(5, 4), Fr(15, 13)))    # ab = 224, ac = 9/16, bc = 56/169
        self.assertNotIn(0, (a + b + c + 2 * a * b * c + 2 * r * s * t, a + b + c + 2 * a * b * c - 2 * r * s * t))
        A, B, C = a * b * c, a * b + a * c + b * c, a + b + c

        def add(P, Q):
            (x1, y1), (x2, y2) = P, Q
            lam = (3 * A * x1 * x1 + 2 * B * x1 + C) / (2 * y1) if x1 == x2 else (y2 - y1) / (x2 - x1)
            x3 = (lam * lam - B) / A - x1 - x2
            return (x3, -(y1 + lam * (x3 - x1)))
        R = (1 / A, r * s * t / A)
        self.assertEqual(R[1] ** 2, ((a * R[0] + 1) * (b * R[0] + 1) * (c * R[0] + 1)))
        R2 = add(R, R)
        self.assertEqual(R2[0], R[0])                    # 2R = -R  <=>  3R = O
        self.assertEqual(R2[1], -R[1])
        d = tmpdir()
        G.run("order3", out_dir=d, params={"u_list": ["2/3"], "per_hub": 2}, verbose=False)
        recs = lines_of(Path(d) / "order3.jsonl")
        self.check_records(recs)
        self.assertEqual(len(recs), 2)
        for rec in recs:
            xs = [Fr(x) for x in rec["elements"]]
            self.assertEqual(xs[:3], hub)
            self.assertFalse(rec["provenance"]["params"]["hub_regular"])
            # the three extra elements are x(P), x(P+R), x(P+2R): each is e_+- of the others
            dd, ep, em = xs[3:]
            self.assertEqual({ep, em}, set(G.RG.quad_ext(a, b, c, dd)))
            self.assertIsNone(rec["known"])


@unittest.skipUnless(HAVE_PARI and HAVE_GCC, "cypari2/gmpy2 or gcc missing")
class TestDeterminismResume(unittest.TestCase):
    GEN_PARAMS = {"dkms": {"t_max_height": 12}, "order3": {"u_max_height": 7}}

    def run_to(self, d, gen, n, **kw):
        return G.run(gen, out_dir=d, params=self.GEN_PARAMS[gen], max_units=n, verbose=False, **kw)

    def test_two_runs_identical(self):
        for gen in ("dkms", "order3"):
            d1, d2 = tmpdir(), tmpdir()
            self.run_to(d1, gen, 30)
            self.run_to(d2, gen, 30)
            self.assertEqual((Path(d1) / (gen + ".jsonl")).read_bytes(),
                             (Path(d2) / (gen + ".jsonl")).read_bytes())
            u1 = [strip_timing(u) for u in lines_of(Path(d1) / (gen + ".units.jsonl"))]
            u2 = [strip_timing(u) for u in lines_of(Path(d2) / (gen + ".units.jsonl"))]
            self.assertEqual(u1, u2)
            self.assertGreater(len(lines_of(Path(d1) / (gen + ".jsonl"))), 0)

    def test_resume_equals_uninterrupted(self):
        for gen in ("dkms", "order3"):
            ref = tmpdir()
            self.run_to(ref, gen, 30)
            want = (Path(ref) / (gen + ".jsonl")).read_bytes()
            # (1) stopped by max_units, resumed twice
            d = tmpdir()
            for n in (7, 19, 30):
                self.run_to(d, gen, n)
            self.assertEqual((Path(d) / (gen + ".jsonl")).read_bytes(), want)
            st = json.loads((Path(d) / (gen + ".state.json")).read_text())
            self.assertEqual(st["next_unit"], 30)
            runl = G._read_jsonl(Path(d) / (gen + ".runs.jsonl"))
            self.assertEqual([r["event"] for r in runl], ["start", "end"] * 3)
            # (2) crash in the middle of a seed line: partial last line, unit line present
            d = tmpdir()
            self.run_to(d, gen, 19)
            p = Path(d) / (gen + ".jsonl")
            data = p.read_bytes()
            p.write_bytes(data[:-40])
            self.run_to(d, gen, 30)
            self.assertEqual(p.read_bytes(), want)
            # (3) lost unit lines and lost state file
            d = tmpdir()
            self.run_to(d, gen, 23)
            up = Path(d) / (gen + ".units.jsonl")
            lines = up.read_bytes().splitlines(keepends=True)
            up.write_bytes(b"".join(lines[:-4]))
            (Path(d) / (gen + ".state.json")).unlink()
            self.run_to(d, gen, 30)
            self.assertEqual((Path(d) / (gen + ".jsonl")).read_bytes(), want)
            self.assertEqual([u["unit"] for u in lines_of(up)], list(range(30)))

    def test_parameter_mismatch_refused(self):
        d = tmpdir()
        self.run_to(d, "dkms", 3)
        with self.assertRaises(ValueError):
            G.run("dkms", out_dir=d, params={"t_max_height": 12, "per_hub": 3}, max_units=5,
                  verbose=False)
        (Path(d) / "dkms.state.json").unlink()             # the unit lines carry params_sha too
        with self.assertRaises(ValueError):
            G.run("dkms", out_dir=d, params={"t_max_height": 12, "per_hub": 3}, max_units=5,
                  verbose=False)
        with self.assertRaises(ValueError):
            G.make_params("dkms", {"no_such_parameter": 1})

    def test_budget_zero(self):
        d = tmpdir()
        s = G.run("dkms", out_dir=d, params={"t_max_height": 12}, budget_seconds=0, verbose=False)
        self.assertEqual(s["units"], 0)
        self.assertEqual(s["stop_reason"], "budget")

    def test_cli_run_report_audit(self):
        d = tmpdir()
        env = dict(os.environ)
        p = subprocess.run([sys.executable, "-m", "src.p02.generators", "run", "dkms", "--out", d,
                            "--t-list", "3/2,4", "--quiet"], cwd=REPO, capture_output=True, text=True,
                           env=env, timeout=600)
        self.assertEqual(p.returncode, 0, p.stderr)
        p = subprocess.run([sys.executable, "-m", "src.p02.generators", "report", "--out", d],
                           cwd=REPO, capture_output=True, text=True, timeout=600)
        self.assertEqual(p.returncode, 0, p.stderr)
        rep = json.loads(p.stdout)
        self.assertEqual(rep["runs"]["dkms"]["records"], 4)
        self.assertEqual(len(rep["runs"]["dkms"]["known_overlap"]), 4)
        p = subprocess.run([sys.executable, "-m", "src.p02.generators", "audit", "--out", d],
                           cwd=REPO, capture_output=True, text=True, timeout=600)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["dkms.jsonl"]["verdicts"], {"ACCEPT/ACCEPT": 4})
        p = subprocess.run([sys.executable, "-m", "src.p02.generators", "run", "dkms", "--out", d,
                            "--t-list", "3/2", "--quiet"], cwd=REPO, capture_output=True, text=True,
                           timeout=600)
        self.assertEqual(p.returncode, 64)               # parameter mismatch: usage error (not 2,
        self.assertIn("error:", p.stderr)                # which means SEPTUPLE CANDIDATE only)


class _FakeGen(G.Generator if HAVE_PARI else object):
    name = "fake"
    DEFAULTS = {"items": None}

    def units(self, start):
        for i, it in enumerate(self.params["items"]):
            if i >= start:
                yield i, it

    def process(self, index, item, store):
        return {"status": "ok"}, [([Fr(x) for x in item], {"i": index})], []


@unittest.skipUnless(HAVE_PARI and HAVE_GCC, "cypari2/gmpy2 or gcc missing")
class TestGate(unittest.TestCase):
    def setUp(self):
        G.GENERATORS["fake"] = _FakeGen

    def tearDown(self):
        G.GENERATORS.pop("fake", None)

    def test_bad_candidates_not_written(self):
        good = [str(x) for x in T32_SEXTUPLE]
        bad = [str(x) for x in T32_SEXTUPLE[:5]] + ["2"]
        dup = [str(-x) for x in T32_SEXTUPLE]          # the same sextuple up to sign
        d = tmpdir()
        G.run("fake", out_dir=d, params={"items": [bad, good, dup, good[:5] + good[:1]]},
              verbose=False)
        recs = lines_of(Path(d) / "fake.jsonl")
        self.assertEqual([canon([Fr(x) for x in r["elements"]]) for r in recs], [canon(T32_SEXTUPLE)])
        units = lines_of(Path(d) / "fake.units.jsonl")
        self.assertEqual(len(units[0]["rejected"]), 1)
        self.assertEqual(len(units[3]["rejected"]), 1)   # repeated element
        self.assertEqual(units[2]["written"], 0)         # duplicate key
        st = json.loads((Path(d) / "fake.state.json").read_text())
        self.assertEqual(st["rejected"], 2)

    def test_pair_scan_finds_known_seed1_almost_septuple(self):
        seed1 = [Fr(s) for s in ("243/560", "1147/5040", "1100/63", "7820/567", "95/112")]
        x, y = Fr(196, 45), Fr(38269, 6480)
        d = tmpdir()
        G.run("fake", out_dir=d, params={"items": [[str(v) for v in seed1 + [x]]]}, verbose=False)
        pairs = lines_of(Path(d) / "fake.pairs.jsonl")
        self.assertEqual(len(pairs), 1)
        p = pairs[0]
        self.assertEqual({Fr(p["x"]), Fr(p["y"])}, {x, y})
        self.assertEqual(canon([Fr(v) for v in p["quintuple"]]), canon(seed1))
        self.assertTrue(p["verification"]["as_expected"])
        self.assertEqual(p["verification"]["nonsquare_A"], [[6, 7]])
        self.assertEqual(p["verification"]["nonsquare_B"], [[6, 7]])

    def test_pair_not_verified_as_expected_is_flagged(self):
        """Review F10 (c): an almost-septuple that the verifiers do not REJECT at exactly (6, 7)
        is written with as_expected false, a WARNING is printed, and it is counted."""
        real = G.verify_lines

        def fake(lines, size, strict=False):
            if size == 7:
                return [({"verdict": "ACCEPT", "nonsquare_list": []},
                         {"verdict": "REJECT", "nonsquare_list": [[6, 7]]}) for _ in lines]
            return real(lines, size, strict)
        d = tmpdir()
        buf = io.StringIO()
        with patched(G, verify_lines=fake), contextlib.redirect_stdout(buf):
            G.run("fake", out_dir=d, params={"items": [[str(v) for v in SEED1 + [X1]]]}, verbose=False)
        self.assertIn("WARNING almost-septuple", buf.getvalue())
        p = lines_of(Path(d) / "fake.pairs.jsonl")
        self.assertEqual(len(p), 1)
        self.assertFalse(p[0]["verification"]["as_expected"])
        self.assertEqual(json.loads((Path(d) / "fake.state.json").read_text())["pairs_unexpected"], 1)
        self.assertEqual(G.report(d, save_candidates=False)["runs"]["fake"]["pairs_unexpected"], 1)

    def test_verifiers_zero_square_verdict(self):
        certs = [G._dumps({"elements": ["1", "-1", "24/25"]}), G._dumps({"elements": ["1", "3", "8"]})]
        (a0, b0), (a1, b1) = G.verify_lines(certs, size=3)
        self.assertEqual((a0["verdict"], b0["verdict"]), ("ACCEPT_ZERO_SQUARE",) * 2)
        self.assertEqual((a1["verdict"], b1["verdict"]), ("ACCEPT",) * 2)

    def test_septuple_path(self):
        """The stop-and-save path, exercised on the seed-1 almost-septuple (no septuple is known):
        with the real verifiers it is saved as FLAGGED_REJECTED (review F9: labelled so, not
        SEPTUPLE CANDIDATE); with verifier_full_output patched so that both verifiers ACCEPT
        it is a SEPTUPLE_CANDIDATE; with A and B disagreeing (ACCEPT / ACCEPT_ZERO_SQUARE) it
        is FLAGGED_REJECTED again.  Output is captured."""
        seven = SEED1 + [X1, Y1]
        d = tmpdir()
        cand = Path(d) / "candidates"
        with patched(G, CANDIDATE_DIR=cand), G.SeedStore(d, "fake", "fake", {"items": []}) as store:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), self.assertRaises(G.SeptupleCandidate) as cm:
                store._septuple(seven, "k1", "k2")
            self.assertFalse(cm.exception.accepted)
            self.assertTrue(buf.getvalue().startswith("FLAGGED_REJECTED"))
            self.assertNotIn("SEPTUPLE CANDIDATE", buf.getvalue())
            files = list(cand.glob("FLAGGED_REJECTED_generators_*.json"))
            self.assertEqual(len(files), 1)
            doc = json.loads(files[0].read_text())
            self.assertEqual(doc["type"], "flagged_rejected")
            self.assertEqual(doc["verdicts"], {"A": "REJECT", "B": "REJECT"})
            self.assertIn("P02_SUMMARY", doc["verifier_default"]["A"]["stdout"])
            self.assertIn("VERDICT REJECT", doc["verifier_strict"]["B"]["stdout"])
            with patched(G, verifier_full_output=fake_full_output("ACCEPT", "ACCEPT")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), self.assertRaises(G.SeptupleCandidate) as cm:
                    store._septuple(seven, "k1", "k2")
            self.assertTrue(cm.exception.accepted)
            self.assertTrue(buf.getvalue().startswith("SEPTUPLE CANDIDATE"))
            files = list(cand.glob("SEPTUPLE_CANDIDATE_generators_*.json"))
            self.assertEqual(len(files), 1)
            doc = json.loads(files[0].read_text())
            self.assertEqual((doc["type"], doc["zero_square"]), ("septuple_candidate", False))
            for f in files:
                f.unlink()
            with patched(G, verifier_full_output=fake_full_output("ACCEPT", "ACCEPT_ZERO_SQUARE")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), self.assertRaises(G.SeptupleCandidate) as cm:
                    store._septuple(seven, "k1", "k2")
            self.assertFalse(cm.exception.accepted)       # A and B must agree
            self.assertEqual(list(cand.glob("SEPTUPLE_CANDIDATE_*.json")), [])
            self.assertEqual(cm.exception.verdicts, {"A": "ACCEPT", "B": "ACCEPT_ZERO_SQUARE"})

    def test_verifier_gate_rejects_on_any_disagreement(self):
        """Review F7: a candidate that passes the exact pre-check is written only if BOTH
        verifiers return the verdict the exact check predicts.  verify_lines is patched to
        return each wrong combination for the (valid, strict) T(3/2) sextuple."""
        good = [str(x) for x in T32_SEXTUPLE]
        real = G.verify_lines
        for va, vb in (("ACCEPT", "REJECT"), ("REJECT", "ACCEPT"), ("REJECT", "REJECT"),
                       ("ACCEPT", "ACCEPT_ZERO_SQUARE"), ("ACCEPT_ZERO_SQUARE", "ACCEPT"),
                       ("ACCEPT_ZERO_SQUARE", "ACCEPT_ZERO_SQUARE"), ("MALFORMED", "ACCEPT"),
                       ("ACCEPT", "MALFORMED")):
            def fake(lines, size, strict=False, va=va, vb=vb):
                if size != 6:
                    return real(lines, size, strict)
                return [({"verdict": va}, {"verdict": vb}) for _ in lines]
            d = tmpdir()
            with patched(G, verify_lines=fake):
                G.run("fake", out_dir=d, params={"items": [good]}, verbose=False)
            self.assertEqual((Path(d) / "fake.jsonl").read_bytes(), b"", (va, vb))
            u = lines_of(Path(d) / "fake.units.jsonl")[0]
            self.assertEqual((u["written"], u["new_keys"]), (0, []))
            self.assertEqual(u["rejected"], [{"elements": good, "why": "verifiers", "A": va, "B": vb,
                                              "expected": "ACCEPT"}])
            self.assertEqual(json.loads((Path(d) / "fake.state.json").read_text())["rejected"], 1)
        d = tmpdir()                                     # control: the real verifiers accept it
        G.run("fake", out_dir=d, params={"items": [good]}, verbose=False)
        self.assertEqual(len(lines_of(Path(d) / "fake.jsonl")), 1)

    def test_verifiers_see_the_exact_written_bytes(self):
        """Review F10(a): the bytes given to both verifiers are exactly the lines written."""
        seen = []
        real = G.verify_lines

        def spy(lines, size, strict=False):
            if size == 6:
                seen.extend(lines)
            return real(lines, size, strict)
        d = tmpdir()
        with patched(G, verify_lines=spy):
            G.run("fake", out_dir=d, params={"items": [[str(x) for x in T32_SEXTUPLE],
                                                       [str(v) for v in SEED1 + [X1]]]}, verbose=False)
        self.assertEqual(b"".join(ln + b"\n" for ln in seen), (Path(d) / "fake.jsonl").read_bytes())
        self.assertEqual(len(seen), 2)


# ---------------------------------------------------------------- crash safety (review F1-F5, F10)
SEED1 = [Fr(s) for s in ("243/560", "1147/5040", "1100/63", "7820/567", "95/112")]
X1, Y1 = Fr(196, 45), Fr(38269, 6480)          # seed 1 + x and seed 1 + y are sextuples
FAKE_ITEMS = [[str(v) for v in SEED1] + ["2"],                  # 0 rejected by the pre-check
              [str(v) for v in SEED1 + [X1]],                   # 1 almost-septuple with known seed 1
              [str(x) for x in T32_SEXTUPLE],                   # 2 known family sextuple
              [str(-v) for v in SEED1 + [X1]],                  # 3 duplicate of 1 up to sign
              [str(v) for v in SEED1] + ["3"]]                  # 4 rejected


class _Crash(BaseException):
    """Simulates the process dying at a chosen point (not caught by the run loop)."""


@contextlib.contextmanager
def patched(obj, **attrs):
    old = {k: getattr(obj, k) for k in attrs}
    for k, v in attrs.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


def fake_full_output(va, vb):
    """A verifier_full_output replacement whose two verifiers give the verdicts va, vb."""
    code = {"ACCEPT": 0, "REJECT": 1, "MALFORMED": 2, "ACCEPT_ZERO_SQUARE": 3}

    def one(v):
        return {"exit": code[v], "stdout": "VERDICT %s\nP02_SUMMARY %s\n" % (v, json.dumps({"verdict": v})),
                "stderr": ""}

    def vfo(elements, size, strict):
        return {"certificate": "", "options": [], "A": one(va), "B": one(vb)}
    return vfo


def simulated_septuple_sqrt():
    """rational_sqrt that also calls X1*Y1 + 1 a square: the seed-1 pair becomes a simulated
    septuple (no real one is known)."""
    real, target = G.RG.rational_sqrt, X1 * Y1 + 1

    def f(q):
        return Fr(1) if Fr(q) == target else real(q)
    return f


CHILD = r"""
import os, signal, sys
from fractions import Fraction as Fr
from pathlib import Path
sys.path.insert(0, %(repo)r)
from src.p02 import generators as G

class FakeGen(G.Generator):
    name = "fake"
    DEFAULTS = {"items": None}
    def units(self, start):
        for i, it in enumerate(self.params["items"]):
            if i >= start:
                yield i, it
    def process(self, index, item, store):
        return {"status": "ok"}, [([Fr(x) for x in item], {"i": index})], []

G.GENERATORS["fake"] = FakeGen
G.CANDIDATE_DIR = Path(%(cand)r)
def die():
    os.kill(os.getpid(), signal.SIGKILL)
real_vl, real_ss = G.verify_lines, G.SeedStore.save_state
def vl(lines, size, strict=False):
    if size == %(kill_verify_size)r:
        die()
    return real_vl(lines, size, strict)
def ss(self):
    if self.state.get("next_unit") == %(kill_state_unit)r:
        die()
    return real_ss(self)
G.verify_lines = vl
G.SeedStore.save_state = ss
G.run("fake", out_dir=%(out)r, params={"items": %(items)r}, verbose=False)
"""


@unittest.skipUnless(HAVE_PARI and HAVE_GCC, "cypari2/gmpy2 or gcc missing")
class TestCrashSafety(unittest.TestCase):
    def setUp(self):
        G.GENERATORS["fake"] = _FakeGen
        G.GENERATORS["flaky"] = _FlakyGen
        self.cand = Path(tmpdir()) / "candidates"
        self._p = patched(G, CANDIDATE_DIR=self.cand)
        self._p.__enter__()

    def tearDown(self):
        self._p.__exit__(None, None, None)
        G.GENERATORS.pop("fake", None)
        G.GENERATORS.pop("flaky", None)
        _FlakyGen.FAILS = {}

    def files(self, d, name="fake"):
        d = Path(d)
        st = json.loads((d / (name + ".state.json")).read_text())
        pairs = d / (name + ".pairs.jsonl")
        return {"seeds": (d / (name + ".jsonl")).read_bytes(),
                "units": [strip_timing(u) for u in lines_of(d / (name + ".units.jsonl"))],
                "pairs": pairs.read_bytes() if pairs.exists() else b"",
                "state": {k: st[k] for k in ("records", "rejected", "almost_septuples", "next_unit",
                                             "orphan_records")}}

    def reference(self, items=FAKE_ITEMS, name="fake"):
        d = tmpdir()
        G.run(name, out_dir=d, params={"items": items}, verbose=False)
        return self.files(d, name)

    def child(self, d, kill_verify_size=None, kill_state_unit=None, items=FAKE_ITEMS):
        code = CHILD % {"repo": str(REPO), "cand": str(self.cand), "out": str(d), "items": items,
                        "kill_verify_size": kill_verify_size, "kill_state_unit": kill_state_unit}
        p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600)
        self.assertEqual(p.returncode, -9, p.stderr[-2000:])     # it really died by SIGKILL

    def assert_prefix_property(self, d):
        """reproduce_prefix.py's check: the records claimed by the first n units' new_keys are
        a prefix of the seed file, for every n (review F3)."""
        units = lines_of(Path(d) / "fake.units.jsonl")
        keys = [r["key"] for r in lines_of(Path(d) / "fake.jsonl")]
        claimed = []
        for u in units:
            claimed += u["new_keys"]
            self.assertEqual(claimed, keys[:len(claimed)])
        self.assertEqual(claimed, keys)

    def test_sigkill_in_pair_scan_then_resume(self):
        """Review F1 (a), F2, F3: SIGKILL while the seed-1 almost-septuple is being verified
        (the seed line is already fsynced, the pairs line and the unit line are not).  The
        resumed run writes the pairs line, the redone unit accounts for the record, and every
        file equals an uninterrupted run's.  The killed invocation left its start line."""
        ref = self.reference()
        self.assertEqual(len(ref["pairs"].splitlines()), 1)
        d = tmpdir()
        self.child(d, kill_verify_size=7)
        self.assertEqual(len(lines_of(Path(d) / "fake.jsonl")), 1)        # the orphan record
        self.assertFalse((Path(d) / "fake.pairs.jsonl").exists())
        s = G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(s["stop_reason"], "units exhausted")
        self.assertEqual(self.files(d), ref)
        self.assert_prefix_property(d)
        runl = lines_of(Path(d) / "fake.runs.jsonl")
        self.assertEqual([r["event"] for r in runl], ["start", "start", "end"])
        killed, resumed = runl[0]["run_id"], runl[1]["run_id"]
        self.assertNotEqual(killed, resumed)
        for r in runl[:2]:
            self.assertEqual(len(r["provenance"]["sha256"]["src/p02/generators.py"]), 64)
        self.assertEqual((runl[1]["orphan_records"], runl[1]["pending_pairs"]), (1, 1))
        units = lines_of(Path(d) / "fake.units.jsonl")
        self.assertEqual(units[0]["run_id"], killed)                     # unit 0 committed first
        self.assertTrue(all(u["run_id"] == resumed for u in units[1:]))
        self.assertEqual(units[1]["new_keys"], [G.key_of(SEED1 + [X1])])  # adopted
        rep = G.report(d, save_candidates=False)["runs"]["fake"]
        self.assertEqual((rep["invocations"], rep["invocations_without_end_line"]), (2, 1))
        self.assertEqual((rep["orphan_records"], rep["almost_septuples"]), (0, 1))

    def test_sigkill_before_state_save_then_resume(self):
        """Review F4 (1): SIGKILL after unit 0's line (a pre-check rejection) but before the
        state is saved: the counters are rebuilt from the files on resume."""
        ref = self.reference()
        d = tmpdir()
        self.child(d, kill_state_unit=1)
        self.assertEqual(len(lines_of(Path(d) / "fake.units.jsonl")), 1)
        G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(self.files(d), ref)
        self.assertEqual(ref["state"]["rejected"], 2)
        self.assertEqual(ref["state"]["almost_septuples"], 1)

    def test_lost_state_and_ledger(self):
        """Review F4 (2), (3): a complete run whose state file is lost gets it back (with the
        ledger's CPU) on the next invocation even though no unit runs, and report lists the
        run; with the ledger partly lost as well, the CPU does not restart at 0."""
        d = tmpdir()
        G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        want = self.files(d)
        stp = Path(d) / "fake.state.json"
        stp.unlink()
        rep = G.report(d, save_candidates=False)
        self.assertTrue(rep["runs"]["fake"]["state_missing"])            # still reported
        self.assertEqual(rep["distinct_total"], 2)
        s = G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(s["units"], 0)
        self.assertTrue(stp.exists())
        self.assertEqual(self.files(d), want)
        units = lines_of(Path(d) / "fake.units.jsonl")
        st = json.loads(stp.read_text())
        self.assertGreater(st["cpu_seconds"], 0.0)
        self.assertAlmostEqual(st["cpu_seconds"], G.ledger_cpu_seconds(units), places=6)
        rep = G.report(d, save_candidates=False)["runs"]["fake"]
        self.assertFalse(rep["state_missing"])
        self.assertEqual(rep["cpu_minutes"], round(max(st["cpu_seconds"], G.ledger_cpu_seconds(units)) / 60, 3))
        # ledger cut to 2 lines and state lost: the CPU of the 2 kept units is kept
        up = Path(d) / "fake.units.jsonl"
        up.write_bytes(b"".join(up.read_bytes().splitlines(keepends=True)[:2]))
        kept = G.ledger_cpu_seconds(lines_of(up))
        stp.unlink()
        G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(self.files(d), want)
        self.assertGreater(kept, 0.0)
        self.assertGreaterEqual(json.loads(stp.read_text())["cpu_seconds"], kept)

    def test_simulated_septuple_survives_crash_and_restart(self):
        """Review F1 (b), F9: the stop-and-save rule survives a crash inside the candidate
        saving, and a run that found a flagged 7-set stops again on every restart (it never
        continues silently).  The 7-set is simulated (seed 1 + x, y with x*y+1 declared a
        square); with the real verifiers it is FLAGGED_REJECTED (exit status 1), with both
        verifiers patched to ACCEPT it is a SEPTUPLE CANDIDATE (exit status 2)."""
        d = tmpdir()
        items = FAKE_ITEMS[:3]
        with patched(G.RG, rational_sqrt=simulated_septuple_sqrt()):
            def crash(*a, **k):
                raise _Crash()
            with patched(G, verifier_full_output=crash), self.assertRaises(_Crash):
                G.run("fake", out_dir=d, params={"items": items}, verbose=False)
            self.assertFalse(self.cand.exists() and any(self.cand.iterdir()))
            for _ in range(2):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    s = G.run("fake", out_dir=d, params={"items": items}, verbose=False)
                self.assertTrue(s["stop_reason"].startswith("FLAGGED_REJECTED "), s["stop_reason"])
                self.assertNotIn("SEPTUPLE CANDIDATE", buf.getvalue())
                self.assertEqual(G.exit_status_of(s), 1)
                self.assertEqual(s["units"], 0)
                self.assertEqual(len(list(self.cand.glob("FLAGGED_REJECTED_generators_*.json"))), 1)
            with patched(G, verifier_full_output=fake_full_output("ACCEPT", "ACCEPT")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    s = G.run("fake", out_dir=d, params={"items": items}, verbose=False)
            self.assertTrue(s["stop_reason"].startswith("SEPTUPLE CANDIDATE "))
            self.assertTrue(buf.getvalue().startswith("SEPTUPLE CANDIDATE"))
            self.assertEqual(G.exit_status_of(s), 2)
            self.assertEqual(len(list(self.cand.glob("SEPTUPLE_CANDIDATE_generators_*.json"))), 1)
            # unit 0 (pre-check rejection) is committed; unit 1, which found the 7-set, never is
            self.assertEqual([u["unit"] for u in lines_of(Path(d) / "fake.units.jsonl")], [0])

    def test_report_saves_cross_scan_septuple_candidates(self):
        """Review F1 (d): report verifies and saves every septuple candidate of the cross-scan
        and the CLI exits 2 (SEPTUPLE CANDIDATE first on stdout), or 1 if the verifiers reject
        it; without one it exits 0.  Almost-septuples missing from the pairs files are listed."""
        d = tmpdir()
        G.run("fake", out_dir=d, params={"items": FAKE_ITEMS[1:3]}, verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(G.main(["report", "--out", d]), 0)
        rep = G.report(d)
        self.assertEqual(len(rep["cross_scan"]["almost_septuples"]), 1)
        self.assertEqual(rep["cross_scan"]["almost_septuples_not_in_pairs_files"], [])
        (Path(d) / "fake.pairs.jsonl").unlink()
        self.assertEqual(len(G.report(d)["cross_scan"]["almost_septuples_not_in_pairs_files"]), 1)
        with patched(G.RG, rational_sqrt=simulated_septuple_sqrt()):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(G.main(["report", "--out", d]), 1)       # real verifiers: REJECT
            self.assertTrue(buf.getvalue().startswith("FLAGGED_REJECTED"))
            with patched(G, verifier_full_output=fake_full_output("ACCEPT", "ACCEPT")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertEqual(G.main(["report", "--out", d]), 2)
            self.assertTrue(buf.getvalue().startswith("SEPTUPLE CANDIDATE"))
            self.assertEqual(len(list(self.cand.glob("SEPTUPLE_CANDIDATE_generators_*.json"))), 1)

    def test_run_lock_and_duplicate_lines(self):
        """Review F5: a second invocation on a run that is in use is refused (RunLocked; CLI
        exit 75), so concurrent runs cannot duplicate lines.  A seed file damaged that way
        before the lock existed is loaded with the duplicates ignored and counted, and
        ``repair`` removes them."""
        d = tmpdir()
        with G.SeedStore(d, "fake", "fake", G.make_params("fake", {"items": FAKE_ITEMS})):
            with self.assertRaises(G.RunLocked):
                G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
            p = subprocess.run([sys.executable, "-m", "src.p02.generators", "run", "dkms", "--out", d,
                                "--name", "fake", "--t-list", "3/2", "--quiet"], cwd=REPO,
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(p.returncode, 75, p.stderr)
            self.assertIn("held by another process", p.stderr)
        G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)   # lock released
        want = self.files(d)
        seeds, pairs = Path(d) / "fake.jsonl", Path(d) / "fake.pairs.jsonl"
        good_seeds, good_pairs = seeds.read_bytes(), pairs.read_bytes()
        lines = good_seeds.splitlines(keepends=True)
        seeds.write_bytes(lines[0] + good_seeds + lines[1])        # as two interleaved writers
        pairs.write_bytes(good_pairs * 2)
        with G.SeedStore(d, "fake", "fake", G.make_params("fake", {"items": FAKE_ITEMS})) as st:
            self.assertEqual((st.duplicate_lines, len(st.records), len(st.orphans)), (2, 2, 0))
            self.assertEqual(len(st.pending_hits), 0)
        s = G.run("fake", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(s["units"], 0)
        self.assertEqual(G.report(d, save_candidates=False)["runs"]["fake"]["duplicate_lines"], 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(G.main(["repair", "--out", d, "--name", "fake"]), 0)
        self.assertEqual(seeds.read_bytes(), good_seeds)
        self.assertEqual(pairs.read_bytes(), good_pairs)
        self.assertEqual(self.files(d), want)

    def test_unit_errors_are_retried_not_skipped(self):
        """Review F10 (d): a unit that raises is retried once in the process; if it raises again
        the run stops without committing it (exit status 1) and the next invocation retries
        it, so a transient failure cannot change the files.  on_error="record" keeps the old
        behaviour (status "error", never retried)."""
        ref = self.reference(name="flaky")
        d = tmpdir()
        _FlakyGen.FAILS = {1: 1, 3: 1}                     # transient: one failure each
        G.run("flaky", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(self.files(d, "flaky"), ref)
        d = tmpdir()
        _FlakyGen.FAILS = {2: 2}                           # fails twice: the run stops at unit 2
        s = G.run("flaky", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertTrue(s["stop_reason"].startswith("error at unit 2"), s["stop_reason"])
        self.assertEqual(G.exit_status_of(s), 1)
        self.assertEqual(len(lines_of(Path(d) / "flaky.units.jsonl")), 2)
        s = G.run("flaky", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False)
        self.assertEqual(s["stop_reason"], "units exhausted")
        self.assertEqual(self.files(d, "flaky"), ref)
        d = tmpdir()
        _FlakyGen.FAILS = {2: 5}
        G.run("flaky", out_dir=d, params={"items": FAKE_ITEMS}, verbose=False, on_error="record")
        u = lines_of(Path(d) / "flaky.units.jsonl")
        self.assertEqual(len(u), 5)
        self.assertEqual((u[2]["status"], u[2]["attempts"]), ("error", 2))
        self.assertIn("RuntimeError", u[2]["error"])


class _FlakyGen(_FakeGen):
    """_FakeGen whose process() raises FAILS[index] times before it succeeds."""
    name = "flaky"
    FAILS: dict = {}

    def process(self, index, item, store):
        if self.FAILS.get(index, 0) > 0:
            self.FAILS[index] -= 1
            raise RuntimeError("simulated failure at unit %d" % index)
        return super().process(index, item, store)


@unittest.skipUnless(HAVE_PARI and HAVE_GCC, "cypari2/gmpy2 or gcc missing")
class TestStoredSeeds(unittest.TestCase):
    def test_stored_seed_files(self):
        files = [p for p in sorted(SEEDS.glob("*.jsonl"))
                 if not p.name.endswith((".units.jsonl", ".pairs.jsonl", ".runs.jsonl"))]
        if not files:
            self.skipTest("no seed files in results/P02/seeds")
        for path in files:
            raw = [ln for ln in path.read_bytes().splitlines() if ln.strip()]
            recs = [json.loads(ln) for ln in raw]
            keys = set()
            gen = path.name[:-len(".jsonl")]
            for r in recs:
                self.assertEqual(r["type"], "sextuple")
                xs = [Fr(x) for x in r["elements"]]
                self.assertTrue(dioph(xs), (path.name, r["elements"]))
                self.assertEqual(r["key"], ",".join(G.fmt(x) for x in canon(xs)))
                self.assertNotIn(r["key"], keys)
                keys.add(r["key"])
                self.assertIn("generator", r["provenance"])
                self.assertIn("params", r["provenance"])
                self.assertTrue(gen.startswith(r["provenance"]["generator"]))
            for i in range(0, len(raw), 3000):
                for sa, sb in G.verify_lines(raw[i:i + 3000], size=6):
                    self.assertIn(sa["verdict"], ("ACCEPT", "ACCEPT_ZERO_SQUARE"))
                    self.assertEqual(sa["verdict"], sb["verdict"])


if __name__ == "__main__":
    unittest.main()
