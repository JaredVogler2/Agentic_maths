#!/usr/bin/env python3
"""Tests for src/p02/corpus.py, src/p02/miner.py and src/p02/clique.py (plain unittest).

    python3 tests/p02/test_miner.py          # full run (~30 s on the shared 4-CPU VM)
    python3 tests/p02/test_miner.py -v

Checks:
  * canonical forms: sign equivalence {a_i} ~ {-a_i}, permutations, unreduced spellings,
    compound keys (almost-septuples, extension sets, sign-symmetric bases), parsing;
  * the corpus: deduplication by canonical key within and across Corpus instances,
    verification by BOTH verifiers recorded in every record, anomalies for objects that
    fail, novelty against known.py, septuple-candidate files with both verifiers' output;
  * work units with the real engine: the DKP quadruple -> its 5 extensions, 3 compatible
    pairs (the 3 known sextuples) and the 2 almost-septuples; a Q5 unit on each Gibbs 2016
    seed -> exactly its almost-septuple; certified coverage metadata in the ledger;
  * planted septuple-like graphs from a mock extension oracle: a triangle in a Q4 graph
    and a compatible pair in a Q5 set are flagged (and rejected by the verifiers, since
    they are not septuples); an accepted candidate stops the search with status 2;
  * resume: a run killed without a checkpoint (os._exit, like a VM restart) and a run
    stopped by SIGTERM, each resumed, end in exactly the state of an uninterrupted run
    (units, sextuples, indexes, counters, ledger, corpus keys); the ledger outbox is
    replayed without duplicates;
  * the clique search: on the 21 known sextuples it finds exactly the known K6s and no
    K7; Bron-Kerbosch agrees with a direct k-clique listing; the modular prefilter is
    sound (agrees with exact tests on all pairs); the incremental pair cache gives the
    same graph as a one-shot run; a planted K7 is found;
  * regression tests for the adversarial review of the miner (TestReview*, findings
    F1-F9; each fails on the reviewed code of commit 11c602e): interrupted initialisation,
    alarms in pure-Python engine code under run(), the clique cache lock and its
    validation, rejected K6s, git porcelain paths, the 'engine' triple rule, unverified
    records, seed polls with growing seed files, PARI version and code archive in runs.jsonl.
"""
import json
import os
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from fractions import Fraction as Fr
from itertools import combinations
from math import isqrt
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import importlib.util

HAVE_PARI = importlib.util.find_spec("cypari2") is not None and importlib.util.find_spec("gmpy2") is not None

from src.p02 import corpus as C  # noqa: E402
from src.p02 import known as K  # noqa: E402

if HAVE_PARI:
    from src.p02 import miner as M  # noqa: E402
    from src.p02 import clique as Q  # noqa: E402


# ---------------------------------------------------------------- independent checker
def is_sq(q) -> bool:
    q = Fr(q)
    if q < 0:
        return False
    return isqrt(q.numerator) ** 2 == q.numerator and isqrt(q.denominator) ** 2 == q.denominator


def is_dioph(xs) -> bool:
    xs = [Fr(x) for x in xs]
    return all(x != 0 for x in xs) and len(set(xs)) == len(xs) and \
        all(is_sq(a * b + 1) for a, b in combinations(xs, 2))


def F(*ss):
    return [Fr(s) for s in ss]


SEED1 = K.GIBBS_2016_SEED1
DKP = K.DKP_2018_QUADRUPLE
_ENGINE = None


def engine():
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = M.Engine()
    return _ENGINE


def quiet(*a, **k):
    pass


def new_miner(root, engine_=None, **kw):
    cfg = {"known_seeds": False, "max_level": 0}
    cfg.update(kw.pop("config", {}))
    return M.Miner(root, kw.pop("search_id", "t"), engine=engine_ or engine(), config=cfg, log=quiet,
                   unit_timeout=None, **kw)


def run_unit(miner, type_, elements):
    miner._enqueue(type_, elements, None, 0)
    row = miner.state.unit_row(C.key_of(elements))
    assert row is not None and row[1] == type_
    return miner.process_unit(row)


def store_records(root, type_):
    return [r for _, r in C.read_jsonl(Path(root) / "corpus" / C.STORE_FILES[type_])]


# ================================================================ canonical forms
class TestCanonical(unittest.TestCase):
    def test_sign_and_permutation_equivalence(self):
        S = SEED1.elements + (SEED1.extensions[1],)
        k = C.key_of(S)
        self.assertEqual(C.key_of([-x for x in S]), k)
        self.assertEqual(C.key_of(list(reversed(S))), k)
        self.assertEqual(C.key_of(["%d/%d" % (2 * x.numerator, 2 * x.denominator) for x in S]), k)
        # an all-positive set has an all-negative canonical form
        self.assertTrue(all(x < 0 for x in C.canonical(S)))
        self.assertEqual(C.canonical_sign(S), -1)
        self.assertEqual(C.canonical_sign([-x for x in S]), 1)
        self.assertEqual(C.parse_key(k), C.canonical(S))

    def test_canonical_is_lexicographic_min(self):
        for S in (F(1, 3, 8, 120), F("-1/2", 3, "7/5"), F(-5, 2, 1, "-1/3")):
            xs = tuple(sorted(S))
            ns = tuple(sorted(-x for x in S))
            self.assertEqual(C.canonical(S), min(xs, ns))

    def test_symmetric_sets(self):
        self.assertTrue(C.is_sign_symmetric(F("3/5", "-3/5", 2, -2)))
        self.assertEqual(C.canonical_sign(F("3/5", "-3/5", 2, -2)), 1)
        for S in (F(1, 2, 3), F(1, -1, 2, -2, 3)):
            self.assertFalse(C.is_sign_symmetric(S))   # odd size never symmetric
        # extension sets over a symmetric base: the orientation making sorted X smaller
        B, X, s, key = C.canonical_with_extensions(F(2, -2, 3, -3), F(5, 7))
        self.assertEqual(X, (Fr(-7), Fr(-5)))
        B2, X2, _, key2 = C.canonical_with_extensions(F(2, -2, 3, -3), F(-5, -7))
        self.assertEqual(key, key2)

    def test_compound_keys(self):
        q = list(SEED1.elements)
        x, y = SEED1.extensions
        Q1, x1, y1, k1 = C.canonical_almost(q, x, y)
        Q2, x2, y2, k2 = C.canonical_almost([-v for v in q], -y, -x)
        self.assertEqual((Q1, x1, y1, k1), (Q2, x2, y2, k2))
        self.assertLess(x1, y1)
        self.assertEqual(k1, C.key_of(q + [x, y]))
        _, Xa, _, ka = C.canonical_with_extensions(DKP.elements, DKP.extensions)
        _, Xb, _, kb = C.canonical_with_extensions([-v for v in DKP.elements], [-v for v in DKP.extensions])
        self.assertEqual(ka, kb)

    def test_parsing(self):
        self.assertEqual(C.to_fraction("0003/-0004"), Fr(-3, 4))
        self.assertEqual(C.to_fraction(" 7 "), Fr(7))
        for bad in (1.5, True, None, "1/0", "1.0", "1e3", "a/b", "1//2", ""):
            with self.assertRaises(ValueError):
                C.to_fraction(bad)
        self.assertEqual(C.fmt(Fr(-6, 4)), "-3/2")
        self.assertEqual(C.parse_key(""), ())

    def test_exact_tests(self):
        self.assertTrue(C.is_diophantine(F(1, 3, 8, 120)))
        self.assertFalse(C.is_diophantine(F(1, 3, 8, 121)))
        self.assertFalse(C.is_diophantine(F(1, 3, 3)))
        self.assertFalse(C.is_diophantine(F(0, 3, 8)))
        self.assertTrue(C.pair_ok(Fr(2), Fr(-1, 2)))      # 0 = 0^2
        self.assertEqual(C.failing_pairs(F(1, 3, 8, 121)), [(0, 3), (1, 3), (2, 3)])


