#!/usr/bin/env python3
"""Tests for src/p02/public_known.py, the public lists in results/P02/public/ and the novelty hook in
src/p02/corpus.py (plain unittest).

    python3 tests/p02/test_public_known.py          # about 20 s
    python3 tests/p02/test_public_known.py -v

What is tested:
  * counts.  37 almost-septuples up to global sign, not the 34 of the prior-art report: Rathbun's
    table has 37 quintuples with two sextuple extensions when quintuples are matched up to sign
    (corpus.key_of), and 33 when they are matched as exactly equal sorted sets (the prior-art
    verifier's rule and Rathbun's own count).  The other 4 pairs of rows share the quintuple only up
    to sign; one of them is ratio.html's DKP almost-septuple 10, so the union is 34 + 3 = 37.
    Both counts are reproduced here from the stored sextuples, with a grouping written below;
  * every stored object re-verifies: by an exact checker written below (Fraction + isqrt, no code
    from src/p02), and by both repository verifiers (default and --strict), from the stored lists
    alone;
  * the canonical keys and ids; the MANIFEST check of the loader (a changed or missing file is
    refused);
  * the five known.py almost-septuples are among the public ones, and known.py's sextuples are
    matched as reported;
  * no public quintuple has two extensions x, y with x*y+1 a square (no septuple), and no Diophantine
    sub-triple of a public object satisfies the order-4 criterion (1+BC)^2 = BC(A-B)(A-C);
  * the novelty hook: corpus.Corpus marks a public sextuple, almost-septuple or multi-extension
    quadruple as not novel (public_as set), a non-public one as novel; summary() counts old records
    flagged novel that are public;
  * the hub list: hub.read_hub_list format, every hub a Diophantine sub-triple of its parents with
    the stated role, 30 per public almost-septuple, the tier-0 hubs already run excluded;
  * the parsers (skipped when the local source copies are absent: they are not committed, see
    results/P02/public/sources/SOURCES.md): source hashes, the ratio.html and Rathbun parses, and a
    rebuild into a temporary directory that reproduces the stored keys.
"""
import json
import shutil
import sys
import tempfile
import unittest
from collections import defaultdict
from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from src.p02 import corpus as C  # noqa: E402
from src.p02 import known as K  # noqa: E402
from src.p02 import public_known as P  # noqa: E402

PUB = REPO / "results" / "P02" / "public"
SRC = PUB / "sources"
HAVE_SOURCES = all((SRC / P.SOURCES[k]["file"]).exists() for k in P.SOURCES)


# ----------------------------------------------------------------------------
# independent exact checker (definition only)
# ----------------------------------------------------------------------------
def sq(v):
    v = Fr(v)
    if v < 0:
        return False
    return isqrt(v.numerator) ** 2 == v.numerator and isqrt(v.denominator) ** 2 == v.denominator


def fails(xs):
    xs = [Fr(x) for x in xs]
    return [(i, j) for i, j in combinations(range(len(xs)), 2) if not sq(xs[i] * xs[j] + 1)]


def fr(s):
    n, _, d = s.partition("/")
    return Fr(int(n), int(d) if d else 1)


def frs(xs):
    return [fr(s) for s in xs]


def canon(xs):
    a = tuple(sorted(xs))
    b = tuple(sorted(-x for x in xs))
    return min(a, b)


def load(name):
    return [json.loads(l) for l in (PUB / P.DATA_FILES[name]).read_text().splitlines() if l.strip()]


ALMOST = load("almost_septuple")
RATH = load("sextuple_rathbun")
RATIO = load("sextuple_ratio")
QUADS = load("quadruple_multi")


def group_quintuples(sextuples, up_to_sign):
    """{quintuple: {sixth elements}} over all 5-subsets; up to sign: the orientation of canon(Q)."""
    g = defaultdict(set)
    for S in sextuples:
        for i in range(6):
            q = S[:i] + S[i + 1:]
            if up_to_sign:
                c = canon(q)
                s = 1 if c == tuple(sorted(q)) else -1
                g[c].add(s * S[i])
            else:
                g[tuple(sorted(q))].add(S[i])
    return g


