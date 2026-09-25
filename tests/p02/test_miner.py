#!/usr/bin/env python3
"""Tests for src/p02/corpus.py, src/p02/miner.py and src/p02/clique.py (plain unittest).

    python3 tests/p02/test_miner.py          # full run (~2-3 min on the shared 4-CPU VM)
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
    same graph as a one-shot run; a planted K7 is found.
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


if __name__ == "__main__":
    unittest.main()
