#!/usr/bin/env python3
"""P02 production search: a resumable best-first search over quintuple / quadruple work units.

Documentation: src/p02/MINER_README.md.  Storage layer: src/p02/corpus.py.  Extension
engine: src/p02/extend.py + src/p02/mw.py (PARI via cypari2, gmpy2).

Work units
----------
Q5 (a quintuple Q).  X = the x with Q + {x} a sextuple, from the certified engine on an
    ellipsoid of radius R5 * growth^level (R5 = 150) on the triple chosen by the Engine
    (below), united with the extensions of Q already known to this search (the sixth
    elements of sextuples seen so far that contain Q).  Every x gives the sextuple Q + x.
    Every pair x, y of X: x*y+1 a square -> SEPTUPLE CANDIDATE; otherwise the
    almost-septuple (Q; x, y).  |X| >= 3 -> a "quintuple_multi" record.
Q4 (a quadruple Q4).  X = its quintuple extensions (radius R4 * growth^level, R4 = 120),
    united with the known ones.  The compatibility graph on X (edge {x, y} iff x*y+1 is a
    square): each edge is the sextuple Q4 + {x, y}; each triangle is a SEPTUPLE
    CANDIDATE; each vertex x with two non-adjacent neighbours y, z gives the
    almost-septuple (Q4 + x; y, z).  The graph is stored as a "quadruple_graph" record when
    |X| >= 3.  With expand_q4 (default on) every quintuple Q4 + x becomes a Q5 unit.
Every sextuple not seen before by this search enqueues its 6 quintuples and 15
quadruples (deduplicated by canonical key).
Order: (level, priority, insertion order); priority = max naive height
log max(|num|, den) of the unit's tuple (+ q4_bias for quadruples), so the search stays
near low heights.  Iterative deepening: a unit finished at level L < max_level (default
3) is re-queued at level L + 1 with the radius multiplied by growth (default 2), so all
level-L work precedes level-(L+1) work, and new units always get the cheap level 0 first.

Joins (exact, cheap).  The search keeps, for every quintuple and quadruple it has met,
the set of its known extensions (ext5 / ext4 tables).  When a new sextuple arrives, its
sixth element is added to each of its 6 quintuples: any pair with an earlier extension
is a septuple candidate or an almost-septuple ("miner:join5").  Its two extra elements
are added to each of its 15 quadruples: a new extension compatible with an earlier one
gives the sextuple Q4 + {x, y} ("miner:join4"), which is registered in turn.

Engine and caching.  The triple is chosen from the effort-0 ellrank data (lower, upper
bound R, number of points found) of all triples of the tuple.  triple_rule
"effort0-first" (default) ranks by ("effort 0 found R points" first, R, indices) and
builds TripleMW with extra_x = () first (pass 0), then, only if no triple certifies that
way, with the tuple's other elements as extra coset points (pass 1).  triple_rule
"engine" is exactly extend.choose_triple_mw: ranked by R first, every TripleMW built with
the other elements as extra points.  In both, the first candidate whose TripleMW
certifies the rank is used.  The default avoids the expensive certification attempts
(ellrank up to effort 3 plus the isogeny class, up to ~50 s per curve) on curves where
effort 0 already fails; heights on different curves are not comparable anyway, so the
rule is a work heuristic and every outcome records its triple.  The effort-0 data and
the TripleMW objects are cached per curve: {a,b,c} and {-a,-b,-c} have the same curve, so
the key is the canonical triple (plus the extra points, for TripleMW), and a unit whose
triple is in the other orientation is run on the negated tuple and its extensions negated
back.  The effort-0 data are also kept on disk (results/P02/miner_state/rank0_cache.jsonl,
keyed by curve, rand_seed and PARI version; they are deterministic functions of the
curve).  A cached object depends only on its key, never on the unit that built it, so
the caches are history-free.

Seed files are polled only at deterministic points: at the initialisation, every
seed_poll_units units done (a search parameter, default 200) and when the queue is
empty.  A poll is: checkpoint, COMMIT the byte ranges to be read, read them.  A resumed
search replays the last committed poll exactly, however much the files have grown since.
So a resumed search repeats exactly what the interrupted process did, and no unit index
ever describes two different units.  With static seed files it also repeats an
uninterrupted run exactly; with seed files that other processes are writing, what a poll
reads depends on when it happens (recorded in the state's polls table).

State.  One SQLite database per search, results/P02/miner_state/<search_id>/state.sqlite
(WAL, synchronous=FULL): units (queue, levels, done set), sextuples seen, ext5 / ext4
indexes, almost-septuples seen, flagged 7-sets, counters, seed-file offsets, seed polls,
and an outbox of ledger lines.  A new search commits its parameters (init_complete =
false) before seeding; an interrupted initialisation is redone by the next start.  A
checkpoint (every --checkpoint-seconds, default 60, at every seed poll, on SIGTERM/SIGINT,
and at the end) is: flush the corpus (verifier B on the buffered records), COMMIT, then
move the outbox to results/P02/ledger.jsonl (skipping lines already there, so a crash
between the two steps never duplicates a ledger line).  A crash loses at most the units
since the last commit; --resume redoes them identically.  The unit timeout and the budget
(--budget-seconds) interrupt a running unit, also in the pure-Python part of the engine
(the SIGINT handler of run() passes cysignals' alarm on); a unit stopped by the budget
stays queued.

Usage:
    nice -n 5 python3 -m src.p02.miner --search-id main --budget-seconds 36000
    nice -n 5 python3 -m src.p02.miner --search-id main --resume --budget-seconds 36000
    python3 -m src.p02.miner --search-id main --status
Exit status: 0 normal stop (budget, max units, empty queue, signal); 2 a SEPTUPLE
CANDIDATE accepted by both verifiers was found and saved (the run stops); 3 usage error.
"""
from __future__ import annotations

import argparse
import glob as globmod
import json
import math
import os
import signal
import sqlite3
import sys
import time
from collections import Counter, OrderedDict, deque
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

try:  # package import (python3 -m src.p02.miner, tests)
    from . import corpus as C
    _PKG = True
except ImportError:  # pragma: no cover - direct script execution
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import corpus as C  # type: ignore
    _PKG = False

Q5, Q4 = "Q5", "Q4"
QUEUED, DONE, ERROR, TIMEOUT = 0, 1, 2, 3
STATUS_NAMES = {QUEUED: "queued", DONE: "ok", ERROR: "error", TIMEOUT: "timeout"}

# parameters that determine the search (stored at creation; a resumed search uses these)
SEARCH_DEFAULTS = {
    "r5": 150.0, "r4": 120.0, "q4_bias": 0.0, "do_q5": True, "do_q4": True, "join4": True,
    "saturation_bound": 1000, "rand_seed": 1, "max_effort": 3, "isogeny_search": True,
    "check_triple": "sample", "max_points": 2_000_000, "known_seeds": True,
    "graph_min_x": 3, "triple_rule": "effort0-first", "growth": 2.0, "max_level": 3,
    "expand_q4": True, "seed_poll_units": 200,
}
TRIPLE_RULES = ("effort0-first", "engine")


def _engine_modules():
    """(extend, mw) modules, imported lazily (they need PARI)."""
    if _PKG:
        from . import extend as X
        from . import mw as MW
    else:  # pragma: no cover
        import extend as X  # type: ignore
        import mw as MW  # type: ignore
    return X, MW


def _json_float(v):
    if v is None:
        return None
    if isinstance(v, float) and math.isinf(v):
        return "inf" if v > 0 else "-inf"
    return v


# ----------------------------------------------------------------------------
# the engine with per-curve caches
# ----------------------------------------------------------------------------
class EngineOutcome:
    """Result of one engine call: ``extensions`` maps x (in the orientation of the tuple
    given) to {"height", "zero_square"}; ``info`` is the JSON-safe coverage metadata."""

    __slots__ = ("extensions", "info")

    def __init__(self, extensions: Dict[Fraction, dict], info: dict):
        self.extensions = extensions
        self.info = info

    @property
    def certified(self) -> bool:
        return bool(self.info.get("certified"))