class TestCounts(unittest.TestCase):
    def test_list_sizes(self):
        self.assertEqual(len(ALMOST), 37)
        self.assertEqual(len(RATH), 2001)
        self.assertEqual(len(RATIO), 54)
        self.assertEqual(len(QUADS), 3)
        for recs in (ALMOST, RATH, RATIO, QUADS):
            keys = [r["key"] for r in recs]
            self.assertEqual(len(keys), len(set(keys)))

    def test_almost_by_source(self):
        stated = [r for r in ALMOST if r["in_ratio_html_stated"]]
        self.assertEqual(len(stated), 18)
        self.assertEqual(sum(r["in_ratio_html"] for r in ALMOST), 20)
        self.assertEqual(sum(r["in_rathbun"] for r in ALMOST), 37)
        self.assertEqual(sum(r["signs"]["same_sign"] for r in ALMOST), 11)
        ctx = defaultdict(int)
        for r in ALMOST:
            for s in r["sources"]:
                if s["source"] == "ratio_stated":
                    ctx[s["context"]] += 1
        self.assertEqual(sorted(ctx.values()), [3, 3, 12])

    def test_rathbun_grouping_37_up_to_sign_33_exact(self):
        """Reproduce 37 (up to sign) and 33 (exact sorted quintuples, the prior-art rule)."""
        rows = [frs(s["as_published"]) for r in RATH for s in r["sources"]]
        self.assertEqual(len(rows), 2001)
        g_sign = group_quintuples(rows, True)
        g_exact = group_quintuples(rows, False)
        multi_sign = {q: e for q, e in g_sign.items() if len(e) >= 2}
        multi_exact = {q: e for q, e in g_exact.items() if len(e) >= 2}
        self.assertEqual(len(multi_sign), 37)
        self.assertEqual(len(multi_exact), 33)
        self.assertTrue(all(len(e) == 2 for e in multi_sign.values()))
        sevens = {canon(list(q) + sorted(e)) for q, e in multi_sign.items()}
        self.assertEqual(sevens, {tuple(frs(r["key"].split(","))) for r in ALMOST if r["in_rathbun"]})
        exact7 = {canon(list(q) + sorted(e)) for q, e in multi_exact.items()}
        self.assertTrue(exact7 <= sevens)
        cross = [r for r in ALMOST if any(s.get("cross_sign") for s in r["sources"])]
        self.assertEqual(len(cross), 4)
        self.assertEqual({canon(frs(r["elements"])) for r in cross}, sevens - exact7)
        rows_cross = sorted(sorted([s["rows_x"][0], s["rows_y"][0]]) for r in cross for s in r["sources"]
                            if s["source"] == "rathbun_implied")
        self.assertEqual(rows_cross, [[152, 1675], [174, 1955], [462, 1746], [1073, 1649]])
        # the one cross-sign pair on ratio.html: DKP 2018 mixed signs, almost-septuple 10
        on_page = [r for r in cross if r["in_ratio_html_stated"]]
        self.assertEqual(len(on_page), 1)
        self.assertEqual([s["ordinal"] for s in on_page[0]["sources"] if s["source"] == "ratio_stated"], [10])

    def test_summary_consistent(self):
        s = json.loads((PUB / P.SUMMARY_FILE).read_text())
        self.assertEqual(s["per_source"]["union"]["almost_septuples_distinct_up_to_sign"], 37)
        self.assertEqual(s["per_source"]["rathbun"]["almost_septuples_implied"], 37)
        self.assertEqual(s["per_source"]["ratio_html"]["almost_septuple_statements"], 18)
        pa = s["prior_art_verifier_comparison"]
        if isinstance(pa, dict):
            self.assertEqual((pa["theirs"]["rathbun_almost_septuples"], pa["theirs"]["union"]), (33, 34))
            self.assertTrue(pa["theirs_contained_in_mine"])
            self.assertEqual(len(pa["union_mine_not_theirs"]), 3)


