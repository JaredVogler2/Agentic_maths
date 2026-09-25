#!/usr/bin/env python3
"""P02 hub search: the sextuples, almost-septuples and septuples through one Diophantine triple.

Documentation: src/p02/HUB_README.md.  Tests: tests/p02/test_hub.py.  Pair sieve (C):
src/p02/hubsieve.c.  Mordell-Weil machinery (reused, not reimplemented): src/p02/mw.py.
Storage, canonical forms, novelty and both verifiers: src/p02/corpus.py.

Mathematics
-----------
Let T = {a, b, c} be a rational Diophantine triple and E_T : y^2 = (ax+1)(bx+1)(cx+1), with
S = (0, 1) (integral model and proof in the docstring of mw.py).  The 2-descent criterion
(mw.py, section 1; it includes the 2-torsion points, with 0 = 0^2 counted as a square):

    x != 0 extends T  (ax+1, bx+1, cx+1 all squares)   <=>   x = x(P) for some P in S + 2E_T(Q).

So a Diophantine set containing T is T together with coset points.  For 7 elements: T plus
four distinct x-values u_1..u_4 of coset points, nonzero, not in T, with u_i u_j + 1 a square
for all i < j.  (T's three pairs hold because T is a triple, the 12 pairs (t, u_i) because u_i
is a coset point, the 6 pairs (u_i, u_j) by assumption.)  In the *compatibility graph* on the
x-values of coset points (edge {u, v} iff uv + 1 is a square):
    * a K3 {u, v, w}                       <=> the sextuple T + {u, v, w};
    * a K4 minus the edge {u_i, u_j}        <=> the almost-septuple (Q = T + {u_k, u_l}; u_i, u_j):
      Q is a quintuple, both u_i and u_j extend it, and u_i u_j + 1 is not a square
      (exactly 20 of the 21 conditions hold);
    * a K4                                  <=> a septuple T + {u_1, .., u_4};
    * an edge {u_k, u_l} with >= 3 common neighbours W <=> the quintuple T + {u_k, u_l} with the
      |W| sextuple extensions W (a "quintuple_multi" record).
All four are read off one graph, for one Mordell-Weil computation.  Scope: this is every
sextuple and every septuple containing T, and every almost-septuple (Q; x, y) with T inside
Q.  An almost-septuple that meets T in x (or y) is NOT a K4 minus an edge of this hub: its
other extension y does not extend T (xy + 1 is not a square), so it is not a vertex.  It
shows up only as the sextuple Q + x (Q + y), a K3.

Coverage.  The coset is enumerated by mw.TripleMW's ellipsoid enumerator (Fincke-Pohst on the
height pairing matrix H, every torsion translate t_P + 2E_tors, one point of each pair +-P).
If the rank is certified (A1) and the enumeration complete, every coset point with canonical
height hhat <= B on E_T is visited, under (A2) saturation (no index prime < Bsat; 2 by the
phi-rank) and (A3) PARI heights at 256 bits.  Then the hub lists EVERY object above whose
non-hub elements all have hhat <= B on E_T.  Otherwise (rank uncertified, or enumeration
incomplete) the result makes NO coverage claim; it still lists only exactly verified objects.
These are the semantics of extend.py (radius None and "NO COVERAGE CLAIM" when uncertified).
(A2) is also tested on every hub: R (below) is a rational point, so R not in <G, E_tors>
proves (A2) false, at any prime.  The hub then makes NO coverage claim and records why
("a2_violation"); the enumeration covered only a sub-coset.
With a point budget N the radius is chosen from the lattice-point count and then lowered, if
needed, to the largest radius at which at most N points are kept (points of equal height are
never split).

Pair test.  u = p_u/q_u, v = p_v/q_v in lowest terms (q > 0).  uv + 1 = Z/(q_u q_v)^2 with
Z = (p_u p_v + q_u q_v) q_u q_v, so uv + 1 is a rational square iff the integer Z is a perfect
square.  Filter: a perfect square is 0 or a quadratic residue modulo every prime l.  The C
sieve (hubsieve.c) keeps exactly the pairs with Z = 0 or a QR modulo each of ~48 odd primes
< 256, from residues r = p q^{-1} mod l (r = "infinity" when l | q: then l | Z, which PASSES).
It can only keep too much, never drop a true pair.  Every surviving pair is decided exactly:
Z >= 0 and gmpy2.is_square(Z).  Run-time soundness checks on every hub:
    * R-pairs.  R = (1/abc, rst/abc) lies in 2E(Q), and {x(P+R), x(P-R)} = {e_+, e_-}(T + {x(P)})
      are the regular quintuple extensions (research/P02_STRUCTURE.md section 1.2).  So every
      coset point P gives true pairs {x(P), x(P +- R)}.  They are predicted from the lattice
      coordinates alone (no sieve), and each must be a confirmed edge; the hub raises otherwise.
      The coordinates of R come from mw.coords (exact).  If they do not exist, R is not in
      <G, E_tors>: (A2) is violated, recorded, and the hub makes no coverage claim.  The check
      is skipped (and says so) only when T contains a zero square (a root r, s, t is 0: then R
      is 2-torsion);
    * a random sample of pairs is decided exactly and compared with the sieve.
Edges are reported as R-edges (the regular quintuples T + {x(P), x(P +- R)}) or "other".

Objects.  Each K3 / K4-minus-edge / K4 / quintuple_multi is assembled with T, re-verified by
BOTH repository verifiers (verifiers/p02_verify.py in process, verifiers/p02_verify.c in one
batch), canonicalised with corpus.py, compared with known.py and with the corpus stores, stored
in the per-hub JSON, and (unless --no-corpus) appended to the corpus stores with provenance
(source "hub").  A K4 is a SEPTUPLE CANDIDATE: it is saved with both verifiers' full output by
corpus.Corpus.save_septuple_candidate (results/P02/candidates/), also under --no-corpus, and
the run stops (exit 2).  --strict removes the zero squares (points x = -1/t, t in T, and edges
with uv = -1) from the graph in which K3, K4 minus an edge and quintuple_multi are sought, but
K4 are always sought in the full graph (0 counts as a square: the primary, literal convention
of the frozen statement), so a septuple with a zero square is never lost; it is flagged.

Commands (repository root; see HUB_README.md):
    python3 -m src.p02.hub one 243/560 1147/5040 7820/567 --height 20         # one hub
    python3 -m src.p02.hub one 243/560 1147/5040 7820/567 --points 50000 --json OUT.json
    python3 -m src.p02.hub select --out results/P02/hub/hubs_main.jsonl       # hub list
    nice -n 5 python3 -m src.p02.hub run --run-id main --hubs results/P02/hub/hubs_main.jsonl \\
        --points 50000 --hub-seconds 900 --budget-seconds 7200               # resumable driver
    python3 -m src.p02.hub run --run-id main --resume ...                     # after a restart
    python3 -m src.p02.hub status --run-id main
    python3 -m src.p02.hub bench --sizes 10000 50000 100000                   # throughput
Exit status: 0 ok; 1 error; 2 SEPTUPLE CANDIDATE accepted by both verifiers (saved); 3 usage.
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import json
import math
import os
import platform
import signal
import struct
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import gmpy2
import numpy as np

try:  # package import (python3 -m src.p02.hub, tests)
    from . import corpus as C
    from .mw import TripleMW, default_pari, json_float
except ImportError:  # pragma: no cover - direct script execution
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import corpus as C  # type: ignore
    from mw import TripleMW, default_pari, json_float  # type: ignore

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

REPO = Path(__file__).resolve().parents[2]
HUB_ROOT = REPO / "results" / "P02" / "hub"
CORPUS_ROOT = REPO / "results" / "P02"
SIEVE_SRC = REPO / "src" / "p02" / "hubsieve.c"
MINER_STATE = REPO / "results" / "P02" / "miner_state"
CODE_FILES = ("src/p02/hub.py", "src/p02/hubsieve.c", "src/p02/mw.py", "src/p02/corpus.py",
              "src/p02/known.py", "verifiers/p02_verify.py", "verifiers/p02_verify.c")
VERSION = "1.0"

def _code_hashes() -> Dict[str, Optional[str]]:
    out = {}
    for f in CODE_FILES:
        try:
            with open(REPO / f, "rb") as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
        except OSError:  # pragma: no cover
            out[f] = None
    return out


# SHA-256 of the code files as imported (= the code that runs, even if a file is edited later)
CODE_SHA256_AT_IMPORT = _code_hashes()

PRIME_POOL = tuple(p for p in range(3, 256) if all(p % d for d in range(2, int(p ** 0.5) + 1)))
DEFAULT_NPRIMES = 48
MAX_OTHER_LIST = 2000       # non-R edges listed per hub record (the production maximum is 7)
EXIT_OK, EXIT_ERROR, EXIT_SEPTUPLE, EXIT_USAGE = 0, 1, 2, 3
INF = float("inf")


# ============================================================================ small helpers
def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def fmt(x) -> str:
    return C.fmt(x)


def frac(p, q) -> Fraction:
    return Fraction(int(p), int(q))


def sha256_file(path) -> Optional[str]:
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def atomic_write_json(path: Path, obj, indent: Optional[int] = 1) -> None:
    data = json.dumps(obj, indent=indent, allow_nan=False, default=str).encode() + b"\n"
    C.atomic_write(Path(path), data)


def json_safe(obj):
    """Recursively replace +-inf / nan floats by strings ("inf", "-inf", "nan"): strict JSON."""
    if isinstance(obj, float):
        return json_float(obj)
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return obj


def hub_key(T: Sequence) -> str:
    """Canonical key of a triple up to sign ({a,b,c} and {-a,-b,-c} have the same curve)."""
    return C.key_of(T)


def hub_id(T: Sequence) -> str:
    return C.short_id(hub_key(T))


def _is_sq_q(q: Fraction) -> bool:
    return C.is_square_q(q)


def check_triple(T: Sequence, strict: bool = False) -> Tuple[Fraction, Fraction, Fraction]:
    xs = [C.to_fraction(v) if not isinstance(v, Fraction) else v for v in T]
    if len(xs) != 3:
        raise ValueError("a hub is a triple (3 rationals), got %d" % len(xs))
    if not C.is_diophantine(xs):
        raise ValueError("not a rational Diophantine triple: %s" % [fmt(x) for x in xs])
    if strict and any(u * w == -1 for u, w in combinations(xs, 2)):
        raise ValueError("strict mode needs a triple without zero squares")
    return tuple(xs)  # type: ignore


# ============================================================================ counting / radius
def unit_ball_volume(r: int) -> float:
    return math.pi ** (r / 2) / math.gamma(r / 2 + 1)


def estimated_count(mw: TripleMW, B: float) -> float:
    """Heuristic number of coset points (up to sign) with hhat <= B:
    |C| V_r B^{r/2} / (2^{r+1} sqrt(Reg))  (lattice p + 2Z^r of covolume 2^r in the H metric,
    |C| torsion translates, the sign symmetry halves the count; EXTEND_README.md)."""
    r = mw.r
    nC = len(mw.coset_torsion)
    if r == 0:
        return float(nC)
    return nC * unit_ball_volume(r) * B ** (r / 2) / (2 ** (r + 1) * math.sqrt(mw.regulator))


def radius_for_count(r: int, regulator: float, n_translates: int, N: float) -> float:
    """B with estimated_count = N (inverse of estimated_count); +inf for r = 0."""
    if r == 0:
        return INF
    return (N * 2 ** (r + 1) * math.sqrt(regulator) / (n_translates * unit_ball_volume(r))) ** (2.0 / r)


# ============================================================================ hub points
class HubPoints:
    """The x-values of the coset points of E_T enumerated for a hub (parallel lists).

    p[i]/q[i] (gmpy2 mpz, lowest terms, q > 0) is x(P_i) with P_i = sum v[i]_j G_j + torsion[t[i]]
    on mw's integral model, and h[i] = v^T H v = hhat(P_i).  Points with x = 0 (P = +-S), x in T,
    and repeated x (+-P at v = 0) are dropped and counted.
    """

    def __init__(self):
        self.p: List = []
        self.q: List = []
        self.v: List[Tuple[int, ...]] = []
        self.t: List[int] = []
        self.h: List[float] = []
        self.index: Dict[Tuple, int] = {}      # (p, q) -> i

    def __len__(self) -> int:
        return len(self.p)

    def x(self, i: int) -> Fraction:
        return frac(self.p[i], self.q[i])

    def append(self, p, q, v, t, h) -> None:
        self.index[(p, q)] = len(self.p)
        self.p.append(p)
        self.q.append(q)
        self.v.append(tuple(int(c) for c in v))
        self.t.append(int(t))
        self.h.append(float(h))

    def subset(self, keep: Sequence[int]) -> "HubPoints":
        out = HubPoints()
        for i in keep:
            out.append(self.p[i], self.q[i], self.v[i], self.t[i], self.h[i])
        return out


def _xpq(X, kn, kd):
    """x = X/k in lowest terms from a PARI t_INT/t_FRAC X and k = kn/kd (kn, kd coprime)."""
    num = gmpy2.mpz(int(X.numerator()))
    den = gmpy2.mpz(int(X.denominator()))
    if num == 0:
        return gmpy2.mpz(0), gmpy2.mpz(1)
    g1 = gmpy2.gcd(num, kn)
    g2 = gmpy2.gcd(den, kd)
    p = (num // g1) * (kd // g2)
    q = (den // g2) * (kn // g1)
    if q < 0:
        p, q = -p, -q
    return p, q


def zero_square_values(T: Sequence) -> set:
    """{(p, q)} (gmpy2, lowest terms) of the x = -1/t, t in T: t*x + 1 = 0, a zero square."""
    out = set()
    for z in T:
        w = -1 / Fraction(z)
        out.add((gmpy2.mpz(w.numerator), gmpy2.mpz(w.denominator)))
    return out


def enumerate_points(mw: TripleMW, B: float, max_points: Optional[int] = None,
                     check_every: int = 64) -> Tuple[HubPoints, dict]:
    """Every coset point of E_T with hhat <= B (mw's ellipsoid enumerator), as HubPoints.

    ``max_points`` bounds the number of enumerated points (a safety cap): if it is hit the
    result is incomplete (info["complete"] = False) and carries no coverage claim.  Every
    ``check_every``-th kept point is re-tested exactly against the 2-descent claim
    (ax+1, bx+1, cx+1 squares); a violation raises AssertionError.  Points x with t*x = -1
    for some t in T (zero squares) are kept and counted ("zero_square_points"); --strict
    removes them later, from the graph of the strict search only (run_hub).
    """
    k = Fraction(mw.k)
    kn, kd = gmpy2.mpz(k.numerator), gmpy2.mpz(k.denominator)
    Tvals = {(gmpy2.mpz(z.numerator), gmpy2.mpz(z.denominator)) for z in (mw.a, mw.b, mw.c)}
    zvals = zero_square_values((mw.a, mw.b, mw.c))   # x = -1/z for z in T: z*x + 1 = 0
    pts = HubPoints()
    info = {"B": float(B), "visited": 0, "origin": 0, "x_zero": 0, "x_in_T": [], "duplicates": 0,
            "zero_square_points": 0, "triple_checks": 0, "complete": True,
            "max_points": max_points}
    counter = {"points": 0}
    t0 = time.time()
    for T, v, ti in mw.enumerate_coset("ellipsoid", B, counter):
        if max_points is not None and counter["points"] > max_points:
            info["complete"] = False
            counter["points"] -= 1
            break
        if len(T) == 1:
            info["origin"] += 1
            continue
        p, q = _xpq(T[0], kn, kd)
        if p == 0:
            info["x_zero"] += 1
            continue
        if (p, q) in pts.index:
            info["duplicates"] += 1
            continue
        if (p, q) in Tvals:
            info["x_in_T"].append(fmt(frac(p, q)))
            continue
        if (p, q) in zvals:
            info["zero_square_points"] += 1
        if check_every and len(pts) % check_every == 0:
            info["triple_checks"] += 1
            if not mw.in_coset_by_squares(frac(p, q)):
                raise AssertionError("2-descent claim violated at v=%s t=%d" % (v, ti))
        pts.append(p, q, v, ti, mw.quad(v) if mw.r else 0.0)
    info["visited"] = counter["points"]
    info["seconds"] = time.time() - t0
    info["kept"] = len(pts)
    return pts, info


def collect_points(mw: TripleMW, height: Optional[float] = None, points: Optional[int] = None,
                   height_cap: Optional[float] = None, max_points: Optional[int] = None,
                   overshoot: float = 1.08) -> Tuple[HubPoints, dict]:
    """Hub points for a height bound ``height`` or a point budget ``points`` (exactly one).

    Budget mode: B is estimated from the lattice-point count (radius_for_count) for a target
    of min(overshoot * N, 0.9 * cap) points, capped by ``height_cap``; the ellipsoid of that
    radius is enumerated completely (safety cap = max_points, default 3N + 1000; if the cap
    is hit, B is lowered (always by a factor <= 0.95) towards the target count and the
    enumeration repeated, at most 4 enumerations in all); if more than N points were kept,
    only the points of height < h_(N+1) are kept (h_(N+1) = the (N+1)-th smallest height)
    and the claimed radius becomes min(B, h_(N+1) (1 - 1e-9)).  The margin covers the float
    error of v^T H v (relative ~1e-12 here): every coset point of true height <= the claimed
    radius is kept.
    Returns (points, info) with info["radius_region"] = the radius covered by the
    enumeration in the sub-coset P + 2<G, E_tors> (a lattice statement), and info["complete"].
    An incomplete enumeration (cap hit) covers no radius: radius_region is None, and
    info["B_enumerated"] is the B of the last (incomplete) enumeration.
    """
    if (height is None) == (points is None):
        raise ValueError("give exactly one of height (B) or points (N)")
    if max_points is not None and max_points < 1:
        raise ValueError("max_points must be >= 1")
    t0 = time.time()
    if mw.r == 0:
        pts, info = enumerate_points(mw, 0.0)
        info["radius_region"] = INF
        info["mode"] = "rank0"
        info["seconds_total"] = time.time() - t0
        return pts, info
    if height is not None:
        B = float(height)
        if not (math.isfinite(B) and B >= 0):
            raise ValueError("height must be finite and >= 0")
        pts, info = enumerate_points(mw, B, max_points=max_points)
        info["radius_region"] = B if info["complete"] else None
        info["B_enumerated"] = B
        info["mode"] = "height"
        info["seconds_total"] = time.time() - t0
        return pts, info
    N = int(points)
    if N < 1:
        raise ValueError("points must be >= 1")
    cap = max_points if max_points is not None else 3 * N + 1000
    target = min(overshoot * N, 0.9 * cap)
    B = radius_for_count(mw.r, mw.regulator, len(mw.coset_torsion), target)
    capped = False
    if height_cap is not None and B > height_cap:
        B, capped = float(height_cap), True
    attempts = []
    for attempt in range(4):
        pts, info = enumerate_points(mw, B, max_points=cap)
        attempts.append({"B": B, "visited": info["visited"], "kept": info["kept"],
                         "complete": info["complete"], "seconds": info["seconds"]})
        if info["complete"] or attempt == 3:
            break
        # the count at B exceeds the cap (> target): shrink B towards the target count and
        # retry; the factor is < 0.95 by construction, clamped for safety
        B *= min(0.95, (target / max(info["visited"], 1)) ** (2.0 / mw.r) * 0.95)
    info["attempts"] = attempts
    info["mode"] = "points"
    info["N_target"] = N
    info["target_count"] = target
    info["height_capped"] = capped
    info["B_enumerated"] = B               # the B of the last enumeration (attempts[-1])
    radius = B if info["complete"] else None
    if info["complete"] and len(pts) > N:
        order = sorted(range(len(pts)), key=lambda i: pts.h[i])
        hN1 = pts.h[order[N]]
        keep = [i for i in order if pts.h[i] < hN1]
        keep.sort()
        info["truncated_from"] = len(pts)
        pts = pts.subset(keep)
        radius = min(B, hN1 * (1 - 1e-9))
        info["kept"] = len(pts)
    info["radius_region"] = radius
    info["seconds_total"] = time.time() - t0
    return pts, info


# ============================================================================ residues
def _prime_chunks(primes: Sequence[int]) -> List[Tuple[int, List[int]]]:
    out, cur, M = [], [], 1
    for l in primes:
        if M * l >= 2 ** 62:
            out.append((M, cur))
            cur, M = [], 1
        cur.append(l)
        M *= l
    if cur:
        out.append((M, cur))
    return out


def residue_table(ps: Sequence, qs: Sequence, primes: Sequence[int]) -> np.ndarray:
    """uint8 array (N, K): r = p q^{-1} mod l in [0, l-1], or l when l | q ("infinity")."""
    N, K = len(ps), len(primes)
    res = np.zeros((N, K), dtype=np.uint8)
    col = {l: k for k, l in enumerate(primes)}
    for M, plist in _prime_chunks(primes):
        Mz = gmpy2.mpz(M)
        pm = np.fromiter((int(gmpy2.f_mod(p, Mz)) for p in ps), dtype=np.uint64, count=N)
        qm = np.fromiter((int(gmpy2.f_mod(q, Mz)) for q in qs), dtype=np.uint64, count=N)
        for l in plist:
            rp = (pm % np.uint64(l)).astype(np.int64)
            rq = (qm % np.uint64(l)).astype(np.int64)
            inv = np.zeros(l, dtype=np.int64)
            for z in range(1, l):
                inv[z] = pow(z, -1, l)
            r = (rp * inv[rq]) % l
            r[rq == 0] = l
            res[:, col[l]] = r.astype(np.uint8)
    return res


def qr_table(l: int) -> np.ndarray:
    t = np.zeros(l, dtype=bool)
    t[(np.arange(l, dtype=np.int64) ** 2) % l] = True
    return t


def pass_prime(ru: np.ndarray, rv: np.ndarray, l: int, qr: Optional[np.ndarray] = None) -> np.ndarray:
    """The sieve's rule at one prime (vectorised): infinity passes; else r_u r_v + 1 QR or 0."""
    qr = qr_table(l) if qr is None else qr
    ru = ru.astype(np.int64)
    rv = rv.astype(np.int64)
    inf = (ru == l) | (rv == l)
    z = (np.where(inf, 0, ru) * np.where(inf, 0, rv) + 1) % l
    return inf | qr[z]


def choose_primes(res_pool: np.ndarray, pool: Sequence[int], nprimes: int = DEFAULT_NPRIMES,
                  sample: int = 20000, seed: int = 1) -> Tuple[List[int], Dict[int, float]]:
    """The ``nprimes`` most selective primes of the pool, most selective first.

    The pass rate of each prime is measured on ``sample`` random pairs of distinct points
    (deterministic seed).  Ordering only changes speed: every prime is a sound filter.
    """
    N = res_pool.shape[0]
    rates: Dict[int, float] = {}
    if N >= 2:
        rng = np.random.default_rng(seed)
        i = rng.integers(0, N, size=sample)
        j = rng.integers(0, N, size=sample)
        m = i != j
        i, j = i[m], j[m]
        for k, l in enumerate(pool):
            rates[l] = float(pass_prime(res_pool[i, k], res_pool[j, k], l).mean()) if len(i) else 1.0
    else:
        rates = {l: 1.0 for l in pool}
    order = sorted(pool, key=lambda l: (rates[l], l))
    return order[:nprimes], rates


# ============================================================================ child processes
def die_with_parent_preexec():
    """A ``preexec_fn`` that makes the child get SIGKILL when its parent dies (Linux
    prctl(PR_SET_PDEATHSIG)), or None where that is unavailable.  The child exits at once if
    the parent is already gone when the request takes effect (no race).  Used for the hub
    processes of the driver and for hubsieve: no helper outlives the process that waits for it
    (driver killed with SIGKILL, OOM), so the per-hub timeout and the process budget hold.
    The function runs in the forked child before exec and makes two system calls only
    (prctl, getppid), so the idle numpy/OpenBLAS threads of the parent cannot block it."""
    if not sys.platform.startswith("linux"):
        return None
    try:
        import ctypes
        prctl = ctypes.CDLL(None, use_errno=True).prctl
    except (OSError, AttributeError):  # pragma: no cover - no libc / no prctl
        return None
    parent = os.getpid()
    sigkill = int(signal.SIGKILL)

    def preexec():
        prctl(1, sigkill, 0, 0, 0)          # 1 = PR_SET_PDEATHSIG
        if os.getppid() != parent:          # the parent died before the request took effect
            os._exit(1)
    return preexec


# ============================================================================ the C sieve
_SIEVE_BIN: Optional[str] = None
# Portable flags: no -march=native, so a cached binary runs on every CPU of the architecture
# (a VM restored on another host type must not die with SIGILL).  -march=native was measured
# to give no speed-up: the scan is bound by memory and by the early exit, not by the ISA.
SIEVE_CFLAGS = ("-O2", "-std=gnu99", "-pthread")


def sieve_binary() -> str:
    """Path of the compiled hubsieve, built on first use into $TMPDIR as
    p02_hubsieve_<sha16>, where sha16 is the SHA-256 prefix of (hubsieve.c, the compiler
    flags SIEVE_CFLAGS, the machine architecture).  A new build must pass ``--selftest``
    before it is used.  P02_HUBSIEVE overrides the path."""
    global _SIEVE_BIN
    if _SIEVE_BIN is not None and os.access(_SIEVE_BIN, os.X_OK):
        return _SIEVE_BIN
    env = os.environ.get("P02_HUBSIEVE")
    if env:
        if not os.access(env, os.X_OK):
            raise RuntimeError("P02_HUBSIEVE=%s is not executable" % env)
        _SIEVE_BIN = env
        return env
    try:
        src = SIEVE_SRC.read_bytes()
    except OSError:
        raise RuntimeError("cannot read %s" % SIEVE_SRC) from None
    tag = hashlib.sha256(src + b"\0" + " ".join(SIEVE_CFLAGS).encode() + b"\0"
                         + platform.machine().encode()).hexdigest()[:16]
    path = os.path.join(tempfile.gettempdir(), "p02_hubsieve_%s" % tag)
    if not os.access(path, os.X_OK):
        tmp = "%s.build.%d" % (path, os.getpid())
        p = subprocess.run(["gcc", *SIEVE_CFLAGS, "-o", tmp, str(SIEVE_SRC)],
                           capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            raise RuntimeError("building hubsieve failed: %s" % p.stderr[-2000:])
        st = subprocess.run([tmp, "--selftest"], capture_output=True, text=True, timeout=600)
        if st.returncode != 0 or '"failures": 0' not in st.stdout:
            os.unlink(tmp)
            raise RuntimeError("the new hubsieve build failed its self-test (exit %d): %s"
                               % (st.returncode, (st.stdout + st.stderr)[-2000:]))
        os.replace(tmp, path)
    _SIEVE_BIN = path
    return path


def run_sieve(res: np.ndarray, primes: Sequence[int], threads: int = 1,
              binary: Optional[str] = None, block_words: Optional[int] = None) -> Tuple[np.ndarray, dict]:
    """All pairs i < j passing the QR test at every prime (C sieve).  Returns (pairs (M, 2)
    uint32 sorted, summary dict).  res is (N, K) uint8 with columns in the order of primes."""
    N, K = res.shape
    if K != len(primes):
        raise ValueError("residue table has %d columns for %d primes" % (K, len(primes)))
    if N < 2:
        return np.zeros((0, 2), dtype=np.uint32), {"N": N, "K": K, "survivors": 0,
                                                    "pairs_total": 0, "seconds_scan": 0.0,
                                                    "seconds_build": 0.0}
    binary = binary or sieve_binary()
    with tempfile.TemporaryDirectory(prefix="p02hub_") as td:
        fin, fout = os.path.join(td, "in.bin"), os.path.join(td, "out.bin")
        with open(fin, "wb") as fh:
            fh.write(b"P02HUBR1" + struct.pack("<II", N, K) + struct.pack("<%dI" % K, *[int(l) for l in primes]))
            fh.write(np.ascontiguousarray(res, dtype=np.uint8).tobytes())
        cmd = [binary, fin, fout, "--threads", str(int(threads))]
        if block_words:
            cmd += ["--block-words", str(int(block_words))]
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True, preexec_fn=die_with_parent_preexec())
        wall = time.time() - t0
        if p.returncode != 0:
            raise RuntimeError("hubsieve failed (exit %d): %s" % (p.returncode, p.stderr[-2000:]))
        summary = None
        for line in p.stdout.splitlines():
            if line.startswith("HUBSIEVE_SUMMARY "):
                summary = json.loads(line[len("HUBSIEVE_SUMMARY "):])
        if summary is None:
            raise RuntimeError("hubsieve printed no summary")
        with open(fout, "rb") as fh:
            data = fh.read()
    if data[:8] != b"P02HUBP1":
        raise RuntimeError("hubsieve output: bad magic")
    M = struct.unpack("<Q", data[8:16])[0]
    if len(data) != 16 + 8 * M:
        raise RuntimeError("hubsieve output: wrong length")
    pairs = np.frombuffer(data, dtype="<u4", offset=16).reshape(M, 2).astype(np.uint32)
    if M and not (np.all(pairs[:, 0] < pairs[:, 1]) and int(pairs[:, 1].max()) < N):
        raise RuntimeError("hubsieve output: invalid pair")
    summary["wall_seconds"] = wall
    return pairs, summary


def sieve_python(res: np.ndarray, primes: Sequence[int]) -> np.ndarray:
    """Reference implementation of the sieve rule in numpy (O(N^2 K); tests and tiny hubs)."""
    N = res.shape[0]
    out = []
    qrs = [qr_table(l) for l in primes]
    for i in range(N - 1):
        j = np.arange(i + 1, N)
        ok = np.ones(len(j), dtype=bool)
        for k, l in enumerate(primes):
            ok &= pass_prime(np.full(len(j), res[i, k]), res[j, k], l, qrs[k])
            if not ok.any():
                break
        for jj in j[ok]:
            out.append((i, int(jj)))
    return np.array(out, dtype=np.uint32).reshape(-1, 2)


# ============================================================================ exact tests
def pair_Z(pu, qu, pv, qv):
    """(n, Z) with uv + 1 = n/(q_u q_v) and Z = n q_u q_v (uv+1 square <=> Z a perfect square)."""
    n = pu * pv + qu * qv
    return n, n * qu * qv


def confirm_pairs(pairs: np.ndarray, pts: HubPoints) -> List[Tuple[int, int, bool]]:
    """Exact decision of every candidate pair: (i, j, zero_square) for uv+1 a rational square."""
    out = []
    P, Qd = pts.p, pts.q
    for i, j in pairs.tolist():
        n, Z = pair_Z(P[i], Qd[i], P[j], Qd[j])
        if n >= 0 and gmpy2.is_square(Z):
            out.append((i, j, n == 0))
    return out


def exact_pair(pts: HubPoints, i: int, j: int) -> bool:
    n, Z = pair_Z(pts.p[i], pts.q[i], pts.p[j], pts.q[j])
    return n >= 0 and bool(gmpy2.is_square(Z))


# ============================================================================ lattice structure
def torsion_tables(mw: TripleMW) -> Tuple[List[List[int]], List[int]]:
    """add[i][j], neg[i]: the torsion group law on mw.torsion indices (exact, PARI)."""
    pari, E = mw.pari, mw.E
    keys = {str(T): i for i, T in enumerate(mw.torsion)}
    n = len(mw.torsion)
    add = [[keys[str(pari.elladd(E, mw.torsion[i], mw.torsion[j]))] for j in range(n)] for i in range(n)]
    neg = [keys[str(pari.ellneg(E, mw.torsion[i]))] for i in range(n)]
    return add, neg


def canon_key(v: Sequence[int], t: int, neg: Sequence[int]) -> Tuple[Tuple[int, ...], int]:
    """Key of the pair {P, -P} for P = sum v_i G_i + torsion[t]: the representative the
    enumerator visits (first nonzero of v_r, ..., v_1 positive), and min(t, -t) at v = 0."""
    for c in reversed(v):
        if c > 0:
            return tuple(v), t
        if c < 0:
            return tuple(-x for x in v), neg[t]
    return tuple(v), min(t, neg[t])


class A2Violation(Exception):
    """A rational point of E_T that is not in <G, E_tors>: the generators and the torsion do
    not generate E(Q), i.e. assumption (A2) is false (at some prime, possibly >= Bsat), and
    the enumeration covered only the sub-coset P + 2<G, E_tors>.  Deliberately not a
    ValueError, so that it can never be taken for the zero-square skip of the R-pair check."""


R_SKIP_ZERO_SQUARE = "zero square inside the hub (a root of ab+1, ac+1, bc+1 is 0): R is 2-torsion, no R-pair check"


def r_point(mw: TripleMW):
    """R = (1/abc, rst/abc) on E_T, i.e. (X, Y) = (D^2, D^3 rst) on mw's model (r, s, t >= 0 the
    roots of ab+1, ac+1, bc+1).  R lies in 2E(Q) (STRUCTURE.md section 1.2).  Returns None,
    explicitly, if a root is 0 (a zero square inside T: R is then 2-torsion); the R-pair check
    is skipped in that case only."""
    a, b, c = mw.a, mw.b, mw.c
    roots = []
    for u, w in ((a, b), (a, c), (b, c)):
        z = u * w + 1
        if z < 0 or not _is_sq_q(z):
            raise AssertionError("hub is not a Diophantine triple")
        roots.append(Fraction(math.isqrt(z.numerator), math.isqrt(z.denominator)))
    if 0 in roots:
        return None
    D = mw.D
    X = Fraction(D * D)
    Y = Fraction(D ** 3) * roots[0] * roots[1] * roots[2]
    if Y.denominator != 1:
        raise AssertionError("R not integral on the model")
    pari = mw.pari
    R = pari([pari(int(X)), pari(int(Y))])
    if not pari.ellisoncurve(mw.E, R):
        raise AssertionError("R = (D^2, D^3 rst) is not on the curve")
    return R


def r_pairs(mw: TripleMW, pts: HubPoints) -> Tuple[set, dict]:
    """Every pair {x(P), x(P +- R)} with both ends among the hub points, from the lattice
    coordinates only (no arithmetic on x).  Returns (set of (i, j) with i < j, info).

    info["skipped"] is set only for a zero square inside T (r_point returns None).  If R has
    no coordinates (mw.coords raises ValueError: R - sum rho_i G_i is not torsion for any
    integral rho), R is a rational point outside <G, E_tors> and A2Violation is raised.
    Otherwise info["R_in_lattice"] is True: a rational point not built from G was found in
    <G, E_tors> (exactly), a consistency witness for (A2), not a proof of it."""
    info = {"R_coords": None, "R_torsion_index": None}
    R = r_point(mw)
    if R is None:
        info["skipped"] = R_SKIP_ZERO_SQUARE
        return set(), info
    try:
        rho, tR = mw.coords(R)
    except ValueError as ex:
        raise A2Violation("R = (1/abc, rst/abc), a rational point, is not in <G, E_tors> (%s): the "
                          "generators and the torsion do not generate E(Q), so (A2) is false and the "
                          "enumeration covered only the sub-coset P + 2<G, E_tors>" % ex) from None
    info["R_coords"], info["R_torsion_index"] = list(rho), tR
    info["R_in_lattice"] = True
    info["R_height"] = mw.height(R)
    add, neg = torsion_tables(mw)
    idx = {canon_key(pts.v[i], pts.t[i], neg): i for i in range(len(pts))}
    out = set()
    for i in range(len(pts)):
        v, t = pts.v[i], pts.t[i]
        for sgn in (1, -1):
            w = tuple(v[j] + sgn * rho[j] for j in range(len(v)))
            tt = add[t][tR if sgn > 0 else neg[tR]]
            j = idx.get(canon_key(w, tt, neg))
            if j is not None and j != i:
                out.add((min(i, j), max(i, j)))
    return out, info


# ============================================================================ graph search
def graph_objects(n: int, edges: Iterable[Tuple[int, int]], max_common: int = 5000) -> dict:
    """K3, K4 minus one edge, K4 and edges with >= 3 common neighbours (index form)."""
    adj: List[set] = [set() for _ in range(n)]
    E = []
    for i, j in edges:
        if i == j:
            continue
        i, j = min(i, j), max(i, j)
        if j in adj[i]:
            continue
        adj[i].add(j)
        adj[j].add(i)
        E.append((i, j))
    E.sort()
    tri, k4e, k4, multi = [], [], set(), []
    for k, l in E:
        W = adj[k] & adj[l]
        if not W:
            continue
        if len(W) > max_common:
            raise RuntimeError("edge %s has %d common neighbours (> max_common)" % ((k, l), len(W)))
        Ws = sorted(W)
        for w in Ws:
            if w > l:
                tri.append((k, l, w))
        for a, b in combinations(Ws, 2):
            if b in adj[a]:
                k4.add(tuple(sorted((a, b, k, l))))
            else:
                k4e.append({"spine": (k, l), "missing": (a, b)})
        if len(Ws) >= 3:
            multi.append({"edge": (k, l), "common": Ws})
    deg = [len(s) for s in adj]
    hist: Dict[int, int] = {}
    for d in deg:
        hist[d] = hist.get(d, 0) + 1
    return {"triangles": tri, "k4_minus_edge": k4e, "k4": sorted(k4), "multi": multi,
            "degree_histogram": {str(d): hist[d] for d in sorted(hist)}, "degrees": deg,
            "n_edges": len(E), "adj": adj}


def hub_graphs(n: int, edges: Sequence[Tuple[int, int, bool]], zero_square_points: Iterable[int],
               strict: bool, max_common: int = 5000) -> dict:
    """The graph objects of a hub (graph_objects), with the zero-square rule of --strict.

    ``edges``: (i, j, zero_square) for every compatible pair; ``zero_square_points``: the
    indices of the points x = -1/t, t in T.  Default: one graph on all edges (0 = 0^2 counts:
    the primary, literal convention).  --strict: K3, K4 minus an edge and quintuple_multi are
    read off the strict graph (no zero-square edge, no zero-square point), but K4 are always
    read off the full graph, so a septuple that has a zero square (a septuple under the primary
    convention; under --strict a 7-set failing only at its zero-square pairs) is never lost.
    A strict K4 minus the edge {x, y} with xy + 1 = 0 is such a K4: it is listed as a K4 only.
    """
    full = graph_objects(n, [(i, j) for i, j, _ in edges], max_common)
    if not strict:
        return full
    zp = set(zero_square_points)
    sedges = [(i, j) for i, j, zs in edges if not zs and i not in zp and j not in zp]
    g = graph_objects(n, sedges, max_common)
    k4e = [o for o in g["k4_minus_edge"] if o["missing"][1] not in full["adj"][o["missing"][0]]]
    g["strict"] = {"zero_square_points": len(zp), "zero_square_edges": sum(1 for e in edges if e[2]),
                   "strict_graph_edges": g["n_edges"], "full_graph_edges": full["n_edges"],
                   "K4_strict_graph": len(g["k4"]), "K4_full_graph": len(full["k4"]),
                   "K4_minus_edge_that_are_zero_square_K4": len(g["k4_minus_edge"]) - len(k4e)}
    g["k4_minus_edge"] = k4e
    g["k4"] = full["k4"]
    return g


# ============================================================================ verification
def _expect_accept(m):
    return {"kind": "accept", "m": m}


def _expect_reject(m, pairs):
    return {"kind": "reject_only", "m": m, "pairs": pairs}


def verify_objects(objs: List[dict]) -> None:
    """Run both verifiers on every certificate of every object (in place: obj["verification"])."""
    certs, owners = [], []
    for oi, o in enumerate(objs):
        for elems, exp in o["_certs"]:
            certs.append((elems, exp))
            owners.append(oi)
    if not certs:
        return
    b = C.verify_c_batch([c[0] for c in certs])
    per: Dict[int, dict] = {}
    for (elems, exp), sb, oi in zip(certs, b, owners):
        sa = C.verify_py(elems)
        d = per.setdefault(oi, {"certificates": 0, "A_ok": 0, "B_ok": 0, "A_verdicts": {},
                                "B_verdicts": {}, "zero_square": False, "A_summary": None,
                                "B_summary": None})
        d["certificates"] += 1
        d["A_ok"] += C.meets(sa, exp)
        d["B_ok"] += C.meets(sb, exp)
        d["A_verdicts"][sa.get("verdict")] = d["A_verdicts"].get(sa.get("verdict"), 0) + 1
        d["B_verdicts"][sb.get("verdict")] = d["B_verdicts"].get(sb.get("verdict"), 0) + 1
        d["zero_square"] |= bool(sa.get("zero_square_list") or sb.get("zero_square_list"))
        if d["certificates"] == 1:
            d["A_summary"], d["B_summary"] = sa, sb
    for oi, o in enumerate(objs):
        d = per[oi]
        d["ok"] = d["A_ok"] == d["certificates"] and d["B_ok"] == d["certificates"]
        o["verification"] = d


# ============================================================================ one hub
class HubResult:
    """Everything a hub run produced; ``as_json()`` is the per-hub record."""

    def __init__(self, T, mw, pts, enum_info, params):
        self.T = T
        self.mw = mw
        self.pts = pts
        self.enum = enum_info
        self.params = params
        self.sieve: dict = {}
        self.edges: List[Tuple[int, int, bool]] = []
        self.graph: dict = {}
        self.objects: Dict[str, List[dict]] = {"sextuples": [], "almost_septuples": [],
                                               "septuples": [], "quintuples_multi": []}
        self.checks: dict = {}
        self.timing: dict = {}
        self.corpus: dict = {}
        self.started_utc = utc_now()
        # set by run_hub when the R-check proves (A2) false (r_pairs raised A2Violation)
        self.a2_violation: Optional[str] = None
        self.novelty: dict = {}             # the corpus root and run id of novelty_annotate

    # ---------------------------------------------------------------- coverage
    @property
    def complete(self) -> bool:
        return bool(self.enum.get("complete"))

    @property
    def certified(self) -> bool:
        return bool(self.mw.rank_certified and self.complete and self.a2_violation is None)

    @property
    def radius(self) -> Optional[float]:
        return self.enum.get("radius_region") if self.certified else None

    def assumptions(self) -> List[str]:
        mw = self.mw
        if self.a2_violation is not None:
            a2 = "(A2) VIOLATED: %s; no completeness claim" % self.a2_violation
        else:
            a2 = ("(A2) generators + torsion generate E(Q): proven at primes < %d by ellsaturation (and "
                  "at p = 2 by the phi-rank %d = r + 2); primes >= %d dividing the index are not excluded"
                  % (mw.saturation_bound, mw.phi_rank, mw.saturation_bound))
            if (self.checks.get("R_pairs") or {}).get("R_in_lattice"):
                a2 += ("; consistency witness: R = (1/abc, rst/abc), a rational point, lies in "
                       "<G, E_tors> (exact)")
        out = ["(A1) rank certified: %d independent points, rank upper bound %d%s"
               % (mw.r, mw.rank_upper, "" if not mw.points_added else
                  " (points added to ellrank's: %s)" % ", ".join(mw.points_added))
               if mw.rank_certified else
               "RANK UNCERTIFIED: %d independent points, rank bounds [%d, %d]; no completeness claim"
               % (mw.r, mw.rank_lower, mw.rank_upper),
               a2,
               "(A3) PARI canonical heights accurate at 256 bits; radii shrunk by 1e-9",
               "(A4) pair sieve: a necessary condition (a perfect square is 0 or a QR modulo every "
               "prime; l | q_u q_v passes), so it drops no compatible pair; the implementation is "
               "checked at run time on every R-pair and on a random sample of pairs (this record's "
               "'checks'), and every kept pair is decided exactly (gmpy2.is_square)"]
        if not self.complete:
            out.append("ENUMERATION INCOMPLETE (safety cap max_points=%s hit); no completeness claim"
                       % self.enum.get("max_points"))
        return out

    def coverage_statement(self) -> str:
        curve = "E_{%s,%s,%s}" % tuple(fmt(x) for x in self.T)
        if not self.certified:
            why = []
            if not self.mw.rank_certified:
                why.append("rank not certified: %d independent points, rank bounds [%d, %d]"
                           % (self.mw.r, self.mw.rank_lower, self.mw.rank_upper))
            if not self.complete:
                why.append("enumeration incomplete")
            if self.a2_violation is not None:
                why.append("(A2) violated: R = (1/abc, rst/abc) is a rational point outside <G, E_tors>, "
                           "so the enumeration covered only a sub-coset")
            return ("NO COVERAGE CLAIM (%s). The %d points and %d edges listed are verified exactly, "
                    "but other coset points of %s may exist at any height, so objects through the hub "
                    "may be missing." % ("; ".join(why), len(self.pts), len(self.edges), curve))
        strict = ""
        if self.params.get("strict"):
            strict = (" (--strict: sextuples, almost-septuples and quintuple_multi are listed only "
                      "without zero squares; septuples are sought with 0 counted as a square, the "
                      "primary convention, and a zero square is flagged)")
        if self.radius == INF:
            return ("Every x != 0, x not in T, with T u {x} Diophantine (0 accepted as a square) is among "
                    "the %d hub points: rank %s(Q) = 0 is certified, so the coset is finite and was "
                    "visited completely. Hence every sextuple and every septuple containing T, and every "
                    "almost-septuple (Q; x, y) with T inside Q, is listed (K3, K4, K4 minus the edge "
                    "{x, y})%s. An almost-septuple that meets T in x or y appears only as the sextuple "
                    "Q + x or Q + y." % (len(self.pts), curve, strict))
        return ("Every x != 0, x not in T, with T u {x} Diophantine (0 accepted as a square), whose point "
                "on %s has canonical height hhat <= %.6f, is among the %d hub points. Hence every "
                "sextuple T u {u,v,w}, almost-septuple (T u {u,v}; x, y) and septuple T u {u1,..,u4} "
                "whose non-hub elements all have hhat <= %.6f on %s is listed (as a K3, a K4 minus an "
                "edge, a K4)%s, under assumptions (A1)-(A4)."
                % (curve, self.radius, len(self.pts), self.radius, curve, strict))

    # ---------------------------------------------------------------- JSON
    def point_json(self, i: int) -> dict:
        return {"i": i, "x": fmt(self.pts.x(i)), "v": list(self.pts.v[i]), "t": self.pts.t[i],
                "height": self.pts.h[i]}

    def as_json(self) -> dict:
        mw = self.mw
        md = mw.metadata()
        g = self.graph
        other = [e for e in self.edges if (e[0], e[1]) not in self.checks.get("_rset", set())]
        max_other = self.params.get("max_other", MAX_OTHER_LIST)
        rr = self.enum.get("radius_region")
        d = {
            "type": "hub_result", "version": VERSION,
            "hub": [fmt(x) for x in self.T], "hub_key": hub_key(self.T), "hub_id": hub_id(self.T),
            "params": self.params,
            "curve": md,
            "rank": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper],
            "rank_certified": mw.rank_certified, "regulator": mw.regulator,
            "torsion_structure": mw.torsion_structure,
            "torsion_translates": len(mw.coset_torsion),
            "saturation_bound": mw.saturation_bound, "phi_rank": mw.phi_rank,
            "enumeration": {k: v for k, v in self.enum.items() if not k.startswith("_")},
            "n_points": len(self.pts),
            "max_point_height": max(self.pts.h) if len(self.pts) else 0.0,
            "estimated_count_at_radius": (estimated_count(mw, rr)
                                          if mw.r and rr is not None and math.isfinite(rr) else None),
            "complete": self.complete,
            "certified": self.certified,
            "a2_violation": self.a2_violation,
            "coverage_radius": json_float(self.radius),
            "region_radius": json_float(rr),
            "coverage_statement": self.coverage_statement(),
            "assumptions": self.assumptions(),
            "sieve": self.sieve,
            "edges": {
                "n": len(self.edges),
                "zero_square": sum(1 for e in self.edges if e[2]),
                "R_edges": len(self.edges) - len(other),
                "other": len(other),
                # every non-R edge (a quintuple T + {u, v} that is not regular through T) up to
                # max_other (default 2000; production maximum 7 per hub); analyze_runs.py
                # reports hubs whose list is truncated
                "other_list": [{"i": i, "j": j, "zero_square": zs,
                                "u": self.point_json(i), "v": self.point_json(j)}
                               for i, j, zs in other[:max_other]],
                "other_list_truncated": len(other) > max_other,
            },
            "degree_histogram": g.get("degree_histogram"),
            "high_degree_vertices": [
                {"point": self.point_json(i), "degree": dg,
                 "neighbours": [fmt(self.pts.x(j)) for j in sorted(g["adj"][i])]}
                for i, dg in enumerate(g.get("degrees", [])) if dg >= self.params.get("high_degree", 4)
            ][:self.params.get("max_list", 200)],
            "counts": {"K3": len(g.get("triangles", [])), "K4_minus_edge": len(g.get("k4_minus_edge", [])),
                       "K4": len(g.get("k4", [])), "quintuple_multi": len(g.get("multi", []))},
            "objects": {k: [{kk: vv for kk, vv in o.items() if not kk.startswith("_")} for o in v]
                        for k, v in self.objects.items()},
            "checks": {k: v for k, v in self.checks.items() if not k.startswith("_")},
            "novelty": self.novelty,
            "corpus": self.corpus,
            "timing": self.timing,
            "started_utc": self.started_utc,
            "finished_utc": utc_now(),
            "provenance": provenance(),
        }
        if g.get("strict") is not None:
            d["strict_search"] = g["strict"]
        return json_safe(d)