class Engine:
    """extend.extend() with cached effort-0 ellrank data and TripleMW objects per curve.

    The triples of the tuple are ranked from their effort-0 ellrank data (lower bound, upper
    bound R, number of points found):
      * triple_rule "effort0-first" (the default): by ('effort 0 found R points' first, R,
        indices).  Pass 0 builds TripleMW with extra_x = () (cacheable across units); if no
        candidate certifies, pass 1 retries the candidates with the tuple's other elements
        as extra coset points.
      * triple_rule "engine": exactly extend.choose_triple_mw (extend.CHOICE_RULE): by (R,
        'found R points' first, indices), every TripleMW built with the tuple's other
        elements as extra coset points (one pass, recorded as choice_pass 1).
    The first candidate whose TripleMW certifies the rank is used; if none does, the first
    candidate is used and the outcome is uncertified (no coverage claim).  TripleMW objects
    are cached per (canonical triple, extra points), so a cached object depends only on its
    key, never on the unit that built it.
    """

    def __init__(self, saturation_bound: int = 1000, rand_seed: int = 1, max_effort: int = 3,
                 isogeny_search: bool = True, check_triple: str = "sample",
                 max_points: Optional[int] = 2_000_000, mw_cache_size: int = 1500,
                 rank_cache_size: int = 500_000, pari=None, triple_rule: str = "effort0-first"):
        if triple_rule not in TRIPLE_RULES:
            raise ValueError("triple_rule must be one of %s" % (TRIPLE_RULES,))
        self.triple_rule = triple_rule
        X, MW = _engine_modules()
        self.X, self.MW = X, MW
        self.pari = pari if pari is not None else MW.default_pari()
        self.saturation_bound = int(saturation_bound)
        self.rand_seed = int(rand_seed)
        self.max_effort = int(max_effort)
        self.isogeny_search = bool(isogeny_search)
        self.check_triple = check_triple
        self.max_points = max_points
        self.mw_cache_size = int(mw_cache_size)
        self.rank_cache_size = int(rank_cache_size)
        self.rank0_cache: Dict[str, Tuple[int, int, int]] = {}
        self.mw_cache: "OrderedDict[Tuple[str, Tuple[str, ...]], object]" = OrderedDict()
        self.stats: Counter = Counter()
        self.curve_log: List[dict] = []
        self.pari_version = str(self.pari("version()"))
        self.rank0_log: List[bytes] = []
        self.rank0_path: Optional[Path] = None

    def load_rank0(self, path) -> int:
        """Load the persistent effort-0 ellrank cache (lines written by earlier processes with
        the same rand_seed and PARI version; the values are deterministic functions of the
        curve, so reusing them does not change any result).  Later values are appended by
        flush_caches()."""
        self.rank0_path = Path(path)
        n = 0
        for _, rec in C.read_jsonl(self.rank0_path):
            try:
                if rec["seed"] == self.rand_seed and rec["pari"] == self.pari_version:
                    self.rank0_cache[rec["key"]] = tuple(int(v) for v in rec["rank0"])
                    n += 1
            except (KeyError, TypeError, ValueError):
                continue
        self.stats["rank0_loaded"] = len(self.rank0_cache)
        return n

    def flush_caches(self, curves_path=None) -> None:
        if self.rank0_log and self.rank0_path is not None:
            C.append_lines_locked(self.rank0_path, self.rank0_log, fsync=False)
        self.rank0_log = []
        if self.curve_log and curves_path is not None:
            C.append_lines_locked(Path(curves_path), [json.dumps(r, separators=(",", ":"), default=str).encode()
                                                      for r in self.curve_log], fsync=False)
        self.curve_log = []

    def params(self) -> dict:
        return {"saturation_bound": self.saturation_bound, "rand_seed": self.rand_seed,
                "max_effort": self.max_effort, "isogeny_search": self.isogeny_search,
                "check_triple": self.check_triple, "max_points": self.max_points,
                "triple_rule": self.triple_rule}

    # -------------------------------------------------------------- caches
    def rank0(self, ckey: str, T: Sequence[Fraction]) -> Tuple[int, int, int]:
        """(lower, upper, #points) of effort-0 ellrank after setrand(rand_seed), as in
        extend.triple_candidates (cached per canonical triple = per curve)."""
        v = self.rank0_cache.get(ckey)
        if v is not None:
            self.stats["rank0_hit"] += 1
            return v
        self.stats["rank0_miss"] += 1
        t = time.time()
        ainvs, _, _ = self.MW.triple_model(*T)
        self.pari.setrand(self.rand_seed)
        rk = self.pari.ellrank(self.pari.ellinit(ainvs))
        v = (int(rk[0]), int(rk[1]), len(rk[3]))
        self.stats["rank0_seconds_ms"] += int(1000 * (time.time() - t))
        if len(self.rank0_cache) >= self.rank_cache_size:
            self.rank0_cache.clear()
        self.rank0_cache[ckey] = v
        if self.rank0_path is not None:
            self.rank0_log.append(json.dumps({"key": ckey, "rank0": list(v), "seed": self.rand_seed,
                                              "pari": self.pari_version,
                                              "seconds": round(time.time() - t, 3)},
                                             separators=(",", ":")).encode())
        return v

    def mw_for(self, Tc: Tuple[Fraction, ...], extra: Tuple[Fraction, ...] = ()):
        """TripleMW of the canonical triple Tc (cached, LRU)."""
        key = (C.key_str(Tc), tuple(C.fmt(x) for x in extra))
        mw = self.mw_cache.get(key)
        if mw is not None:
            self.mw_cache.move_to_end(key)
            self.stats["mw_hit"] += 1
            return mw
        self.stats["mw_miss"] += 1
        t = time.time()
        mw = self.MW.TripleMW(*Tc, pari=self.pari, saturation_bound=self.saturation_bound,
                              extra_x=list(extra), rand_seed=self.rand_seed,
                              max_effort=self.max_effort, isogeny_search=self.isogeny_search)
        dt = time.time() - t
        self.stats["mw_seconds_ms"] += int(1000 * dt)
        self.mw_cache[key] = mw
        while len(self.mw_cache) > self.mw_cache_size:
            self.mw_cache.popitem(last=False)
        self.curve_log.append({
            "key": key[0], "extra_x": list(key[1]), "ainvs": [str(v) for v in mw.ainvs],
            "rank_bounds": [mw.rank_lower, mw.rank_upper], "r": mw.r,
            "rank_certified": mw.rank_certified, "rank_effort": mw.rank_effort,
            "points_added": mw.points_added, "torsion": mw.torsion_structure,
            "regulator": mw.regulator, "generator_heights": [mw.H[i][i] for i in range(mw.r)],
            "saturation_bound": mw.saturation_bound, "phi_rank": mw.phi_rank,
            "isogeny_status": None if mw.isogeny_info is None else mw.isogeny_info.get("status"),
            "build_seconds": round(dt, 3), "utc": C.utc_now()})
        return mw

    # -------------------------------------------------------------- the call
    def extensions(self, base: Sequence, radius: float) -> EngineOutcome:
        xs = [Fraction(v) for v in base]
        t0 = time.time()
        cands = []
        for idx in combinations(range(len(xs)), 3):
            T = [xs[i] for i in idx]
            lo, R, npts = self.rank0(C.key_of(T), T)
            flag = 0 if npts >= R else 1
            key = (R, flag, idx) if self.triple_rule == "engine" else (flag, R, idx)
            cands.append((key, idx, (lo, R, npts)))
        cands.sort(key=lambda c: c[0])
        tried: List[list] = []
        chosen = first = None
        # "engine" = choose_triple_mw, which always passes the other elements as extra_x
        passes = (1,) if self.triple_rule == "engine" else (0, 1)
        for pass_ in passes:
            for _, idx, rk0 in cands:
                T = [xs[i] for i in idx]
                s = C.canonical_sign(T)
                Tc = tuple(sorted(s * v for v in T))
                extra = () if pass_ == 0 else \
                    tuple(sorted(s * xs[i] for i in range(len(xs)) if i not in idx))
                try:
                    mw = self.mw_for(Tc, extra)
                except Exception as ex:  # an assertion of TripleMW: try the next triple
                    self.stats["mw_errors"] += 1
                    tried.append([list(idx), pass_, None, repr(ex)[:160]])
                    continue
                tried.append([list(idx), pass_, bool(mw.rank_certified), [mw.rank_lower, mw.rank_upper, mw.r]])
                if first is None:
                    first = (idx, s, mw, pass_)
                if mw.rank_certified:
                    chosen = (idx, s, mw, pass_)
                    break
            if chosen is not None:
                break
        if chosen is None:
            if first is None:
                raise RuntimeError("no TripleMW could be built for any triple of %s" % C.key_str(xs))
            chosen = first
        idx, s, mw, pass_ = chosen
        mw_seconds = time.time() - t0
        S2 = [s * v for v in xs]
        res = self.X.extend(S2, mw=mw, height=radius, pari=self.pari,
                            check_triple=self.check_triple, max_points=self.max_points)
        exts = {s * x: {"height": e.height, "zero_square": bool(e.zero_square)}
                for x, e in res.extensions.items()}
        self.stats["points"] += res.points
        info = {
            "triple": [C.fmt(xs[i]) for i in idx], "triple_indices": list(idx),
            "curve": C.key_of([xs[i] for i in idx]), "orientation": s, "choice_pass": pass_,
            "triple_rule": self.triple_rule,
            "candidates_tried": tried,
            "rank": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper],
            "rank_certified": bool(mw.rank_certified), "points_added": list(mw.points_added),
            "torsion": list(mw.torsion_structure), "regulator": mw.regulator,
            "saturation_bound": mw.saturation_bound,
            "radius": float(radius), "region_radius": _json_float(res.region_radius),
            "complete": bool(res.complete), "certified": bool(res.certified),
            "radius_certified": _json_float(res.radius),
            "points": res.points, "enum_seconds": round(res.seconds, 4),
            "mw_seconds": round(mw_seconds, 4),
        }
        return EngineOutcome(exts, info)