class TestExact(unittest.TestCase):
    def test_keys_and_ids(self):
        for r in ALMOST:
            xs = frs(r["elements"])
            self.assertEqual(C.key_of(xs), r["key"])
            self.assertEqual(frs(r["quintuple"]) + [fr(r["x"]), fr(r["y"])], xs)
            self.assertEqual(tuple(xs[:5]), tuple(sorted(xs[:5])))
            self.assertLess(fr(r["x"]), fr(r["y"]))
            self.assertEqual(canon(xs), tuple(frs(r["key"].split(","))))
            self.assertEqual(r["id"], C.short_id(r["key"]))
        for r in RATH + RATIO:
            xs = frs(r["elements"])
            self.assertEqual(tuple(xs), canon(xs))
            self.assertEqual(",".join(r["elements"]), r["key"])
            self.assertEqual(r["id"], C.short_id(r["key"]))
            for s in r["sources"]:
                if isinstance(s.get("as_published"), list) and s["source"] == "rathbun":
                    self.assertEqual(canon(frs(s["as_published"])), tuple(xs))

    def test_almost_septuples_exactly_20_of_21(self):
        for r in ALMOST:
            xs = frs(r["elements"])
            self.assertEqual(len(set(xs)), 7)
            self.assertNotIn(0, xs)
            self.assertEqual(fails(xs), [(5, 6)], r["id"])
            self.assertEqual(fails(xs[:5] + [xs[5]]), [])
            self.assertEqual(fails(xs[:5] + [xs[6]]), [])
            self.assertEqual(fr(r["xy_plus_1"]), xs[5] * xs[6] + 1)

    def test_sextuples(self):
        for r in RATH + RATIO:
            xs = frs(r["elements"])
            self.assertEqual(len(set(xs)), 6)
            self.assertNotIn(0, xs)
            self.assertEqual(fails(xs), [], r["id"])
            self.assertFalse(any(u * v == -1 for u, v in combinations(xs, 2)))

    def test_quadruples(self):
        for r in QUADS:
            B, X = frs(r["quadruple"]), frs(r["extensions"])
            self.assertEqual(fails(B), [])
            for x in X:
                self.assertEqual(fails(B + [x]), [])
            pairs = [[i, j] for i, j in combinations(range(len(X)), 2) if sq(X[i] * X[j] + 1)]
            self.assertEqual(pairs, r["compatible_pairs"])
        self.assertEqual(sorted(r["n_extensions"] for r in QUADS), [4, 6, 6])

    def test_stored_verification_records(self):
        for r in ALMOST + RATH + RATIO + QUADS:
            v = r["verification"]
            self.assertTrue(v["ok"], r["id"])
            self.assertFalse(v["zero_square"])
        for r in ALMOST:
            for t in ("A", "B", "A_strict", "B_strict"):
                self.assertEqual(r["verification"][t]["verdict"], "REJECT")
                self.assertEqual(r["verification"][t]["nonsquare_list"], [[6, 7]])
        for r in RATH + RATIO:
            for t in ("A", "B", "A_strict", "B_strict"):
                self.assertEqual(r["verification"][t]["verdict"], "ACCEPT")

    def test_no_septuple_among_public_sextuples(self):
        allsx = [frs(r["elements"]) for r in RATH + RATIO]
        for q, e in group_quintuples(allsx, True).items():
            for x, y in combinations(sorted(e), 2):
                self.assertFalse(sq(x * y + 1), "SEPTUPLE CANDIDATE %s + %s, %s" % (q, x, y))

    def test_no_order4_subtriple(self):
        def order4(T):
            a, b, c = T
            return any((1 + B * Cc) ** 2 == B * Cc * (A - B) * (A - Cc)
                       for A, B, Cc in ((a, b, c), (b, a, c), (c, a, b)))
        n = 0
        for r in ALMOST + RATH + RATIO:
            for T in combinations(frs(r["elements"]), 3):
                if not fails(T):
                    n += 1
                    self.assertFalse(order4(T), "%s: %s" % (r["id"], T))
        self.assertGreater(n, 40000)