# ================================================================ corpus
class TestCorpus(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dedupe_and_verification(self):
        c = C.Corpus(self.root)
        S = list(SEED1.elements) + [SEED1.extensions[0]]
        r1 = c.add_sextuple(S, {"source": "test"})
        self.assertTrue(r1.new and r1.py_ok)
        self.assertFalse(c.add_sextuple([-x for x in reversed(S)]).new)
        self.assertFalse(c.add_sextuple(["%d/%d" % (3 * x.numerator, 3 * x.denominator) for x in S]).new)
        self.assertEqual(c.flush()["written"], 1)
        c2 = C.Corpus(self.root)                       # a second process: index read from disk
        self.assertFalse(c2.add_sextuple(S).new)
        recs = store_records(self.root, "sextuple")
        self.assertEqual(len(recs), 1)
        v = recs[0]["verification"]
        self.assertTrue(v["ok"])
        self.assertEqual(v["A"]["verifier"], "A-python")
        self.assertEqual(v["B"]["verifier"], "B-c-gmp")
        self.assertEqual(v["A_summary"]["verdict"], "ACCEPT")
        self.assertEqual(v["B_summary"]["verdict"], "ACCEPT")
        self.assertFalse(recs[0]["novel"])             # known.py object
        for f in ("source", "run_id", "git_commit", "command"):
            self.assertIn(f, recs[0]["provenance"])
        # the audit re-verifies every stored record with both verifiers
        self.assertEqual(C.audit(self.root)["failures"], 0)

    def test_almost_septuple_dedupe(self):
        c = C.Corpus(self.root)
        q = list(SEED1.elements)
        x, y = SEED1.extensions
        self.assertTrue(c.add_almost_septuple(q, x, y).new)
        self.assertFalse(c.add_almost_septuple([-v for v in q], -y, -x).new)
        c.flush()
        recs = store_records(self.root, "almost_septuple")
        self.assertEqual(len(recs), 1)
        self.assertTrue(recs[0]["verification"]["ok"])
        self.assertEqual(recs[0]["verification"]["B_summary"]["nonsquare_list"], [[6, 7]])

    def test_novelty_flag(self):
        fam = K.family_sextuples(ks=(3,))
        known = {C.key_of(s.elements) for s in K.known_sextuples()}
        new = [s for s in fam if C.key_of(s) not in known]
        self.assertTrue(new)
        c = C.Corpus(self.root)
        c.add_sextuple(new[0])
        c.flush()
        self.assertTrue(store_records(self.root, "sextuple")[0]["novel"])

    def test_bad_object_goes_to_anomalies(self):
        c = C.Corpus(self.root)
        r = c.add_sextuple(F(1, 3, 8, 120, 2, 5))
        self.assertFalse(r.py_ok)
        fl = c.flush()
        self.assertEqual((fl["written"], fl["anomalies"]), (0, 1))
        self.assertEqual(store_records(self.root, "sextuple"), [])
        bad = [r for _, r in C.read_jsonl(self.root / "corpus" / "anomalies.jsonl")]
        self.assertEqual(len(bad), 1)
        self.assertGreater(bad[0]["n_failed"], 0)

    def test_candidate_file_has_both_verifier_outputs(self):
        c = C.Corpus(self.root)
        seven = list(SEED1.elements) + list(SEED1.extensions)   # an almost-septuple: rejected
        rec = c.save_septuple_candidate(seven, {"source": "test"}, how="test")
        self.assertFalse(rec["accepted_by_both"])
        full = json.loads((self.root / rec["file"]).read_text())
        for mode in ("default", "strict"):
            for v in ("A", "B"):
                out = full["verifier_runs"][mode][v]
                self.assertIn("P02_SUMMARY", out["output"])
                self.assertEqual(out["summary"]["verdict"], "REJECT")
        self.assertEqual(rec["failing_pairs"], [[C.canonical(seven).index(v) + 1 for v in
                                                 sorted(C.canonical_sign(seven) * x for x in SEED1.extensions)]])


# ================================================================ work units (real engine)
@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestUnits(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dkp_quadruple_unit(self):
        m = new_miner(self.root)
        line = run_unit(m, M.Q4, DKP.elements)
        s = m.state
        exts = sorted(C.to_fraction(e[0]) for e in line["extensions"])
        sign = C.canonical_sign(DKP.elements)
        self.assertEqual(exts, sorted(sign * x for x in DKP.extensions))
        self.assertTrue(line["certified"] and line["rank_certified"] and line["complete"])
        self.assertEqual(line["radius_certified"], 120.0)
        self.assertEqual(line["n_ext"], 5)
        pairs = {frozenset(C.fracs(e)) for e in line["edges"]}
        self.assertEqual(pairs, {frozenset((sign * x, sign * y)) for x, y in DKP.sextuple_pairs})
        # the three sextuples, registered and stored
        want6 = {C.key_of(DKP.elements + (x, y)) for x, y in DKP.sextuple_pairs}
        got6 = {r[0] for r in s.db.execute("SELECT key FROM sextuples")}
        self.assertEqual(got6, want6)
        # the two almost-septuples (the DKP chain), no candidates
        known_almost = {C.key_of(a.seven()) for a in K.known_almost_septuples()
                        if set(DKP.elements) <= set(a.quintuple)}
        self.assertEqual(len(known_almost), 2)
        self.assertEqual({r[0] for r in s.db.execute("SELECT key FROM almost")}, known_almost)
        self.assertEqual(line["triangles"], 0)
        self.assertEqual(m.counters["flagged"], 0)
        m.checkpoint("test")
        g = store_records(self.root, "quadruple_graph")
        self.assertEqual(len(g), 1)
        self.assertEqual(g[0]["n_edges"], 3)
        self.assertTrue(g[0]["verification"]["ok"])
        self.assertEqual(g[0]["provenance"]["engine"]["radius_certified"], 120.0)
        self.assertEqual(len(store_records(self.root, "sextuple")), 3)
        a = store_records(self.root, "almost_septuple")
        self.assertEqual({r["key"] for r in a}, known_almost)
        self.assertTrue(all(r["verification"]["ok"] and not r["novel"] for r in a))
        self.assertTrue(is_dioph(C.fracs(g[0]["quadruple"])))
        # the children of the three sextuples were enqueued (6 + 15 each, deduplicated)
        n_units = s.count("SELECT count(*) FROM units")
        self.assertGreater(n_units, 30)
        m.close()

    def test_gibbs_seed_quintuple_units(self):
        m = new_miner(self.root)
        for o in K.ALMOST_SEPTUPLES:
            before = m.counters["almost_new"]
            line = run_unit(m, M.Q5, o.elements)
            sign = C.canonical_sign(o.elements)
            got = sorted(C.to_fraction(e[0]) for e in line["extensions"])
            self.assertEqual(got, sorted(sign * x for x in o.extensions), o.name)
            self.assertTrue(line["certified"], o.name)
            self.assertEqual(m.counters["almost_new"] - before, 1, o.name)
            key = C.key_of(o.elements + o.extensions)
            self.assertTrue(m.state.has_almost(key), o.name)
            for x in o.extensions:
                self.assertTrue(m.state.has_sextuple(C.key_of(o.elements + (x,))))
        m.checkpoint("test")
        a = store_records(self.root, "almost_septuple")
        self.assertEqual(len(a), 3)
        for r in a:
            self.assertTrue(r["verification"]["ok"])
            self.assertEqual(r["provenance"]["source"], "miner:Q5")
            self.assertTrue(is_dioph(C.fracs(r["quintuple"]) + [C.to_fraction(r["x"])]))
            self.assertFalse(is_sq(C.to_fraction(r["x"]) * C.to_fraction(r["y"]) + 1))
        led = [r for _, r in C.read_jsonl(self.root / "ledger.jsonl")]
        self.assertEqual(len(led), 3)
        for r in led:
            for f in ("type", "key", "triple", "rank", "certified", "radius", "points", "n_ext",
                      "seconds", "outcome"):
                self.assertIn(f, r)
        m.close()

    def test_unit_timeout_and_budget_interrupt(self):
        """A unit that exceeds --unit-timeout is recorded as 'timeout' (and not re-queued);
        a unit interrupted by the run budget stays queued with nothing recorded; PARI is
        usable afterwards."""
        m = new_miner(self.root, engine_=M.Engine(), config={"max_level": 1})   # cold caches
        m.unit_timeout = 1e-3
        line = run_unit(m, M.Q4, K.GIBBS_2016_QUADRUPLE_SIX.elements)
        self.assertTrue(line["outcome"].startswith("timeout"), line["outcome"])
        self.assertEqual(m.state.unit_status(C.key_of(K.GIBBS_2016_QUADRUPLE_SIX.elements)), M.TIMEOUT)
        self.assertEqual(m.counters["outcome_timeout"], 1)
        m.unit_timeout = 900.0
        m._enqueue(M.Q4, DKP.elements, None, 0)
        row = m.state.unit_row(C.key_of(DKP.elements))
        done = m.counters["units_done"]
        with self.assertRaises(M.StopSearch):
            m.process_unit(row, deadline=time.time() - 1)       # budget already spent
        m.engine = M.Engine()                                    # cold caches: the unit needs > 1 ms
        with self.assertRaises(M.StopSearch):
            m.process_unit(row, deadline=time.time() + 1e-3)    # interrupted while running
        self.assertEqual(m.counters["units_done"], done)
        self.assertEqual(m.state.unit_status(C.key_of(DKP.elements)), M.QUEUED)
        self.assertEqual(len(m.state.outbox_rows()), 1)          # only the timed-out unit's line
        line = m.process_unit(row)                               # PARI still fine
        self.assertEqual(line["outcome"], "ok")
        self.assertEqual(line["n_ext"], 5)
        self.assertEqual(line["requeued_at_level"], 1)
        m.close()

    def test_engine_orientation_and_cache(self):
        """A unit and its negation give negated extension sets; the second call hits the caches."""
        e = M.Engine()
        S = list(SEED1.elements)
        o1 = e.extensions(S, 60)
        hits = e.stats["mw_hit"]
        o2 = e.extensions([-x for x in S], 60)
        self.assertEqual(sorted(o2.extensions), sorted(-x for x in o1.extensions))
        self.assertEqual(sorted(o1.extensions), sorted(SEED1.extensions))
        self.assertGreater(e.stats["mw_hit"], hits)
        self.assertTrue(o1.certified and o2.certified)
        # the "engine" rule reproduces extend.choose_triple_mw's choice
        e2 = M.Engine(triple_rule="engine")
        from src.p02 import extend as X
        idx, _, _ = X.choose_triple_mw(S)
        self.assertEqual(tuple(e2.extensions(S, 60).info["triple_indices"]), tuple(idx))


# ================================================================ planted graphs (mock oracle)
@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestPlanted(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_triangle_in_quadruple_graph_is_flagged(self):
        q4 = list(DKP.elements)
        mock = M.MockEngine({C.key_of(q4): [1, 3, 8, 120]})       # {1,3,8,120}: all pairs square
        m = new_miner(self.root, engine_=mock)
        line = run_unit(m, M.Q4, q4)
        self.assertEqual(line["triangles"], 4)
        self.assertEqual(line["flagged"], 4)                       # Q4 + each triangle of K4
        # the joins take the (mocked) edges at face value and also flag the four 7-sets
        # (Q4 minus one element) + {1, 3, 8, 120}: exactly what exact edges would imply
        qc = list(C.canonical(q4))                                 # the mock's X is in this orientation
        want = {C.key_of(qc + list(t)) for t in combinations(F(1, 3, 8, 120), 3)} | \
               {C.key_of([v for v in qc if v != q] + F(1, 3, 8, 120)) for q in qc}
        got = {r[0] for r in m.state.db.execute("SELECT key FROM flagged")}
        self.assertEqual(got, want)
        self.assertEqual(m.counters["flagged"], 8)
        self.assertEqual(m.counters["flagged_rejected"], 8)       # not septuples: the verifiers reject
        self.assertIsNone(m.stop_reason)
        cands = [r for _, r in C.read_jsonl(self.root / "candidates" / "candidates.jsonl")]
        self.assertEqual(len(cands), 8)
        for r in cands:
            self.assertFalse(r["accepted_by_both"])
            self.assertTrue(r["file"].startswith("candidates/FLAGGED_REJECTED_"))
            full = json.loads((self.root / r["file"]).read_text())
            self.assertEqual(set(full["verifier_runs"]), {"default", "strict"})
            self.assertEqual(full["verifier_runs"]["default"]["B"]["summary"]["verdict"], "REJECT")
        # the mock "sextuples" fail verification: anomalies, nothing stored as verified
        m.checkpoint("test")
        self.assertEqual(store_records(self.root, "sextuple"), [])
        self.assertGreater(m.counters["corpus_anomalies"], 0)
        m.close()

    def test_compatible_pair_in_quintuple_set_is_flagged(self):
        q5 = list(SEED1.elements)
        mock = M.MockEngine({C.key_of(q5): [1, 3]})
        m = new_miner(self.root, engine_=mock)
        line = run_unit(m, M.Q5, q5)
        self.assertEqual(line["flagged"], 1)
        self.assertEqual(m.counters["flagged"], 1)
        m.close()

    def test_accepted_candidate_stops_the_search(self):
        q5 = list(SEED1.elements)
        mock = M.MockEngine({C.key_of(q5): [1, 3]})
        m = new_miner(self.root, engine_=mock)
        m._enqueue(M.Q5, q5, None, 0)
        m._enqueue(M.Q4, DKP.elements, None, 0)
        orig = m.corpus.save_septuple_candidate

        def fake(elements, provenance=None, how=""):
            rec = orig(elements, provenance, how)
            rec["accepted_by_both"] = True             # pretend both verifiers accepted
            return rec

        m.corpus.save_septuple_candidate = fake
        rc = m.run(install_signals=False)
        self.assertEqual(rc, 2)
        self.assertEqual(m.stop_reason, "SEPTUPLE_CANDIDATE")
        self.assertEqual(m.counters["units_done"], 1)  # stopped right after the unit
        self.assertEqual(m.state.count("SELECT count(*) FROM flagged WHERE accepted=1"), 1)
        m.close()


# ================================================================ iterative deepening
@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestDeepening(unittest.TestCase):
    def test_levels_and_order(self):
        with tempfile.TemporaryDirectory() as d:
            m = M.Miner(d, "d", engine=M.MockEngine({}), log=quiet, unit_timeout=None,
                        config={"known_seeds": False, "max_level": 2, "growth": 2.0, "r4": 10.0})
            m._enqueue(M.Q4, K.FERMAT_QUADRUPLE.elements, None, 0)     # lower height: first
            m._enqueue(M.Q4, DKP.elements, None, 0)
            self.assertEqual(m.run(install_signals=False), 0)
            self.assertEqual(m.last_stop_reason, "queue_empty")
            led = [r for _, r in C.read_jsonl(Path(d) / "ledger.jsonl")]
            order = [(r["level"], r["key"] == C.key_of(DKP.elements), r["radius"]) for r in led]
            self.assertEqual(order, [(0, False, 10.0), (0, True, 10.0), (1, False, 20.0), (1, True, 20.0),
                                     (2, False, 40.0), (2, True, 40.0)])
            self.assertEqual(m.counters["queued"], 0)
            self.assertEqual(m.state.count("SELECT count(*) FROM units WHERE status=1 AND done_level=2"), 2)
            m.close()


# ================================================================ resume equivalence
def _miner_cmd(root, seeds, extra=()):
    return [sys.executable, "-m", "src.p02.miner", "--root", str(root), "--search-id", "r",
            "--no-known-seeds", "--seeds", str(seeds), "--r5", "40", "--r4", "30", "--max-level", "1",
            "--stats-seconds", "3600", "--unit-timeout", "0", "--checkpoint-seconds", "3600"] + list(extra)


def _snapshot(root) -> dict:
    db = sqlite3.connect(str(Path(root) / "miner_state" / "r" / "state.sqlite"))
    snap = {
        "units": list(db.execute("SELECT key, type, priority, seq, status, level, done_level, depth, parent, "
                                 "unit_index FROM units ORDER BY key")),
        "sextuples": list(db.execute("SELECT key, seq, source, depth FROM sextuples ORDER BY key")),
        "ext5": list(db.execute("SELECT * FROM ext5 ORDER BY qkey, x")),
        "ext4": list(db.execute("SELECT * FROM ext4 ORDER BY qkey, x")),
        "almost": list(db.execute("SELECT * FROM almost ORDER BY key")),
        "flagged": list(db.execute("SELECT key, accepted FROM flagged ORDER BY key")),
        "outbox": list(db.execute("SELECT * FROM outbox")),
    }
    meta = dict(db.execute("SELECT k, v FROM meta"))
    snap["counters"] = json.loads(meta["counters"])
    snap["seq"] = meta["seq"]
    snap["hist"] = (meta["hist_Q5"], meta["hist_Q4"])
    db.close()
    drop = {"run_id", "utc", "seconds", "mw_seconds", "enum_seconds"}
    led = [r for _, r in C.read_jsonl(Path(root) / "ledger.jsonl")]
    snap["ledger"] = sorted(json.dumps({k: v for k, v in r.items() if k not in drop}, sort_keys=True)
                            for r in led)
    snap["ledger_uids"] = sorted(r["uid"] for r in led)
    for t, f in C.STORE_FILES.items():
        snap["corpus_" + t] = sorted(r["key"] for _, r in C.read_jsonl(Path(root) / "corpus" / f))
    return snap


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestResume(unittest.TestCase):
    TOTAL = 14

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.seeds = base / "seeds.jsonl"
        S = [C.fmt(x) for x in SEED1.elements + (SEED1.extensions[1],)]
        cls.seeds.write_text(json.dumps({"type": "sextuple", "elements": S, "provenance": {"test": 1}}) + "\n")
        cls.ref = base / "ref"
        p = subprocess.run(_miner_cmd(cls.ref, cls.seeds, ["--max-total-units", str(cls.TOTAL)]),
                           cwd=str(REPO), capture_output=True, text=True, timeout=900)
        assert p.returncode == 0, p.stdout + p.stderr
        cls.ref_snap = _snapshot(cls.ref)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _resume_and_compare(self, root):
        p = subprocess.run(_miner_cmd(root, self.seeds, ["--resume", "--max-total-units", str(self.TOTAL)]),
                           cwd=str(REPO), capture_output=True, text=True, timeout=900)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        snap = _snapshot(root)
        for k in self.ref_snap:
            self.assertEqual(snap[k], self.ref_snap[k], k)
        self.assertEqual(len(snap["ledger_uids"]), len(set(snap["ledger_uids"])))
        self.assertEqual(len(snap["ledger_uids"]), self.TOTAL)

    def test_reference_run(self):
        s = self.ref_snap
        self.assertEqual(s["counters"]["units_done"], self.TOTAL)
        self.assertEqual(s["outbox"], [])
        self.assertGreaterEqual(len(s["sextuples"]), 1)

    def test_crash_without_checkpoint_then_resume(self):
        root = Path(self.tmp.name) / "crash"
        env = dict(os.environ, P02_MINER_CRASH_AFTER_UNITS="8")
        p = subprocess.run(_miner_cmd(root, self.seeds, ["--max-total-units", str(self.TOTAL),
                                                         "--checkpoint-units", "3"]),
                           cwd=str(REPO), capture_output=True, text=True, timeout=900, env=env)
        self.assertEqual(p.returncode, 97, p.stdout + p.stderr)
        # the last commit was after unit 6: units 7 and 8 are lost and will be redone
        db = sqlite3.connect(str(root / "miner_state" / "r" / "state.sqlite"))
        done = json.loads(dict(db.execute("SELECT k, v FROM meta"))["counters"])["units_done"]
        db.close()
        self.assertEqual(done, 6)
        self._resume_and_compare(root)

    def test_sigterm_then_resume(self):
        root = Path(self.tmp.name) / "term"
        proc = subprocess.Popen(_miner_cmd(root, self.seeds, ["--max-total-units", str(self.TOTAL),
                                                              "--checkpoint-units", "1"]),
                                cwd=str(REPO), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        ledger = root / "ledger.jsonl"
        t0 = time.time()
        while time.time() - t0 < 300:
            if ledger.exists() and len(ledger.read_bytes().splitlines()) >= 3:
                break
            if proc.poll() is not None:
                break
            time.sleep(0.05)
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=300)
        self.assertEqual(proc.returncode, 0, out)
        status = json.loads((root / "miner_state" / "r" / "status.json").read_text())
        if status["counters"]["units_done"] < self.TOTAL:
            self.assertIn("signal", status["reason"])
        self._resume_and_compare(root)

    def test_outbox_replay_does_not_duplicate(self):
        """Crash between the COMMIT and the ledger append: the outbox is replayed, skipping
        the lines that did reach the ledger."""
        root = Path(self.tmp.name) / "outbox"
        mock = M.MockEngine({})
        m = M.Miner(root, "r", engine=mock, config={"known_seeds": False, "max_level": 0}, log=quiet,
                    unit_timeout=None)
        for S in (DKP.elements, K.FERMAT_QUADRUPLE.elements, K.DIOPHANTUS_QUADRUPLE.elements):
            m._enqueue(M.Q4, S, None, 0)
        for _ in range(3):
            m.process_unit(m.state.next_unit())
        m._save_meta()
        m.state.commit()
        rows = m.state.outbox_rows()
        self.assertEqual(len(rows), 3)
        C.append_lines_locked(m.ledger_path, [rows[0][1].encode()])   # only the first line got out
        m.state.db.close()                                           # crash (the process dies:
        m._lock_fh.close()                                           # its lock is released)
        m2 = M.Miner(root, "r", engine=mock, resume=True, log=quiet, unit_timeout=None)
        uids = [r["uid"] for _, r in C.read_jsonl(m2.ledger_path)]
        self.assertEqual(sorted(uids), ["r:0", "r:1", "r:2"])
        self.assertEqual(m2.state.outbox_rows(), [])
        m2.close()


# ================================================================ clique search
@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestClique(unittest.TestCase):
    def test_known_sextuples_give_exactly_the_known_k6(self):
        ks = K.known_sextuples()
        rep = Q.search([x for s in ks for x in s.elements])
        self.assertEqual(set(rep["K6"]), {C.key_of(s.elements) for s in ks})
        self.assertEqual(rep["K7"], {})
        g = rep["graph"]
        adj = g.signed_adjacency()
        direct6 = {C.key_of([g.value(w) for w in c]) for c in Q.k_cliques_direct(adj, 6)}
        self.assertEqual(direct6, set(rep["K6"]))
        self.assertEqual(Q.k_cliques_direct(adj, 7), set())

    def test_prefilter_is_sound(self):
        ks = K.known_sextuples()
        vals = sorted({abs(x) for s in ks for x in s.elements} | {Fr(1), Fr(3), Fr(8), Fr(120), Fr(3, 5)})
        g = Q.PairGraph()
        g.add(vals)
        g.update()
        brute = set()
        for i in range(len(g.U)):
            for j in range(i + 1):
                for s in (1, -1):
                    if j == i and s == 1:
                        continue
                    if is_sq(s * g.U[i] * g.U[j] + 1):
                        brute.add((i, j, s))
        self.assertEqual({e[:3] for e in g.edges}, brute)
        self.assertIn((g.index[Fr(3, 5)], g.index[Fr(3, 5)], -1), brute)   # 1 - 9/25 = (4/5)^2

    def test_incremental_cache(self):
        ks = K.known_sextuples()
        vals = [x for s in ks for x in s.elements]
        with tempfile.TemporaryDirectory() as d:
            r1 = Q.search(vals[:40], cache_dir=Path(d))
            r2 = Q.search(vals, cache_dir=Path(d))
            self.assertEqual(r2["pair_stats"]["cached_vertices"], r1["vertices_abs"])
            one = Q.search(vals)
            self.assertEqual(set(r2["K6"]), set(one["K6"]))
            self.assertEqual(r2["edges_same_sign"] + r2["edges_cross_sign"],
                             one["edges_same_sign"] + one["edges_cross_sign"])

    def test_planted_k7_and_k8(self):
        adj = {}

        def clique(vs):
            for a, b in combinations(vs, 2):
                adj.setdefault(a, set()).add(b)
                adj.setdefault(b, set()).add(a)

        clique(range(7))
        clique(range(10, 18))           # a K8: 8 K7s, 28 K6s
        clique([20, 21, 22, 23, 24, 0])  # a K6 sharing a vertex with the K7
        mc = Q.maximal_cliques(adj, kmin=6)
        self.assertEqual(sorted(mc), [tuple(range(7)), (0, 20, 21, 22, 23, 24), tuple(range(10, 18))])
        self.assertEqual(len(Q.k_cliques_direct(adj, 7)), 1 + 8)
        self.assertEqual(len(Q.k_cliques_direct(adj, 6)), 7 + 28 + 1)

    def test_run_stores_new_k6(self):
        """A K6 among extra elements that is not in the corpus is stored as a new sextuple
        (verified by both verifiers) and written in the miner's seed format."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            S = SEED1.elements + (SEED1.extensions[0],)
            f = root / "extra.txt"
            f.write_text(" ".join(C.fmt(x) for x in S) + "\n")
            rep, rc = Q.run(root, [str(f)], use_corpus=True, log=quiet)
            self.assertEqual(rc, 0)
            self.assertEqual(rep["K6_new"], [C.key_of(S)])
            self.assertEqual([r["key"] for r in store_records(root, "sextuple")], [C.key_of(S)])
            seeds = [r for _, r in C.read_jsonl(root / "clique" / "new_sextuples.jsonl")]
            self.assertEqual(C.key_of(seeds[0]["elements"]), C.key_of(S))
            rep2, _ = Q.run(root, [str(f)], use_corpus=True, log=quiet)
            self.assertEqual(rep2["K6_new"], [])
            self.assertEqual(rep2["K6_in_corpus"], 1)


# ================================================================ CLI
@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestCLI(unittest.TestCase):
    def test_usage_errors(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            rc = M.main(["--root", d, "--search-id", "x", "--status"])
            self.assertEqual(rc, 3)
            rc = M.main(["--root", d, "--search-id", "x", "--resume", "--max-units", "0"])
            self.assertEqual(rc, 3)
            rc = M.main(["--root", d, "--search-id", "x", "--no-known-seeds", "--max-units", "0"])
            self.assertEqual(rc, 0)
            rc = M.main(["--root", d, "--search-id", "x", "--no-known-seeds", "--max-units", "0"])
            self.assertEqual(rc, 3)                      # exists: needs --resume
            self.assertEqual(M.main(["--root", d, "--search-id", "x", "--status"]), 0)
            held = M.Miner(d, "x", engine=M.MockEngine({}), resume=True, log=quiet, unit_timeout=None)
            rc = M.main(["--root", d, "--search-id", "x", "--resume", "--max-units", "0"])
            self.assertEqual(rc, 3)                      # one process per search
            held.close()
            self.assertEqual(M.main(["--root", d, "--search-id", "x", "--resume", "--max-units", "0"]), 0)

    def test_seed_file_polling_and_rejects(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "seeds"
            sd.mkdir()
            f = sd / "a.jsonl"
            good = [C.fmt(x) for x in SEED1.elements + (SEED1.extensions[0],)]
            f.write_text(json.dumps({"type": "sextuple", "elements": good}) + "\n" +
                         json.dumps({"type": "sextuple", "elements": ["1", "3", "8", "120", "2", "5"]}) + "\n" +
                         '{"type": "sextuple", "elements": ["1", "3"')          # torn last line: not read yet
            m = M.Miner(root, "s", engine=M.MockEngine({}), config={"known_seeds": False}, seeds=[str(sd)],
                        log=quiet, unit_timeout=None)
            self.assertEqual(m.counters["seeds_read"], 1)
            self.assertEqual(m.counters["seeds_rejected"], 1)
            self.assertEqual(m.counters["sextuples_new"], 1)
            self.assertEqual(m.counters["queued"], 21)
            with open(f, "a") as fh:                      # the writer completes the line
                fh.write(', "8", "120"]}\n')
            m.poll_seeds()
            self.assertEqual(m.counters["seeds_rejected"], 2)   # a quadruple typed as sextuple
            m.close()


# ================================================================ review fixes (F1-F9)
class _Crash(BaseException):
    """Stands for the death of the process (SIGKILL, VM restart): not caught by the code."""


def _die(miner):
    """What the death of the process leaves behind: the committed state, a free lock."""
    try:
        miner.state.db.close()
    except Exception:
        pass
    miner._lock_fh.close()


def _seed_line(S) -> str:
    return json.dumps({"type": "sextuple", "elements": [C.fmt(x) for x in S]}) + "\n"


def _state_snapshot(root, sid) -> dict:
    db = sqlite3.connect(str(Path(root) / "miner_state" / sid / "state.sqlite"))
    snap = {"units": list(db.execute("SELECT key, type, priority, seq, status, level, done_level, depth, "
                                     "parent, unit_index FROM units ORDER BY key")),
            "sextuples": list(db.execute("SELECT key, seq, source, depth FROM sextuples ORDER BY key")),
            "ext5": list(db.execute("SELECT * FROM ext5 ORDER BY qkey, x")),
            "ext4": list(db.execute("SELECT * FROM ext4 ORDER BY qkey, x"))}
    meta = dict(db.execute("SELECT k, v FROM meta"))
    db.close()
    snap["counters"] = json.loads(meta.get("counters", "{}"))
    snap["seed_offsets"] = {os.path.basename(k): v for k, v in json.loads(meta.get("seed_offsets", "{}")).items()}
    drop = {"run_id", "utc", "seconds", "mw_seconds", "enum_seconds"}
    snap["ledger"] = [json.dumps({k: v for k, v in r.items() if k not in drop}, sort_keys=True)
                      for _, r in C.read_jsonl(Path(root) / "ledger.jsonl")]
    snap["corpus_sextuples"] = sorted(r["key"] for _, r in C.read_jsonl(Path(root) / "corpus" / "sextuples.jsonl"))
    return snap


if HAVE_PARI:
    class SpinEngine:
        """An engine that is not a MockEngine (so _run_engine arms the alarm): on the listed
        calls it spins in pure Python (no PARI) for the given seconds, optionally sending
        itself a real SIGINT first."""

        def __init__(self, spin=None, sigint_on=()):
            self.spin, self.sigint_on, self.calls = dict(spin or {}), set(sigint_on), 0
            self.stats = __import__("collections").Counter()

        def params(self):
            return {"spin": True}

        def load_rank0(self, path):
            return 0

        def flush_caches(self, curves_path=None):
            pass

        def extensions(self, base, radius):
            self.calls += 1
            if self.calls in self.sigint_on:
                os.kill(os.getpid(), signal.SIGINT)
            t = time.time()
            while time.time() - t < self.spin.get(self.calls, 0.0):
                pass
            return M.EngineOutcome({}, {"certified": False, "points": 0, "radius": radius})

    class GrowingSeeds(M.MockEngine):
        """A mock oracle; on call c it appends appends[c] to the seed file (a generator
        writing while the search runs); on call crash_at it raises _Crash first."""

        def __init__(self, seedfile, appends=None, crash_at=None):
            super().__init__({})
            self.seedfile, self.appends, self.crash_at, self.calls = seedfile, dict(appends or {}), crash_at, 0

        def extensions(self, base, radius):
            self.calls += 1
            if self.calls == self.crash_at:
                raise _Crash()
            if self.calls in self.appends:
                with open(self.seedfile, "a") as fh:
                    fh.write(self.appends[self.calls])
            return super().extensions(base, radius)


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestReviewInit(unittest.TestCase):
    """F1: a search whose initialisation was interrupted can be resumed and restarted."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.seeds = self.base / "seeds.jsonl"
        ks = sorted(K.known_sextuples(), key=lambda s: C.key_of(s.elements))
        self.seeds.write_text("".join(_seed_line(s.elements) for s in ks[:4]))
        self.cfg = {"known_seeds": False, "max_level": 0}

    def tearDown(self):
        self.tmp.cleanup()

    def _interrupted(self, root):
        """Start a new search and interrupt it while it reads its second seed line."""
        orig = M.Miner._ingest_seed_line
        calls = [0]

        def boom(miner, line, rel, off):
            calls[0] += 1
            if calls[0] == 2:
                raise KeyboardInterrupt()      # Ctrl-C (or any exception) during seeding
            return orig(miner, line, rel, off)

        from unittest import mock
        with mock.patch.object(M.Miner, "_ingest_seed_line", boom):
            with self.assertRaises(KeyboardInterrupt):
                M.Miner(root, "i", engine=M.MockEngine({}), config=self.cfg, seeds=[str(self.seeds)],
                        log=quiet, unit_timeout=None)
        db = root / "miner_state" / "i" / "state.sqlite"
        self.assertEqual(M.read_meta(db, "init_complete"), False)      # the parameters are committed
        self.assertEqual(M.read_meta(db, "config")["max_level"], 0)
        c = sqlite3.connect(str(db))
        self.assertEqual(c.execute("SELECT count(*) FROM units").fetchone()[0], 0)   # nothing else
        c.close()

    def _reference(self):
        ref = self.base / "ref"
        m = M.Miner(ref, "i", engine=M.MockEngine({}), config=self.cfg, seeds=[str(self.seeds)], log=quiet,
                    unit_timeout=None)
        m.close()
        return _state_snapshot(ref, "i")

    def _compare(self, root, ref):
        snap = _state_snapshot(root, "i")
        for k in ("units", "sextuples", "ext5", "ext4", "counters", "seed_offsets", "corpus_sextuples"):
            self.assertEqual(snap[k], ref[k], k)

    def test_resume_redoes_an_interrupted_initialisation(self):
        root = self.base / "a"
        self._interrupted(root)
        # no seeds given: the redone initialisation reads the seed files of the original command
        m = M.Miner(root, "i", engine=M.MockEngine({}), resume=True, log=quiet, unit_timeout=None)
        self.assertEqual(m.config["max_level"], 0)                   # the stored parameters
        self.assertTrue(m.state.get("init_complete"))
        m.close()
        self._compare(root, self._reference())

    def test_fresh_start_redoes_an_interrupted_initialisation(self):
        root = self.base / "b"
        self._interrupted(root)
        m = M.Miner(root, "i", engine=M.MockEngine({}), config=self.cfg, seeds=[str(self.seeds)], log=quiet,
                    unit_timeout=None)
        m.close()
        self._compare(root, self._reference())
        with self.assertRaises(FileExistsError):                     # now it exists for real
            M.Miner(root, "i", engine=M.MockEngine({}), config=self.cfg, log=quiet, unit_timeout=None)

    def test_state_without_parameters_from_older_code(self):
        """A database with the schema but no meta rows (what the old code left after a kill
        during seeding): --resume initialises it (exit 0), no TypeError."""
        import contextlib
        import io
        root = self.base / "c"
        st = M.State(root / "miner_state" / "x" / "state.sqlite")
        st.commit()
        st.close()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = M.main(["--root", str(root), "--search-id", "x", "--resume", "--no-known-seeds",
                         "--max-units", "0", "--max-level", "0"])
        self.assertEqual(rc, 0)
        self.assertEqual(M.read_meta(root / "miner_state" / "x" / "state.sqlite", "config")["known_seeds"], False)

    def test_process_killed_during_initialisation(self):
        """The CLI, killed (os._exit) after seeding but before the init checkpoint, then
        --resume: the same state as an uninterrupted initialisation."""
        cmd = [sys.executable, "-m", "src.p02.miner", "--search-id", "i", "--no-known-seeds", "--max-level", "0",
               "--seeds", str(self.seeds), "--max-units", "0", "--unit-timeout", "0"]
        ref, root = self.base / "cref", self.base / "ckill"
        p = subprocess.run(cmd + ["--root", str(ref)], cwd=str(REPO), capture_output=True, text=True, timeout=600)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        p = subprocess.run(cmd + ["--root", str(root)], cwd=str(REPO), capture_output=True, text=True,
                           timeout=600, env=dict(os.environ, P02_MINER_CRASH_IN_INIT="1"))
        self.assertEqual(p.returncode, 97, p.stdout + p.stderr)
        p = subprocess.run(cmd + ["--root", str(root), "--resume"], cwd=str(REPO), capture_output=True, text=True,
                           timeout=600)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("did not finish", p.stdout)
        a, b = _state_snapshot(ref, "i"), _state_snapshot(root, "i")
        for k in ("units", "sextuples", "ext5", "ext4", "counters", "seed_offsets", "corpus_sextuples"):
            self.assertEqual(a[k], b[k], k)


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestReviewSignals(unittest.TestCase):
    """F2: under run(), an alarm (unit timeout, budget) that fires in pure-Python engine code
    interrupts the unit; it is not taken for Ctrl-C.  A real SIGINT still stops the search
    gracefully after the current unit."""

    def setUp(self):
        import cypari2  # noqa: F401  (initialises cysignals, as the real Engine does)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _miner(self, engine_, timeout):
        m = M.Miner(self.root, "s", engine=engine_, config={"known_seeds": False, "max_level": 0}, log=quiet,
                    unit_timeout=timeout)
        for q in (DKP.elements, K.FERMAT_QUADRUPLE.elements, K.DIOPHANTUS_QUADRUPLE.elements):
            m._enqueue(M.Q4, q, None, 0)
        return m

    def _ledger(self):
        return [r for _, r in C.read_jsonl(self.root / "ledger.jsonl")]

    def test_unit_timeout_in_python_code(self):
        m = self._miner(SpinEngine(spin={1: 4.0}), 0.5)
        t = time.time()
        self.assertEqual(m.run(), 0)
        self.assertEqual(m.last_stop_reason, "queue_empty")            # not "signal 2"
        self.assertLess(time.time() - t, 3.5)
        led = self._ledger()
        self.assertEqual(len(led), 3)
        self.assertTrue(led[0]["outcome"].startswith("timeout"), led[0]["outcome"])
        self.assertLess(led[0]["seconds"], 3.0)
        self.assertEqual([r["outcome"] for r in led[1:]], ["ok", "ok"])
        m.close()

    def test_budget_in_python_code(self):
        m = self._miner(SpinEngine(spin={1: 4.0}), 900.0)
        t = time.time()
        m.run(budget_seconds=0.5)
        self.assertLess(time.time() - t, 3.5)
        self.assertEqual(m.last_stop_reason, "budget (a unit was interrupted and left queued)")
        self.assertEqual(m.counters["units_done"], 0)
        self.assertEqual(self._ledger(), [])
        m.close()

    def test_real_sigint_stops_after_the_unit(self):
        before = signal.getsignal(signal.SIGINT)
        m = self._miner(SpinEngine(spin={1: 0.3}, sigint_on={1}), 900.0)
        m.run()
        self.assertEqual(m.last_stop_reason, "signal %d" % signal.SIGINT)
        self.assertEqual([r["outcome"] for r in self._ledger()], ["ok"])
        self.assertIs(signal.getsignal(signal.SIGINT), before)       # the handler is restored
        m.close()


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestReviewClique(unittest.TestCase):
    """F3: one clique run at a time; a cache that is not consistent is rebuilt.
    F4: only verified K6s are reported as new sextuples."""

    @classmethod
    def setUpClass(cls):
        ks = K.known_sextuples()
        cls.vals = [x for s in ks for x in s.elements]
        cls.fresh = Q.search(cls.vals)
        cls.fresh_edges = cls._edges(cls.fresh)

    @staticmethod
    def _edges(rep):
        """The edges by value (independent of the vertex order)."""
        g = rep["graph"]
        return {(frozenset((g.U[i], g.U[j])), s, z) for i, j, s, z in g.edges}

    def test_one_run_at_a_time(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.txt"
            f.write_text("1 3 8 120\n")
            g1 = Q.PairGraph(Path(d) / "clique")
            with self.assertRaises(Q.CliqueBusy):
                Q.PairGraph(Path(d) / "clique")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(Q.main(["--root", d, "--no-corpus", "--extra", str(f)]), 3)
            g1.release()
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(Q.main(["--root", d, "--no-corpus", "--extra", str(f)]), 0)

    def _check_rebuilt(self, d):
        r = Q.search(self.vals, cache_dir=d)
        self.assertEqual(r["pair_stats"].get("cache_rebuilt"), 1, r["cache_notes"])
        self.assertEqual(set(r["K6"]), set(self.fresh["K6"]))
        self.assertEqual(self._edges(r), self.fresh_edges)
        r2 = Q.search(self.vals, cache_dir=d)                          # consistent again: fully cached
        self.assertNotIn("cache_rebuilt", r2["pair_stats"])
        self.assertEqual(r2["pair_stats"]["cached_vertices"], r2["vertices_abs"])
        self.assertEqual(set(r2["K6"]), set(self.fresh["K6"]))
        self.assertEqual(self._edges(r2), self.fresh_edges)

    def test_legacy_interleaved_cache_is_rebuilt(self):
        """What two concurrent runs of the old code left: vertices from two orders, index
        edges from each, no format stamp (the review's reproduction)."""
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            A, B = self.vals[:60], self.vals[60:]
            ua, ub = sorted({abs(x) for x in A}), sorted({abs(x) for x in B} - {abs(x) for x in A})
            gA, gB = Q.PairGraph(), Q.PairGraph()
            gA.add(A)
            gA.update()
            gB.add(B)
            gB.update()
            (d / "vertices.txt").write_text("".join(C.fmt(u) + "\n" for u in ua + ub))
            (d / "edges.jsonl").write_text("".join(json.dumps(list(e)) + "\n" for e in sorted(gA.edges | gB.edges)))
            (d / "state.json").write_text(json.dumps({"tested": len(ub), "vertices": len(ua) + len(ub)}))
            self._check_rebuilt(d)

    def test_inconsistent_caches_are_rebuilt(self):
        def false_edge(d):
            with open(d / "edges.jsonl", "a") as fh:
                u = (d / "vertices.txt").read_text().split()
                fh.write(json.dumps([u[0], u[1], -1, 0]) + "\n")   # checked: not an edge below
        def missing_edge(d):
            lines = (d / "edges.jsonl").read_text().splitlines(True)
            (d / "edges.jsonl").write_text("".join(lines[1:]))
        def reordered(d):
            v = (d / "vertices.txt").read_text().splitlines(True)
            (d / "vertices.txt").write_text("".join([v[1], v[0]] + v[2:]))
        def duplicated(d):
            with open(d / "vertices.txt", "a") as fh:
                fh.write((d / "vertices.txt").read_text().splitlines(True)[0])
        def truncated(d):
            v = (d / "vertices.txt").read_text().splitlines(True)
            (d / "vertices.txt").write_text("".join(v[:-3]))
        for corrupt in (false_edge, missing_edge, reordered, duplicated, truncated):
            with tempfile.TemporaryDirectory() as d:
                d = Path(d)
                Q.search(self.vals[:60], cache_dir=d)
                if corrupt is false_edge:
                    u = (d / "vertices.txt").read_text().split()
                    self.assertFalse(C.pair_ok(C.to_fraction(u[0]), -C.to_fraction(u[1])))
                corrupt(d)
                with self.subTest(corruption=corrupt.__name__):
                    self._check_rebuilt(d)

    def test_rejected_k6_is_not_reported_as_new(self):
        """F4: a K6 of a wrong graph (here injected) that the verifiers reject is reported in
        K6_rejected, not in K6_new or new_sextuples.jsonl, and the exit status is 1."""
        from unittest import mock
        bogus = F(1, 3, 8, 120, 2, 5)
        orig = Q.search

        def bad_search(values, cache_dir=None, log=None):
            rep = orig(values, cache_dir=cache_dir, log=log)
            rep["K6"][C.key_of(bogus)] = list(C.canonical(bogus))
            return rep

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            S = SEED1.elements + (SEED1.extensions[0],)
            f = root / "extra.txt"
            f.write_text(" ".join(C.fmt(x) for x in S) + "\n")
            with mock.patch.object(Q, "search", bad_search):
                rep, rc = Q.run(root, [str(f)], use_corpus=True, log=quiet)
                self.assertEqual(rc, 1)
                self.assertEqual(rep["K6_new"], [C.key_of(S)])
                self.assertEqual(rep["K6_rejected"], [C.key_of(bogus)])
                seeds = [r for _, r in C.read_jsonl(root / "clique" / "new_sextuples.jsonl")]
                self.assertEqual([C.key_of(r["elements"]) for r in seeds], [C.key_of(S)])
                self.assertEqual(len(list(C.read_jsonl(root / "corpus" / "anomalies.jsonl"))), 1)
                rep2, rc2 = Q.run(root, [str(f)], use_corpus=False, store=False, log=quiet)
                self.assertEqual(rc2, 1)
                self.assertEqual(rep2["K6_rejected"], [C.key_of(bogus)])
                self.assertEqual(rep2["K6_new"], [C.key_of(S)])


class TestReviewProvenance(unittest.TestCase):
    """F5: modified code files are listed with their full paths.  F7: unverified records
    never enter the verified stores.  F9: runs.jsonl carries the PARI version and an
    archive of the modified code."""

    def test_porcelain_parsing(self):
        out = " M src/p02/corpus.py\0 M src/p02/clique.py\0?? src/p02/new.py\0R  src/p02/b.py\0src/p02/a.py\0"
        self.assertEqual(C.porcelain_z_paths(out),
                         ["src/p02/b.py", "src/p02/clique.py", "src/p02/corpus.py", "src/p02/new.py"])
        self.assertEqual(C.porcelain_z_paths(""), [])
        mod = C.base_provenance()["code_files_modified_since_commit"]
        self.assertIsNotNone(mod)
        for f in mod:
            self.assertIn(f, C.CODE_FILES)          # e.g. never 'rc/p02/corpus.py'

    def test_code_archive(self):
        with tempfile.TemporaryDirectory() as d:
            arch = C.archive_code(d, ["src/p02/corpus.py"])
            path = Path(d) / arch["src/p02/corpus.py"]
            self.assertEqual(path.read_bytes(), (REPO / "src/p02/corpus.py").read_bytes())
            self.assertEqual(path.parts[-4], C.base_provenance()["code_sha256"]["src/p02/corpus.py"])
            C.Corpus(d, run_info={"tool": "test"})
            run = [r for _, r in C.read_jsonl(Path(d) / "runs.jsonl")][-1]
            self.assertEqual(sorted(run["code_archive"]), sorted(run["code_files_modified_since_commit"]))
            for f, rel in run["code_archive"].items():
                self.assertEqual((Path(d) / rel).read_bytes(), (REPO / f).read_bytes())
                self.assertIn(run["code_sha256"][f], rel)

    def test_unverified_records_stay_out_of_the_verified_stores(self):
        S = list(SEED1.elements) + [SEED1.extensions[0]]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            c1 = C.Corpus(root, verify_c=False, register_run=False)
            c1.add_sextuple(S)
            self.assertEqual(c1.flush()["written"], 1)
            self.assertEqual(store_records(root, "sextuple"), [])                   # not in corpus/
            self.assertEqual(len(list(C.read_jsonl(root / "corpus_unverified" / "sextuples.jsonl"))), 1)
            c2 = C.Corpus(root, register_run=False)                                    # production
            self.assertTrue(c2.add_sextuple(S).new)
            self.assertEqual(c2.flush()["written"], 1)
            rec = store_records(root, "sextuple")
            self.assertEqual(len(rec), 1)
            self.assertTrue(rec[0]["verification"]["ok"])
            self.assertEqual(rec[0]["verification"]["B_summary"]["verdict"], "ACCEPT")
            summ = C.Corpus(root, register_run=False).summary()
            self.assertEqual(summ["sextuple"]["unverified"], 0)
            self.assertEqual(summ["other_stores"]["records"]["sextuple"], 1)

    def test_unverified_line_in_a_verified_store_is_not_taken_as_present(self):
        S = list(SEED1.elements) + [SEED1.extensions[0]]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "corpus").mkdir()
            legacy = {"type": "sextuple", "key": C.key_of(S), "elements": [C.fmt(x) for x in C.canonical(S)],
                      "verification": {"A": {}, "B": "NOT RUN", "ok": False}}
            (root / "corpus" / "sextuples.jsonl").write_text(json.dumps(legacy) + "\n")
            c = C.Corpus(root, register_run=False)
            self.assertTrue(c.add_sextuple(S).new)
            c.flush()
            recs = store_records(root, "sextuple")
            self.assertEqual([r["verification"]["ok"] for r in recs], [False, True])
            self.assertEqual(C.Corpus(root, register_run=False).summary()["sextuple"]["unverified"], 1)
            self.assertEqual(C.audit(root)["records_without_ok_verification"], 1)

    @unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
    def test_runs_line_has_pari_version(self):
        with tempfile.TemporaryDirectory() as d:
            m = new_miner(d)
            m.close()
            run = [r for _, r in C.read_jsonl(Path(d) / "runs.jsonl")][-1]
            self.assertEqual(run["pari"], engine().pari_version)      # PARI's version(), e.g. [2, 15, 4]
            self.assertTrue(run["pari"])


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestReviewEngineRule(unittest.TestCase):
    """F6: triple_rule 'engine' reproduces extend.choose_triple_mw also when the top-ranked
    triple certifies only with the other elements as extra points (review's example, under
    --max-effort 0 --no-isogeny)."""

    def test_engine_rule_with_extra_points(self):
        from src.p02 import extend as X
        from src.p02 import mw as MW
        xs = list(C.parse_key("-89/88,-4840920/5217091,-627/712,840/979"))
        idx, mw, rep = X.choose_triple_mw(xs, max_effort=0, isogeny_search=False)
        self.assertTrue(rep["certified"])
        # the case discriminates: the chosen triple certifies only with the extra points
        bare = MW.TripleMW(*(xs[i] for i in idx), max_effort=0, isogeny_search=False)
        self.assertFalse(bare.rank_certified)
        e = M.Engine(triple_rule="engine", max_effort=0, isogeny_search=False)
        o = e.extensions(xs, 1.0)
        self.assertEqual(tuple(o.info["triple_indices"]), tuple(idx))
        self.assertTrue(o.info["rank_certified"])


@unittest.skipUnless(HAVE_PARI, "cypari2/gmpy2 missing")
class TestReviewSeedPolls(unittest.TestCase):
    """F8: seed files are polled at deterministic, committed points, so a search resumed
    after a crash replays the committed poll exactly and equals the uninterrupted run,
    even though the seed file kept growing (also while the search was down)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        ks = sorted(K.known_sextuples(), key=lambda s: C.key_of(s.elements))
        self.S = [ks[i].elements for i in (0, 5, 10, 15)]
        self.kw = dict(log=quiet, unit_timeout=None)
        self.cfg = {"known_seeds": False, "max_level": 0, "seed_poll_units": 3}

    def tearDown(self):
        self.tmp.cleanup()

    def _start(self, root, eng):
        f = root / "seeds.jsonl"
        root.mkdir()
        f.write_text(_seed_line(self.S[0]))
        return f, M.Miner(root, "g", engine=eng(f), config=self.cfg, seeds=[str(f)], **self.kw)

    def test_crash_and_resume_with_growing_seed_file(self):
        S = self.S
        # reference: S1 at 2 (read by the poll at 3), S2 at 5 and S3 at 6 (read by the poll at 6)
        ref = self.base / "ref"
        _, m = self._start(ref, lambda f: GrowingSeeds(f, {2: _seed_line(S[1]), 5: _seed_line(S[2]),
                                                           6: _seed_line(S[3])}))
        m.run(max_total_units=12, install_signals=False)
        m.close()
        # crash during unit 5 (after the poll at 3 was committed, S2 already in the file);
        # S3 is written while the search is down
        root = self.base / "crash"
        f, m = self._start(root, lambda f: GrowingSeeds(f, {2: _seed_line(S[1]), 5: _seed_line(S[2])},
                                                        crash_at=6))
        with self.assertRaises(_Crash):
            m.run(max_total_units=12, install_signals=False)
        _die(m)
        with open(f, "a") as fh:
            fh.write(_seed_line(S[3]))
        m = M.Miner(root, "g", engine=GrowingSeeds(f), resume=True, seeds=[str(f)], **self.kw)
        m.run(max_total_units=12, install_signals=False)
        m.close()
        a, b = _state_snapshot(ref, "g"), _state_snapshot(root, "g")
        for k in a:
            self.assertEqual(b[k], a[k], k)
        self.assertEqual(a["counters"]["seed_polls"], 4)               # init, 3, 6, 9
        led = [json.loads(x) for x in a["ledger"]]
        self.assertEqual(len(led), 12)
        self.assertEqual([r["seed_polls"] for r in led], [1] * 3 + [2] * 3 + [3] * 3 + [4] * 3)

    def test_stop_and_resume_with_growing_seed_file(self):
        """The review's reproduction: a generator appends while the search runs; a stop after
        5 units and a resume give the same units as an uninterrupted run."""
        S = self.S
        ref = self.base / "ref2"
        _, m = self._start(ref, lambda f: GrowingSeeds(f, {3: _seed_line(S[1])}))
        m.run(max_total_units=12, install_signals=False)
        m.close()
        root = self.base / "stop2"
        f, m = self._start(root, lambda f: GrowingSeeds(f, {3: _seed_line(S[1])}))
        m.run(max_total_units=5, install_signals=False)
        m.close()
        m = M.Miner(root, "g", engine=GrowingSeeds(f), resume=True, seeds=[str(f)], **self.kw)
        m.run(max_total_units=12, install_signals=False)
        m.close()
        a, b = _state_snapshot(ref, "g"), _state_snapshot(root, "g")
        self.assertEqual(b["ledger"], a["ledger"])
        self.assertEqual(b["units"], a["units"])


if __name__ == "__main__":
    unittest.main()