def engine_from_config(config: dict, mw_cache_size: int = 1500) -> "Engine":
    c = dict(SEARCH_DEFAULTS)
    c.update(config)
    return Engine(saturation_bound=c["saturation_bound"], rand_seed=c["rand_seed"],
                  max_effort=c["max_effort"], isogeny_search=c["isogeny_search"],
                  check_triple=c["check_triple"], max_points=c["max_points"],
                  mw_cache_size=mw_cache_size, triple_rule=c["triple_rule"])


class MockEngine:
    """Test double: extension sets given per canonical base key (in the canonical
    orientation of the base).  Unknown bases get an empty set.  Never certified."""

    def __init__(self, table: Dict[str, Sequence], certified: bool = False):
        self.table = {k: [C.to_fraction(v) for v in X] for k, X in table.items()}
        self.certified = certified
        self.stats: Counter = Counter()
        self.curve_log: List[dict] = []

    def params(self) -> dict:
        return {"mock": True}

    def load_rank0(self, path) -> int:
        return 0

    def flush_caches(self, curves_path=None) -> None:
        pass

    def extensions(self, base: Sequence, radius: float) -> EngineOutcome:
        xs = [Fraction(v) for v in base]
        s = C.canonical_sign(xs)
        X = self.table.get(C.key_of(xs), [])
        exts = {s * x: {"height": None, "zero_square": False} for x in X}
        return EngineOutcome(exts, {"mock": True, "radius": float(radius), "certified": self.certified,
                                    "rank_certified": self.certified, "complete": True,
                                    "radius_certified": float(radius) if self.certified else None,
                                    "points": 0, "triple": None, "rank": None, "rank_bounds": None})


# ----------------------------------------------------------------------------
# persistent state (SQLite)
# ----------------------------------------------------------------------------
_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS units(key TEXT PRIMARY KEY, type TEXT NOT NULL, priority REAL NOT NULL,
    seq INTEGER NOT NULL, status INTEGER NOT NULL, level INTEGER NOT NULL DEFAULT 0,
    done_level INTEGER NOT NULL DEFAULT -1, depth INTEGER NOT NULL, parent TEXT, unit_index INTEGER);