class TestVerifiers(unittest.TestCase):
    """Both repository verifiers, default and --strict, on every stored object (from the lists)."""

    def test_every_object_reverifies_with_both_verifiers(self):
        rc, rep = P.check(PUB, log=lambda *a: None)
        self.assertEqual(rc, 0, rep)
        self.assertEqual(rep["almost_septuple"], {"n": 37, "not_as_expected": 0})
        self.assertEqual(rep["sextuple_rathbun"], {"n": 2001, "not_as_expected": 0})
        self.assertEqual(rep["sextuple_ratio"], {"n": 54, "not_as_expected": 0})
        self.assertEqual(rep["key_mismatches"], 0)

    def test_quadruple_certificates(self):
        items = []
        for r in QUADS:
            B, X = frs(r["quadruple"]), frs(r["extensions"])
            items.append((B, {"kind": "accept", "m": 4}))
            items += [(B + [x], {"kind": "accept", "m": 5}) for x in X]
            for i, j in combinations(range(len(X)), 2):
                ok = [i, j] in r["compatible_pairs"]
                items.append(([X[i], X[j]], {"kind": "accept", "m": 2} if ok else
                              {"kind": "reject_pairs", "m": 2, "pairs": [[1, 2]]}))
        g = P.verify_group("q", items, "any", None)
        self.assertTrue(g["all_ok"])

    def test_expectation_rejects_wrong_verdicts(self):
        """A mutated almost-septuple (fails at two pairs) and a mutated sextuple do not pass."""
        r = ALMOST[0]
        xs = frs(r["elements"])
        bad7 = xs[:4] + [xs[4] + 1] + xs[5:]
        bad6 = frs(RATH[0]["elements"])
        bad6[0] += 1
        g = P.verify_group("m", [(bad7, {"kind": "reject_pairs", "m": 7, "pairs": [[6, 7]]}),
                                 (bad6, {"kind": "accept", "m": 6})], "any", None)
        self.assertEqual([v["ok"] for v in g["results"]], [False, False])


class TestKnownAndCorpus(unittest.TestCase):
    def test_known_py_almost_septuples_included(self):
        keys = {r["key"] for r in ALMOST}
        known = {C.key_of(a.seven()): a.source for a in K.known_almost_septuples()}
        self.assertEqual(len(known), 5)
        self.assertTrue(set(known) <= keys)
        self.assertEqual(sum(r["in_known_py"] for r in ALMOST), 5)
        self.assertEqual({r["key"] for r in ALMOST if r["in_known_py"]}, set(known))

    def test_known_py_sextuples(self):
        rk = {r["key"] for r in RATH}
        ks = {C.key_of(s.elements): s.source for s in K.known_sextuples()}
        self.assertEqual(len(ks), 21)
        inr = sorted(v for k, v in ks.items() if k in rk)
        self.assertEqual(len(inr), 13)
        self.assertIn("Gibbs 1999 sextuple", inr)

    def test_public_index_matches_lists(self):
        idx = P.PublicIndex(PUB)
        self.assertEqual(set(idx.almost), {r["key"] for r in ALMOST})
        self.assertEqual(set(idx.sextuples), {r["key"] for r in RATH} | {r["key"] for r in RATIO})
        self.assertEqual(len(idx.sextuples), 2002)
        self.assertEqual(set(idx.quadruples), {r["quadruple_key"] for r in QUADS})
        r = ALMOST[0]
        self.assertTrue(idx.has("quintuple", C.key_of(frs(r["quintuple"]))))
        self.assertTrue(P.is_public_almost(frs(r["quintuple"]), fr(r["x"]), fr(r["y"])))
        self.assertTrue(P.is_public("sextuple", [-v for v in frs(RATH[5]["elements"])]))   # up to sign
        self.assertFalse(P.is_public("sextuple", [1, 3, 8, 120, 2, 5]))
        with self.assertRaises(ValueError):
            idx.has("septuple", "x")