_PROV: Optional[dict] = None


def provenance() -> dict:
    global _PROV
    if _PROV is None:
        head = C._git("rev-parse", "HEAD")
        status = C._git("status", "--porcelain", "-z", "--", *CODE_FILES)
        try:
            from importlib.metadata import version
            cyp = version("cypari2")
        except Exception:  # pragma: no cover
            cyp = None
        try:
            pv = str(default_pari()("version()"))
        except Exception:  # pragma: no cover
            pv = None
        _PROV = {"git_commit": None if head is None else head.strip(),
                 "code_files_modified_since_commit": None if status is None else C.porcelain_z_paths(status),
                 "code_sha256": {f: (h or "")[:16] for f, h in CODE_SHA256_AT_IMPORT.items()},
                 "argv": list(sys.argv), "python": sys.version.split()[0], "pari": pv, "cypari2": cyp,
                 "gmpy2": str(gmpy2.version()), "numpy": np.__version__,
                 "host": platform.node(), "pid": os.getpid()}
    return dict(_PROV)


def archive_code(root: Path = HUB_ROOT) -> Dict[str, str]:
    """Copy this tool's code files to <root>/code_archive/<sha16>/<path> (once per hash).
    A file whose content no longer matches its hash at import (edited since) is skipped."""
    out = {}
    for f in CODE_FILES:
        try:
            data = (REPO / f).read_bytes()
        except OSError:
            continue
        sha = hashlib.sha256(data).hexdigest()
        if CODE_SHA256_AT_IMPORT.get(f) not in (None, sha):
            out[f] = "not archived: edited since import"
            continue
        sha = sha[:16]
        dest = Path(root) / "code_archive" / sha / f
        if not dest.exists():
            C.atomic_write(dest, data)
        out[f] = str(dest.relative_to(root))
    return out


