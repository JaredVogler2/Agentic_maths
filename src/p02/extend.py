#!/usr/bin/env python3
"""Certified extension engine for rational Diophantine tuples (P02).

Given a rational Diophantine k-tuple S (k >= 3), find the x with S u {x} a Diophantine
(k+1)-tuple: x != 0, x not in S, and s*x + 1 a rational square for every s in S (0 = 0^2
is accepted and flagged ``zero_square``, as in the frozen convention; ``strict=True``
drops such x, and then S itself must have no zero square).  The result carries explicit
coverage metadata.

Method (derivation and proofs: docstring of src/p02/mw.py).
  1. Pick a triple {a, b, c} in S and build the integral model
     E_abc : Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab),  X = D^2 abc x,  P = (0, D^3 abc).
     The x extending {a, b, c} are exactly the x(T), T in (P + 2E(Q)) \\ {O}.
  2. Mordell-Weil: PARI ellrank (the rank is certified iff the number of independent
     points found equals an upper bound; if ellrank finds too few, the known coset points
     P and T_y (y in S minus the triple) are tried, then ellrank on the curves isogenous
     to E_abc, whose points are mapped back and whose upper bounds also bound the rank),
     elltors, ellsaturation(., Bsat), LLL on the height pairing matrix H, and an
     independent 2-saturation check (phi-rank r + 2).
  3. Enumerate the coset P + 2E(Q) = { sum v_i G_i + t : v = p (mod 2), t in t_P + 2E_tors }
     up to sign, over a box |v_i| <= L or an ellipsoid v^T H v <= B, map T -> x = X/k,
     and test the other k - 3 conditions exactly with integer square tests.
  4. Coverage.  The enumerated region always covers the sub-coset P + 2<G, E_tors> up to
     the *region radius*: for a box min_i (L_i+1)^2 / (H^{-1})_ii (and the weaker
     lambda_min(H) (min L_i + 1)^2), for an ellipsoid B, and +inf when r = 0 (finite
     sub-coset).  This becomes a *coverage claim* -- every x in Ext(S) whose point T_x on
     E_abc has canonical height hhat(T_x) <= radius is found -- only for a certified run:
     rank certified (A1) and enumeration complete.  ``ExtensionResult.radius`` is that
     certified radius, and None otherwise; ``coverage_statement()`` then reads
     "NO COVERAGE CLAIM (...)".  Remaining assumptions of a certified claim: (A2)
     <G, E_tors> = E(Q), proven by ellsaturation only at primes < Bsat (and at p = 2 also
     by the phi-rank); (A3) PARI heights accurate at 256 bits.  The result lists them in
     ``assumptions()``.

Default triple (``choose_triple``): all triples are ranked by (effort-0 ellrank upper
bound R, "effort 0 already found R points" first, indices), and the first one whose
TripleMW certifies the rank is used; if none does, the first candidate is used and the
result says so (``triple_choice``) and makes no coverage claim.

Independent cross-checks (functions below; exercised by tests/p02/test_extend.py):
  (i)   cross_check(): run the engine on two different triples of S and compare the
        extension sets on the common coverage region (x with hhat_1 <= radius_1 and
        hhat_2 <= radius_2), in both directions;
  (ii)  brute_force_extensions(): every x = p/q with |p|, q <= N, found by a numpy
        modular sieve with exact final tests; compared with the engine by
        brute_force_check();
  (iii) regular_check(): the regular extensions (d_+- for triples, e_+- for quadruples),
        derived independently here and compared with src/p02/regular.py when present,
        must appear whenever they are in coverage.
A check reports ``agree`` = True only if the compared results are certified (otherwise
there is no coverage to check, and ``reason`` says so) and nothing is missing.

Every returned extension is re-verified with an independent Fraction/isqrt checker
(``_is_diophantine``) before it is reported.  ``as_json()`` records the parameters
(rand_seed, efforts, saturation bound, isogeny search), the source commit and the SHA-256
of extend.py/mw.py, the command line, library versions, host and start time.

Usage:
    python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --height 40
    python3 -m src.p02.extend 1 3 8 120 --triple 0,1,2 --box 6 --json out.json
    python3 -m src.p02.extend 1 3 8 120 --height 30 --cross 1,2,3 --brute 300
    python3 -m src.p02.extend --bench            # points/second table (rank 4, 5, 6)
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import numbers
import os
import shlex
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from math import isqrt
from typing import Dict, List, Optional, Sequence, Tuple

import gmpy2

try:  # package import (python3 -m src.p02.extend, tests)
    from .mw import TripleMW, default_pari, json_float, triple_model
except ImportError:  # pragma: no cover - direct script execution
    sys.path.insert(0, os.path.dirname(__file__))
    from mw import TripleMW, default_pari, json_float, triple_model  # type: ignore

INF = float("inf")
_ENGINE_FILES = ("extend.py", "mw.py")


def _source_sha256() -> Dict[str, Optional[str]]:
    here = os.path.dirname(os.path.abspath(__file__))
    out: Dict[str, Optional[str]] = {}
    for name in _ENGINE_FILES:
        try:
            with open(os.path.join(here, name), "rb") as fh:
                out[name] = hashlib.sha256(fh.read()).hexdigest()
        except OSError:  # pragma: no cover
            out[name] = None
    return out


_SOURCE_SHA256 = _source_sha256()      # hashes of the code as imported (the code that runs)


# ----------------------------------------------------------------------------
# independent exact checker (Fraction + math.isqrt only; shares nothing with mw.py)
# ----------------------------------------------------------------------------
def _sqrt_q(q: Fraction) -> Optional[Fraction]:
    if q < 0:
        return None
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    return Fraction(rn, rd) if rn * rn == n and rd * rd == d else None


def _is_diophantine(xs: Sequence[Fraction], strict: bool = False) -> bool:
    xs = [Fraction(x) for x in xs]
    if any(x == 0 for x in xs) or len(set(xs)) != len(xs):
        return False
    for u, w in combinations(xs, 2):
        s = _sqrt_q(u * w + 1)
        if s is None or (strict and s == 0):
            return False
    return True


def _check_input(xs: Sequence[Fraction], strict: bool) -> None:
    if len(xs) < 3:
        raise ValueError("need k >= 3 elements")
    if not _is_diophantine(xs):
        raise ValueError("input is not a rational Diophantine tuple")
    if strict and not _is_diophantine(xs, strict=True):
        pairs = [(str(u), str(w)) for u, w in combinations(xs, 2) if u * w + 1 == 0]
        raise ValueError("strict=True needs an input without zero squares, but s*t + 1 = 0 for %s"
                         % pairs)


# ----------------------------------------------------------------------------
# provenance
# ----------------------------------------------------------------------------
def _pkg_version(name: str) -> Optional[str]:
    try:
        from importlib.metadata import version
        return version(name)
    except Exception:  # pragma: no cover
        return None


def provenance(started_utc: Optional[str] = None) -> dict:
    """Source commit, engine source hashes, command line, library versions, host, start time."""
    import platform
    import subprocess

    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    def git(*args) -> Optional[str]:
        try:
            p = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=30)
            return p.stdout.strip() if p.returncode == 0 else None
        except Exception:  # pragma: no cover
            return None

    status = git("status", "--porcelain", "--", "src/p02/extend.py", "src/p02/mw.py")
    cpu_model = None
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.startswith("model name"):
                    cpu_model = line.split(":", 1)[1].strip()
                    break
    except OSError:  # pragma: no cover
        pass
    try:
        pari_version = str(default_pari()("version()"))
    except Exception:  # pragma: no cover
        pari_version = None
    try:
        load = [round(v, 2) for v in os.getloadavg()]
    except OSError:  # pragma: no cover
        load = None
    return {
        "source_commit": git("rev-parse", "HEAD"),
        "engine_files_modified_since_commit": None if status is None else bool(status),
        "engine_source_sha256": dict(_SOURCE_SHA256),
        "argv": list(sys.argv), "executable": sys.executable, "cwd": os.getcwd(),
        "versions": {"python": sys.version.split()[0], "pari": pari_version,
                     "cypari2": _pkg_version("cypari2"), "gmpy2": str(gmpy2.version()),
                     "numpy": _pkg_version("numpy")},
        "host": {"node": platform.node(), "platform": platform.platform(),
                 "cpu_count": os.cpu_count(), "cpu_model": cpu_model, "loadavg_at_report": load},
        "start_time_utc": started_utc,
    }


def _utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------
# result containers
# ----------------------------------------------------------------------------
@dataclass
class Extension:
    x: Fraction
    v: Tuple[int, ...]          # T = sum v_i G_i + torsion[t_index] on E_abc
    t_index: int
    height: float               # hhat(T) = v^T H v, cross-checked against ellheight
    zero_square: bool           # some s*x + 1 == 0

    def as_json(self) -> dict:
        return {"x": str(self.x), "v": list(self.v), "t_index": self.t_index,
                "height": self.height, "zero_square": self.zero_square}


@dataclass
class ExtensionResult:
    elements: List[Fraction]
    triple: Tuple[int, int, int]
    mw: TripleMW
    region: str                     # "box" or "ellipsoid"
    bound: object                   # the requested region: L_i list (box) or B (ellipsoid)
    region_radius: float            # hhat radius of the region in the sub-coset P + 2<G, E_tors>
    region_radius_eig: Optional[float]   # eigenvalue-form region radius (box only)
    points: int                     # coset points visited (lexicographically positive reps)
    seconds: float
    complete: bool
    strict: bool
    extensions: Dict[Fraction, Extension] = field(default_factory=dict)
    triple_checks: int = 0          # points on which the 3 triple conditions were re-tested
    x_zero_seen: int = 0            # points with x = 0 (T = +-P), excluded
    x_in_tuple: List[Fraction] = field(default_factory=list)  # elements of S passing all tests (excluded)
    check_triple: str = "sample"
    max_points: Optional[int] = None
    mw_seconds: float = 0.0
    started_utc: Optional[str] = None
    triple_choice: Optional[dict] = None

    @property
    def certified(self) -> bool:
        """True iff rank certified and enumeration complete (saturation caveat still applies)."""
        return self.mw.rank_certified and self.complete

    @property
    def radius(self) -> Optional[float]:
        """Certified coverage radius (hhat on E_abc; +inf for a certified rank 0), or None."""
        return self.region_radius if self.certified else None

    certified_radius = radius

    @property
    def radius_eig(self) -> Optional[float]:
        """Certified eigenvalue-form radius (box only), or None."""
        return self.region_radius_eig if self.certified else None

    def assumptions(self) -> List[str]:
        mw = self.mw
        out = []
        out.append("(A1) rank certified: %d independent points, rank upper bound %d%s"
                   % (mw.r, mw.rank_upper,
                      "" if not mw.points_added else
                      " (points added to ellrank's: %s)" % ", ".join(mw.points_added))
                   if mw.rank_certified else
                   "RANK UNCERTIFIED: %d independent points, rank bounds [%d, %d]; "
                   "no completeness claim" % (mw.r, mw.rank_lower, mw.rank_upper))
        out.append("(A2) generators + torsion generate E(Q): proven at primes < %d by ellsaturation "
                   "(and at p = 2 by the phi-rank %d = r + 2); primes >= %d dividing the index are "
                   "not excluded" % (mw.saturation_bound, mw.phi_rank, mw.saturation_bound))
        out.append("(A3) PARI canonical heights accurate at 256 bits; radii shrunk by 1e-9")
        if not self.complete:
            out.append("ENUMERATION INCOMPLETE (point budget max_points=%s hit after %d points); "
                       "no completeness claim" % (self.max_points, self.points))
        if self.triple_choice and self.triple_choice.get("warning"):
            out.append("TRIPLE CHOICE: %s" % self.triple_choice["warning"])
        return out

    def coverage_statement(self) -> str:
        a, b, c = (self.elements[i] for i in self.triple)
        curve = "E_{%s,%s,%s}" % (a, b, c)
        if not self.certified:
            why = []
            if not self.mw.rank_certified:
                why.append("rank not certified: %d independent points, rank bounds [%d, %d]"
                           % (self.mw.r, self.mw.rank_lower, self.mw.rank_upper))
            if not self.complete:
                why.append("enumeration incomplete: stopped after %d points (max_points)" % self.points)
            return ("NO COVERAGE CLAIM (%s). The %d extension(s) listed are verified exactly, but "
                    "other extensions of S may exist at any height on %s."
                    % ("; ".join(why), len(self.extensions), curve))
        kind = " (no zero squares)" if self.strict else " (0 accepted as a square)"
        if self.radius == INF:
            return ("Every x != 0, x not in S, with S u {x} Diophantine%s is in the extension set: "
                    "rank %s(Q) = 0 is certified (A1: PARI's 2-descent upper bound 0 is trusted), "
                    "so the coset P + 2E(Q) is finite (torsion points only), and all of its "
                    "points were visited." % (kind, curve))
        return ("Every x != 0, x not in S, with S u {x} Diophantine%s, whose point T_x on "
                "%s has canonical height hhat(T_x) <= %.6f, is in the extension set "
                "(%s region, %s), under assumptions (A1)-(A3)." %
                (kind, curve, self.radius, self.region,
                 "L=%s" % self.bound if self.region == "box" else "B=%s" % self.bound))

    def sorted_extensions(self) -> List[Extension]:
        return sorted(self.extensions.values(), key=lambda e: (e.height, e.x))

    def as_json(self, with_provenance: bool = True) -> dict:
        """Strict-JSON-safe dict (no inf/nan: infinite radii are the string "inf")."""
        md = self.mw.metadata()
        d = {
            "elements": [str(x) for x in self.elements],
            "triple_indices": list(self.triple),
            "triple_choice": self.triple_choice,
            "curve": md,
            "region": self.region,
            "requested_bound": self.bound,
            "region_radius": json_float(self.region_radius),
            "region_radius_eig": json_float(self.region_radius_eig),
            "region_radius_meaning": ("every point of the sub-coset P + 2<G,E_tors> with hhat <= "
                                      "region_radius lies in the requested region (always true; "
                                      "a coverage claim only if certified)"),
            "certified": self.certified,
            "certified_radius": json_float(self.radius),
            "certified_radius_eig": json_float(self.radius_eig),
            "radius_inequality": ("box: hhat(T) < (L_i+1)^2/(H^-1)_ii for all i => |v_i| <= L_i "
                                  "(Cauchy-Schwarz in the H inner product); eigenvalue form "
                                  "hhat(T) < lambda_min (L+1)^2 => |v|_inf <= L; ellipsoid: "
                                  "direct (v^T H v <= B enumerated by Fincke-Pohst with margin)"),
            "complete": self.complete,
            "strict": self.strict,
            "check_triple": self.check_triple,
            "max_points": self.max_points,
            "points_examined": self.points,
            "seconds": self.seconds,
            "mw_seconds": self.mw_seconds,
            "points_per_second": self.points / self.seconds if self.seconds > 0 else None,
            "assumptions": self.assumptions(),
            "coverage_statement": self.coverage_statement(),
            "triple_condition_rechecks": self.triple_checks,
            "x_zero_points": self.x_zero_seen,
            "tuple_elements_met": [str(x) for x in self.x_in_tuple],
            "extensions": [e.as_json() for e in self.sorted_extensions()],
        }
        if with_provenance:
            d["provenance"] = provenance(self.started_utc)
        return d


# ----------------------------------------------------------------------------
# the engine
# ----------------------------------------------------------------------------
def _square_testers(ys: Sequence[Fraction], k: Fraction):
    """For each y: (A, B) with y*x + 1 = (A num + B den) / (B den) when x = X/k, X = num/den.

    x = num*kd / (den*kn) with k = kn/kd, so y x + 1 = (yn kd num + yd kn den) / (yd kn den).
    The rational (A num + B den)/(B den) is a square iff (A num + B den) * B * den is a
    perfect square integer (>= 0): u/w is a square iff u*w = (u/w) * w^2 is.
    """
    kn, kd = k.numerator, k.denominator
    return [(gmpy2.mpz(y.numerator * kd), gmpy2.mpz(y.denominator * kn)) for y in ys]


def _passes(testers, num, den) -> bool:
    for A, B in testers:
        z = (A * num + B * den) * B * den
        if z < 0 or not gmpy2.is_square(z):
            return False
    return True


def extend(elements: Sequence, triple: Optional[Sequence[int]] = None, L=None,
           height: Optional[float] = None, pari=None, saturation_bound: int = 1000,
           strict: bool = False, check_triple: str = "sample", max_points: Optional[int] = None,
           mw: Optional[TripleMW] = None, rand_seed: int = 1, max_effort: int = 3,
           isogeny_search: bool = True) -> ExtensionResult:
    """Extensions of the Diophantine tuple ``elements`` via the triple ``triple`` (indices).

    Exactly one of ``L`` (box |v_i| <= L; an integer or a list per coordinate) or ``height``
    (ellipsoid hhat <= height) must be given.  ``triple`` defaults to choose_triple_mw()
    (or to the triple of ``mw`` when an ``mw`` is passed).  ``check_triple``: "all"
    re-tests the three triple conditions on every visited point (an exact check of the
    2-descent claim), "sample" on every 64th point, "none" never.  ``max_points``: stop
    after that many points (the result is then incomplete: no coverage claim).
    ``rand_seed``, ``max_effort``, ``isogeny_search``, ``saturation_bound``: passed to
    TripleMW (recorded in the metadata).  ``strict=True`` requires an input without zero
    squares.  Deterministic.
    """
    xs = [Fraction(x) for x in elements]
    _check_input(xs, strict)
    if (L is None) == (height is None):
        raise ValueError("give exactly one of L (box) or height (ellipsoid)")
    if height is not None:
        height = float(height)
        if not (math.isfinite(height) and height >= 0):
            raise ValueError("height must be a finite number >= 0")
    if check_triple not in ("all", "sample", "none"):
        raise ValueError("check_triple must be 'all', 'sample' or 'none'")
    started = _utc_now()
    pari = pari if pari is not None else default_pari()
    t_mw = time.time()
    if triple is None and mw is not None:
        try:
            triple = tuple(xs.index(v) for v in (mw.a, mw.b, mw.c))
        except ValueError:
            raise ValueError("mw's triple is not contained in the tuple") from None
    if triple is None:
        triple, mw, choice = choose_triple_mw(xs, pari=pari, saturation_bound=saturation_bound,
                                              rand_seed=rand_seed, max_effort=max_effort,
                                              isogeny_search=isogeny_search)
    else:
        triple = tuple(int(i) for i in triple)
        if len(triple) != 3 or len(set(triple)) != 3 or not all(0 <= i < len(xs) for i in triple):
            raise ValueError("triple must be three distinct indices into the tuple")
        choice = {"method": "given", "triple": list(triple)}
    a, b, c = (xs[i] for i in triple)
    others = [xs[i] for i in range(len(xs)) if i not in triple]
    if mw is None:
        mw = TripleMW(a, b, c, pari=pari, saturation_bound=saturation_bound, extra_x=others,
                      rand_seed=rand_seed, max_effort=max_effort, isogeny_search=isogeny_search)
    elif (mw.a, mw.b, mw.c) != (a, b, c):
        raise ValueError("mw does not match the triple")
    mw_seconds = time.time() - t_mw

    if L is not None:
        region = "box"
        if not isinstance(L, numbers.Integral):
            L = list(L)
        bound = mw._box_bounds(L)
        if any(Li < 0 for Li in bound):
            raise ValueError("box bounds must be >= 0")
        region_radius, region_radius_eig = mw.box_radius(bound, lattice_only=True)
    else:
        region, bound = "ellipsoid", height
        region_radius = height if mw.r else INF   # r = 0: the finite sub-coset is visited completely
        region_radius_eig = None

    testers = _square_testers(others, mw.k)
    triple_testers = _square_testers([a, b, c], mw.k)
    sample = {"all": 1, "sample": 64, "none": 0}[check_triple]
    elem_set = set(xs)
    res = ExtensionResult(elements=xs, triple=triple, mw=mw, region=region, bound=bound,
                          region_radius=region_radius, region_radius_eig=region_radius_eig,
                          points=0, seconds=0.0, complete=True, strict=strict,
                          check_triple=check_triple, max_points=max_points,
                          mw_seconds=mw_seconds, started_utc=started, triple_choice=choice)
    counter = {"points": 0}
    t0 = time.time()
    for T, v, ti in mw.enumerate_coset(region, bound, counter):
        n = counter["points"]
        if max_points is not None and n > max_points:
            res.complete = False
            counter["points"] -= 1
            break
        if len(T) == 1:
            continue                       # O: no x
        X = T[0]
        num, den = gmpy2.mpz(int(X.numerator())), gmpy2.mpz(int(X.denominator()))
        if sample and n % sample == 0:
            res.triple_checks += 1
            if not _passes(triple_testers, num, den):
                raise AssertionError("2-descent claim violated at v=%s t=%d" % (v, ti))
        if num == 0:
            res.x_zero_seen += 1
            continue
        if not _passes(testers, num, den):
            continue
        x = Fraction(int(num), int(den)) / mw.k
        if x in elem_set:
            if x not in res.x_in_tuple:
                res.x_in_tuple.append(x)
            continue
        # exact, independent verification of the whole (k+1)-tuple
        if not _is_diophantine(xs + [x]):
            raise AssertionError("fast test accepted x=%s but the exact check fails" % x)
        zero_sq = any(s * x + 1 == 0 for s in xs)
        if strict and zero_sq:
            continue
        h = mw.quad(v) if mw.r else 0.0
        h_pari = mw.height(T)
        if abs(h - h_pari) > 1e-6 * max(1.0, h):
            raise AssertionError("height mismatch %r vs %r" % (h, h_pari))
        if x not in res.extensions:
            res.extensions[x] = Extension(x=x, v=v, t_index=ti, height=h_pari, zero_square=zero_sq)
    res.points = counter["points"]
    res.seconds = time.time() - t0
    return res


CHOICE_RULE = ("triples ranked by (effort-0 ellrank upper bound R after setrand(rand_seed); "
               "'effort 0 found R points' first; indices); the first whose TripleMW certifies "
               "the rank is used (lower rank = fewer lattice points below a given height; heights "
               "on different curves are not comparable, so this is a work heuristic)")


def triple_candidates(elements: Sequence, pari=None, rand_seed: int = 1) -> List[dict]:
    """Every triple of ``elements`` with its effort-0 ellrank data, sorted by the choice key."""
    pari = pari if pari is not None else default_pari()
    xs = [Fraction(x) for x in elements]
    out = []
    for idx in combinations(range(len(xs)), 3):
        ainvs, _, _ = triple_model(*(xs[i] for i in idx))
        pari.setrand(int(rand_seed))
        rk = pari.ellrank(pari.ellinit(ainvs))
        R, npts = int(rk[1]), len(rk[3])
        out.append({"triple": idx, "ellrank": [int(rk[0]), R], "points": npts,
                    "key": (R, 0 if npts >= R else 1, idx)})
    out.sort(key=lambda c: c["key"])
    return out


def choose_triple_mw(elements: Sequence, pari=None, saturation_bound: int = 1000,
                     rand_seed: int = 1, max_effort: int = 3, isogeny_search: bool = True
                     ) -> Tuple[Tuple[int, int, int], TripleMW, dict]:
    """Default triple and its TripleMW (see CHOICE_RULE), plus a report of the choice.

    TripleMW is built for the candidates in key order until one certifies the rank; if none
    does, the first candidate is returned and the report carries a warning.
    """
    pari = pari if pari is not None else default_pari()
    xs = [Fraction(x) for x in elements]
    cands = triple_candidates(xs, pari=pari, rand_seed=rand_seed)
    tried = []
    first = None
    for cand in cands:
        idx = cand["triple"]
        others = [xs[i] for i in range(len(xs)) if i not in idx]
        mw = TripleMW(*(xs[i] for i in idx), pari=pari, saturation_bound=saturation_bound,
                      extra_x=others, rand_seed=rand_seed, max_effort=max_effort,
                      isogeny_search=isogeny_search)
        tried.append({"triple": list(idx), "effort0_ellrank": cand["ellrank"],
                      "effort0_points": cand["points"], "rank_certified": mw.rank_certified,
                      "independent_points": mw.r, "rank_bounds": [mw.rank_lower, mw.rank_upper]})
        if first is None:
            first = (idx, mw)
        if mw.rank_certified:
            return idx, mw, {"method": "auto", "rule": CHOICE_RULE, "triple": list(idx),
                             "certified": True, "tried": tried, "warning": None}
    idx, mw = first
    return idx, mw, {"method": "auto", "rule": CHOICE_RULE, "triple": list(idx), "certified": False,
                     "tried": tried,
                     "warning": "no triple of S has a certified rank at these settings; using %s "
                                "(no coverage claim)" % (idx,)}


def choose_triple(elements: Sequence, pari=None, **kw) -> Tuple[int, int, int]:
    """Indices of the default triple (choose_triple_mw; keyword arguments are passed on)."""
    return choose_triple_mw(elements, pari=pari, **kw)[0]


# ----------------------------------------------------------------------------
# (i) cross-check on a different triple
# ----------------------------------------------------------------------------
def height_on(mw: TripleMW, x) -> Optional[float]:
    """hhat of the point T_x on mw's curve, or None if x does not extend mw's triple."""
    T = mw.point_from_x(x)
    if T is None:
        return None
    return mw.height(T)


def _height_required(mw: TripleMW, x) -> float:
    h = height_on(mw, x)
    if h is None:
        raise RuntimeError("x = %s extends the tuple but has no point on E_{%s,%s,%s}"
                           % (x, mw.a, mw.b, mw.c))
    return h


def _in_coverage(h: float, radius: Optional[float]) -> bool:
    return radius is not None and h <= radius


def compare_results(r1: ExtensionResult, r2: ExtensionResult) -> dict:
    """Compare two engine runs on the same tuple (different triples) on the common coverage.

    For x found by run 1, compute hhat_2(T_x); if <= radius_2, run 2 must have found x
    (and symmetrically).  ``agree`` needs both runs certified.  Identical triples are
    rejected (the comparison would be vacuous).
    """
    if [str(x) for x in r1.elements] != [str(x) for x in r2.elements]:
        raise ValueError("different tuples")
    if sorted(r1.triple) == sorted(r2.triple):
        raise ValueError("both runs use the triple %s; the comparison would be vacuous"
                         % (tuple(sorted(r1.triple)),))
    rep = {"triple1": list(r1.triple), "triple2": list(r2.triple),
           "radius1": json_float(r1.radius), "radius2": json_float(r2.radius),
           "certified1": r1.certified, "certified2": r2.certified,
           "found1": sorted(map(str, r1.extensions)), "found2": sorted(map(str, r2.extensions)),
           "missing_in_2": [], "missing_in_1": [], "common": [], "only_1_outside_2": [],
           "only_2_outside_1": []}
    for x in r1.extensions:
        h2 = _height_required(r2.mw, x)
        if _in_coverage(h2, r2.radius):
            if x not in r2.extensions:
                rep["missing_in_2"].append(str(x))
            else:
                rep["common"].append(str(x))
        else:
            rep["only_1_outside_2"].append((str(x), h2))
    for x in r2.extensions:
        h1 = _height_required(r1.mw, x)
        if _in_coverage(h1, r1.radius):
            if x not in r1.extensions:
                rep["missing_in_1"].append(str(x))
        else:
            rep["only_2_outside_1"].append((str(x), h1))
    rep["common"].sort()
    rep["mismatch"] = bool(rep["missing_in_1"] or rep["missing_in_2"])
    rep["agree"] = r1.certified and r2.certified and not rep["mismatch"]
    if not (r1.certified and r2.certified):
        rep["reason"] = "not both runs certified: no common coverage to compare"
    return rep


def cross_check(elements: Sequence, triple1, triple2, height1: float, height2: float,
                pari=None, **kw) -> dict:
    """Run the engine (ellipsoid regions) on two different triples and compare (compare_results)."""
    if sorted(int(i) for i in triple1) == sorted(int(i) for i in triple2):
        raise ValueError("cross_check needs two different triples, got %s twice" % (tuple(triple1),))
    r1 = extend(elements, triple=triple1, height=height1, pari=pari, **kw)
    r2 = extend(elements, triple=triple2, height=height2, pari=pari, **kw)
    rep = compare_results(r1, r2)
    rep["results"] = (r1, r2)
    return rep


# ----------------------------------------------------------------------------
# (ii) brute-force small-height enumerator
# ----------------------------------------------------------------------------
_SIEVE_MODULI = (64 * 9 * 5 * 7, 11 * 13 * 17, 19 * 23 * 29, 31 * 37 * 41, 43 * 47 * 53)


def brute_force_extensions(elements: Sequence, N: int, strict: bool = False) -> List[Fraction]:
    """All x = p/q (lowest terms, 1 <= q <= N, 1 <= |p| <= N), x not in S, S u {x} Diophantine.

    For x = p/q and y = yn/yd: y x + 1 = (yn p + yd q)/(yd q), which is a square iff
    Z = (yn p + yd q) * yd * q is a perfect square.  numpy discards (p, q) with
    Z mod m not a square residue mod m, for the moduli in _SIEVE_MODULI.  This is sound,
    since a perfect square is a square mod every m.  Survivors get the exact isqrt test
    and a final _is_diophantine check.  Independent of mw.py and PARI.  ``strict=True``
    rejects Z = 0 and requires an input without zero squares (ValueError otherwise).
    """
    import numpy as np

    xs = [Fraction(x) for x in elements]
    _check_input(xs, strict)
    sq_tables = []
    for m in _SIEVE_MODULI:
        t = np.zeros(m, dtype=bool)
        t[(np.arange(m, dtype=np.int64) ** 2) % m] = True
        sq_tables.append((m, t))
    P = np.arange(-N, N + 1, dtype=np.int64)
    P = P[P != 0]
    out = []
    elem_set = set(xs)
    for q in range(1, N + 1):
        p = P[np.gcd(P, q) == 1]
        for y in xs:
            if p.size == 0:
                break
            yn, yd = y.numerator, y.denominator
            for m, tab in sq_tables:
                z = (((yn % m) * p + (yd % m) * q) % m) * ((yd * q) % m) % m
                p = p[tab[z]]
                if p.size == 0:
                    break
        for pv in p.tolist():
            x = Fraction(pv, q)
            if x in elem_set:
                continue
            ok = True
            for y in xs:
                Z = (y.numerator * pv + y.denominator * q) * y.denominator * q
                if Z < 0 or isqrt(Z) ** 2 != Z or (strict and Z == 0):
                    ok = False
                    break
            if ok:
                if not _is_diophantine(xs + [x], strict=strict):
                    raise RuntimeError("brute force: integer test accepted x = %s but the exact "
                                       "check rejects it" % x)
                out.append(x)
    return sorted(out)


def brute_force_check(res: ExtensionResult, N: int) -> dict:
    """Compare an engine result with brute_force_extensions(N) (both directions).

    (a) every engine extension with max(|p|, q) <= N is found by brute force (soundness;
        checked for every result);
    (b) every brute-force x whose point has hhat <= res.radius is found by the engine
        (completeness; needs a certified result, otherwise ``agree`` is False and
        ``reason`` says why).
    """
    brute = brute_force_extensions(res.elements, N, strict=res.strict)
    rep = {"N": N, "brute": [str(x) for x in brute], "engine": sorted(map(str, res.extensions)),
           "certified": res.certified, "coverage_radius": json_float(res.radius),
           "engine_small_missing_in_brute": [], "brute_in_coverage_missing_in_engine": [],
           "brute_outside_coverage": []}
    bset = set(brute)
    for x in res.extensions:
        if max(abs(x.numerator), x.denominator) <= N and x not in bset:
            rep["engine_small_missing_in_brute"].append(str(x))
    for x in brute:
        h = _height_required(res.mw, x)
        if _in_coverage(h, res.radius):
            if x not in res.extensions:
                rep["brute_in_coverage_missing_in_engine"].append(str(x))
        else:
            rep["brute_outside_coverage"].append((str(x), h))
    rep["mismatch"] = bool(rep["engine_small_missing_in_brute"]
                           or rep["brute_in_coverage_missing_in_engine"])
    rep["agree"] = res.certified and not rep["mismatch"]
    if not res.certified:
        rep["reason"] = "result not certified: completeness (b) cannot be checked"
    return rep


# ----------------------------------------------------------------------------
# (iii) regular extensions (derived independently here)
# ----------------------------------------------------------------------------
def _root(x: Fraction, y: Fraction) -> Fraction:
    r = _sqrt_q(x * y + 1)
    if r is None:
        raise ValueError("not a Diophantine pair")
    return r


def regular_extensions_own(elements: Sequence) -> List[Fraction]:
    """Regular extensions (not filtered): d_+- for a triple, e_+- for a quadruple.

    Triple (Arkin-Hoggatt-Straus): d = a + b + c + 2abc +- 2 r_ab r_ac r_bc.
    Quadruple (Dujella 1997), p = abcd != 1:
        e = [(a+b+c+d)(p+1) + 2(abc+abd+acd+bcd) +- 2 prod r_xy] / (p - 1)^2.
    The identities are checked exactly on every call (s*e + 1 must be a square for all s).
    """
    xs = [Fraction(x) for x in elements]
    if len(xs) == 3:
        a, b, c = xs
        rst = _root(a, b) * _root(a, c) * _root(b, c)
        base = a + b + c + 2 * a * b * c
        out = [base + 2 * rst, base - 2 * rst]
    elif len(xs) == 4:
        a, b, c, d = xs
        p = a * b * c * d
        if p == 1:
            return []
        R = Fraction(1)
        for u, w in combinations(xs, 2):
            R *= _root(u, w)
        num = (a + b + c + d) * (p + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d)
        out = [(num + 2 * R) / (p - 1) ** 2, (num - 2 * R) / (p - 1) ** 2]
    else:
        raise ValueError("regular extensions are defined here for k = 3, 4")
    for e in out:
        if not all(_sqrt_q(s * e + 1) is not None for s in xs):
            raise RuntimeError("regular identity failed for %s" % e)
    return out


def regular_check(res: ExtensionResult) -> dict:
    """The genuine regular extensions of S (k = 3 or 4) that lie in coverage must be found.

    Also compares regular_extensions_own with src/p02/regular.py (if importable).  Each
    distinct value is reported once (d_+ = d_- when some r_xy = 0).  ``agree`` needs a
    certified result.
    """
    xs = res.elements
    own = regular_extensions_own(xs)
    distinct = list(dict.fromkeys(own))
    rep = {"regular": [str(e) for e in distinct], "in_coverage": [], "outside": [], "missing": [],
           "excluded": [], "regular_py": None, "certified": res.certified,
           "coverage_radius": json_float(res.radius)}
    try:
        from . import regular as REG
        other = REG.triple_ext(*xs) if len(xs) == 3 else REG.quad_ext(*xs)
        rep["regular_py"] = sorted(map(str, other)) == sorted(map(str, own))
    except Exception as ex:  # pragma: no cover - module absent or changed
        rep["regular_py"] = "unavailable: %s" % ex
    for e in distinct:
        if e == 0 or e in xs or not _is_diophantine(xs + [e], strict=res.strict):
            rep["excluded"].append(str(e))
            continue
        h = _height_required(res.mw, e)
        if _in_coverage(h, res.radius):
            rep["in_coverage"].append((str(e), h))
            if e not in res.extensions:
                rep["missing"].append(str(e))
        else:
            rep["outside"].append((str(e), h))
    rep["mismatch"] = bool(rep["missing"]) or rep["regular_py"] is False
    rep["agree"] = res.certified and not rep["mismatch"]
    if not res.certified:
        rep["reason"] = "result not certified: no coverage to check"
    return rep


# ----------------------------------------------------------------------------
# benchmark
# ----------------------------------------------------------------------------
BENCH_CURVES = {  # (tuple, triple) with certified ranks 4, 5, 6 (seed 1, Gibbs 2016)
    4: (["243/560", "1147/5040", "1100/63", "7820/567", "95/112"], (0, 1, 3)),
    5: (["243/560", "1147/5040", "1100/63", "7820/567", "95/112"], (0, 1, 2)),
    6: (["243/560", "1147/5040", "1100/63", "7820/567", "95/112"], (0, 3, 4)),
}


def bench(Ls: Sequence[int] = (2, 4, 6, 8, 10), ranks: Sequence[int] = (4, 5, 6),
          max_points: int = 300000, pari=None) -> List[dict]:
    """Points/second of the box enumeration |v_i| <= L for rank 4, 5, 6 curves (seed 1 triples).

    For every L, the ellipsoid run with B = sharp box radius is also timed.  It covers the
    same certified height with fewer points.  Boxes estimated above ``max_points`` points
    are skipped.
    """
    pari = pari if pari is not None else default_pari()
    rows = []
    for r in ranks:
        elems, tri = BENCH_CURVES[r]
        xs = [Fraction(e) for e in elems]
        mw = TripleMW(*(xs[i] for i in tri), pari=pari,
                      extra_x=[xs[i] for i in range(len(xs)) if i not in tri])
        if not (mw.r == r and mw.rank_certified):
            raise AssertionError("bench curve of rank %d not certified" % r)
        for L in Ls:
            if (L + 1) ** r // 2 > max_points:
                break
            box = extend(xs, triple=tri, mw=mw, pari=pari, check_triple="none", L=L)
            ell = extend(xs, triple=tri, mw=mw, pari=pari, check_triple="none",
                         height=box.region_radius)
            row = {"rank": r, "L": L, "points": box.points, "seconds": box.seconds,
                   "radius": box.radius, "radius_eig": box.radius_eig,
                   "extensions": sorted(map(str, box.extensions)),
                   "ell_points": ell.points, "ell_seconds": ell.seconds,
                   "ell_extensions": sorted(map(str, ell.extensions))}
            row["points_per_second"] = row["points"] / max(row["seconds"], 1e-9)
            row["ell_points_per_second"] = row["ell_points"] / max(row["ell_seconds"], 1e-9)
            rows.append(row)
    return rows


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------
def _fmt_radius(v: Optional[float]) -> str:
    return "none" if v is None else ("inf" if v == INF else "%.4f" % v)


def _print_result(res: ExtensionResult) -> None:
    md = res.mw
    print("tuple           %s" % [str(x) for x in res.elements])
    print("triple          %s = %s  (%s)" % (res.triple, [str(res.elements[i]) for i in res.triple],
                                             (res.triple_choice or {}).get("method", "given")))
    print("curve ainvs     %s" % [str(v) for v in md.ainvs])
    print("rank            [%d, %d] r=%d certified=%s  torsion %s  saturation < %d  phi-rank %d"
          % (md.rank_lower, md.rank_upper, md.r, md.rank_certified, md.torsion_structure,
             md.saturation_bound, md.phi_rank))
    if md.points_added:
        print("points added    %s" % md.points_added)
    print("lambda_min      %s   max (H^-1)_ii %.6f   regulator %.6g"
          % (_fmt_radius(md.lambda_min), max(md.Hinv_diag) if md.Hinv_diag else 0.0, md.regulator))
    print("P coords        %s (+ torsion #%d); coset torsion %s"
          % (md.p_coords, md.tP_index, md.coset_torsion))
    print("region          %s %s  region radius %s%s" % (
          res.region, res.bound, _fmt_radius(res.region_radius),
          "" if res.region_radius_eig is None else "  (eigenvalue form %s)" % _fmt_radius(res.region_radius_eig)))
    print("points          %d in %.2fs (%.0f/s; MW data %.2fs) complete=%s certified=%s"
          % (res.points, res.seconds, res.points / max(res.seconds, 1e-9), res.mw_seconds,
             res.complete, res.certified))
    print("coverage        %s" % ("certified radius %s" % _fmt_radius(res.radius) if res.certified
                                  else "NO COVERAGE CLAIM"))
    print("extensions      %d" % len(res.extensions))
    for e in res.sorted_extensions():
        print("   %-40s hhat=%9.4f v=%s t=%d%s" % (e.x, e.height, list(e.v), e.t_index,
                                                   "  ZERO_SQUARE" if e.zero_square else ""))
    for s in res.assumptions():
        print("assumption      %s" % s)
    print(res.coverage_statement())


def _parse_triple(ap, s: str, k: int) -> Tuple[int, ...]:
    try:
        t = tuple(int(i) for i in s.split(","))
    except ValueError:
        ap.error("triple %r: expected three comma-separated indices, e.g. 0,1,2" % s)
    if len(t) != 3 or len(set(t)) != 3 or not all(0 <= i < k for i in t):
        ap.error("triple %r: need three distinct indices in 0..%d" % (s, k - 1))
    return t


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.extend", description=__doc__.split("\n")[0])
    ap.add_argument("elements", nargs="*", help="the tuple (k >= 3 rationals, e.g. 1 3 8 120)")
    ap.add_argument("--triple", help="indices, e.g. 0,1,2 (default: choose_triple)")
    ap.add_argument("--box", type=int, help="box |v_i| <= L")
    ap.add_argument("--height", type=float, help="ellipsoid hhat <= B (default 30 if no --box)")
    ap.add_argument("--saturation", type=int, default=1000, help="ellsaturation bound Bsat")
    ap.add_argument("--rand-seed", type=int, default=1, help="PARI setrand seed for ellrank")
    ap.add_argument("--max-effort", type=int, default=3, help="maximal ellrank effort")
    ap.add_argument("--no-isogeny", action="store_true", help="do not search the isogeny class")
    ap.add_argument("--max-points", type=int, help="stop after N points (result then uncertified)")
    ap.add_argument("--strict", action="store_true", help="reject zero squares")
    ap.add_argument("--check-triple", default="sample", choices=("all", "sample", "none"))
    ap.add_argument("--cross", help="a different triple for cross-check (i), e.g. 1,2,3")
    ap.add_argument("--cross-height", type=float, help="height for the second triple")
    ap.add_argument("--brute", type=int, help="brute-force cross-check (ii) with |p|,q <= N")
    ap.add_argument("--json", help="write the result (and checks) as strict JSON")
    ap.add_argument("--bench", action="store_true", help="points/second table")
    args = ap.parse_args(argv)
    wall0, wall0_utc = time.time(), _utc_now()
    if args.bench:
        print("rank  L   box points   seconds   pts/s  radius(sharp)  radius(eig) | "
              "ellipsoid points  seconds   pts/s | extensions")
        for row in bench():
            print("%4d %2d %12d %9.2f %7.0f %14.2f %12.2f | %16d %8.2f %7.0f | %s"
                  % (row["rank"], row["L"], row["points"], row["seconds"],
                     row["points_per_second"], row["radius"], row["radius_eig"],
                     row["ell_points"], row["ell_seconds"], row["ell_points_per_second"],
                     row["extensions"]), flush=True)
        return 0
    if len(args.elements) < 3:
        ap.error("need a Diophantine tuple of at least 3 elements (or --bench)")
    try:
        xs = [Fraction(s) for s in args.elements]
    except (ValueError, ZeroDivisionError) as ex:
        ap.error("cannot parse the elements: %s" % ex)
    if args.box is not None and args.height is not None:
        ap.error("give at most one of --box and --height")
    tri = _parse_triple(ap, args.triple, len(xs)) if args.triple else None
    t2 = _parse_triple(ap, args.cross, len(xs)) if args.cross else None
    if tri is not None and t2 is not None and sorted(tri) == sorted(t2):
        ap.error("--cross %s is the same triple as --triple: the comparison would be vacuous" % args.cross)
    if args.box is None and args.height is None:
        args.height = 30.0
    common = dict(strict=args.strict, saturation_bound=args.saturation, rand_seed=args.rand_seed,
                  max_effort=args.max_effort, isogeny_search=not args.no_isogeny)
    try:
        res = extend(xs, triple=tri, L=args.box, height=args.height, check_triple=args.check_triple,
                     max_points=args.max_points, **common)
    except ValueError as ex:
        ap.error(str(ex))
    if t2 is not None and sorted(t2) == sorted(res.triple):
        ap.error("--cross %s is the triple chosen for the main run: the comparison would be "
                 "vacuous; pick another triple" % args.cross)
    _print_result(res)
    out = {"command_line": " ".join(["python3 -m src.p02.extend"] + [shlex.quote(a) for a in argv]),
           "result": res.as_json()}
    mismatch = False
    if len(xs) in (3, 4):
        rc = regular_check(res)
        print("regular check   %s" % {k: rc[k] for k in ("regular", "missing", "outside", "agree")})
        out["regular_check"] = rc
        mismatch |= rc["mismatch"]
    if t2 is not None:
        r2 = extend(xs, triple=t2, height=args.cross_height or args.height or 30.0,
                    check_triple=args.check_triple, max_points=args.max_points, **common)
        rep = compare_results(res, r2)
        print("cross check     triple %s radius %s: agree=%s common=%s missing1=%s missing2=%s"
              % (t2, _fmt_radius(r2.radius), rep["agree"], rep["common"], rep["missing_in_1"],
                 rep["missing_in_2"]))
        out["cross_check"] = rep
        out["cross_result"] = r2.as_json(with_provenance=False)
        mismatch |= rep["mismatch"]
    if args.brute:
        rep = brute_force_check(res, args.brute)
        print("brute check     N=%d brute=%s agree=%s" % (args.brute, rep["brute"], rep["agree"]))
        out["brute_check"] = rep
        mismatch |= rep["mismatch"]
    out["mismatch"] = mismatch
    out["wall_clock"] = {"start_utc": wall0_utc, "end_utc": _utc_now(),
                         "seconds": round(time.time() - wall0, 3)}
    if args.json:
        tmp = args.json + ".tmp"             # atomic: a crash never leaves a truncated file
        with open(tmp, "w") as fh:
            json.dump(out, fh, indent=1, allow_nan=False, default=str)
        os.replace(tmp, args.json)
    if mismatch:
        print("MISMATCH in a cross-check (see above)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