class TestManifest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for f in list(P.DATA_FILES.values()) + [P.MANIFEST_FILE]:
            shutil.copy(PUB / f, self.root / f)

    def tearDown(self):
        self.tmp.cleanup()

    def test_copy_loads(self):
        self.assertEqual(P.PublicIndex(self.root).counts["almost_septuple"], 37)

    def test_tampered_file_refused(self):
        p = self.root / P.DATA_FILES["almost_septuple"]
        lines = p.read_text().splitlines()
        p.write_text("\n".join(lines[1:]) + "\n")          # drop one public object
        with self.assertRaises(P.PublicDataError):
            P.PublicIndex(self.root)

    def test_missing_files_refused(self):
        (self.root / P.DATA_FILES["sextuple_rathbun"]).unlink()
        with self.assertRaises(P.PublicDataError):
            P.PublicIndex(self.root)
        (self.root / P.MANIFEST_FILE).unlink()
        with self.assertRaises(P.PublicDataError):
            P.PublicIndex(self.root)


class TestNoveltyHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def recs(self, t):
        return [r for _, r in C.read_jsonl(self.root / "corpus" / C.STORE_FILES[t])]

    def test_known_index_has_public(self):
        ki = C.known_index()
        self.assertIsInstance(ki.public, P.PublicIndex)
        self.assertEqual(len(ki.public.almost), 37)

    def test_public_objects_are_not_novel(self):
        ks = {C.key_of(s.elements) for s in K.known_sextuples()}
        ka = {C.key_of(a.seven()) for a in K.known_almost_septuples()}
        sx = next(r for r in RATH if r["key"] not in ks)                      # public, not known.py
        al = next(r for r in ALMOST if r["key"] not in ka and not r["in_ratio_html"])
        gibbs2 = next(r for r in QUADS if "152/357" in [v.lstrip("-") for v in r["quadruple"]])
        fam = [s for s in K.family_sextuples(ks=(3,)) if C.key_of(s) not in ks and not P.is_public("sextuple", s)]
        self.assertTrue(fam)
        c = C.Corpus(self.root, register_run=False)
        self.assertTrue(c.add_sextuple([-v for v in frs(sx["elements"])]).new)   # the other sign
        self.assertTrue(c.add_sextuple(fam[0]).new)
        self.assertTrue(c.add_almost_septuple(frs(al["quintuple"]), fr(al["y"]), fr(al["x"])).new)
        self.assertTrue(c.add_quadruple_graph(frs(gibbs2["quadruple"]), frs(gibbs2["extensions"])).new)
        fl = c.flush()
        self.assertEqual((fl["written"], fl["anomalies"]), (4, 0))
        s = {r["key"]: r for r in self.recs("sextuple")}
        self.assertFalse(s[sx["key"]]["novel"])
        self.assertIsNone(s[sx["key"]]["known_as"])
        self.assertIn("Rathbun", s[sx["key"]]["public_as"])
        self.assertTrue(s[C.key_of(fam[0])]["novel"])
        self.assertIsNone(s[C.key_of(fam[0])]["public_as"])
        a = self.recs("almost_septuple")[0]
        self.assertEqual(a["key"], al["key"])
        self.assertFalse(a["novel"])
        self.assertIsNone(a["known_as"])
        self.assertIn("Rathbun", a["public_as"])
        self.assertFalse(a["quintuple_novel"])
        g = self.recs("quadruple_graph")[0]
        self.assertFalse(g["novel"])
        self.assertIn("ratio.html", g["quadruple_public_as"])
        self.assertEqual(g["extensions_not_in_public"], [])
        self.assertIsNone(g["quadruple_known_as"])
        self.assertTrue(all(r["verification"]["ok"] for t in ("sextuple", "almost_septuple", "quadruple_graph")
                            for r in self.recs(t)))
        summ = c.summary()
        self.assertEqual(summ["sextuple"]["novel"], 1)
        self.assertEqual(summ["sextuple"]["novel_but_public"], 0)

    def test_novelty_query(self):
        """Corpus.novelty: new = not in known.py, not in the corpus, not public."""
        c = C.Corpus(self.root, register_run=False)
        known_key = C.key_of(K.GIBBS_1999_SEXTUPLE.elements)
        pub = next(r for r in RATH if not r["in_known_py"])
        fam = next(s for s in K.family_sextuples(ks=(3,)) if not P.is_public("sextuple", s))
        n = c.novelty("sextuple", known_key)
        self.assertEqual((n["new"], n["known_as"], n["in_corpus"]), (False, "Gibbs 1999 sextuple", False))
        self.assertIn("Rathbun", n["public_as"])
        n = c.novelty("sextuple", pub["key"])
        self.assertEqual((n["new"], n["known_as"]), (False, None))
        self.assertTrue(c.novelty("sextuple", C.key_of(fam))["new"])
        c.add_sextuple(fam)                                   # pending counts as in the corpus
        self.assertEqual(c.novelty("sextuple", C.key_of(fam)), {"known_as": None, "public_as": None,
                                                                "in_corpus": True, "new": False})
        c.flush()
        self.assertTrue(C.Corpus(self.root, register_run=False).novelty("sextuple", C.key_of(fam))["in_corpus"])
        a = next(r for r in ALMOST if not r["in_known_py"])
        self.assertFalse(c.novelty("almost_septuple", a["key"])["new"])
        q = QUADS[0]
        n = c.novelty("quadruple_graph", q["key"])
        self.assertFalse(n["new"])
        self.assertIsNotNone(n["public_as"])
        with self.assertRaises(ValueError):
            c.novelty("septuple", "x")

    def test_summary_counts_old_records_that_are_public(self):
        """A record written before the hook (novel computed against known.py only)."""
        sx = next(r for r in RATH if not r["in_known_py"])
        c = C.Corpus(self.root, register_run=False)
        c.add_sextuple(frs(sx["elements"]))
        c.flush()
        p = self.root / "corpus" / C.STORE_FILES["sextuple"]
        rec = json.loads(p.read_text())
        rec["novel"] = True
        rec.pop("public_as")
        p.write_text(json.dumps(rec) + "\n")
        summ = C.Corpus(self.root, register_run=False).summary()
        self.assertEqual((summ["sextuple"]["novel"], summ["sextuple"]["novel_but_public"]), (1, 1))


