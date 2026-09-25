#!/usr/bin/env python3
"""P02 global compatibility-graph search: every K6 and K7 among the elements of the corpus.

Documentation: src/p02/MINER_README.md.  Storage: src/p02/corpus.py.

Vertices.  Every distinct nonzero element met in the corpus stores (sextuples,
almost-septuples, quintuple_multi and quadruple_graph records, including all extension
sets), in septuple-candidate records, and in optional extra element files.  A Diophantine
tuple and its negation are equivalent, and the stores keep canonical orientations, which
differ between records, so the graph is built on the signed set W = U u -U, where U is
the set of absolute values u > 0.  x ~ y (x != y) iff x*y + 1 is a rational square
(0 included and flagged, as in the frozen convention).

Pair tests.  Negation is an automorphism of the graph: adj(u, v) = adj(-u, -v) and
adj(u, -v) = adj(-u, v).  So for u_i, u_j in U only two tests are needed: same sign
(u_i u_j + 1) and cross sign (1 - u_i u_j, also for i = j).  For u = p/q (lowest terms),
u_i u_j s + 1 = (s p_i p_j + q_i q_j)/(q_i q_j) is a square iff
T = (s p_i p_j + q_i q_j) q_i q_j is a perfect square.  A numpy prefilter rejects pairs
where T mod l is not a square residue (0 included) for one of 40 primes l; this is sound,
because a perfect square is a square residue mod every l.  Survivors get the exact test
(gmpy2.is_square).  The tested pairs are cached in <root>/clique/ (vertices.txt,
edges.jsonl, state.json): a later run tests only the new vertices against all others.
One run at a time uses the cache (an exclusive flock on <root>/clique/lock; a second run
exits with status 3).  Edges are cached by their values, and the cache is checked when it
is read (vertex-order stamp, edge count, every cached edge re-tested exactly); a cache
that fails the check is rebuilt from scratch (PairGraph).

Cliques.  Degeneracy-ordered Bron-Kerbosch with pivoting on local bitsets (Python ints)
lists the maximal cliques of size >= 6.  Every 6- and 7-subset of them is a K6 / K7.
Cliques come in mirror pairs (K, -K); both are reported once, by canonical key.  A K6 not
in the corpus is a NEW SEXTUPLE: it is stored (source "clique", verified by both
verifiers) and appended to <root>/clique/new_sextuples.jsonl in the miner's seed format.
A K7 is a SEPTUPLE CANDIDATE: saved to <root>/candidates/ with the full output of both
verifiers; the exit status is then 2.  Only K6s that both verifiers accept are reported
as new (K6_new) and written to new_sextuples.jsonl; a K6 or K7 that fails verification
(possible only with a wrong edge, i.e. a bug) is reported in K6_rejected / K7_rejected,
goes to corpus/anomalies.jsonl, and the exit status is 1 (unless it is 2).

Usage:
    python3 -m src.p02.clique                       # corpus of results/P02, cached pair tests
    python3 -m src.p02.clique --extra FILE ...      # also elements from FILE (JSONL objects
                                                    # with "elements"/"extensions"/..., or
                                                    # whitespace/comma-separated rationals)
    python3 -m src.p02.clique --no-cache --no-store # test everything afresh, store nothing
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    from . import corpus as C
except ImportError:  # pragma: no cover
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import corpus as C  # type: ignore

import gmpy2
import numpy as np

PRIMES = (1009, 1013, 1019, 1021, 1031, 1033, 1039, 1049, 1051, 1061, 1063, 1069, 1087, 1091,
          1093, 1097, 1103, 1109, 1117, 1123, 1129, 1151, 1153, 1163, 1171, 1181, 1187, 1193,
          1201, 1213, 1217, 1223, 1229, 1231, 1237, 1249, 1259, 1277, 1279, 1283)
ELEMENT_FIELDS = ("elements", "quintuple", "quadruple", "extensions", "found_as")
SCALAR_FIELDS = ("x", "y")


# ----------------------------------------------------------------------------
# collecting elements
# ----------------------------------------------------------------------------
def _values_of(rec: dict) -> List[Fraction]:
    out = []
    for f in ELEMENT_FIELDS:
        v = rec.get(f)
        if isinstance(v, list):
            for e in v:
                try:
                    out.append(C.to_fraction(e))
                except ValueError:
                    pass
    for f in SCALAR_FIELDS:
        v = rec.get(f)
        if isinstance(v, (str, int)) and not isinstance(v, bool):
            try:
                out.append(C.to_fraction(v))
            except ValueError:
                pass
    return out


def elements_from_file(path) -> List[Fraction]:
    """Elements of an extra file: JSONL objects (fields as in the corpus), or plain lines of
    rationals separated by whitespace or commas.  Unparsable tokens are skipped."""
    out: List[Fraction] = []
    with open(path, "rb") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            if line.startswith(b"{"):
                try:
                    out += _values_of(json.loads(line))
                except ValueError:
                    pass
                continue
            for tok in line.replace(b",", b" ").split():
                try:
                    out.append(C.to_fraction(tok.decode()))
                except (ValueError, UnicodeDecodeError):
                    pass
    return out


def corpus_elements(root) -> List[Fraction]:
    root = Path(root)
    out: List[Fraction] = []
    for f in C.STORE_FILES.values():
        for _, rec in C.read_jsonl(root / "corpus" / f):
            if isinstance(rec, dict):
                out += _values_of(rec)
    for _, rec in C.read_jsonl(root / "candidates" / C.CANDIDATES_FILE):
        if isinstance(rec, dict):
            out += _values_of(rec)
    return out


# ----------------------------------------------------------------------------
# pair tests (numpy prefilter + exact), with an incremental cache
# ----------------------------------------------------------------------------
def _qr_table(l: int) -> np.ndarray:
    t = np.zeros(l, dtype=bool)
    t[(np.arange(l, dtype=np.int64) ** 2) % l] = True
    return t


def exact_pair(ui: Fraction, uj: Fraction, s: int) -> Tuple[bool, bool]:
    """(adjacent, zero_square) for the signed pair (u_i, s u_j)."""
    N = s * ui.numerator * uj.numerator + ui.denominator * uj.denominator
    D = ui.denominator * uj.denominator
    T = N * D
    if T < 0:
        return False, False
    return bool(gmpy2.is_square(T)), N == 0


class CliqueBusy(RuntimeError):
    """The pair cache (<root>/clique/lock) is held by another clique run."""


CACHE_FORMAT = 2


class PairGraph:
    """The same-sign / cross-sign adjacency of U (positive values), built incrementally.

    edges: set of (i, j, s, z) with j <= i; s = +1: u_i u_j + 1 square; s = -1:
    1 - u_i u_j square (j = i allowed); z = 1 for a zero square.

    Pair cache (``cache_dir``; format 2).  One process at a time: an exclusive flock on
    cache_dir/lock is taken before the cache is read and held until release() (search()
    releases it after update()); a second process gets CliqueBusy.  Files:
      vertices.txt  one value per line, in vertex order (append-only);
      edges.jsonl   ["p/q", "p/q", s, z]: an edge by its two VALUES (never by index);
      state.json    {"format": 2, "tested": n, "tested_sha256": ..., "edges": m}: rows
                    0..n-1 were tested against all earlier vertices; tested_sha256 is the
                    SHA-256 of the first n lines of vertices.txt; m = number of edges among
                    them.
    At load the cache is checked: no duplicate or unparsable vertex, the stamp matches the
    vertex order, every cached edge among the tested rows passes the exact test again, and
    their number is m.  Otherwise (a legacy format-1 cache, a cache written by concurrent
    runs of old code, a truncated file) the cache is rebuilt from scratch: its vertices
    are kept, and every pair is tested again.
    """

    def __init__(self, cache_dir: Optional[Path] = None, log=None):
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.log = log
        self.U: List[Fraction] = []
        self.index: Dict[Fraction, int] = {}
        self.edges: Set[Tuple[int, int, int, int]] = set()
        self.tested = 0
        self.stats = Counter()
        self._tables = {l: _qr_table(l) for l in PRIMES}
        self._lock_fh = None
        self._tested_hash = hashlib.sha256()
        self.stats_notes: Dict[str, str] = {}
        if self.cache_dir is not None:
            self._lock()
            try:
                self._load()
            except BaseException:
                self.release()
                raise

    # lock
    def _lock(self) -> None:
        import fcntl
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        fh = open(self.cache_dir / "lock", "a")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fh.close()
            raise CliqueBusy("the pair cache %s is in use by another clique run" % self.cache_dir) from None
        self._lock_fh = fh

    def release(self) -> None:
        """Release the cache lock (the cache is not written after this)."""
        if self._lock_fh is not None:
            try:
                self._lock_fh.close()
            finally:
                self._lock_fh = None

    def __del__(self):  # pragma: no cover - a safety net; search() releases explicitly
        try:
            self.release()
        except Exception:
            pass

    # cache files
    @staticmethod
    def _vline(u: Fraction) -> bytes:
        return C.fmt(u).encode() + b"\n"

    def _load(self) -> None:
        d = self.cache_dir
        vpath, epath, spath = d / "vertices.txt", d / "edges.jsonl", d / "state.json"
        problems: List[str] = []
        if vpath.exists():
            for line in vpath.read_text().split("\n"):
                if not line.strip():
                    continue
                try:
                    u = C.to_fraction(line.strip())
                except ValueError:
                    problems.append("unparsable vertex %r" % line[:40])
                    continue
                if u <= 0 or not self._add_vertex(u):
                    problems.append("duplicate or non-positive vertex %s" % C.fmt(u))
        st = None
        if spath.exists():
            try:
                st = json.loads(spath.read_text())
            except ValueError:
                problems.append("unreadable state.json")
        tested = 0
        if st is None:
            if epath.exists() and epath.stat().st_size:
                problems.append("edges without state.json")
        elif st.get("format") != CACHE_FORMAT:
            problems.append("cache format %r (expected %d)" % (st.get("format", 1), CACHE_FORMAT))
        else:
            tested = int(st.get("tested", 0))
            if tested > len(self.U):
                problems.append("vertices.txt has %d vertices, %d were tested" % (len(self.U), tested))
            else:
                h = hashlib.sha256(b"".join(self._vline(u) for u in self.U[:tested]))
                if h.hexdigest() != st.get("tested_sha256"):
                    problems.append("vertex order differs from the tested prefix")
                else:
                    self._tested_hash = h
        if not problems and tested:
            for _, e in C.read_jsonl(epath):
                try:
                    u, v = C.to_fraction(e[0]), C.to_fraction(e[1])
                    s, z = int(e[2]), int(e[3])
                    i, j = self.index[u], self.index[v]
                except (ValueError, KeyError, TypeError, IndexError):
                    problems.append("bad edge line %r" % (e,))
                    break
                i, j = max(i, j), min(i, j)
                if i >= tested:
                    continue            # a row tested after the last stamp: it is tested again
                if exact_pair(u, v, s) != (True, bool(z)):
                    problems.append("false edge %s %s %d" % (C.fmt(u), C.fmt(v), s))
                    break
                self.edges.add((i, j, s, z))
            if not problems and len(self.edges) != int(st.get("edges", -1)):
                problems.append("%d cached edges among the tested rows, %s expected"
                                % (len(self.edges), st.get("edges")))
        if problems:
            self._rebuild(problems)
            return
        self.tested = tested
        self.stats["cached_vertices"] = self.tested
        self.stats["cached_edges"] = len(self.edges)

    def _rebuild(self, problems: List[str]) -> None:
        """Discard the edges and the tested count; keep the vertices (deduplicated, in order)."""
        msg = "; ".join(problems[:3]) + (" (+%d more)" % (len(problems) - 3) if len(problems) > 3 else "")
        if self.log:
            self.log("[clique] pair cache %s rebuilt from scratch: %s" % (self.cache_dir, msg))
        self.stats["cache_rebuilt"] = 1
        self.stats_notes = {"cache_rebuilt_because": msg}
        self.edges = set()
        self.tested = 0
        self._tested_hash = hashlib.sha256()
        d = self.cache_dir
        C.atomic_write(d / "vertices.txt", b"".join(self._vline(u) for u in self.U))
        C.atomic_write(d / "edges.jsonl", b"")
        self._write_state()

    def _write_state(self) -> None:
        C.atomic_write(self.cache_dir / "state.json", json.dumps(
            {"format": CACHE_FORMAT, "tested": self.tested, "tested_sha256": self._tested_hash.hexdigest(),
             "edges": len(self.edges), "vertices": len(self.U), "utc": C.utc_now(),
             "primes": len(PRIMES)}).encode())

    def _add_vertex(self, u: Fraction) -> bool:
        if u in self.index:
            return False
        self.index[u] = len(self.U)
        self.U.append(u)
        return True

    def add(self, values: Iterable[Fraction]) -> int:
        """Add |x| for every nonzero x; returns the number of new vertices (sorted, appended)."""
        new = sorted({abs(Fraction(v)) for v in values if v != 0} - set(self.index))
        for u in new:
            self._add_vertex(u)
        if new and self.cache_dir is not None:
            C.append_lines_locked(self.cache_dir / "vertices.txt", [C.fmt(u).encode() for u in new])
        return len(new)

    def update(self, block: int = 256, log=None) -> int:
        """Test every untested vertex against all earlier ones (and itself); returns #rows."""
        n = len(self.U)
        if self.tested >= n:
            return 0
        t0 = time.time()
        res = {l: (np.array([u.numerator % l for u in self.U], dtype=np.int64),
                   np.array([u.denominator % l for u in self.U], dtype=np.int64)) for l in PRIMES}
        start = self.tested
        rows = 0
        for b0 in range(start, n, block):
            b1 = min(b0 + block, n)
            new_edges = []
            for i in range(b0, b1):
                for s in (1, -1):
                    cand = np.arange(i + (1 if s < 0 else 0), dtype=np.int64)
                    for l in PRIMES:
                        if cand.size == 0:
                            break
                        a, b = res[l]
                        ai, bi = int(a[i]), int(b[i])
                        num = (s * ai * a[cand] + bi * b[cand]) % l
                        den = (bi * b[cand]) % l
                        cand = cand[self._tables[l][(num * den) % l]]
                        self.stats["prefilter_ops"] += 1
                    self.stats["exact_tests"] += int(cand.size)
                    for j in cand.tolist():
                        ok, z = exact_pair(self.U[i], self.U[j], s)
                        if ok:
                            e = (i, j, s, int(z))
                            self.edges.add(e)
                            new_edges.append(e)
                        else:
                            self.stats["prefilter_false_positives"] += 1
                rows += 1
            self._tested_hash.update(b"".join(self._vline(u) for u in self.U[b0:b1]))
            self.tested = b1
            if self.cache_dir is not None:
                if new_edges:
                    C.append_lines_locked(self.cache_dir / "edges.jsonl", [json.dumps(
                        [C.fmt(self.U[i]), C.fmt(self.U[j]), s, z], separators=(",", ":")).encode()
                        for i, j, s, z in new_edges])
                self._write_state()
            if log and (b1 - start) % (block * 20) == 0:
                log("[clique] tested %d / %d vertices (%.0fs)" % (b1, n, time.time() - t0))
        self.stats["rows_tested"] += rows
        self.stats["pair_seconds_ms"] += int(1000 * (time.time() - t0))
        return rows

    # signed graph
    def signed_adjacency(self) -> Dict[int, Set[int]]:
        """Adjacency on W: vertex 2i = +u_i, 2i+1 = -u_i."""
        adj: Dict[int, Set[int]] = {}
        for i, j, s, _ in self.edges:
            if s > 0:
                pairs = ((2 * i, 2 * j), (2 * i + 1, 2 * j + 1))
            else:
                pairs = ((2 * i, 2 * j + 1), (2 * i + 1, 2 * j))
            for a, b in pairs:
                if a != b:
                    adj.setdefault(a, set()).add(b)
                    adj.setdefault(b, set()).add(a)
        return adj

    def value(self, w: int) -> Fraction:
        u = self.U[w // 2]
        return u if w % 2 == 0 else -u

    def zero_edges(self) -> int:
        return sum(1 for e in self.edges if e[3])


# ----------------------------------------------------------------------------
# cliques
# ----------------------------------------------------------------------------
def degeneracy_order(adj: Dict[int, Set[int]]) -> List[int]:
    deg = {v: len(ns) for v, ns in adj.items()}
    buckets: Dict[int, Set[int]] = {}
    for v, d in deg.items():
        buckets.setdefault(d, set()).add(v)
    order, removed = [], set()
    d = 0
    maxd = max(deg.values()) if deg else 0
    while len(order) < len(deg):
        d = 0
        while d <= maxd and not buckets.get(d):
            d += 1
        v = min(buckets[d])           # deterministic
        buckets[d].discard(v)
        order.append(v)
        removed.add(v)
        for u in adj[v]:
            if u in removed:
                continue
            du = deg[u]
            buckets[du].discard(u)
            deg[u] = du - 1
            buckets.setdefault(du - 1, set()).add(u)
    return order


def maximal_cliques(adj: Dict[int, Set[int]], kmin: int = 6) -> List[Tuple[int, ...]]:
    """All maximal cliques of size >= kmin (Eppstein-Loffler-Strash: degeneracy order, then
    Bron-Kerbosch with pivoting on local bitsets)."""
    order = degeneracy_order(adj)
    pos = {v: i for i, v in enumerate(order)}
    out: List[Tuple[int, ...]] = []
    for v in order:
        later = sorted(u for u in adj[v] if pos[u] > pos[v])
        if 1 + len(later) < kmin:
            continue
        earlier = sorted(u for u in adj[v] if pos[u] < pos[v])
        local = later + earlier
        bit = {u: 1 << k for k, u in enumerate(local)}
        nb = {}
        for u in local:
            m = 0
            for w in adj[u]:
                b = bit.get(w)
                if b:
                    m |= b
            nb[bit[u]] = m
        P = (1 << len(later)) - 1
        X = ((1 << len(local)) - 1) & ~P

        def bits(m):
            while m:
                low = m & -m
                yield low
                m ^= low

        def bk(R: List[int], P: int, X: int):
            if P == 0:
                if X == 0 and len(R) >= kmin:
                    out.append(tuple(sorted(R)))
                return
            if len(R) + bin(P).count("1") < kmin:
                return
            PX = P | X
            piv = max(bits(PX), key=lambda b: bin(P & nb[b]).count("1"))
            for b in list(bits(P & ~nb[piv])):
                bk(R + [local[b.bit_length() - 1]], P & nb[b], X & nb[b])
                P &= ~b
                X |= b

        bk([v], P, X)
    return out


def k_cliques_direct(adj: Dict[int, Set[int]], k: int) -> Set[Tuple[int, ...]]:
    """All k-cliques by forward-neighbourhood recursion (an independent check of the
    Bron-Kerbosch listing; used by the tests)."""
    out: Set[Tuple[int, ...]] = set()
    fwd = {v: sorted(u for u in ns if u > v) for v, ns in adj.items()}

    def rec(cl: List[int], cand: List[int]):
        if len(cl) == k:
            out.add(tuple(cl))
            return
        for idx, u in enumerate(cand):
            if len(cl) + 1 + (len(cand) - idx - 1) < k:
                break
            rec(cl + [u], [w for w in cand[idx + 1:] if w in adj[u]])

    for v in sorted(adj):
        rec([v], fwd[v])
    return out


def search(values: Iterable[Fraction], cache_dir: Optional[Path] = None, log=None) -> dict:
    """Build/extend the graph on the given values and list K6 / K7 by canonical key.

    With a cache_dir, the cache lock is held while the cache is read and extended (raises
    CliqueBusy if another run holds it)."""
    g = PairGraph(cache_dir, log=log)
    try:
        n_new = g.add(values)
        g.update(log=log)
    finally:
        g.release()
    adj = g.signed_adjacency()
    t = time.time()
    maxc = maximal_cliques(adj, kmin=6)
    k6: Dict[str, List[Fraction]] = {}
    k7: Dict[str, List[Fraction]] = {}
    hist = Counter()
    for cl in maxc:
        hist[len(cl)] += 1
        vals = [g.value(w) for w in cl]
        for sub in combinations(vals, 6):
            k6.setdefault(C.key_of(sub), list(C.canonical(sub)))
        for sub in combinations(vals, 7):
            k7.setdefault(C.key_of(sub), list(C.canonical(sub)))
    n_same = sum(1 for e in g.edges if e[2] > 0)
    return {"graph": g, "vertices_abs": len(g.U), "vertices_signed": 2 * len(g.U), "new_vertices": n_new,
            "edges_same_sign": n_same, "edges_cross_sign": len(g.edges) - n_same,
            "zero_square_edges": g.zero_edges(),
            "signed_edges": sum(len(v) for v in adj.values()) // 2,
            "maximal_cliques_ge6": {str(k): v for k, v in sorted(hist.items())},
            "K6": k6, "K7": k7, "clique_seconds": round(time.time() - t, 3), "pair_stats": dict(g.stats),
            "cache_notes": g.stats_notes}


# ----------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------
def run(root=C.DEFAULT_ROOT, extra_files: Sequence[str] = (), use_corpus: bool = True, cache: bool = True,
        store: bool = True, log=print) -> Tuple[dict, int]:
    """The global search; returns (report, exit status).

    Exit status: 0; 1 if a K6 or K7 of the graph fails verification (both verifiers when
    storing, the exact check with --no-store): the graph is then wrong, which is a bug;
    2 if a K7 is accepted by both verifiers (a SEPTUPLE CANDIDATE; with --no-store: passes
    the exact check).  K6_new lists only the K6s that passed (stored, or exact with
    --no-store); the others are in K6_rejected (and, when storing, in corpus/anomalies.jsonl).
    Raises CliqueBusy if another run holds the pair cache.
    """
    root = Path(root)
    t0 = time.time()
    values: List[Fraction] = []
    if use_corpus:
        values += corpus_elements(root)
    for f in extra_files:
        values += elements_from_file(f)
    cdir = root / "clique" if cache else None
    rep = search(values, cache_dir=cdir, log=log)
    rep.pop("graph")
    k6, k7 = rep.pop("K6"), rep.pop("K7")
    corpus = C.Corpus(root, register_run=store, run_info={"tool": "clique"}) if store or use_corpus else None
    known_store = set(corpus.stores["sextuple"].keys) if corpus is not None else set()
    new6 = sorted(k for k in k6 if k not in known_store)
    run_id = corpus.run_id if corpus is not None else None
    rc = 0
    cands = []
    k7_rejected: List[str] = []
    if store and corpus is not None:
        prov = {"source": "clique", "clique_run": run_id}
        for k in new6:
            corpus.add_sextuple(k6[k], provenance=prov)
        flush = corpus.flush()
        stored = corpus.stores["sextuple"].keys          # refreshed by the append
        new_ok = [k for k in new6 if k in stored]
        rejected = [k for k in new6 if k not in stored]
        if new_ok:
            C.append_lines_locked(root / "clique" / "new_sextuples.jsonl", [json.dumps(
                {"type": "sextuple", "elements": [C.fmt(v) for v in k6[k]],
                 "provenance": {"source": "clique", "clique_run": run_id, "utc": C.utc_now()}}).encode()
                for k in new_ok])
        for k in sorted(k7):
            rec = corpus.save_septuple_candidate(k7[k], provenance=prov, how="clique: K7 in the global graph")
            cands.append({"key": k, "accepted_by_both": rec["accepted_by_both"], "file": rec["file"]})
            if rec["accepted_by_both"]:
                log("SEPTUPLE CANDIDATE %s (K7 in the global compatibility graph); saved to %s"
                    % (k, rec["file"]))
                rc = 2
            else:
                k7_rejected.append(k)
        verification = "both verifiers (corpus flush: %s)" % json.dumps(flush)
    else:
        new_ok = [k for k in new6 if C.is_diophantine(k6[k])]
        rejected = [k for k in new6 if k not in set(new_ok)]
        good7 = sorted(k for k in k7 if C.is_diophantine(k7[k]))
        k7_rejected = sorted(k for k in k7 if k not in set(good7))
        if good7:
            log("SEPTUPLE CANDIDATE(S) (K7 passing the exact check; not stored: --no-store): %s" % good7)
            rc = 2
        verification = "exact check only (--no-store): not stored, not run through the verifiers"
    if (rejected or k7_rejected) and rc == 0:
        rc = 1
    if rejected or k7_rejected:
        log("[clique] ERROR: %d K6 and %d K7 of the graph failed verification (a wrong edge: see "
            "K6_rejected / K7_rejected and corpus/anomalies.jsonl)" % (len(rejected), len(k7_rejected)))
    rep.update({"utc": C.utc_now(), "root": str(root), "extra_files": list(extra_files),
                "corpus_used": use_corpus, "K6_count": len(k6), "K6_in_corpus": len(k6) - len(new6),
                "K6_new": new_ok, "K6_rejected": rejected, "K6_new_verification": verification,
                "K7_count": len(k7), "K7": sorted(k7), "K7_rejected": k7_rejected, "candidates": cands,
                "exit_status": rc, "seconds": round(time.time() - t0, 3), "run_id": run_id})
    if store:
        (root / "clique").mkdir(parents=True, exist_ok=True)
        C.atomic_write(root / "clique" / "report.json", (json.dumps(rep, indent=1) + "\n").encode())
        C.append_lines_locked(root / "clique" / "reports.jsonl", [json.dumps(rep).encode()])
    return rep, rc


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.clique", description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(C.DEFAULT_ROOT))
    ap.add_argument("--extra", nargs="*", default=[], help="extra element files")
    ap.add_argument("--no-corpus", action="store_true", help="only the extra files")
    ap.add_argument("--no-cache", action="store_true", help="do not read/write <root>/clique/ pair cache")
    ap.add_argument("--no-store", action="store_true", help="store nothing (report only)")
    args = ap.parse_args(argv)
    try:
        rep, rc = run(args.root, args.extra, use_corpus=not args.no_corpus, cache=not args.no_cache,
                      store=not args.no_store)
    except CliqueBusy as ex:
        print("error: %s" % ex, file=sys.stderr)
        return 3
    print(json.dumps({k: v for k, v in rep.items() if k not in ("K6_new",)}, indent=1))
    print("new sextuples (K6 not in the corpus, verified): %d" % len(rep["K6_new"]))
    for k in rep["K6_new"][:50]:
        print("   ", k)
    return rc


if __name__ == "__main__":
    sys.exit(main())