CREATE INDEX IF NOT EXISTS units_queue ON units(level, priority, seq) WHERE status = 0;
CREATE TABLE IF NOT EXISTS sextuples(key TEXT PRIMARY KEY, seq INTEGER NOT NULL, source TEXT NOT NULL,
    depth INTEGER NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS ext5(qkey TEXT NOT NULL, x TEXT NOT NULL, PRIMARY KEY(qkey, x)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS ext4(qkey TEXT NOT NULL, x TEXT NOT NULL, PRIMARY KEY(qkey, x)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS almost(key TEXT PRIMARY KEY, source TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS flagged(key TEXT PRIMARY KEY, accepted INTEGER NOT NULL, file TEXT);
CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY, uid TEXT UNIQUE NOT NULL, line TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS polls(id INTEGER PRIMARY KEY, units_done INTEGER NOT NULL, why TEXT NOT NULL,
    ranges TEXT NOT NULL, utc TEXT NOT NULL);
"""
_TABLES = ("meta", "units", "sextuples", "ext5", "ext4", "almost", "flagged", "outbox", "polls")


def read_meta(db_path: Path, key: str):
    """One meta value of a search database, read-only (no schema change, no write lock);
    None if the database, the table or the key is missing."""
    try:
        db = sqlite3.connect("file:%s?mode=ro" % Path(db_path), uri=True)
    except sqlite3.Error:
        return None
    try:
        row = db.execute("SELECT v FROM meta WHERE k=?", (key,)).fetchone()
        return None if row is None else json.loads(row[0])
    except sqlite3.Error:
        return None
    finally:
        db.close()


class State:
    """The search state in one SQLite file; every change is inside one open transaction,
    made durable by commit() (the checkpoint)."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path), isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(_SCHEMA)
        self.db.execute("BEGIN")

    def commit(self) -> None:
        self.db.execute("COMMIT")
        self.db.execute("BEGIN")

    def rollback(self) -> None:
        try:
            self.db.execute("ROLLBACK")
        except sqlite3.OperationalError:
            pass

    def close(self) -> None:
        self.rollback()
        self.db.close()

    def reset(self) -> None:
        """Delete every row (in the open transaction): used to redo an initialisation that
        an earlier process did not finish."""
        for t in _TABLES:
            self.db.execute("DELETE FROM %s" % t)

    # meta
    def get(self, k: str, default=None):
        row = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return default if row is None else json.loads(row[0])

    def put(self, k: str, v) -> None:
        self.db.execute("INSERT OR REPLACE INTO meta(k, v) VALUES(?, ?)", (k, json.dumps(v, sort_keys=True)))

    # units
    def enqueue(self, key: str, type_: str, priority: float, seq: int, depth: int, parent: Optional[str]) -> bool:
        cur = self.db.execute("INSERT OR IGNORE INTO units(key, type, priority, seq, status, depth, parent) "
                              "VALUES(?, ?, ?, ?, 0, ?, ?)", (key, type_, priority, seq, depth, parent))
        return cur.rowcount == 1

    def next_unit(self):
        return self.db.execute("SELECT key, type, priority, seq, depth, parent, level FROM units "
                               "WHERE status=0 ORDER BY level, priority, seq LIMIT 1").fetchone()

    def finish_unit(self, key: str, status: int, unit_index: int, level: int, requeue: bool) -> None:
        """Record a processed unit; ``requeue`` puts it back at level + 1 (iterative deepening)."""
        if requeue:
            self.db.execute("UPDATE units SET status=0, level=?, done_level=?, unit_index=? WHERE key=?",
                            (level + 1, level, unit_index, key))
        else:
            self.db.execute("UPDATE units SET status=?, done_level=?, unit_index=? WHERE key=?",
                            (status, level if status == DONE else level - 1, unit_index, key))

    def unit_row(self, key: str):
        """The row of one unit, in next_unit()'s format (or None)."""
        return self.db.execute("SELECT key, type, priority, seq, depth, parent, level FROM units "
                               "WHERE key=?", (key,)).fetchone()

    def unit_status(self, key: str) -> Optional[int]:
        row = self.db.execute("SELECT status FROM units WHERE key=?", (key,)).fetchone()
        return None if row is None else row[0]

    # sextuples / almost / flagged
    def has_sextuple(self, key: str) -> bool:
        return self.db.execute("SELECT 1 FROM sextuples WHERE key=?", (key,)).fetchone() is not None

    def add_sextuple(self, key: str, seq: int, source: str, depth: int) -> None:
        self.db.execute("INSERT INTO sextuples(key, seq, source, depth) VALUES(?, ?, ?, ?)", (key, seq, source, depth))

    def has_almost(self, key: str) -> bool:
        return self.db.execute("SELECT 1 FROM almost WHERE key=?", (key,)).fetchone() is not None

    def add_almost(self, key: str, source: str) -> None:
        self.db.execute("INSERT INTO almost(key, source) VALUES(?, ?)", (key, source))

    def has_flagged(self, key: str) -> bool:
        return self.db.execute("SELECT 1 FROM flagged WHERE key=?", (key,)).fetchone() is not None

    def add_flagged(self, key: str, accepted: bool, file: Optional[str]) -> None:
        self.db.execute("INSERT INTO flagged(key, accepted, file) VALUES(?, ?, ?)", (key, int(accepted), file))

    # extension indexes
    def ext_of(self, table: str, qkey: str) -> List[Fraction]:
        return [C.to_fraction(r[0]) for r in
                self.db.execute("SELECT x FROM %s WHERE qkey=? ORDER BY x" % table, (qkey,))]

    def ext_add(self, table: str, qkey: str, x: Fraction) -> bool:
        cur = self.db.execute("INSERT OR IGNORE INTO %s(qkey, x) VALUES(?, ?)" % table, (qkey, C.fmt(x)))
        return cur.rowcount == 1

    # outbox
    def outbox_add(self, uid: str, line: str) -> None:
        self.db.execute("INSERT OR REPLACE INTO outbox(uid, line) VALUES(?, ?)", (uid, line))

    def outbox_rows(self) -> List[Tuple[str, str]]:
        return list(self.db.execute("SELECT uid, line FROM outbox ORDER BY id"))

    def outbox_clear(self) -> None:
        self.db.execute("DELETE FROM outbox")

    # seed polls
    def add_poll(self, units_done: int, why: str, ranges: List[list]) -> int:
        cur = self.db.execute("INSERT INTO polls(units_done, why, ranges, utc) VALUES(?, ?, ?, ?)",
                              (units_done, why, json.dumps(ranges), C.utc_now()))
        return int(cur.lastrowid)

    # reporting
    def count(self, sql: str, args=()) -> int:
        return int(self.db.execute(sql, args).fetchone()[0])


# ----------------------------------------------------------------------------
# the miner
# ----------------------------------------------------------------------------
class StopSearch(Exception):
    pass


class SearchBusy(RuntimeError):
    """The search's lock file is held by another process."""


def _unit_prov_parent(type_: str) -> str:
    return "quintuple" if type_ == Q5 else "quadruple"


class Miner:
    """The resumable best-first search (module docstring).

    ``engine`` needs a method extensions(base, radius) -> EngineOutcome (Engine, or
    MockEngine in tests).  All decisions depend only on the state, the engine's outcomes
    and the seed-file bytes read at the (deterministic, committed) seed polls, never on
    timing (except the unit timeout), so a resumed search repeats exactly what the
    interrupted one did (tests/p02/test_miner.py).

    A new search commits its parameters with init_complete = false before it reads any
    seed, and sets init_complete = true in the "init" checkpoint.  A search whose
    initialisation did not finish (the process was killed, or seeding raised) is
    initialised again by the next start, with or without --resume.
    """

    def __init__(self, root=C.DEFAULT_ROOT, search_id: str = "main", engine=None, resume: bool = False,
                 config: Optional[dict] = None, seeds: Sequence[str] = (), log: Callable = print,
                 checkpoint_seconds: float = 60.0, checkpoint_units: int = 0, stats_seconds: float = 60.0,
                 unit_timeout: Optional[float] = 900.0,
                 verify_c: bool = True, ledger_path=None, corpus: Optional[C.Corpus] = None):
        self.root = Path(root)
        self.search_id = search_id
        self.dir = self.root / "miner_state" / search_id
        self.db_path = self.dir / "state.sqlite"
        self.log = log
        self.ledger_path = Path(ledger_path) if ledger_path else self.root / "ledger.jsonl"
        self.curves_path = self.root / "miner_state" / "curves.jsonl"
        exists = self.db_path.exists()
        if resume and not exists:
            raise FileNotFoundError("no search %r to resume at %s" % (search_id, self.db_path))
        # one process per search: an exclusive lock, released when the process dies
        import fcntl
        self.dir.mkdir(parents=True, exist_ok=True)
        self._lock_fh = open(self.dir / "lock", "a")
        try:
            fcntl.flock(self._lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self._lock_fh.close()
            raise SearchBusy("search %r is being run by another process (lock %s)"
                             % (search_id, self.dir / "lock")) from None
        self.checkpoint_seconds = checkpoint_seconds
        self.checkpoint_units = checkpoint_units
        self.stats_seconds = stats_seconds
        self.unit_timeout = unit_timeout
        self.state: Optional[State] = None
        try:
            self._open(exists, resume, config, engine, seeds, verify_c, corpus)
        except BaseException:
            # nothing half-done stays open: the next start sees the committed state only
            if self.state is not None:
                self.state.close()
            self._lock_fh.close()
            raise

    def _open(self, exists: bool, resume: bool, config: Optional[dict], engine, seeds, verify_c: bool,
              corpus) -> None:
        search_id = self.search_id
        self.state = State(self.db_path)
        stored = self.state.get("config") if exists else None
        unfinished = exists and (stored is None or self.state.get("init_complete", True) is False)
        if exists and not unfinished and not resume:
            raise FileExistsError("search %r already exists at %s: use --resume (or another --search-id)"
                                  % (search_id, self.db_path))
        if unfinished:
            # an earlier process died (or failed) before its "init" checkpoint: nothing but
            # the parameters was committed, so the initialisation is simply done again
            use_stored = resume and stored is not None
            stored_seeds = self.state.get("seeds") if use_stored else None
            self.log("[miner] search %r: the initialisation of an earlier process did not finish; "
                     "initialising again with the %s parameters%s"
                     % (search_id, "stored" if use_stored else "given",
                        " and the stored seed files" if stored_seeds and not seeds else ""))
            self.state.reset()
            if use_stored:
                config = stored
                if not seeds and stored_seeds:
                    seeds = stored_seeds
            resume = False
        added: List[str] = []
        if resume:
            self.config = dict(SEARCH_DEFAULTS)
            self.config.update(stored)
            added = sorted(k for k in SEARCH_DEFAULTS if k not in stored)
            if added:
                self.log("[miner] resume: parameters introduced after this search was created get their "
                         "defaults: %s" % {k: self.config[k] for k in added})
            if config:
                diff = {k: (stored.get(k), v) for k, v in config.items() if k in stored and stored.get(k) != v}
                if diff:
                    self.log("[miner] resume: stored search parameters are used; ignoring %s" % diff)
            self.counters = Counter(self.state.get("counters", {}))
            self.hist = {t: Counter({int(k): v for k, v in self.state.get("hist_" + t, {}).items()})
                         for t in (Q5, Q4)}
            self.seed_offsets = dict(self.state.get("seed_offsets", {}))
            self.seq = int(self.state.get("seq", 0))
            self._last_poll_units = int(self.state.get("last_poll_units", 0))
        else:
            self.config = dict(SEARCH_DEFAULTS)
            if config:
                self.config.update({k: v for k, v in config.items() if v is not None})
            self.counters = Counter()
            self.hist = {Q5: Counter(), Q4: Counter()}
            self.seed_offsets = {}
            self.seq = 0
            self._last_poll_units = 0
        self.engine = engine if engine is not None else engine_from_config(self.config)
        self.engine.load_rank0(self.root / "miner_state" / "rank0_cache.jsonl")
        self.run_id = C.new_run_id("miner")
        self.corpus = corpus if corpus is not None else C.Corpus(
            self.root, run_id=self.run_id, verify_c=verify_c,
            run_info={"tool": "miner", "search_id": search_id, "config": self.config,
                      "engine": self.engine.params(), "pari": getattr(self.engine, "pari_version", None),
                      "resume": resume})
        self.seeds = list(seeds)
        self.stop_reason: Optional[str] = None
        self.accepted_candidates: List[dict] = []
        self._signal: Optional[int] = None
        self._chained_sigint = None
        self._alarm_armed = False
        self._work: deque = deque()
        self._ctx: dict = {}
        self._t_start = time.time()
        self._interval = {"t": time.time(), "units": Counter(), "sext": 0, "almost": 0}
        self.timing: Counter = Counter()
        if resume:
            if added:
                self.state.put("config", self.config)    # committed at the next checkpoint
            if self.state.outbox_rows():
                self._flush_outbox()
            n = self._replay_poll()
            self.log("[miner] resumed search %r: %d units done, %d queued, %d sextuples%s"
                     % (search_id, self.counters["units_done"], self.counters["queued"],
                        self.counters["sextuples_new"],
                        "; replayed the committed seed poll (%d seed lines)" % n if n else ""))
        else:
            self.state.put("config", self.config)
            self.state.put("created_utc", C.utc_now())
            self.state.put("search_id", search_id)
            self.state.put("seeds", [os.path.abspath(x) for x in self.seeds])   # for redoing the init
            self.state.put("init_complete", False)
            self.state.commit()                  # the search exists from here on (F1 of the review)
            self._init_seeds()
            if os.environ.get("P02_MINER_CRASH_IN_INIT"):
                os._exit(97)  # test hook: die after seeding, before the init checkpoint
            self.state.put("init_complete", True)
            self.checkpoint("init")

    # ------------------------------------------------------------------ seeds
    def _init_seeds(self) -> None:
        prov = {"source": "known.py", "search_id": self.search_id}
        if self.config.get("known_seeds", True):
            try:
                from . import known as K
            except ImportError:  # pragma: no cover
                import known as K  # type: ignore
            self._ctx = {"depth": 0, "unit_index": None}
            for s in sorted(K.known_sextuples(), key=lambda s: C.key_of(s.elements)):
                p = dict(prov)
                p["known_as"] = s.source
                self._push_sextuple(s.elements, "known.py", p)
            for o in K.CLASSICAL:
                if len(o.elements) == 5:
                    self._enqueue(Q5, o.elements, None, 0)
                elif len(o.elements) == 4:
                    self._enqueue(Q4, o.elements, None, 0)
            self._drain()
        # the first seed poll; the "init" checkpoint commits it with everything else
        ranges = self._seed_ranges()
        self._record_poll("init", ranges)
        self._ingest_ranges(ranges)

    def _seed_files(self) -> List[str]:
        out = []
        for spec in self.seeds:
            if os.path.isdir(spec):   # generator logs (*.units.jsonl) are not seed files
                out += sorted(f for f in globmod.glob(os.path.join(spec, "*.jsonl"))
                              if not f.endswith(".units.jsonl"))
            elif any(ch in spec for ch in "*?["):
                out += sorted(globmod.glob(spec))
            else:
                out.append(spec)
        return list(dict.fromkeys(out))

    @staticmethod
    def _seed_rel(path: str) -> str:
        return os.path.relpath(os.path.abspath(path), str(C.REPO))

    def _seed_ranges(self) -> List[list]:
        """[[file (relative to the repository), end], ...]: for every seed file, the end offset
        of its complete lines now (in the order of --seeds)."""
        out = []
        for path in self._seed_files():
            if not os.path.isfile(path):
                continue
            rel = self._seed_rel(path)
            off = int(self.seed_offsets.get(rel, 0))
            size = os.path.getsize(path)
            if size < off:
                self.log("[miner] seed file %s shrank (%d < %d): not re-read" % (rel, size, off))
                continue
            with open(path, "rb") as fh:
                fh.seek(off)
                data = fh.read(size - off)
            out.append([rel, off + data.rfind(b"\n") + 1])
        return out

    def _ingest_ranges(self, ranges: Sequence[Sequence]) -> int:
        """Read each seed file from its stored offset up to the given end (complete lines)."""
        n = 0
        for rel, end in ranges:
            off = int(self.seed_offsets.get(rel, 0))
            end = int(end)
            if end <= off:
                continue
            path = os.path.join(str(C.REPO), rel)
            try:
                with open(path, "rb") as fh:
                    fh.seek(off)
                    data = fh.read(end - off)
            except OSError as ex:
                self.log("[miner] seed file %s cannot be read (%s): skipped" % (rel, ex))
                continue
            cut = data.rfind(b"\n") + 1
            if off + cut != end:
                self.log("[miner] seed file %s changed below the recorded end %d: read up to %d"
                         % (rel, end, off + cut))
            pos = off
            for line in data[:cut].split(b"\n")[:-1]:
                here = pos
                pos += len(line) + 1
                if not line.strip():
                    continue
                n += self._ingest_seed_line(line, rel, here)
            self.seed_offsets[rel] = off + cut
        if n:
            self._drain()
        return n

    def poll_seeds(self) -> int:
        """Read the complete lines appended to the seed files since the last poll (no
        checkpoint; the search itself polls through _seed_poll_point)."""
        return self._ingest_ranges(self._seed_ranges())

    def _record_poll(self, why: str, ranges: List[list]) -> None:
        self._last_poll_units = self.counters["units_done"]
        self.counters["seed_polls"] += 1
        self.state.put("poll_ranges", ranges)
        self.state.put("last_poll_units", self._last_poll_units)
        self.state.add_poll(self._last_poll_units, why, ranges)

    def _seed_poll_point(self, why: str) -> int:
        """A seed poll at a deterministic point of the search (every seed_poll_units units,
        and when the queue is empty).  Checkpoint (all work so far is durable), then COMMIT
        the byte ranges to be read, then read them.  After a crash, _replay_poll reads
        exactly the committed ranges again, however much the files have grown since, so no
        unit index ever describes two different units."""
        self.checkpoint("seed poll (%s)" % why)
        ranges = self._seed_ranges()
        self._record_poll(why, ranges)
        self._save_meta()
        self.state.commit()
        return self._ingest_ranges(ranges)

    def _replay_poll(self) -> int:
        """On resume: read the ranges of the last committed poll that were not read yet."""
        ranges = self.state.get("poll_ranges") or []
        if any(int(end) > int(self.seed_offsets.get(rel, 0)) for rel, end in ranges):
            return self._ingest_ranges(ranges)
        return 0

    def _ingest_seed_line(self, line: bytes, rel: str, offset: int) -> int:
        try:
            obj = json.loads(line)
            if not isinstance(obj, dict) or "type" not in obj:
                self.counters["seeds_ignored"] += 1     # not a seed record (e.g. a log line)
                return 0
            typ = obj["type"]
            prov = {"source": "seedfile", "search_id": self.search_id, "seed_file": rel,
                    "seed_offset": offset, "seed_provenance": obj.get("provenance")}
            self._ctx = {"depth": 0, "unit_index": None}
            if typ == "sextuple":
                xs = C.fracs(obj["elements"])
                if len(xs) != 6 or not C.is_diophantine(xs):
                    raise ValueError("not a Diophantine sextuple")
                self._push_sextuple(xs, "seedfile", prov)
            elif typ == "almost_septuple":
                q = C.fracs(obj["quintuple"])
                x, y = C.to_fraction(obj["x"]), C.to_fraction(obj["y"])
                if len(q) != 5 or not (C.is_diophantine(q + [x]) and C.is_diophantine(q + [y])):
                    raise ValueError("not an almost-septuple")
                self._push_sextuple(q + [x], "seedfile", prov)
                self._push_sextuple(q + [y], "seedfile", prov)
            elif typ in ("quintuple", "quadruple"):
                xs = C.fracs(obj["elements"])
                want = 5 if typ == "quintuple" else 4
                if len(xs) != want or not C.is_diophantine(xs):
                    raise ValueError("not a Diophantine %s" % typ)
                self._enqueue(Q5 if want == 5 else Q4, xs, None, 0)
            else:
                raise ValueError("unknown seed type %r" % (typ,))
            self.counters["seeds_read"] += 1
            return 1
        except (ValueError, KeyError, TypeError, AttributeError) as ex:
            self.counters["seeds_rejected"] += 1
            C.append_lines_locked(self.dir / "seed_rejects.jsonl", [json.dumps(
                {"file": rel, "offset": offset, "error": str(ex)[:300],
                 "line": line[:2000].decode("utf-8", "replace"), "utc": C.utc_now()}).encode()])
            return 0

    # ------------------------------------------------------------------ queue
    def _enqueue(self, type_: str, elements: Sequence, parent: Optional[str], depth: int) -> bool:
        if (type_ == Q5 and not self.config["do_q5"]) or (type_ == Q4 and not self.config["do_q4"]):
            return False
        xs = C.canonical(elements)
        key = C.key_str(xs)
        prio = round(C.max_naive_height(xs), 9) + (self.config["q4_bias"] if type_ == Q4 else 0.0)
        if self.state.enqueue(key, type_, prio, self.seq, depth, parent):
            self.seq += 1
            self.counters["queued"] += 1
            self.counters["enqueued_" + type_] += 1
            return True
        return False

    # ------------------------------------------------------------------ objects
    def _push_sextuple(self, elements: Sequence, source: str, prov: dict) -> None:
        self._work.append((list(elements), source, prov, self._ctx.get("depth", 0)))

    def _drain(self) -> None:
        """Register the queued sextuples (joins may add more)."""
        while self._work:
            elements, source, prov, depth = self._work.popleft()
            self._register_sextuple(elements, source, prov, depth)

    def _register_sextuple(self, elements, source: str, prov: dict, depth: int) -> bool:
        xs = list(C.canonical(elements))
        if len(xs) != 6 or len(set(xs)) != 6:
            raise ValueError("not six distinct elements: %s" % C.key_str(xs))
        key = C.key_str(xs)
        if self.state.has_sextuple(key):
            return False
        self.state.add_sextuple(key, self.counters["sextuples_new"], source, depth)
        self.counters["sextuples_new"] += 1
        self.counters["sextuples_from_" + source] += 1
        if key not in self.corpus.known.sextuples:
            self.counters["sextuples_novel"] += 1
        self._interval["sext"] += 1
        self.corpus.add_sextuple(xs, provenance=prov)
        uidx = self._ctx.get("unit_index")
        for sub in combinations(xs, 5):
            self._enqueue(Q5, sub, key, depth + (0 if source in ("known.py", "seedfile") else 1))
        for sub in combinations(xs, 4):
            self._enqueue(Q4, sub, key, depth + (0 if source in ("known.py", "seedfile") else 1))
        # ext5 join: the sixth element over each quintuple
        for i in range(6):
            q = xs[:i] + xs[i + 1:]
            s = C.canonical_sign(q)
            qc = sorted(s * v for v in q)
            qk = C.key_str(qc)
            x = s * xs[i]
            others = self.state.ext_of("ext5", qk)
            if x in others:
                continue
            self.state.ext_add("ext5", qk, x)
            for y in others:
                jp = {"source": "miner:join5", "search_id": self.search_id, "unit_index": uidx,
                      "parent": {"type": "quintuple", "key": qk}, "via_sextuple": key}
                if C.pair_ok(x, y):
                    self._flag(qc + [x, y], "join5: two sextuples over one quintuple with x*y+1 square", jp)
                else:
                    self._almost(qc, x, y, "miner:join5", jp)
        # ext4 join: the two extra elements over each quadruple
        for i, j in combinations(range(6), 2):
            q = [xs[k] for k in range(6) if k not in (i, j)]
            s = C.canonical_sign(q)
            qc = sorted(s * v for v in q)
            qk = C.key_str(qc)
            new = [s * xs[i], s * xs[j]]
            if C.is_sign_symmetric(qc):
                new += [-v for v in new]
            for x in new:
                others = self.state.ext_of("ext4", qk)
                if x in others:
                    continue
                self.state.ext_add("ext4", qk, x)
                if not self.config["join4"]:
                    continue
                for y in others:
                    if y != x and C.pair_ok(x, y) and not self._same_set(qc + [x, y], xs):
                        jp = {"source": "miner:join4", "search_id": self.search_id, "unit_index": uidx,
                              "parent": {"type": "quadruple", "key": qk}, "via_sextuple": key}
                        self._work.append((qc + [x, y], "miner:join4", jp, depth + 1))
        return True

    @staticmethod
    def _same_set(a: Sequence, b: Sequence) -> bool:
        return C.key_of(a) == C.key_of(b)

    def _almost(self, quintuple: Sequence, x, y, source: str, prov: dict) -> bool:
        Q, xc, yc, key = C.canonical_almost(quintuple, x, y)
        if self.state.has_almost(key):
            return False
        self.state.add_almost(key, source)
        self.counters["almost_new"] += 1
        if key not in self.corpus.known.almost:
            self.counters["almost_novel"] += 1
        self._interval["almost"] += 1
        self.corpus.add_almost_septuple(Q, xc, yc, provenance=prov)
        return True

    def _flag(self, seven: Sequence, how: str, prov: dict) -> Optional[dict]:
        key = C.key_of(seven)
        if self.state.has_flagged(key):
            return None
        rec = self.corpus.save_septuple_candidate(seven, provenance=prov, how=how)
        self.state.add_flagged(key, bool(rec.get("accepted_by_both")), rec.get("file"))
        self.counters["flagged"] += 1
        if rec.get("accepted_by_both"):
            self.counters["septuple_candidates"] += 1
            self.accepted_candidates.append(rec)
            self.log("SEPTUPLE CANDIDATE %s (%s) accepted by both verifiers; saved to %s"
                     % (key, how, rec.get("file")))
            self.stop_reason = "SEPTUPLE_CANDIDATE"
        else:
            self.counters["flagged_rejected"] += 1
            self.log("[miner] FLAGGED 7-set %s (%s) REJECTED by the verifiers (a bug or a mock "
                     "oracle); saved to %s" % (key, how, rec.get("file")))
        return rec

    # ------------------------------------------------------------------ units
    def radius_of(self, type_: str, level: int) -> float:
        """Radius of a unit at a deepening level: base radius * growth^level."""
        base = self.config["r5"] if type_ == Q5 else self.config["r4"]
        return float(base) * float(self.config["growth"]) ** int(level)

    def _run_engine(self, base: Sequence[Fraction], radius: float, deadline: Optional[float]) -> EngineOutcome:
        """The engine call, bounded by the unit timeout (-> TIMEOUT, recorded) and by the run
        deadline (-> StopSearch: the unit is left queued, nothing is recorded)."""
        if isinstance(self.engine, MockEngine) or (not self.unit_timeout and deadline is None):
            return self.engine.extensions(base, radius)
        from cysignals.alarm import alarm, cancel_alarm
        limit, by_deadline = self.unit_timeout, False
        if deadline is not None:
            left = deadline - time.time()
            if left <= 0:
                raise StopSearch("budget reached before the unit started (unit left queued)")
            if limit is None or left < limit:
                limit, by_deadline = max(left, 1e-3), True
        try:
            self._alarm_armed = True
            alarm(float(limit))
            return self.engine.extensions(base, radius)
        except KeyboardInterrupt as ex:  # cysignals.AlarmInterrupt derives from KeyboardInterrupt
            if type(ex).__name__ == "AlarmInterrupt" and by_deadline:
                raise StopSearch("budget reached during a unit (unit left queued)") from None
            raise
        finally:
            cancel_alarm()
            self._alarm_armed = False

    def process_unit(self, row, deadline: Optional[float] = None) -> dict:
        key, type_, prio, seq, depth, parent, level = row
        base = list(C.parse_key(key))
        radius = self.radius_of(type_, level)
        uidx = self.counters["units_done"]
        t0 = time.time()
        self._ctx = {"depth": depth, "unit_index": uidx, "level": level}
        status, err, outcome = DONE, None, None
        try:
            outcome = self._run_engine(base, radius, deadline)
        except StopSearch:
            raise
        except Exception as ex:  # engine failure: the unit is recorded as an error
            status, err = ERROR, repr(ex)[:500]
        except KeyboardInterrupt as ex:
            if type(ex).__name__ != "AlarmInterrupt":
                raise
            status, err = TIMEOUT, "timeout after %ss" % self.unit_timeout
        summary: dict = {}
        if outcome is not None:
            if type_ == Q5:
                summary = self._analyse_q5(key, base, outcome, parent)
            else:
                summary = self._analyse_q4(key, base, outcome, parent)
            self._drain()
        requeue = status == DONE and level < int(self.config["max_level"])
        self.state.finish_unit(key, status, uidx, level, requeue)
        self.counters["units_done"] += 1
        if not requeue:
            self.counters["queued"] -= 1
        self.counters["units_" + type_] += 1
        self.counters["units_%s_L%d" % (type_, level)] += 1
        self.counters["outcome_" + STATUS_NAMES[status]] += 1
        if outcome is not None:
            self.counters["certified_" + type_] += int(outcome.certified)
            self.counters["points"] += int(outcome.info.get("points") or 0)
            self.hist[type_][summary.get("n_ext", 0)] += 1
        self._interval["units"][type_] += 1
        secs = time.time() - t0
        self.timing["unit_seconds_" + type_] += secs
        line = {"uid": "%s:%d" % (self.search_id, uidx), "search_id": self.search_id,
                "run_id": self.run_id, "unit_index": uidx, "type": type_, "key": key, "level": level,
                "priority": prio, "seq": seq, "depth": depth, "parent": parent,
                "outcome": STATUS_NAMES[status] if err is None else "%s: %s" % (STATUS_NAMES[status], err),
                "seed_polls": self.counters["seed_polls"],
                "requeued_at_level": level + 1 if requeue else None,
                "seconds": round(secs, 4), "utc": C.utc_now()}
        if outcome is not None:
            inf = outcome.info
            line.update({k: inf.get(k) for k in ("triple", "triple_indices", "curve", "rank", "rank_bounds",
                                                 "rank_certified", "complete", "certified", "radius",
                                                 "radius_certified", "points", "mw_seconds",
                                                 "enum_seconds", "torsion", "choice_pass", "triple_rule")})
            line["candidates_tried"] = inf.get("candidates_tried")
            line.update(summary)
        else:
            line["radius"] = radius
        self.state.outbox_add(line["uid"], json.dumps(line, separators=(",", ":")))
        return line

    def _unit_prov(self, key: str, type_: str, source: str, outcome: EngineOutcome) -> dict:
        inf = outcome.info
        return {"source": source, "search_id": self.search_id, "unit_index": self._ctx.get("unit_index"),
                "level": self._ctx.get("level"), "parent": {"type": _unit_prov_parent(type_), "key": key},
                "engine": {k: inf.get(k) for k in ("triple", "rank", "rank_bounds", "rank_certified",
                                                   "certified", "radius", "radius_certified", "points",
                                                   "saturation_bound")}}

    @staticmethod
    def _ext_json(outcome: EngineOutcome) -> List[list]:
        return [[C.fmt(x), None if e["height"] is None else round(e["height"], 6), e["zero_square"]]
                for x, e in sorted(outcome.extensions.items())]

    def _analyse_q5(self, key: str, Q: List[Fraction], outcome: EngineOutcome, parent) -> dict:
        prov = self._unit_prov(key, Q5, "miner:Q5", outcome)
        known = self.state.ext_of("ext5", key)
        X = sorted(set(outcome.extensions) | set(known))
        extra = [x for x in X if x not in outcome.extensions]
        n_almost = n_flag = 0
        for x, y in combinations(X, 2):
            if C.pair_ok(x, y):
                n_flag += self._flag(Q + [x, y], "Q5 unit: two extensions with x*y+1 square", prov) is not None
            else:
                n_almost += self._almost(Q, x, y, "miner:Q5", prov)
        if len(X) >= 3:
            self.corpus.add_quintuple_multi(Q, X, provenance=prov)
            self.counters["quintuples_multi"] += 1
        before = self.counters["sextuples_new"]
        for x in X:
            self._push_sextuple(Q + [x], "miner:Q5", prov)
        self._drain()
        return {"n_ext": len(X), "n_engine": len(outcome.extensions), "extensions": self._ext_json(outcome),
                "known_outside_region": [C.fmt(x) for x in extra],
                "new_sextuples": self.counters["sextuples_new"] - before,
                "new_almost": n_almost, "flagged": n_flag}

    def _analyse_q4(self, key: str, Q4: List[Fraction], outcome: EngineOutcome, parent) -> dict:
        prov = self._unit_prov(key, Q4, "miner:Q4", outcome)
        known = self.state.ext_of("ext4", key)
        Xs = set(outcome.extensions) | set(known)
        if C.is_sign_symmetric(Q4):
            Xs |= {-x for x in Xs}
        X = sorted(Xs)
        n = len(X)
        adj = {i: set() for i in range(n)}
        edges = []
        for i, j in combinations(range(n), 2):
            if C.pair_ok(X[i], X[j]):
                adj[i].add(j)
                adj[j].add(i)
                edges.append((i, j))
        triangles = [(i, j, k) for i, j, k in combinations(range(n), 3)
                     if j in adj[i] and k in adj[i] and k in adj[j]]
        n_flag = n_almost = 0
        for i, j, k in triangles:
            n_flag += self._flag(Q4 + [X[i], X[j], X[k]], "Q4 unit: triangle in the compatibility graph",
                                 prov) is not None
        for v in range(n):
            for a, b in combinations(sorted(adj[v]), 2):
                if b not in adj[a]:
                    n_almost += self._almost(Q4 + [X[v]], X[a], X[b], "miner:Q4", prov)
        if n >= self.config.get("graph_min_x", 3):
            self.corpus.add_quadruple_graph(Q4, X, provenance=prov)
            self.counters["quadruple_graphs"] += 1
        for x in X:   # the engine's extensions join the index (pairs among X were examined above)
            self.state.ext_add("ext4", key, x)
        if self.config.get("expand_q4", False):   # each quintuple Q4 + x becomes a Q5 unit
            d = self._ctx.get("depth", 0) + 1
            for x in X:
                self._enqueue(Q5, Q4 + [x], key, d)
        before = self.counters["sextuples_new"]
        for i, j in edges:
            self._push_sextuple(Q4 + [X[i], X[j]], "miner:Q4", prov)
        self._drain()
        return {"n_ext": n, "n_engine": len(outcome.extensions), "extensions": self._ext_json(outcome),
                "known_outside_region": [C.fmt(x) for x in X if x not in outcome.extensions],
                "edges": [[C.fmt(X[i]), C.fmt(X[j])] for i, j in edges], "triangles": len(triangles),
                "new_sextuples": self.counters["sextuples_new"] - before,
                "new_almost": n_almost, "flagged": n_flag}

    # ------------------------------------------------------------------ checkpoints
    def _ledger_size(self) -> int:
        try:
            return self.ledger_path.stat().st_size
        except FileNotFoundError:
            return 0

    def _flush_outbox(self) -> int:
        rows = self.state.outbox_rows()
        if not rows:
            return 0
        scan_from = int(self.state.get("ledger_scan_from", 0))
        present = set()
        for _, rec in C.read_jsonl(self.ledger_path, min(scan_from, self._ledger_size())):
            if isinstance(rec, dict) and rec.get("search_id") == self.search_id:
                present.add(rec.get("uid"))
        lines = [line.encode() for uid, line in rows if uid not in present]
        if lines:
            C.append_lines_locked(self.ledger_path, lines)
        self.state.outbox_clear()
        self.state.commit()
        return len(lines)

    def _save_meta(self) -> None:
        self.state.put("counters", dict(self.counters))
        for t in (Q5, Q4):
            self.state.put("hist_" + t, {str(k): v for k, v in self.hist[t].items()})
        self.state.put("seed_offsets", self.seed_offsets)
        self.state.put("last_poll_units", self._last_poll_units)
        self.state.put("seq", self.seq)
        self.state.put("ledger_scan_from", self._ledger_size())
        self.state.put("last_checkpoint_utc", C.utc_now())

    def checkpoint(self, reason: str = "periodic") -> dict:
        t = time.time()
        fl = self.corpus.flush()
        self.counters["corpus_anomalies"] += fl.get("anomalies", 0)
        self._save_meta()
        self.state.commit()
        n_ledger = self._flush_outbox()
        self.engine.flush_caches(self.curves_path)
        self.timing["checkpoints"] += 1
        self.timing["checkpoint_seconds"] += time.time() - t
        status = self.status(reason)
        C.atomic_write(self.dir / "status.json", (json.dumps(status, indent=1, default=str) + "\n").encode())
        return {"corpus": fl, "ledger_lines": n_ledger, "seconds": round(time.time() - t, 3)}

    def status(self, reason: str = "") -> dict:
        eng = getattr(self.engine, "stats", Counter())
        return {"search_id": self.search_id, "utc": C.utc_now(), "reason": reason,
                "run_id": self.run_id, "config": self.config, "engine": self.engine.params(),
                "counters": dict(self.counters),
                "x_histogram": {t: {str(k): v for k, v in sorted(self.hist[t].items())} for t in (Q5, Q4)},
                "queue": self.counters["queued"], "timing_this_process": dict(self.timing),
                "engine_cache": dict(eng), "stop_reason": self.stop_reason,
                "accepted_candidates": [r.get("key") for r in self.accepted_candidates],
                "seed_polls": {"count": self.counters["seed_polls"], "last_at_units": self._last_poll_units,
                               "last_ranges": self.state.get("poll_ranges")},
                "state_db": str(self.db_path), "ledger": str(self.ledger_path)}

    # ------------------------------------------------------------------ stats
    def stats_line(self, final: bool = False) -> dict:
        now = time.time()
        dt = max(now - self._interval["t"], 1e-9)
        el = max(now - self._t_start, 1e-9)
        eng = getattr(self.engine, "stats", Counter())

        def rate(h, m):
            return round(h / (h + m), 3) if h + m else None

        iu = self._interval["units"]
        d = {"utc": C.utc_now(), "search_id": self.search_id, "final": final,
             "elapsed_s": round(el, 1), "interval_s": round(dt, 1),
             "units_per_h_interval": {t: round(3600 * iu[t] / dt, 1) for t in (Q5, Q4)},
             "units_per_h_process": {t: round(3600 * self.timing["units_run_" + t] / el, 1) for t in (Q5, Q4)},
             "units_done": self.counters["units_done"], "queue": self.counters["queued"],
             "sextuples_new": self.counters["sextuples_new"], "sextuples_novel": self.counters["sextuples_novel"],
             "sextuples_new_interval": self._interval["sext"],
             "almost_new": self.counters["almost_new"], "almost_novel": self.counters["almost_novel"],
             "almost_new_interval": self._interval["almost"],
             "flagged": self.counters["flagged"], "septuple_candidates": self.counters["septuple_candidates"],
             "certified": {t: "%d/%d" % (self.counters["certified_" + t], self.counters["units_" + t]) for t in (Q5, Q4)},
             "outcomes": {k[8:]: v for k, v in self.counters.items() if k.startswith("outcome_")},
             "x_hist": {t: {str(k): v for k, v in sorted(self.hist[t].items())} for t in (Q5, Q4)},
             "cache_hit_rate": {"rank0": rate(eng["rank0_hit"], eng["rank0_miss"]),
                                "mw": rate(eng["mw_hit"], eng["mw_miss"])},
             "mean_unit_s": {t: round(self.timing["unit_seconds_" + t] / self.timing["units_run_" + t], 3)
                             if self.timing["units_run_" + t] else None for t in (Q5, Q4)}}
        self._interval = {"t": now, "units": Counter(), "sext": 0, "almost": 0}
        return d

    def log_stats(self, final: bool = False) -> dict:
        d = self.stats_line(final)
        self.log("[stats] %s units=%d queue=%d | units/h Q5 %s Q4 %s | sextuples %d (novel %d, +%d) | "
                 "almost %d (novel %d, +%d) | flagged %d | certified Q5 %s Q4 %s | |X| Q5 %s Q4 %s | "
                 "cache rank0 %s mw %s | s/unit Q5 %s Q4 %s"
                 % (d["utc"], d["units_done"], d["queue"], d["units_per_h_interval"][Q5],
                    d["units_per_h_interval"][Q4], d["sextuples_new"], d["sextuples_novel"],
                    d["sextuples_new_interval"], d["almost_new"], d["almost_novel"], d["almost_new_interval"],
                    d["flagged"], d["certified"][Q5], d["certified"][Q4], d["x_hist"][Q5], d["x_hist"][Q4],
                    d["cache_hit_rate"]["rank0"], d["cache_hit_rate"]["mw"], d["mean_unit_s"][Q5],
                    d["mean_unit_s"][Q4]))
        C.append_lines_locked(self.dir / "stats.jsonl", [json.dumps(d).encode()], fsync=False)
        return d

    # ------------------------------------------------------------------ main loop
    def _on_signal(self, signum, frame) -> None:
        """SIGTERM / SIGINT handler of run(): the search stops after the current unit.

        cysignals delivers an alarm that fires outside PARI (the unit timeout or the budget,
        armed in _run_engine, running out in the pure-Python part of the engine) as a
        simulated SIGINT (PyErr_SetInterrupt), i.e. by calling the Python SIGINT handler.
        So the handler that run() replaced (cysignals' python_check_interrupt) is called
        first: it raises the pending AlarmInterrupt if there is one, which is re-raised
        into the unit (-> timeout / budget) instead of being taken for Ctrl-C.  A real SIGINT
        leaves no cysignals interrupt pending, so the chained handler returns (or raises a
        plain KeyboardInterrupt) and the signal is recorded."""
        chained = self._chained_sigint
        if signum == signal.SIGINT and callable(chained):
            try:
                chained(signum, frame)
            except KeyboardInterrupt as ex:
                if type(ex).__name__ == "AlarmInterrupt":
                    if self._alarm_armed:
                        raise
                    return   # a stale alarm: its unit had finished already
        self._signal = signum

    def _poll_due(self) -> bool:
        every = int(self.config.get("seed_poll_units") or 0)
        return bool(self.seeds) and every > 0 and self.counters["units_done"] - self._last_poll_units >= every

    def run(self, budget_seconds: Optional[float] = None, max_units: Optional[int] = None,
            max_total_units: Optional[int] = None, install_signals: bool = True) -> int:
        """Process units until a bound is hit; returns 2 if a septuple candidate was accepted.

        Seed files are polled at deterministic points only: every seed_poll_units units
        done (a search parameter) and when the queue is empty (_seed_poll_point)."""
        old = {}
        if install_signals:
            for sig in (signal.SIGTERM, signal.SIGINT):
                old[sig] = signal.signal(sig, self._on_signal)
            self._chained_sigint = old[signal.SIGINT]
        crash_after = int(os.environ.get("P02_MINER_CRASH_AFTER_UNITS", "0") or 0)
        t_start = time.time()
        last_ckpt = last_stats = time.time()
        since_ckpt = 0
        n = 0
        reason = "?"
        try:
            while True:
                if self._signal is not None:
                    reason = "signal %d" % self._signal
                    break
                if self.stop_reason:
                    reason = self.stop_reason
                    break
                if budget_seconds is not None and time.time() - t_start >= budget_seconds:
                    reason = "budget"
                    break
                if max_units is not None and n >= max_units:
                    reason = "max_units"
                    break
                if max_total_units is not None and self.counters["units_done"] >= max_total_units:
                    reason = "max_total_units"
                    break
                if self._poll_due():
                    self._seed_poll_point("every %d units" % int(self.config["seed_poll_units"]))
                    last_ckpt, since_ckpt = time.time(), 0
                now = time.time()
                if now - last_ckpt >= self.checkpoint_seconds or \
                        (self.checkpoint_units and since_ckpt >= self.checkpoint_units):
                    self.checkpoint("periodic")
                    last_ckpt, since_ckpt = time.time(), 0
                if now - last_stats >= self.stats_seconds:
                    self.log_stats()
                    last_stats = now
                row = self.state.next_unit()
                if row is None and self.seeds:
                    self._seed_poll_point("queue empty")
                    last_ckpt, since_ckpt = time.time(), 0
                    row = self.state.next_unit()
                if row is None:
                    reason = "queue_empty"
                    break
                deadline = None if budget_seconds is None else t_start + budget_seconds
                try:
                    self.process_unit(row, deadline)
                except StopSearch:
                    reason = "budget (a unit was interrupted and left queued)"
                    break
                self.timing["units_run_" + row[1]] += 1
                n += 1
                since_ckpt += 1
                if crash_after and n >= crash_after:
                    os._exit(97)  # test hook: die without a checkpoint (like a VM restart)
        except BaseException:
            self.state.rollback()  # a half-processed unit must not be committed
            raise
        finally:
            for sig, h in old.items():
                signal.signal(sig, h)
            self._chained_sigint = None
        self.checkpoint("stop: " + reason)
        self.log_stats(final=True)
        self.log("[miner] stopped (%s) after %d units in this process; %d done in total, %d queued"
                 % (reason, n, self.counters["units_done"], self.counters["queued"]))
        self.last_stop_reason = reason
        return 2 if self.accepted_candidates else 0

    def close(self) -> None:
        self.state.close()
        try:
            self._lock_fh.close()
        except Exception:  # pragma: no cover
            pass


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def _print_status(root: Path, search_id: str) -> int:
    path = root / "miner_state" / search_id / "status.json"
    if not path.exists():
        print("no status for search %r at %s" % (search_id, path), file=sys.stderr)
        return 3
    print(path.read_text())
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.miner", description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(C.DEFAULT_ROOT), help="results root (default results/P02)")
    ap.add_argument("--search-id", default="main")
    ap.add_argument("--resume", action="store_true", help="continue an existing search")
    ap.add_argument("--status", action="store_true", help="print the last status of the search and exit")
    ap.add_argument("--seeds", nargs="*", default=[], help="seed JSONL files, directories or globs "
                    "(re-read for new lines at the seed polls: every --seed-poll-units units and when the "
                    "queue is empty)")
    ap.add_argument("--no-known-seeds", action="store_true", help="do not seed from src/p02/known.py")
    g = ap.add_argument_group("search parameters (fixed at creation; ignored with --resume)")
    g.add_argument("--r5", type=float, help="quintuple radius (default 150)")
    g.add_argument("--r4", type=float, help="quadruple radius (default 120)")
    g.add_argument("--q4-bias", type=float, help="added to the priority of quadruple units (default 0)")
    g.add_argument("--no-q4", action="store_true", help="no quadruple units")
    g.add_argument("--no-q5", action="store_true", help="no quintuple units")
    g.add_argument("--no-join4", action="store_true", help="no quadruple join")
    g.add_argument("--saturation", type=int, help="ellsaturation bound (default 1000)")
    g.add_argument("--rand-seed", type=int, help="PARI setrand seed (default 1)")
    g.add_argument("--max-effort", type=int, help="ellrank max effort (default 3)")
    g.add_argument("--no-isogeny", action="store_true", help="no isogeny-class rank search")
    g.add_argument("--check-triple", choices=("all", "sample", "none"), help="default sample")
    g.add_argument("--max-points", type=int, help="points per unit before giving up coverage (default 2e6)")
    g.add_argument("--graph-min-x", type=int, help="store quadruple graphs with |X| >= this (default 3)")
    g.add_argument("--triple-rule", choices=TRIPLE_RULES, help="effort0-first (default): triples whose "
                   "effort-0 ellrank found all points first, then by rank; engine: extend.CHOICE_RULE")
    g.add_argument("--growth", type=float, help="radius factor per deepening level (default 2)")
    g.add_argument("--max-level", type=int, help="deepening levels after level 0 (default 3; 0: none)")
    g.add_argument("--no-expand-q4", action="store_true", help="do not enqueue the quintuples Q4 + x "
                   "found by quadruple units as Q5 units")
    g.add_argument("--seed-poll-units", type=int, help="poll the seed files every N units done, and when "
                   "the queue is empty (default 200; 0: only when the queue is empty)")
    r = ap.add_argument_group("run bounds and bookkeeping")
    r.add_argument("--budget-seconds", type=float, help="stop after this wall time")
    r.add_argument("--max-units", type=int, help="stop after this many units in this process")
    r.add_argument("--max-total-units", type=int, help="stop when the search has done this many units")
    r.add_argument("--checkpoint-seconds", type=float, default=60.0)
    r.add_argument("--checkpoint-units", type=int, default=0, help="also checkpoint every N units (0: off)")
    r.add_argument("--stats-seconds", type=float, default=60.0)
    r.add_argument("--unit-timeout", type=float, default=900.0, help="seconds per unit (0: none)")
    r.add_argument("--mw-cache", type=int, default=1500, help="TripleMW objects kept (LRU)")
    r.add_argument("--nice", type=int, default=0, help="add this to the process niceness")
    r.add_argument("--no-verify-c", action="store_true", help="skip verifier B (testing only): records "
                   "go to <root>/corpus_unverified/, never to the verified stores")
    try:
        args = ap.parse_args(argv)
    except SystemExit as ex:
        return 3 if ex.code else 0
    root = Path(args.root)
    if args.status:
        return _print_status(root, args.search_id)
    if args.nice:
        os.nice(args.nice)
    config = {"r5": args.r5, "r4": args.r4, "q4_bias": args.q4_bias,
              "do_q4": False if args.no_q4 else None, "do_q5": False if args.no_q5 else None,
              "join4": False if args.no_join4 else None, "saturation_bound": args.saturation,
              "rand_seed": args.rand_seed, "max_effort": args.max_effort,
              "isogeny_search": False if args.no_isogeny else None, "check_triple": args.check_triple,
              "max_points": args.max_points, "known_seeds": False if args.no_known_seeds else None,
              "graph_min_x": args.graph_min_x, "triple_rule": args.triple_rule, "growth": args.growth,
              "max_level": args.max_level, "expand_q4": False if args.no_expand_q4 else None,
              "seed_poll_units": args.seed_poll_units}
    config = {k: v for k, v in config.items() if v is not None}

    def log(msg: str) -> None:
        print(msg, flush=True)

    try:
        # the engine gets the parameters the Miner will use: the stored ones on --resume (a
        # read-only look: no write lock on a search another process may be running), the
        # given ones for a new search or for redoing an unfinished initialisation
        eng_cfg = dict(SEARCH_DEFAULTS)
        stored = read_meta(root / "miner_state" / args.search_id / "state.sqlite", "config") \
            if args.resume else None
        eng_cfg.update(stored if isinstance(stored, dict) else config)
        engine = engine_from_config(eng_cfg, mw_cache_size=args.mw_cache)
        miner = Miner(root, args.search_id, engine=engine, resume=args.resume, config=config,
                      seeds=args.seeds, log=log, checkpoint_seconds=args.checkpoint_seconds,
                      checkpoint_units=args.checkpoint_units, stats_seconds=args.stats_seconds,
                      unit_timeout=args.unit_timeout or None, verify_c=not args.no_verify_c)
    except (FileExistsError, FileNotFoundError, SearchBusy) as ex:
        print("error: %s" % ex, file=sys.stderr)
        return 3
    log("[miner] search %r run %s: config %s" % (args.search_id, miner.run_id, json.dumps(miner.config)))
    try:
        rc = miner.run(budget_seconds=args.budget_seconds, max_units=args.max_units,
                       max_total_units=args.max_total_units)
    finally:
        miner.close()
    if rc == 2:
        log("SEPTUPLE CANDIDATE found: see %s" % (root / "candidates"))
    return rc


if __name__ == "__main__":
    sys.exit(main())