class TestHubList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from src.p02 import hub as H
        except ImportError as ex:  # pragma: no cover
            raise unittest.SkipTest("src.p02.hub not importable: %s" % ex)
        cls.H = H
        cls.path = PUB / P.HUB_LIST_FILE
        cls.hubs = H.read_hub_list(cls.path)
        cls.meta = json.loads(cls.path.read_text().splitlines()[0])

    def test_meta(self):
        m = self.meta
        self.assertEqual(m["type"], "hub_list_meta")
        self.assertEqual(m["almost_septuples"], 37)
        self.assertEqual(m["candidates"], 1090)
        self.assertEqual(m["written"], len(self.hubs))
        self.assertEqual(m["candidates"], m["written"] + m["excluded_already_run"])
        self.assertGreaterEqual(m["excluded_already_run"], 130)

    def test_hubs_are_subtriples_with_roles(self):
        by = {r["id"]: r for r in ALMOST}
        per_parent = defaultdict(lambda: defaultdict(int))
        for h in self.hubs:
            T = frs(h["hub"])
            self.assertEqual(tuple(T), canon(T))
            self.assertEqual(h["key"], self.H.hub_key(T))
            self.assertEqual(h["hub_id"], self.H.hub_id(T))
            self.assertEqual(fails(T), [])
            self.assertEqual(h["inside_Q"], any(p["role"] == "Q" for p in h["parents"]))
            for p in h["parents"]:
                r = by[p["id"]]
                Q, x, y = frs(r["quintuple"]), fr(r["x"]), fr(r["y"])
                seven = Q + [x, y]
                sub = [t for t in combinations(seven, 3) if canon(t) == tuple(T)]
                self.assertEqual(len(sub), 1)
                t = sub[0]
                want = "Q" if (x not in t and y not in t) else ("Q+x" if x in t else "Q+y")
                self.assertEqual(p["role"], want)
                ext = [z for z in seven if z not in t and not fails(list(t) + [z])]
                self.assertEqual(len(ext), 4 if want == "Q" else 3)
                per_parent[p["id"]][want] += 1
        # every public almost-septuple outside known.py contributes all 30 of its sub-triples
        for r in ALMOST:
            if not r["in_known_py"]:
                self.assertEqual(dict(per_parent[r["id"]]), {"Q": 10, "Q+x": 10, "Q+y": 10}, r["id"])

    def test_known_tier0_hubs_excluded(self):
        written = {h["key"] for h in self.hubs}
        for a in K.known_almost_septuples():
            for T in combinations(a.seven(), 3):
                if a.x in T and a.y in T:
                    continue
                self.assertNotIn(C.key_of(T), written)

    def test_driver_accepts_the_list(self):
        with tempfile.TemporaryDirectory() as d:
            drv = self.H.Driver("t", root=Path(d))
            drv.create(self.path, {"points": 10, "height_cap": 10})
            st = json.loads((Path(d) / "runs" / "t" / "state.json").read_text())
            self.assertEqual(len(st["hubs"]), len(self.hubs))
            self.assertEqual(st["hubs"][0]["hub_id"], self.hubs[0]["hub_id"])