def build_mw(T, pari=None, saturation_bound: int = 1000, rand_seed: int = 1, max_effort: int = 3,
             isogeny_search: bool = True, extra_x: Sequence = ()) -> TripleMW:
    """TripleMW of the hub (mw.py; the rank certification is mw.py's, not reimplemented)."""
    a, b, c = T
    return TripleMW(a, b, c, pari=pari if pari is not None else default_pari(),
                    saturation_bound=saturation_bound, extra_x=extra_x, rand_seed=rand_seed,
                    max_effort=max_effort, isogeny_search=isogeny_search)


def run_hub(T: Sequence, height: Optional[float] = None, points: Optional[int] = None,
            height_cap: Optional[float] = None, mw: Optional[TripleMW] = None, pari=None,
            strict: bool = False, threads: int = 1, nprimes: int = DEFAULT_NPRIMES,
            sample_pairs: int = 20000, saturation_bound: int = 1000, rand_seed: int = 1,
            max_effort: int = 3, isogeny_search: bool = True, extra_x: Sequence = (),
            max_points: Optional[int] = None, verify: bool = True, sieve: str = "c",
            max_list: int = 200, max_other: int = MAX_OTHER_LIST, max_objects: int = 2000,
            corpus_root: Path = CORPUS_ROOT, own_run_id: Optional[str] = None, log=None) -> HubResult:
    """The hub search on T (module docstring).  Exactly one of ``height`` (B) / ``points`` (N).

    Nothing is written anywhere; see process_hub() for storage (per-hub JSON, corpus).
    ``sieve``: "c" (hubsieve), "python" (numpy reference; small N only) or "none" (every pair
    is tested exactly; small N only).  ``max_objects``: at most this many objects of each
    kind are assembled, verified and stored, the ones of lowest height first (a curve on
    which R has order 3 has a DKMS 3-cycle, i.e. a K3 of R-edges, through every point); the
    counts in "counts" are always complete, and "objects_omitted" says how many were left out.
    Septuple candidates (K4) are never omitted.  ``max_list`` bounds the high-degree vertices
    listed, ``max_other`` the non-R edges listed.  Novelty ("in_corpus") is decided against
    the corpus stores under ``corpus_root``; records there whose provenance.run_id is
    ``own_run_id`` were written by an earlier attempt of this same hub run (a restart) and
    do not count as "in the corpus before" (novelty_annotate).
    """
    log = log or (lambda s: None)
    T = check_triple(T, strict=strict)
    t_all = time.time()
    params = {"height": height, "points": points, "height_cap": height_cap, "strict": strict,
              "threads": threads, "nprimes": nprimes, "sample_pairs": sample_pairs,
              "saturation_bound": saturation_bound, "rand_seed": rand_seed, "max_effort": max_effort,
              "isogeny_search": isogeny_search, "extra_x": [fmt(x) for x in extra_x],
              "max_points": max_points, "sieve": sieve, "max_list": max_list, "max_other": max_other,
              "high_degree": 4, "max_objects": max_objects}
    t0 = time.time()
    if mw is None:
        mw = build_mw(T, pari=pari, saturation_bound=saturation_bound, rand_seed=rand_seed,
                      max_effort=max_effort, isogeny_search=isogeny_search, extra_x=extra_x)
    elif {mw.a, mw.b, mw.c} != set(T):
        raise ValueError("mw does not belong to the hub")
    t_mw = time.time() - t0
    log("hub %s: rank %d [%d,%d] certified=%s torsion %s translates %d regulator %.4g (MW %.1fs)"
        % ([fmt(x) for x in T], mw.r, mw.rank_lower, mw.rank_upper, mw.rank_certified,
           mw.torsion_structure, len(mw.coset_torsion), mw.regulator, t_mw))
    pts, enum = collect_points(mw, height=height, points=points, height_cap=height_cap,
                               max_points=max_points)
    res = HubResult(T, mw, pts, enum, params)
    res.timing["mw_seconds"] = t_mw
    res.timing["enumeration_seconds"] = enum.get("seconds_total", 0.0)
    res.timing["points_per_second"] = (enum["visited"] / enum["seconds"]) if enum.get("seconds") else None
    log("  %d points (visited %d, radius %s, complete %s) in %.1fs"
        % (len(pts), enum["visited"], enum.get("radius_region"), enum["complete"], enum.get("seconds_total", 0)))

    # ------------------------------------------------ residues, primes, sieve
    N = len(pts)
    t0 = time.time()
    res_pool = residue_table(pts.p, pts.q, PRIME_POOL) if N else np.zeros((0, len(PRIME_POOL)), np.uint8)
    primes, rates = choose_primes(res_pool, PRIME_POOL, nprimes=nprimes,
                                  seed=int(hub_id(T)[:8], 16))
    cols = [PRIME_POOL.index(l) for l in primes]
    resid = np.ascontiguousarray(res_pool[:, cols])
    res.timing["residue_seconds"] = time.time() - t0
    t0 = time.time()
    if sieve == "c":
        pairs, summ = run_sieve(resid, primes, threads=threads)
    elif sieve == "python":
        pairs = sieve_python(resid, primes)
        summ = {"N": N, "K": len(primes), "survivors": int(len(pairs)), "implementation": "numpy"}
    elif sieve == "none":
        pairs = np.array([(i, j) for i in range(N) for j in range(i + 1, N)], dtype=np.uint32).reshape(-1, 2)
        summ = {"N": N, "K": 0, "survivors": int(len(pairs)), "implementation": "none (all pairs)"}
    else:
        raise ValueError("sieve must be 'c', 'python' or 'none'")
    res.timing["sieve_seconds"] = time.time() - t0
    t0 = time.time()
    # every compatible pair, zero squares included (flagged); --strict filters in hub_graphs
    edges = confirm_pairs(pairs, pts)
    res.timing["confirm_seconds"] = time.time() - t0
    res.edges = edges
    summ.update({"primes": list(primes), "pass_rates": {str(l): round(rates[l], 5) for l in primes},
                 "pairs_total": N * (N - 1) // 2, "survivors": int(len(pairs)),
                 "confirmed": len(edges), "false_positives": int(len(pairs)) - len(edges)})
    if summ.get("seconds_scan"):
        summ["pairs_per_second_scan"] = summ["pairs_total"] / summ["seconds_scan"]
    res.sieve = summ
    log("  sieve: %d pairs -> %d survivors -> %d edges (%.2fs sieve, %.2fs exact)"
        % (summ["pairs_total"], len(pairs), len(edges), res.timing["sieve_seconds"],
           res.timing["confirm_seconds"]))

    # ------------------------------------------------ run-time soundness checks
    t0 = time.time()
    eset = {(i, j) for i, j, _ in edges}
    pset = {(int(i), int(j)) for i, j in pairs.tolist()} if len(pairs) <= 5_000_000 else None
    chk: dict = {}
    try:
        # skipped (explicitly, info["skipped"]) only for a zero square inside T
        rset, rinfo = r_pairs(mw, pts)
    except A2Violation as ex:
        # R is a rational point outside <G, E_tors>: (A2) is false, the enumeration covered a
        # sub-coset only.  No coverage claim (res.certified is False); the objects found are
        # still exact and verified.
        res.a2_violation = str(ex)
        rset, rinfo = set(), {"A2_violation": str(ex)}
        log("  WARNING: (A2) VIOLATED, NO COVERAGE CLAIM: %s" % ex)
    bad = []
    for i, j in sorted(rset - eset):
        n, Z = pair_Z(pts.p[i], pts.q[i], pts.p[j], pts.q[j])
        exact = n >= 0 and bool(gmpy2.is_square(Z))
        bad.append({"i": i, "j": j, "exact": exact,
                    "reason": "SIEVE DROPPED A TRUE PAIR" if exact else "R-pair not compatible"})
    chk["R_pairs"] = {"predicted": len(rset), "confirmed": len(rset & eset), "missing": bad[:20],
                      **{k: v for k, v in rinfo.items()}}
    chk["_rset"] = rset
    if bad:
        raise AssertionError("R-pair check failed (a bug: see the docstring): %s" % bad[:5])
    # random sample of pairs, decided exactly and compared with the sieve output
    rng = np.random.default_rng(int(hub_id(T)[8:16], 16))
    ns = min(sample_pairs, N * (N - 1) // 2) if N >= 2 else 0
    sample_true, sample_bad = 0, []
    if ns and pset is not None:
        ii = rng.integers(0, N, size=ns)
        jj = rng.integers(0, N, size=ns)
        for i, j in zip(ii.tolist(), jj.tolist()):
            if i == j:
                continue
            i, j = min(i, j), max(i, j)
            if exact_pair(pts, i, j):
                sample_true += 1
                if (i, j) not in pset:
                    sample_bad.append((i, j))
        if sample_bad:
            raise AssertionError("sieve dropped true pairs in the random sample: %s" % sample_bad[:5])
    chk["random_sample"] = {"pairs": ns, "true": sample_true, "dropped_by_sieve": len(sample_bad),
                            "skipped": pset is None}
    res.checks = chk
    res.timing["checks_seconds"] = time.time() - t0

    # ------------------------------------------------ graph and objects
    t0 = time.time()
    zvals = zero_square_values(T)
    zpoints = [i for i in range(N) if (pts.p[i], pts.q[i]) in zvals]
    g = hub_graphs(N, edges, zpoints, strict)
    res.graph = g
    x = pts.x
    Tl = list(T)

    def vinfo(idx):
        return [{"x": fmt(x(i)), "height": pts.h[i], "v": list(pts.v[i]), "t": pts.t[i]} for i in idx]

    rc = chk["R_pairs"].get("R_coords")
    r_order3 = False
    if rc is not None and not any(rc):
        R = r_point(mw)
        r_order3 = len(mw.pari.ellmul(mw.E, R, 3)) == 1
    chk["R_order_3"] = r_order3

    def lowest(items, key):
        items = sorted(items, key=key)
        return items[:max_objects], max(0, len(items) - max_objects)

    omitted = {}
    tris, omitted["sextuples"] = lowest(g["triangles"], lambda t: (max(pts.h[i] for i in t), t))
    k4es, omitted["almost_septuples"] = lowest(
        g["k4_minus_edge"], lambda o: (max(pts.h[i] for i in o["spine"] + o["missing"]), o["spine"], o["missing"]))
    multis, omitted["quintuples_multi"] = lowest(
        g["multi"], lambda o: (max(pts.h[i] for i in o["edge"]), o["edge"]))
    chk["objects_omitted"] = omitted

    for (i, j, k) in tris:
        elems = Tl + [x(i), x(j), x(k)]
        res.objects["sextuples"].append({
            "elements": [fmt(e) for e in elems], "key": C.key_of(elems), "vertices": vinfo((i, j, k)),
            "max_height": max(pts.h[i], pts.h[j], pts.h[k]),
            "R_edges": sum((a, b) in rset for a, b in ((i, j), (i, k), (j, k))),
            "order3_R_cycle": r_order3 and all((a, b) in rset for a, b in ((i, j), (i, k), (j, k))),
            "_certs": [(elems, _expect_accept(6))]})
    for ob in k4es:
        (k, l), (a, b) = ob["spine"], ob["missing"]
        Q = Tl + [x(k), x(l)]
        xx, yy = x(a), x(b)
        Qc, x2, y2, key = C.canonical_almost(Q, xx, yy)
        res.objects["almost_septuples"].append({
            "quintuple": [fmt(e) for e in Q], "x": fmt(xx), "y": fmt(yy),
            "xy_plus_1": fmt(xx * yy + 1), "key": key, "vertices": vinfo((k, l, a, b)),
            "max_height": max(pts.h[i] for i in (k, l, a, b)),
            "R_edges": sum((min(p_, q_), max(p_, q_)) in rset
                           for p_, q_ in ((k, l), (k, a), (k, b), (l, a), (l, b))),
            "_certs": [(Q + [xx, yy], _expect_reject(7, [[6, 7]]))]})
    for quad in g["k4"]:
        # always from the full graph (0 = 0^2 counts, the primary convention): see hub_graphs
        elems = Tl + [x(i) for i in quad]
        zpairs = [[a + 1, b + 1] for a, b in combinations(range(7), 2) if elems[a] * elems[b] == -1]
        o = {"elements": [fmt(e) for e in elems], "key": C.key_of(elems), "vertices": vinfo(quad),
             "zero_square": bool(zpairs), "zero_square_pairs": zpairs,
             "_certs": [(elems, _expect_accept(7))]}
        if strict and zpairs:
            o["strict_status"] = ("not a septuple under --strict: it fails exactly at its %d zero-square "
                                  "pair(s) %s (with one such pair, a strict almost-septuple); a septuple "
                                  "under the primary (literal) convention, flagged ZERO_SQUARE"
                                  % (len(zpairs), zpairs))
        res.objects["septuples"].append(o)
    for ob in multis:
        k, l = ob["edge"]
        Q = Tl + [x(k), x(l)]
        X = [x(w) for w in ob["common"]]
        B5, X5, _, key = C.canonical_with_extensions(Q, X)
        certs = [(Q, _expect_accept(5))] + [(Q + [z], _expect_accept(6)) for z in X]
        for a, b in combinations(range(len(X)), 2):
            ok = C.pair_ok(X[a], X[b])
            certs.append(([X[a], X[b]], _expect_accept(2) if ok else _expect_reject(2, [[1, 2]])))
        res.objects["quintuples_multi"].append({
            "quintuple": [fmt(e) for e in Q], "extensions": [fmt(z) for z in X], "key": key,
            "n_extensions": len(X), "vertices": vinfo((k, l) + tuple(ob["common"])), "_certs": certs})
    res.timing["graph_seconds"] = time.time() - t0

    # ------------------------------------------------ novelty and verification
    t0 = time.time()
    novelty_annotate(res, root=corpus_root, own_run_id=own_run_id)
    if verify:
        verify_objects([o for v in res.objects.values() for o in v])
    res.timing["verify_seconds"] = time.time() - t0
    res.timing["total_seconds"] = time.time() - t_all
    log("  objects: %d K3, %d K4-e, %d K4, %d multi; %.1fs total"
        % (len(g["triangles"]), len(g["k4_minus_edge"]), len(g["k4"]), len(g["multi"]),
           res.timing["total_seconds"]))
    return res


# ============================================================================ novelty / corpus
class CorpusIndex:
    """Read-only index of the verified corpus stores under a root (no file is written):
    canonical key -> provenance.run_id of its record.  As in corpus.Store (verified_only), a
    record counts as present only if both verifiers passed it.  refresh() reads the complete
    lines appended since the last read (by any process)."""

    TYPES = ("sextuple", "almost_septuple", "quintuple_multi")

    def __init__(self, root: Path = CORPUS_ROOT):
        self.root = Path(root)
        d = self.root / C.CORPUS_DIR
        self.paths = {t: d / C.STORE_FILES[t] for t in self.TYPES}
        self.keys: Dict[str, Dict[str, Optional[str]]] = {t: {} for t in self.TYPES}
        self.offsets = {t: 0 for t in self.TYPES}
        self.refresh()

    def refresh(self) -> None:
        for t, path in self.paths.items():
            try:
                fh = open(path, "rb")
            except FileNotFoundError:
                continue
            with fh:
                fh.seek(self.offsets[t])
                data = fh.read()
            cut = data.rfind(b"\n") + 1
            for line in data[:cut].split(b"\n"):
                if not line.strip():
                    continue
                try:
                    rec = json.loads(line)
                    key = rec["key"]
                except (ValueError, KeyError, TypeError):
                    continue
                if not isinstance(key, str) or not C.verified_ok(rec):
                    continue
                prov = rec.get("provenance")
                self.keys[t].setdefault(key, prov.get("run_id") if isinstance(prov, dict) else None)
            self.offsets[t] += cut

    def has(self, type_: str, key: str) -> bool:
        return key in self.keys[type_]

    def run_id_of(self, type_: str, key: str) -> Optional[str]:
        return self.keys[type_].get(key)


_CINDEX: Optional[CorpusIndex] = None


def corpus_index(root: Path = CORPUS_ROOT) -> CorpusIndex:
    global _CINDEX
    if _CINDEX is None or _CINDEX.root != Path(root):
        _CINDEX = CorpusIndex(root)
    else:
        _CINDEX.refresh()
    return _CINDEX


def novelty_annotate(res: HubResult, root: Path = CORPUS_ROOT, own_run_id: Optional[str] = None) -> None:
    """known_as (known.py) and in_corpus (in the verified corpus stores under ``root`` before
    this hub run) for every object.

    A stored record whose provenance.run_id is ``own_run_id`` was written by an earlier
    attempt of this same hub run: an attempt killed after its corpus append and before its
    per-hub JSON was written (VM restart, the driver's SIGKILL at a timeout or at the end of
    the budget).  The driver's run id "<run>:<hub_id>" is the same on every attempt.  Such an
    object was not in the corpus before this hub run: in_corpus is False, and the object is
    marked "appended_earlier_attempt"."""
    K = C.known_index()
    ci = corpus_index(root)
    res.novelty = {"corpus_root": str(root), "own_run_id": own_run_id}

    def mark(o: dict, type_: str) -> None:
        present = ci.has(type_, o["key"])
        mine = present and own_run_id is not None and ci.run_id_of(type_, o["key"]) == own_run_id
        o["in_corpus"] = present and not mine
        if mine:
            o["appended_earlier_attempt"] = True

    for o in res.objects["sextuples"]:
        o["known_as"] = K.sextuples.get(o["key"])
        mark(o, "sextuple")
        o["novel_vs_known"] = o["known_as"] is None
    for o in res.objects["almost_septuples"]:
        o["known_as"] = K.almost.get(o["key"])
        mark(o, "almost_septuple")
        o["novel_vs_known"] = o["known_as"] is None
    for o in res.objects["septuples"]:
        o["known_as"] = None
        o["in_corpus"] = False
        o["novel_vs_known"] = True
    for o in res.objects["quintuples_multi"]:
        mark(o, "quintuple_multi")
        o["quintuple_known_as"] = K.quintuples.get(C.key_of(C.fracs(o["quintuple"])))
        o["novel_vs_known"] = True


def _max_digits(o: dict) -> int:
    vals = o.get("elements") or (o.get("quintuple", []) + [o.get("x", "1"), o.get("y", "1")]
                                  + o.get("extensions", []))
    return max(len(str(v)) for v in vals)


def _new_corpus(res: HubResult, run_id: str, search_id: Optional[str], root: Path):
    return C.Corpus(root, run_id=run_id, register_run=True,
                    run_info={"tool": "hub", "search_id": search_id, "hub_version": VERSION,
                              "hub_code_sha256": provenance()["code_sha256"]})


def _provenance_base(res: HubResult, search_id: Optional[str]) -> dict:
    return {"source": "hub", "search_id": search_id, "hub": [fmt(z) for z in res.T],
            "hub_key": hub_key(res.T), "rank": res.mw.r, "rank_bounds": [res.mw.rank_lower, res.mw.rank_upper],
            "rank_certified": res.mw.rank_certified, "certified": res.certified,
            "coverage_radius": json_float(res.radius), "n_points": len(res.pts)}


def save_septuple_candidates(res: HubResult, run_id: str, search_id: Optional[str],
                             root: Path = CORPUS_ROOT, corpus=None) -> List[dict]:
    """Save every K4 of the hub (a septuple candidate) with both verifiers' full output, default
    and --strict (corpus.Corpus.save_septuple_candidate: <root>/candidates/, SEPTUPLE_CANDIDATE_*
    if both verifiers accept, FLAGGED_REJECTED_* otherwise).  Independent of the corpus appends:
    it runs under --no-corpus too, since a candidate must never be lost.  A Corpus (and its
    runs.jsonl line) is created only if there is a K4.  Returns one summary per candidate."""
    out: List[dict] = []
    if not res.objects["septuples"]:
        return out
    if corpus is None:
        corpus = _new_corpus(res, run_id, search_id, root)
    base = _provenance_base(res, search_id)
    for o in res.objects["septuples"]:
        prov = dict(base)
        prov["shape"] = "K4"
        prov["vertices"] = [vv["x"] for vv in o["vertices"]]
        rec = corpus.save_septuple_candidate(C.fracs(o["elements"]), provenance=prov, how="hub K4")
        out.append({k: rec.get(k) for k in ("id", "key", "accepted_by_both", "accepted_by_both_strict",
                                            "zero_square", "file")})
    return out


def append_to_corpus(res: HubResult, run_id: str, search_id: Optional[str], root: Path = CORPUS_ROOT,
                     corpus=None, max_digits: Optional[int] = 300) -> dict:
    """Append the verified objects that the corpus stores do not hold yet (source "hub");
    septuple candidates are saved with both verifiers' full output (save_septuple_candidates).
    Returns a summary: "written" = records written now, "appended_earlier_attempt" = objects
    already stored by an earlier attempt of this hub run (novelty_annotate), "appended" = both.
    The Corpus (and its runs.jsonl line) is created only if something is to be written.
    Objects whose longest element (as "p/q") has more than ``max_digits`` characters stay in
    the per-hub JSON only (verified there by both verifiers): e.g. the DKMS 3-cycles of a
    rank-1 Z/2 x Z/6 hub up to height 3000 have elements of ~1300 digits.  Septuple
    candidates are always saved, whatever their size."""
    todo, too_big, earlier = [], 0, 0
    ci = corpus_index(root)
    for kind, type_ in (("sextuples", "sextuple"), ("almost_septuples", "almost_septuple"),
                        ("quintuples_multi", "quintuple_multi")):
        for o in res.objects[kind]:
            if o.get("in_corpus") and ci.run_id_of(type_, o["key"]) == run_id:
                # stored under this very run id before this call: by an earlier attempt of this
                # hub run (also when novelty_annotate was not given the run id)
                o["in_corpus"] = False
                o["appended_earlier_attempt"] = True
            if o.get("appended_earlier_attempt"):
                earlier += 1
                continue
            if o["in_corpus"] or not o.get("verification", {}).get("ok"):
                continue
            if max_digits is not None and _max_digits(o) > max_digits:
                o["corpus"] = "not appended: an element has more than %d characters" % max_digits
                too_big += 1
                continue
            todo.append((type_, o))
    septs = res.objects["septuples"]
    out = {"appended": earlier, "written": 0, "appended_earlier_attempt": earlier, "duplicates": 0,
           "anomalies": 0, "septuple_candidates": [],
           "corpus_run_id": None, "not_appended_too_large": too_big, "max_digits": max_digits,
           "skipped_unverified": sum(
               1 for v in res.objects.values() for o in v if not o.get("verification", {}).get("ok"))}
    if not todo and not septs:
        return out
    if corpus is None:
        corpus = _new_corpus(res, run_id, search_id, root)
    out["corpus_run_id"] = corpus.run_id
    base = _provenance_base(res, search_id)
    for type_, o in todo:
        prov = dict(base)
        prov["vertices"] = [vv["x"] for vv in o["vertices"]]
        if type_ == "sextuple":
            prov["shape"] = "K3"
            corpus.add_sextuple(C.fracs(o["elements"]), provenance=prov)
        elif type_ == "almost_septuple":
            prov["shape"] = "K4-minus-edge"
            corpus.add_almost_septuple(C.fracs(o["quintuple"]), C.to_fraction(o["x"]),
                                       C.to_fraction(o["y"]), provenance=prov)
        else:
            prov["shape"] = "edge with >= 3 common neighbours"
            corpus.add_quintuple_multi(C.fracs(o["quintuple"]), C.fracs(o["extensions"]), provenance=prov)
    fl = corpus.flush()
    out["written"], out["duplicates"], out["anomalies"] = fl["written"], fl["duplicates"], fl["anomalies"]
    out["appended"] = fl["written"] + earlier
    out["septuple_candidates"] = save_septuple_candidates(res, run_id, search_id, root=root, corpus=corpus)
    return out


def process_hub(T, out_json: Optional[Path] = None, run_id: Optional[str] = None,
                search_id: Optional[str] = None, corpus_append: bool = True,
                corpus_root: Path = CORPUS_ROOT, archive_root: Optional[Path] = None, log=print,
                save_graph: bool = False, **kw) -> Tuple[HubResult, dict]:
    """run_hub + corpus append + per-hub JSON (atomic).  Returns (result, record).
    Novelty, the corpus appends and the septuple candidates all use ``corpus_root``; the
    candidates are saved also when ``corpus_append`` is False.  ``run_id`` (the driver passes
    "<run>:<hub_id>", the same on every attempt) is the provenance run id of the appended
    records.  ``archive_root``: copy the code as imported to <archive_root>/code_archive/ first."""
    archived = archive_code(Path(archive_root)) if archive_root is not None else None
    run_id = run_id or C.new_run_id("hub")
    res = run_hub(T, log=log, corpus_root=corpus_root, own_run_id=run_id, **kw)
    if corpus_append:
        res.corpus = append_to_corpus(res, run_id, search_id, root=corpus_root)
    else:
        res.corpus = {"appended": 0, "disabled": True,
                      "septuple_candidates": save_septuple_candidates(res, run_id, search_id,
                                                                      root=corpus_root)}
    rec = res.as_json()
    rec["run_id"] = run_id
    rec["search_id"] = search_id
    rec["code_archive"] = archived
    if save_graph and out_json is not None:
        gpath = Path(out_json).with_suffix(".graph.json.gz")
        rec["graph_file"] = gpath.name
        write_graph(res, gpath)
    if out_json is not None:
        atomic_write_json(Path(out_json), rec)
    return res, rec


def write_graph(res: HubResult, path: Path) -> None:
    """The whole hub graph as gzip'd JSON: every point as [v_1..v_r, t, height] (x(P) is
    reproducible from the generators and torsion points in the per-hub record's "curve"), and
    every edge as [i, j, zero_square, is_R_edge]."""
    rset = res.checks.get("_rset", set())
    g = {"hub": [fmt(z) for z in res.T], "hub_id": hub_id(res.T),
         "point_format": "[v_1, .., v_r, torsion index, hhat]; P = sum v_i G_i + torsion[t] on the "
                         "model of the record's curve.ainvs; x = X(P)/k",
         "points": [list(res.pts.v[i]) + [res.pts.t[i], res.pts.h[i]] for i in range(len(res.pts))],
         "edge_format": "[i, j, zero_square, R_edge]",
         "edges": [[i, j, bool(zs), (i, j) in rset] for i, j, zs in res.edges]}
    data = gzip.compress(json.dumps(json_safe(g), separators=(",", ":")).encode())
    C.atomic_write(Path(path), data)


def septuple_found(res: HubResult) -> bool:
    return any(o.get("verification", {}).get("ok") for o in res.objects["septuples"])


# ============================================================================ hub selection
def _module(name: str):
    """src.p02.<name> (package import), or <name> when this file runs as a script."""
    import importlib
    try:
        return importlib.import_module("." + name, __package__) if __package__ else importlib.import_module(name)
    except ImportError:  # pragma: no cover
        return importlib.import_module(name)


def _almost_hubs() -> List[Tuple[Tuple[Fraction, ...], str]]:
    K = _module("known")
    out = []
    for a in K.known_almost_septuples():
        seven = list(a.quintuple) + [a.x, a.y]
        for T in combinations(seven, 3):
            if a.x in T and a.y in T:
                continue
            where = "Q" if (a.x not in T and a.y not in T) else "Q+x/y"
            out.append((T, "almost:%s:%s" % (a.source, where)))
    return out


def _known_sextuple_hubs() -> List[Tuple[Tuple[Fraction, ...], str]]:
    K = _module("known")
    out = []
    for s in K.known_sextuples():
        for T in combinations(s.elements, 3):
            out.append((T, "known_sextuple:%s" % s.source))
    return out


def _corpus_sextuple_hubs(root: Path = CORPUS_ROOT) -> List[Tuple[Tuple[Fraction, ...], str]]:
    out = []
    for _, rec in C.read_jsonl(Path(root) / C.CORPUS_DIR / C.STORE_FILES["sextuple"]):
        if not C.verified_ok(rec):
            continue
        xs = C.fracs(rec["elements"])
        src = rec.get("provenance", {}).get("source", "?")
        sf = rec.get("provenance", {}).get("seed_file")
        tag = "corpus_sextuple:%s%s" % (src, (":" + os.path.basename(sf)) if sf else "")
        for T in combinations(xs, 3):
            out.append((T, tag))
    return out


def _order4_hubs(n_max: int = 8) -> List[Tuple[Tuple[Fraction, ...], str]]:
    S = _module("structure")
    out = []
    for row in S.order4_family(n_max):
        T = row.get("triple")
        if T is None:
            continue
        out.append((tuple(Fraction(z) for z in T), "order4:n=%s" % row.get("n")))
    return out


def _miner_caches() -> Tuple[Dict[str, dict], Dict[str, list]]:
    curves, rank0 = {}, {}
    for _, rec in C.read_jsonl(MINER_STATE / "curves.jsonl"):
        if rec.get("extra_x") == [] and rec.get("key"):
            curves[rec["key"]] = rec
    for _, rec in C.read_jsonl(MINER_STATE / "rank0_cache.jsonl"):
        if rec.get("key") and rec.get("seed") == 1:
            rank0[rec["key"]] = rec.get("rank0")
    return curves, rank0


TIER_ORDER = {"almost": 0, "known_sextuple": 1, "corpus_sextuple": 2, "order4": 3}


def _timed_call(seconds: float, fn, *args, **kw):
    """fn(*args, **kw) under a cysignals alarm (interrupts PARI too); raises TimeoutError."""
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    try:
        alarm(float(seconds))
        return fn(*args, **kw)
    except AlarmInterrupt:
        raise TimeoutError("no result within %s s" % seconds) from None
    finally:
        cancel_alarm()


def select_hubs(out_path: Path, sources: Sequence[str] = ("almost", "known_sextuple", "corpus_sextuple"),
                rank_min: int = 4, rank_max: int = 7, n_ref: float = 1e4, compute_budget: float = 1800.0,
                max_hubs: Optional[int] = None, order4_n: int = 8, per_curve_seconds: float = 20.0,
                max_digits: int = 40, log=print) -> List[dict]:
    """Rank candidate hubs and write them as JSONL (one hub per line, best first).

    Candidates: sub-triples of the known almost-septuples (30 per object: every triple not
    containing both x and y), of the known.py sextuples, of the corpus sextuples, and
    optionally the order-4 triples (structure.order4_family).  Deduplicated up to sign.
    Rank data: the miner's caches (results/P02/miner_state/curves.jsonl: TripleMW data, read
    only), else a TripleMW at ellrank effort 0 without the isogeny search (cheap; certified
    only if effort 0 finds all points).  Score: B_ref = the canonical-height radius at which
    the hub has about n_ref coset points, radius_for_count(r, Reg, |C|, n_ref): it combines the
    rank and the regulator ("more low-height points" = smaller B_ref).  Order: hubs whose
    rank is certified and in [rank_min, rank_max] first, then by (tier, B_ref); tiers:
    almost-septuple sub-triples, known.py sextuples, corpus sextuples, order-4.  Candidates
    that are not computed within ``compute_budget`` seconds are listed last ("pending"), and so
    are hubs whose curve data take more than ``per_curve_seconds`` (ellrank needs the
    factorisation of the discriminant) or whose elements have more than ``max_digits`` digits.
    """
    cands: Dict[str, dict] = {}

    def add(T, tag):
        T = tuple(Fraction(z) for z in T)
        if not C.is_diophantine(T):
            return
        key = hub_key(T)
        tier = TIER_ORDER[tag.split(":")[0]]
        c = cands.get(key)
        if c is None:
            c = cands[key] = {"hub": [fmt(z) for z in C.canonical(T)], "key": key, "hub_id": C.short_id(key),
                              "tier": tier, "sources": []}
        c["tier"] = min(c["tier"], tier)
        if tag not in c["sources"] and len(c["sources"]) < 12:
            c["sources"].append(tag)

    t0 = time.time()
    if "almost" in sources:
        for T, tag in _almost_hubs():
            add(T, tag)
    if "known_sextuple" in sources:
        for T, tag in _known_sextuple_hubs():
            add(T, tag)
    if "corpus_sextuple" in sources:
        for T, tag in _corpus_sextuple_hubs():
            add(T, tag)
    if "order4" in sources:
        for T, tag in _order4_hubs(order4_n):
            add(T, tag)
    log("select: %d candidate hubs (%.1fs)" % (len(cands), time.time() - t0))
    curves, rank0 = _miner_caches()
    pari = default_pari()
    deadline = time.time() + compute_budget
    order = sorted(cands.values(), key=lambda c: (c["tier"], C.max_naive_height(C.fracs(c["hub"])), c["key"]))
    computed = cached = 0
    for c in order:
        rec = curves.get(c["key"])
        if rec is not None:
            c.update({"rank": rec["r"], "rank_bounds": rec["rank_bounds"], "rank_certified": rec["rank_certified"],
                      "regulator": rec["regulator"], "torsion": rec["torsion"], "rank_source": "miner_curves_cache"})
            cached += 1
        elif max(max(len(str(abs(z.numerator))), len(str(z.denominator)))
                 for z in C.fracs(c["hub"])) > max_digits:
            c.update({"rank": None, "rank_source": "skipped: more than %d digits" % max_digits})
        elif time.time() < deadline:
            t1 = time.time()
            try:
                mw = _timed_call(per_curve_seconds, TripleMW, *C.fracs(c["hub"]), pari=pari,
                                 max_effort=0, isogeny_search=False)
                c.update({"rank": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper],
                          "rank_certified": mw.rank_certified, "regulator": mw.regulator,
                          "torsion": mw.torsion_structure, "rank_source": "TripleMW effort 0"})
            except TimeoutError:
                c.update({"rank": None, "rank_source": "timeout (%s s)" % per_curve_seconds})
            except Exception as ex:  # pragma: no cover - PARI failure on a curve
                c.update({"rank": None, "rank_source": "error: %s" % str(ex)[:200]})
            c["rank_seconds"] = round(time.time() - t1, 3)
            computed += 1
        else:
            r0 = rank0.get(c["key"])
            c.update({"rank": None, "rank0_cache": r0, "rank_source": "pending"})
        if c.get("rank") is not None and c.get("regulator"):
            tors = c["torsion"]
            n_tr = max(1, (tors[0] * (tors[1] if len(tors) > 1 else 1)) // 4)
            c["torsion_translates"] = n_tr
            c["B_ref"] = radius_for_count(c["rank"], c["regulator"], n_tr, n_ref) if c["rank"] else None
    log("select: %d from the miner cache, %d computed (%.1fs)" % (cached, computed, time.time() - t0))

    def okrank(c):
        return c.get("rank") is not None and c.get("rank_certified") and rank_min <= c["rank"] <= rank_max

    def key(c):
        return (0 if okrank(c) else (1 if c.get("rank") is not None else 2), c["tier"],
                c.get("B_ref") if c.get("B_ref") is not None else INF, c["key"])

    rows = sorted(cands.values(), key=key)
    if max_hubs:
        rows = rows[:max_hubs]
    meta = {"type": "hub_list_meta", "created_utc": utc_now(), "sources": list(sources),
            "rank_min": rank_min, "rank_max": rank_max, "n_ref": n_ref, "candidates": len(cands),
            "in_window": sum(1 for c in rows if okrank(c)), "rule": select_hubs.__doc__.split("\n\n")[1].strip()}
    lines = [json.dumps(meta, separators=(",", ":"))] + \
        [json.dumps(dict(c, rank_window=okrank(c)), separators=(",", ":"), default=str) for c in rows]
    C.atomic_write(Path(out_path), ("\n".join(lines) + "\n").encode())
    log("select: wrote %d hubs (%d with certified rank in [%d, %d]) to %s"
        % (len(rows), meta["in_window"], rank_min, rank_max, out_path))
    return rows


def read_hub_list(path: Path) -> List[dict]:
    out = []
    for _, rec in C.read_jsonl(Path(path)):
        if rec.get("type") == "hub_list_meta":
            continue
        if "hub" in rec:
            out.append(rec)
    return out


# ============================================================================ resumable driver
class Driver:
    """Runs a hub list, one hub per subprocess (hard per-hub timeout), checkpoint per hub.

    State: <root>/runs/<run_id>/state.json (atomic), per-hub JSON in <run>/hubs/<hub_id>.json,
    a log in <run>/driver.log.  A hub whose JSON exists is done; after a VM restart
    ``--resume`` skips the done hubs and repeats the interrupted one.

    One hub process at a time per driver, and never two processes on one hub:
      * <run>/lock (flock): one driver per run;
      * the hub process gets SIGKILL when the driver dies (die_with_parent_preexec: kill -9 or
        OOM of the driver), so it can neither outlive the driver's per-hub timeout nor run
        next to the hub of a resumed driver;
      * <run>/hubs/<hub_id>.lock (flock), taken by the driver and inherited by the hub process
        (pass_fds): it is held while either lives.  A driver that finds it held (a hub process
        of an earlier session, possible only where parent-death signals are unavailable) waits
        for it, at most the hub's time limit, and stops (the hub stays pending) if it is still
        held.  state["running"] names the hub process while it runs.
    """

    PARAM_KEYS = ("points", "height", "height_cap", "hub_seconds", "threads", "strict", "nprimes",
                  "saturation_bound", "max_effort", "isogeny_search", "corpus_append")

    def __init__(self, run_id: str, root: Path = HUB_ROOT):
        self.run_id = run_id
        self.root = Path(root)
        self.dir = Path(root) / "runs" / run_id
        self.state_path = self.dir / "state.json"
        self.hubs_dir = self.dir / "hubs"
        self.state: dict = {}
        self._child: Optional[subprocess.Popen] = None
        self._stop = False

    def log(self, msg: str) -> None:
        line = "%s %s" % (utc_now(), msg)
        print(line, flush=True)
        self.dir.mkdir(parents=True, exist_ok=True)
        with open(self.dir / "driver.log", "a") as fh:
            fh.write(line + "\n")

    def create(self, hub_list: Path, params: dict) -> None:
        if self.state_path.exists():
            raise FileExistsError("run %s exists (use --resume)" % self.run_id)
        hubs = read_hub_list(hub_list)
        self.state = {"run_id": self.run_id, "created_utc": utc_now(), "hub_list": str(hub_list),
                      "hub_list_sha256": sha256_file(hub_list), "params": params,
                      "hubs": [{"hub": h["hub"], "hub_id": h.get("hub_id") or hub_id(C.fracs(h["hub"])),
                                "tier": h.get("tier"), "rank": h.get("rank"), "B_ref": h.get("B_ref")}
                               for h in hubs],
                      "status": {}, "sessions": [], "code_archive": archive_code(self.root)}
        self.save()

    def load(self) -> None:
        with open(self.state_path) as fh:
            self.state = json.load(fh)

    def save(self) -> None:
        atomic_write_json(self.state_path, self.state)

    def _kill_child(self, sig) -> None:
        ch = self._child
        if ch is None or ch.poll() is not None:
            return
        try:
            os.killpg(ch.pid, sig)
        except (ProcessLookupError, PermissionError):  # pragma: no cover
            ch.kill()
        try:
            ch.wait(timeout=30)
        except subprocess.TimeoutExpired:  # pragma: no cover
            ch.kill()
            ch.wait()

    def _on_signal(self, signum, frame):
        """SIGTERM/SIGINT: stop after the current hub is killed (the hub stays pending).
        Only signals the child's process group; the main loop's wait() then returns."""
        self._stop = True
        ch = self._child
        if ch is not None and ch.poll() is None:
            try:
                os.killpg(ch.pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError):  # pragma: no cover
                pass

    def run(self, budget_seconds: Optional[float] = None, max_hubs: Optional[int] = None,
            retry_failed: bool = False, install_signals: bool = True) -> int:
        p = self.state["params"]
        # one driver per run: an exclusive lock on <run>/lock (released when the process ends)
        import fcntl
        self.dir.mkdir(parents=True, exist_ok=True)
        lockfh = open(self.dir / "lock", "w")
        try:
            fcntl.flock(lockfh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            lockfh.close()
            raise RuntimeError("run %s is active in another process (lock held)" % self.run_id) from None
        self._lockfh = lockfh
        t_start = time.time()
        prev = self.state.pop("running", None)
        if prev:
            self.log("the previous session ended while hub %s was running (pid %s, started %s); "
                     "that hub is repeated" % (prev.get("hub_id"), prev.get("pid"), prev.get("started_utc")))
        sess = {"started_utc": utc_now(), "pid": os.getpid(), "budget_seconds": budget_seconds,
                "hubs_done": 0, "argv": list(sys.argv)}
        self.state["sessions"].append(sess)
        self.save()
        old = {}
        if install_signals:
            for sig in (signal.SIGTERM, signal.SIGINT):
                old[sig] = signal.signal(sig, self._on_signal)
        rc = EXIT_OK
        try:
            n = 0
            for h in self.state["hubs"]:
                if self._stop:
                    self.log("stop requested")
                    break
                hid = h["hub_id"]
                st = self.state["status"].get(hid)
                out = self.hubs_dir / ("%s.json" % hid)
                if st and st.get("status") == "done" and out.exists():
                    continue
                if st and st.get("status") in ("timeout", "error") and not retry_failed:
                    continue
                if max_hubs is not None and n >= max_hubs:
                    break
                left = None if budget_seconds is None else budget_seconds - (time.time() - t_start)
                if left is not None and left <= 5:
                    self.log("budget reached")
                    break
                limit = p.get("hub_seconds")
                by_budget = False
                if left is not None and (limit is None or left < limit):
                    limit, by_budget = left, True
                status, info = self._run_one(h, out, limit)
                if status == "interrupted" or (status == "timeout" and by_budget):
                    self.log("hub %s %s interrupted (budget/signal); left pending" % (hid, h["hub"]))
                    break
                if status == "busy":
                    self.log("hub %s %s: its lock is still held by another process after %s s; stopping "
                             "(the hub stays pending; end that process, then --resume)"
                             % (hid, h["hub"], None if limit is None else round(limit)))
                    rc = EXIT_ERROR
                    break
                n += 1
                sess["hubs_done"] = n
                self.state["status"][hid] = dict(info, status=status, utc=utc_now())
                self.save()
                if status == "septuple":
                    rc = EXIT_SEPTUPLE
                    self.log("SEPTUPLE CANDIDATE at hub %s: see %s" % (h["hub"], out))
                    break
        finally:
            sess["ended_utc"] = utc_now()
            sess["seconds"] = round(time.time() - t_start, 1)
            self.save()
            for sig, hd in old.items():
                signal.signal(sig, hd)
            try:
                fcntl.flock(lockfh, fcntl.LOCK_UN)
            finally:
                lockfh.close()
                self._lockfh = None
        return rc

    def _run_one(self, h: dict, out: Path, limit: Optional[float]) -> Tuple[str, dict]:
        p = self.state["params"]
        cmd = [sys.executable, "-u", "-m", "src.p02.hub", "one", *h["hub"], "--json", str(out),
               "--run-id", "%s:%s" % (self.run_id, h["hub_id"]), "--search-id", self.run_id,
               "--threads", str(p.get("threads", 1)), "--nprimes", str(p.get("nprimes", DEFAULT_NPRIMES)),
               "--saturation", str(p.get("saturation_bound", 1000)),
               "--max-effort", str(p.get("max_effort", 3)), "--archive-root", str(self.root)]
        if p.get("points"):
            cmd += ["--points", str(p["points"])]
        else:
            cmd += ["--height", str(p["height"])]
        if p.get("height_cap"):
            cmd += ["--height-cap", str(p["height_cap"])]
        if p.get("strict"):
            cmd.append("--strict")
        if not p.get("isogeny_search", True):
            cmd.append("--no-isogeny")
        if not p.get("corpus_append", True):
            cmd.append("--no-corpus")
        if p.get("save_graph"):
            cmd.append("--save-graph")
        self.hubs_dir.mkdir(parents=True, exist_ok=True)
        logf = self.dir / "hub_logs" / ("%s.log" % h["hub_id"])
        logf.parent.mkdir(parents=True, exist_ok=True)
        hublock = self._hub_lock(h["hub_id"], limit)
        if hublock is None:
            return ("interrupted" if self._stop else "busy"), {}
        try:
            t0 = time.time()
            self.log("hub %s %s (tier %s, rank %s, B_ref %s): start, limit %s s"
                     % (h["hub_id"], h["hub"], h.get("tier"), h.get("rank"), h.get("B_ref"),
                        None if limit is None else round(limit)))
            with open(logf, "ab") as lf:
                # own process group: a timeout kills the hub process and its helpers (hubsieve,
                # verifier B), all started by this driver.  The hub process inherits the hub
                # lock and dies with the driver (class docstring).
                self._child = subprocess.Popen(cmd, cwd=str(REPO), stdout=lf, stderr=subprocess.STDOUT,
                                               start_new_session=True, pass_fds=(hublock.fileno(),),
                                               preexec_fn=die_with_parent_preexec())
                self.state["running"] = {"hub_id": h["hub_id"], "pid": self._child.pid,
                                         "started_utc": utc_now()}
                self.save()
                try:
                    code = self._child.wait(timeout=limit)
                except subprocess.TimeoutExpired:
                    self._kill_child(signal.SIGKILL)
                    self._child = None
                    self.log("hub %s: timeout after %.0f s" % (h["hub_id"], time.time() - t0))
                    return "timeout", {"seconds": round(time.time() - t0, 1)}
                finally:
                    if self._child is not None and self._child.poll() is None:  # pragma: no cover
                        self._kill_child(signal.SIGKILL)
        finally:
            self.state.pop("running", None)
            hublock.close()                 # the hub process has exited: the lock is free
        self._child = None
        secs = round(time.time() - t0, 1)
        if self._stop and code != 0:
            return "interrupted", {}
        if code in (EXIT_OK, EXIT_SEPTUPLE) and out.exists():
            with open(out) as fh:
                rec = json.load(fh)
            info = {"seconds": secs, "n_points": rec["n_points"], "certified": rec["certified"],
                    "coverage_radius": rec["coverage_radius"], "rank": rec["rank"],
                    "edges": rec["edges"]["n"], "other_edges": rec["edges"]["other"],
                    "counts": rec["counts"],
                    "new_vs_corpus": {k: sum(1 for o in v if not o.get("in_corpus", True))
                                      for k, v in rec["objects"].items()},
                    "appended": rec.get("corpus", {}).get("appended")}
            self.log("hub %s: done in %.0f s: %d points, radius %s, %d edges (%d other), %s, new %s"
                     % (h["hub_id"], secs, rec["n_points"], rec["coverage_radius"], rec["edges"]["n"],
                        rec["edges"]["other"], rec["counts"], info["new_vs_corpus"]))
            if rec.get("a2_violation"):
                info["a2_violation"] = rec["a2_violation"]
                self.log("hub %s: WARNING (A2) VIOLATED, no coverage claim: %s" % (h["hub_id"], rec["a2_violation"]))
            return ("septuple" if code == EXIT_SEPTUPLE else "done"), info
        self.log("hub %s: error exit %s after %.0f s (log %s)" % (h["hub_id"], code, secs, logf))
        return "error", {"seconds": secs, "exit": code, "log": str(logf.relative_to(self.dir))}

    def _hub_lock(self, hid: str, limit: Optional[float]):
        """Open <run>/hubs/<hid>.lock and take an exclusive flock on it; returns the open file.

        If another process holds it (a hub process of an earlier driver session), wait for it,
        polling 5 times a second, at most ``limit`` seconds (None: no bound) and only while no
        stop was requested.  Returns None if the lock is still held after that.  (A killed hub
        process releases the lock with its last thread, a few ms after its main thread.)"""
        import fcntl
        fh = open(self.hubs_dir / ("%s.lock" % hid), "a")
        t0 = time.time()
        waited = False
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                pass
            else:
                if waited:
                    self.log("hub %s: lock free after %.1f s" % (hid, time.time() - t0))
                return fh
            if not waited:
                self.log("hub %s: locked by another process (a hub process of an earlier driver session?); "
                         "waiting up to %s s" % (hid, "unbounded" if limit is None else round(limit)))
                waited = True
            if self._stop or (limit is not None and time.time() - t0 >= limit):
                fh.close()
                return None
            time.sleep(0.2)

    def status(self) -> dict:
        st = self.state.get("status", {})
        by = {}
        for v in st.values():
            by[v["status"]] = by.get(v["status"], 0) + 1
        tot = {"K3": 0, "K4_minus_edge": 0, "K4": 0, "quintuple_multi": 0}
        new = {}
        pts = 0
        for v in st.values():
            for k in tot:
                tot[k] += (v.get("counts") or {}).get(k, 0)
            for k, n in (v.get("new_vs_corpus") or {}).items():
                new[k] = new.get(k, 0) + n
            pts += v.get("n_points") or 0
        return {"run_id": self.run_id, "hubs": len(self.state.get("hubs", [])), "by_status": by,
                "pending": len(self.state.get("hubs", [])) - len(st), "points": pts,
                "objects": tot, "new_vs_corpus": new, "params": self.state.get("params"),
                "sessions": len(self.state.get("sessions", []))}


# ============================================================================ benchmark
def bench(T: Sequence, sizes: Sequence[int] = (10000, 50000, 100000), threads: int = 1,
          log=print) -> List[dict]:
    """Throughput of the pipeline at point budgets N (points/s, pairs/s), one hub."""
    T = check_triple(T)
    mw = build_mw(T)
    rows = []
    for N in sizes:
        res = run_hub(T, points=N, mw=mw, threads=threads, verify=True, log=log)
        e = res.enum
        s = res.sieve
        row = {"N": len(res.pts), "N_target": N, "radius": res.enum.get("radius_region"),
               "rank": mw.r, "regulator": mw.regulator,
               "enumeration_seconds": res.timing["enumeration_seconds"],
               "points_visited": e["visited"],
               "points_per_second_enumeration": e["visited"] / e["seconds"] if e.get("seconds") else None,
               "residue_seconds": res.timing["residue_seconds"],
               "points_per_second_end_to_end": len(res.pts) / (res.timing["enumeration_seconds"] +
                                                               res.timing["residue_seconds"]),
               "pairs_total": s["pairs_total"], "sieve_seconds": res.timing["sieve_seconds"],
               "sieve_scan_seconds": s.get("seconds_scan"), "sieve_build_seconds": s.get("seconds_build"),
               "pairs_per_second_scan": s.get("pairs_per_second_scan"),
               "pairs_per_second_wall": s["pairs_total"] / res.timing["sieve_seconds"]
               if res.timing["sieve_seconds"] else None,
               "survivors": s["survivors"], "edges": len(res.edges), "confirm_seconds": res.timing["confirm_seconds"],
               "checks_seconds": res.timing["checks_seconds"], "graph_seconds": res.timing["graph_seconds"],
               "total_seconds": res.timing["total_seconds"], "counts": res.as_json()["counts"],
               "max_digits": max(len(str(abs(int(p)))) for p in res.pts.p) if len(res.pts) else 0,
               "threads": threads, "loadavg": list(os.getloadavg())}
        rows.append(row)
        log("bench N=%d: enum %.1f pts/s, sieve %.3g pairs/s (scan), total %.1fs"
            % (row["N"], row["points_per_second_end_to_end"], row["pairs_per_second_scan"] or 0,
               row["total_seconds"]))
    return rows


# ============================================================================ CLI
def _print_result(res: HubResult, rec: dict) -> None:
    print("hub             %s  (id %s)" % (rec["hub"], rec["hub_id"]))
    print("rank            %d [%d,%d] certified=%s torsion %s translates %d regulator %.6g saturation < %d"
          % (rec["rank"], rec["rank_bounds"][0], rec["rank_bounds"][1], rec["rank_certified"],
             rec["torsion_structure"], rec["torsion_translates"], rec["regulator"], rec["saturation_bound"]))
    en = rec["enumeration"]
    print("points          %d kept (%d visited) region radius %s complete=%s certified=%s"
          % (rec["n_points"], en["visited"], rec["region_radius"], rec["complete"], rec["certified"]))
    s = rec["sieve"]
    print("sieve           %s pairs -> %s survivors -> %s edges (%d R-edges, %d other, %d zero-square)"
          % (s.get("pairs_total"), s.get("survivors"), rec["edges"]["n"], rec["edges"]["R_edges"],
             rec["edges"]["other"], rec["edges"]["zero_square"]))
    rp = rec["checks"]["R_pairs"]
    note = (" (SKIPPED: %s)" % rp["skipped"] if rp.get("skipped") else
            " ((A2) VIOLATED: no coverage claim)" if rp.get("A2_violation") else
            " (R in <G, E_tors>)" if rp.get("R_in_lattice") else "")
    print("checks          R-pairs %s/%s confirmed%s; random sample %s pairs (%s true)"
          % (rp["confirmed"], rp["predicted"], note,
             rec["checks"]["random_sample"]["pairs"], rec["checks"]["random_sample"]["true"]))
    print("objects         %s" % rec["counts"])
    for kind in ("septuples", "almost_septuples", "sextuples", "quintuples_multi"):
        for o in rec["objects"][kind]:
            ver = o.get("verification", {})
            tag = "known: %s" % o.get("known_as") if o.get("known_as") else \
                ("in corpus" if o.get("in_corpus") else "NEW (not in known.py / corpus)")
            if kind == "almost_septuples":
                desc = "Q=%s x=%s y=%s" % (o["quintuple"], o["x"], o["y"])
            elif kind == "quintuples_multi":
                desc = "Q=%s X=%s" % (o["quintuple"], o["extensions"])
            else:
                desc = str(o["elements"])
            print("  %-16s %s  [verifiers ok=%s] %s" % (kind[:-1], desc, ver.get("ok"), tag))
    print("coverage        %s" % rec["coverage_statement"])
    print("timing          %s" % {k: round(v, 3) if isinstance(v, float) else v for k, v in rec["timing"].items()})


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # negative rationals such as -7/6 are values, not options: a leading space keeps argparse
    # from reading them as flags (C.to_fraction strips it)
    import re as _re
    argv = [" " + a if _re.fullmatch(r"-[0-9]+(/[0-9]+)?", a) else a for a in argv]
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.hub", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd")

    def common(sp):
        sp.add_argument("--threads", type=int, default=1, choices=(1, 2))
        sp.add_argument("--nprimes", type=int, default=DEFAULT_NPRIMES)
        sp.add_argument("--saturation", type=int, default=1000)
        sp.add_argument("--max-effort", type=int, default=3)
        sp.add_argument("--no-isogeny", action="store_true")
        sp.add_argument("--strict", action="store_true",
                        help="no zero squares in sextuples, almost-septuples, quintuple_multi (septuples "
                             "are always sought with 0 counted as a square, and flagged)")

    one = sub.add_parser("one", help="run one hub")
    one.add_argument("hub", nargs=3)
    g = one.add_mutually_exclusive_group()
    g.add_argument("--height", type=float, help="canonical-height bound B")
    g.add_argument("--points", type=int, help="point budget N")
    one.add_argument("--height-cap", type=float)
    one.add_argument("--json", help="write the per-hub JSON here (atomic)")
    one.add_argument("--run-id")
    one.add_argument("--search-id")
    one.add_argument("--no-corpus", action="store_true", help="do not append to the corpus stores")
    one.add_argument("--sieve", default="c", choices=("c", "python", "none"))
    one.add_argument("--quiet", action="store_true")
    one.add_argument("--archive-root", help="copy the code (as imported) to DIR/code_archive/")
    one.add_argument("--save-graph", action="store_true",
                     help="also write <json stem>.graph.json.gz: every point (lattice coordinates) and edge")
    common(one)

    sel = sub.add_parser("select", help="hub-selection helper: write a ranked hub list")
    sel.add_argument("--out", required=True)
    sel.add_argument("--sources", default="almost,known_sextuple,corpus_sextuple",
                     help="comma list of almost, known_sextuple, corpus_sextuple, order4")
    sel.add_argument("--rank-min", type=int, default=4)
    sel.add_argument("--rank-max", type=int, default=7)
    sel.add_argument("--n-ref", type=float, default=1e4)
    sel.add_argument("--compute-budget", type=float, default=1800.0)
    sel.add_argument("--max-hubs", type=int)
    sel.add_argument("--per-curve-seconds", type=float, default=20.0)
    sel.add_argument("--max-digits", type=int, default=40)

    run = sub.add_parser("run", help="resumable driver over a hub list")
    run.add_argument("--run-id", required=True)
    run.add_argument("--hubs", help="hub list (JSONL; required for a new run)")
    run.add_argument("--resume", action="store_true")
    g2 = run.add_mutually_exclusive_group()
    g2.add_argument("--height", type=float)
    g2.add_argument("--points", type=int)
    run.add_argument("--height-cap", type=float)
    run.add_argument("--hub-seconds", type=float, default=1800.0)
    run.add_argument("--budget-seconds", type=float)
    run.add_argument("--max-hubs", type=int)
    run.add_argument("--retry-failed", action="store_true")
    run.add_argument("--no-corpus", action="store_true")
    run.add_argument("--save-graph", action="store_true", help="per-hub graph sidecar (points, edges)")
    common(run)

    stt = sub.add_parser("status", help="status of a driver run")
    stt.add_argument("--run-id", required=True)

    bn = sub.add_parser("bench", help="throughput at several point budgets")
    bn.add_argument("--hub", nargs=3, default=["243/560", "1147/5040", "7820/567"])
    bn.add_argument("--sizes", type=int, nargs="+", default=[10000, 50000, 100000])
    bn.add_argument("--threads", type=int, default=1, choices=(1, 2))
    bn.add_argument("--json")

    args = ap.parse_args(argv)
    if args.cmd is None:
        ap.print_help()
        return EXIT_USAGE

    if args.cmd == "one":
        try:
            T = tuple(C.to_fraction(s) for s in args.hub)
        except ValueError as ex:
            ap.error(str(ex))
        if args.height is None and args.points is None:
            args.height = 30.0
        # usage errors are decided here, on the input alone; an exception raised later (inside
        # the search) is an error (traceback, exit 1), never a "usage error"
        try:
            check_triple(T, strict=args.strict)
            if args.height is not None and not (math.isfinite(args.height) and args.height >= 0):
                raise ValueError("--height must be finite and >= 0")
            if args.points is not None and args.points < 1:
                raise ValueError("--points must be >= 1")
            if args.height_cap is not None and not (math.isfinite(args.height_cap) and args.height_cap >= 0):
                raise ValueError("--height-cap must be finite and >= 0")
        except ValueError as ex:
            print("usage error: %s" % ex, file=sys.stderr)
            return EXIT_USAGE
        log = (lambda s: None) if args.quiet else (lambda s: print(s, flush=True))
        res, rec = process_hub(T, out_json=Path(args.json) if args.json else None, run_id=args.run_id,
                               search_id=args.search_id, corpus_append=not args.no_corpus, log=log,
                               archive_root=Path(args.archive_root) if args.archive_root else None,
                               save_graph=args.save_graph,
                               height=args.height, points=args.points, height_cap=args.height_cap,
                               strict=args.strict, threads=args.threads, nprimes=args.nprimes,
                               saturation_bound=args.saturation, max_effort=args.max_effort,
                               isogeny_search=not args.no_isogeny, sieve=args.sieve)
        if not args.quiet:
            _print_result(res, rec)
        if septuple_found(res):
            print("SEPTUPLE CANDIDATE: %s" % [o["elements"] for o in rec["objects"]["septuples"]])
            return EXIT_SEPTUPLE
        return EXIT_OK

    if args.cmd == "select":
        select_hubs(Path(args.out), sources=[s for s in args.sources.split(",") if s],
                    rank_min=args.rank_min, rank_max=args.rank_max, n_ref=args.n_ref,
                    compute_budget=args.compute_budget, max_hubs=args.max_hubs,
                    per_curve_seconds=args.per_curve_seconds, max_digits=args.max_digits)
        return EXIT_OK

    if args.cmd == "run":
        d = Driver(args.run_id)
        if args.resume:
            if not d.state_path.exists():
                print("no run %s to resume" % args.run_id, file=sys.stderr)
                return EXIT_USAGE
            d.load()
            d.log("resume run %s (%d hubs, %d with a status)" % (args.run_id, len(d.state["hubs"]),
                                                                   len(d.state["status"])))
        else:
            if not args.hubs:
                ap.error("--hubs is required for a new run")
            if args.height is None and args.points is None:
                args.points = 50000
            params = {"points": args.points, "height": args.height, "height_cap": args.height_cap,
                      "hub_seconds": args.hub_seconds, "threads": args.threads, "strict": args.strict,
                      "nprimes": args.nprimes, "saturation_bound": args.saturation,
                      "max_effort": args.max_effort, "isogeny_search": not args.no_isogeny,
                      "corpus_append": not args.no_corpus, "save_graph": args.save_graph}
            try:
                d.create(Path(args.hubs), params)
            except FileExistsError as ex:
                print(str(ex), file=sys.stderr)
                return EXIT_USAGE
            d.log("new run %s: %d hubs, params %s" % (args.run_id, len(d.state["hubs"]), params))
        try:
            rc = d.run(budget_seconds=args.budget_seconds, max_hubs=args.max_hubs, retry_failed=args.retry_failed)
        except RuntimeError as ex:
            print(str(ex), file=sys.stderr)
            return EXIT_USAGE
        d.log("status %s" % json.dumps(d.status()))
        return rc

    if args.cmd == "status":
        d = Driver(args.run_id)
        if not d.state_path.exists():
            print("no run %s" % args.run_id, file=sys.stderr)
            return EXIT_USAGE
        d.load()
        print(json.dumps(d.status(), indent=1))
        return EXIT_OK

    if args.cmd == "bench":
        rows = bench(tuple(C.to_fraction(s) for s in args.hub), sizes=args.sizes, threads=args.threads)
        out = {"hub": args.hub, "rows": rows, "provenance": provenance(), "utc": utc_now()}
        if args.json:
            atomic_write_json(Path(args.json), out)
        print(json.dumps(rows, indent=1, default=str))
        return EXIT_OK
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
