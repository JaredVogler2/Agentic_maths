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
import importlib.util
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
    for k in ("seconds", "cpu_seconds", "mw_seconds"):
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
            self.assertEqual(len(G._read_jsonl(Path(d) / (gen + ".runs.jsonl"))), 3)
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
        self.assertEqual(p.returncode, 2)                # parameter mismatch: usage error
        self.assertIn("error:", p.stderr)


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

    def test_verifiers_zero_square_verdict(self):
        certs = [G._dumps({"elements": ["1", "-1", "24/25"]}), G._dumps({"elements": ["1", "3", "8"]})]
        (a0, b0), (a1, b1) = G.verify_lines(certs, size=3)
        self.assertEqual((a0["verdict"], b0["verdict"]), ("ACCEPT_ZERO_SQUARE",) * 2)
        self.assertEqual((a1["verdict"], b1["verdict"]), ("ACCEPT",) * 2)

    def test_septuple_path(self):
        """The stop-and-save path, exercised on the seed-1 almost-septuple (no septuple is known):
        with the real verifiers it is saved as FLAGGED_REJECTED; with verifier_full_output
        patched to report ACCEPT it is saved as SEPTUPLE_CANDIDATE.  Output is captured."""
        import contextlib
        import io
        seed1 = [Fr(s) for s in ("243/560", "1147/5040", "1100/63", "7820/567", "95/112")]
        seven = seed1 + [Fr(196, 45), Fr(38269, 6480)]
        d = tmpdir()
        old_dir, old_vfo = G.CANDIDATE_DIR, G.verifier_full_output
        G.CANDIDATE_DIR = Path(d) / "candidates"
        try:
            store = G.SeedStore(d, "fake", "fake", {"items": []})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), self.assertRaises(G.SeptupleCandidate):
                store._septuple(seven, "k1", "k2")
            self.assertIn("REJECTED", buf.getvalue())
            files = list((Path(d) / "candidates").glob("FLAGGED_REJECTED_generators_*.json"))
            self.assertEqual(len(files), 1)
            doc = json.loads(files[0].read_text())
            self.assertEqual(doc["type"], "flagged_rejected")
            self.assertIn("P02_SUMMARY", doc["verifier_default"]["A"]["stdout"])
            self.assertIn("VERDICT REJECT", doc["verifier_strict"]["B"]["stdout"])

            def fake_vfo(elements, size, strict):
                out = old_vfo(elements, size, strict)
                out["A"]["exit"] = out["B"]["exit"] = 0
                return out
            G.verifier_full_output = fake_vfo
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), self.assertRaises(G.SeptupleCandidate):
                store._septuple(seven, "k1", "k2")
            self.assertTrue(buf.getvalue().startswith("SEPTUPLE CANDIDATE"))
            files = list((Path(d) / "candidates").glob("SEPTUPLE_CANDIDATE_generators_*.json"))
            self.assertEqual(len(files), 1)
            self.assertEqual(json.loads(files[0].read_text())["type"], "septuple_candidate")
        finally:
            G.CANDIDATE_DIR, G.verifier_full_output = old_dir, old_vfo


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