@unittest.skipUnless(HAVE_SOURCES, "local source copies absent (not committed; see sources/SOURCES.md)")
class TestParsers(unittest.TestCase):
    def test_source_hashes(self):
        for k, s in P.SOURCES.items():
            self.assertEqual(P.sha256_file(SRC / s["file"]), s["sha256"], k)

    def test_page_rationals(self):
        self.assertEqual(P.parse_page_rational("75/8^2"), Fr(75, 64))
        self.assertEqual(P.parse_page_rational("-3325/64^2"), Fr(-3325, 4096))
        self.assertEqual(P.parse_page_rational("13/3"), Fr(13, 3))
        self.assertEqual(P.parse_page_rational("-7"), Fr(-7))
        for bad in ("x", "1/0", "1.5", "a/b"):
            with self.assertRaises(ValueError):
                P.parse_page_rational(bad)

    def test_ratio_parse(self):
        rp = P.parse_ratio_html((SRC / "ratio.html").read_bytes())
        self.assertEqual(len(rp["almost"]), 18)
        self.assertEqual(len(rp["contexts_found"]), len(P.RATIO_CONTEXTS))
        self.assertEqual([len(q["pairs"]) for q in rp["quad_pairs"]], [3])
        self.assertEqual([len(q["extensions"]) for q in rp["quad_multi"]], [6, 6])
        self.assertEqual(sorted(s["size"] for s in rp["sets"]), [3] * 4 + [6] * 13)
        self.assertEqual(rp["almost"][0]["as_published"]["x"], "38269/6480")
        self.assertEqual(rp["almost"][-1]["as_published"]["y"], "34397/87360")
        for s in rp["sets"]:
            if s["size"] == 6:
                self.assertEqual(fails(s["elements"]), [], s["as_published"])
        for a in rp["almost"]:
            self.assertEqual(fails(list(a["quintuple"]) + [a["x"], a["y"]]), [(5, 6)])

    def test_rathbun_parse(self):
        zp = P.parse_rathbun((SRC / "zen_sext.txt").read_text(encoding="utf-8"))
        self.assertEqual(len(zp["rows"]), 2001)
        self.assertEqual(sorted(zp["authors"]), list(range(1, 10)))
        self.assertEqual((zp["header"]["z6x2_triples"], zp["header"]["z4x2_triples"]), (263, 17))
        self.assertEqual(sum(r["z6x2"] for r in zp["rows"]), 263)
        self.assertEqual(sum(r["z4x2"] for r in zp["rows"]), 17)
        self.assertEqual({C.key_of(r["elements"]) for r in zp["rows"]}, {r["key"] for r in RATH})

    def test_rebuild_reproduces_the_stored_keys(self):
        with tempfile.TemporaryDirectory() as d:
            rc, summ = P.build(Path(d), sources=SRC, verify=False, prior_art_dir=Path(d) / "none",
                               log=lambda *a: None)
            self.assertEqual(rc, 0)
            for name in P.DATA_FILES:
                got = {json.loads(l)["key"] for l in (Path(d) / P.DATA_FILES[name]).read_text().splitlines()}
                self.assertEqual(got, {r["key"] for r in load(name)}, name)
            self.assertEqual(summ["order4"]["almost_septuples"]["criterion_hits"], [])
            self.assertEqual(summ["comparisons"]["cross_union_new_almost_septuples"], [])


if __name__ == "__main__":
    unittest.main()
