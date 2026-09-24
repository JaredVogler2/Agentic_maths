#!/usr/bin/env python3
"""Certified extension engine for rational Diophantine tuples (P02).

Given a rational Diophantine k-tuple S (k >= 3), find the x with S u {x} a Diophantine
(k+1)-tuple: x != 0, x not in S, and s*x + 1 a rational square for every s in S (0 = 0^2
is accepted and flagged ``zero_square``, as in the frozen convention; ``strict=True``
drops such x).  The result carries explicit coverage metadata.

Method (derivation and proofs: docstring of src/p02/mw.py).
  1. Pick a triple {a, b, c} in S and build the integral model
     E_abc : Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab),  X = D^2 abc x,  P = (0, D^3 abc).
     The x extending {a, b, c} are exactly the x(T), T in (P + 2E(Q)) \\ {O}.
  2. Mordell-Weil: PARI ellrank (the rank is certified iff the number of independent
     points found equals ellrank's upper bound; if ellrank finds too few, the known coset
     points P and T_y (y in S minus the triple) are tried as extra points), elltors,
     ellsaturation(., Bsat), LLL on the height pairing matrix H.
  3. Enumerate the coset P + 2E(Q) = { sum v_i G_i + t : v = p (mod 2), t in t_P + 2E_tors }
     up to sign, over a box |v_i| <= L or an ellipsoid v^T H v <= B, map T -> x = X/k,
     and test the other k - 3 conditions exactly with integer square tests.
  4. Coverage: every x in Ext(S) whose point T_x on E_abc has canonical height
     hhat(T_x) <= radius is found.  For a box, radius = min_i (L_i+1)^2 / (H^{-1})_ii,
     and also the weaker radius_eig = lambda_min(H) (min L_i + 1)^2.  For an ellipsoid,
     radius = B.  Assumptions: certified rank; <G, E_tors> = E(Q), where saturation is
     proven only at primes < Bsat; PARI heights accurate at 256 bits.  The result lists
     them in ``assumptions``.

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

Every returned extension is re-verified with an independent Fraction/isqrt checker
(``_is_diophantine``) before it is reported.

Usage:
    python3 -m src.p02.extend 243/560 1147/5040 1100/63 7820/567 95/112 --height 40
    python3 -m src.p02.extend 1 3 8 120 --triple 0,1,2 --box 6 --json out.json
    python3 -m src.p02.extend 1 3 8 --height 30 --brute 300
    python3 -m src.p02.extend --bench            # points/second table (rank 4, 5, 6)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from math import isqrt
from typing import Dict, List, Optional, Sequence, Tuple

import gmpy2

try:  # package import (python3 -m src.p02.extend, tests)
    from .mw import TripleMW, default_pari, triple_model
except ImportError:  # pragma: no cover - direct script execution
    sys.path.insert(0, __import__("os").path.dirname(__file__))
    from mw import TripleMW, default_pari, triple_model  # type: ignore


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
    bound: object                   # L_i list (box) or B (ellipsoid)
    radius: float                   # coverage radius in hhat on E_abc
    radius_eig: Optional[float]     # eigenvalue-form radius (box only)
    points: int                     # coset points visited (lexicographically positive reps)
    seconds: float
    complete: bool
    strict: bool
    extensions: Dict[Fraction, Extension] = field(default_factory=dict)
    triple_checks: int = 0          # points on which the 3 triple conditions were re-tested
    x_zero_seen: int = 0            # points with x = 0 (T = +-P), excluded
    x_in_tuple: List[Fraction] = field(default_factory=list)  # elements of S passing all tests (excluded)

    @property
    def certified(self) -> bool:
        """True iff rank certified and enumeration complete (saturation caveat still applies)."""
        return self.mw.rank_certified and self.complete

    def assumptions(self) -> List[str]:
        out = []
        out.append("rank certified: %d independent points, ellrank upper bound %d%s"
                   % (self.mw.r, self.mw.rank_upper,
                      "" if not self.mw.points_added else
                      " (points added to ellrank's: %s)" % ", ".join(self.mw.points_added))
                   if self.mw.rank_certified else
                   "RANK UNCERTIFIED: %d independent points, ellrank bounds [%d, %d]; "
                   "no completeness claim" % (self.mw.r, self.mw.rank_lower, self.mw.rank_upper))
        out.append("generators + torsion generate E(Q): proven at primes < %d by ellsaturation; "
                   "primes >= %d dividing the index are not excluded" %
                   (self.mw.saturation_bound, self.mw.saturation_bound))
        out.append("PARI canonical heights accurate at 256 bits; radii shrunk by 1e-9")
        if not self.complete:
            out.append("ENUMERATION INCOMPLETE (point budget hit); no completeness claim")
        return out

    def coverage_statement(self) -> str:
        a, b, c = (self.elements[i] for i in self.triple)
        return ("Every x != 0, x not in S, with S u {x} Diophantine%s, whose point T_x on "
                "E_{%s,%s,%s} has canonical height hhat(T_x) <= %.6f, is in the extension set "
                "(%s region, %s)." %
                (" (no zero squares)" if self.strict else " (0 accepted as a square)",
                 a, b, c, self.radius, self.region,
                 "L=%s" % self.bound if self.region == "box" else "B=%s" % self.bound))

    def sorted_extensions(self) -> List[Extension]:
        return sorted(self.extensions.values(), key=lambda e: (e.height, e.x))

    def as_json(self) -> dict:
        md = self.mw.metadata()
        return {
            "elements": [str(x) for x in self.elements],
            "triple_indices": list(self.triple),
            "curve": md,
            "region": self.region,
            "bound": self.bound,
            "radius": self.radius,
            "radius_eig": self.radius_eig,
            "radius_inequality": ("box: hhat(T) < (L_i+1)^2/(H^-1)_ii for all i => |v_i| <= L_i "
                                  "(Cauchy-Schwarz in the H inner product); eigenvalue form "
                                  "hhat(T) < lambda_min (L+1)^2 => |v|_inf <= L; ellipsoid: "
                                  "direct (v^T H v <= B enumerated by Fincke-Pohst with margin)"),
            "points_examined": self.points,
            "seconds": self.seconds,
            "points_per_second": self.points / self.seconds if self.seconds > 0 else None,
            "complete": self.complete,
            "certified": self.certified,
            "strict": self.strict,
            "assumptions": self.assumptions(),
            "coverage_statement": self.coverage_statement(),
            "triple_condition_rechecks": self.triple_checks,
            "x_zero_points": self.x_zero_seen,
            "tuple_elements_met": [str(x) for x in self.x_in_tuple],
            "extensions": [e.as_json() for e in self.sorted_extensions()],
        }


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
           mw: Optional[TripleMW] = None) -> ExtensionResult:
    """Extensions of the Diophantine tuple ``elements`` via the triple ``triple`` (indices).

    Exactly one of ``L`` (box |v_i| <= L; an int or a list per coordinate) or ``height``
    (ellipsoid hhat <= height) must be given.  ``triple`` defaults to choose_triple().
    ``check_triple``: "all" re-tests the three triple conditions on every visited point
    (an exact check of the 2-descent claim), "sample" on every 64th point, "none" never.
    ``max_points``: stop after that many points (the result is then marked incomplete).
    Deterministic.
    """
    xs = [Fraction(x) for x in elements]
    if len(xs) < 3:
        raise ValueError("need k >= 3 elements")
    if not _is_diophantine(xs):
        raise ValueError("input is not a rational Diophantine tuple")
    if (L is None) == (height is None):
        raise ValueError("give exactly one of L (box) or height (ellipsoid)")
    pari = pari if pari is not None else default_pari()
    if triple is None:
        triple = choose_triple(xs, pari=pari)
    triple = tuple(int(i) for i in triple)
    if len(set(triple)) != 3:
        raise ValueError("triple must be three distinct indices")
    a, b, c = (xs[i] for i in triple)
    others = [xs[i] for i in range(len(xs)) if i not in triple]
    if mw is None:
        mw = TripleMW(a, b, c, pari=pari, saturation_bound=saturation_bound, extra_x=others)
    elif (mw.a, mw.b, mw.c) != (a, b, c):
        raise ValueError("mw does not match the triple")

    if L is not None:
        region, bound = "box", ([int(L)] * mw.r if isinstance(L, int) else [int(v) for v in L])
        radius, radius_eig = mw.box_radius(bound)
    else:
        region, bound = "ellipsoid", float(height)
        radius, radius_eig = float(height), None
    if mw.r == 0:          # finite coset (torsion only): every point is visited
        radius = float("inf")

    testers = _square_testers(others, mw.k)
    triple_testers = _square_testers([a, b, c], mw.k)
    sample = {"all": 1, "sample": 64, "none": 0}[check_triple]
    elem_set = set(xs)
    res = ExtensionResult(elements=xs, triple=triple, mw=mw, region=region, bound=bound,
                          radius=radius, radius_eig=radius_eig, points=0, seconds=0.0,
                          complete=True, strict=strict)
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


def choose_triple(elements: Sequence, pari=None) -> Tuple[int, int, int]:
    """Deterministic default triple: smallest ellrank upper bound, then certified, then lexicographic.

    Lower rank means fewer lattice points below a given height.  Heights on different
    curves are not comparable, so this is a work heuristic, not a coverage statement.
    """
    pari = pari if pari is not None else default_pari()
    xs = [Fraction(x) for x in elements]
    best = None
    for idx in combinations(range(len(xs)), 3):
        ainvs, _, _ = triple_model(*(xs[i] for i in idx))
        rk = pari.ellrank(pari.ellinit(ainvs))
        key = (int(rk[1]), 0 if int(rk[0]) == int(rk[1]) else 1, idx)
        if best is None or key < best:
            best = key
    return best[2]


# ----------------------------------------------------------------------------
# (i) cross-check on a different triple
# ----------------------------------------------------------------------------
def height_on(mw: TripleMW, x) -> Optional[float]:
    """hhat of the point T_x on mw's curve, or None if x does not extend mw's triple."""
    T = mw.point_from_x(x)
    if T is None:
        return None
    return mw.height(T)


def compare_results(r1: ExtensionResult, r2: ExtensionResult) -> dict:
    """Compare two engine runs on the same tuple (different triples) on the common coverage.

    For x found by run 1, compute hhat_2(T_x); if <= radius_2, run 2 must have found x
    (and symmetrically).  Returns a report with ``agree`` and the lists involved.
    """
    if [str(x) for x in r1.elements] != [str(x) for x in r2.elements]:
        raise ValueError("different tuples")
    rep = {"triple1": r1.triple, "triple2": r2.triple, "radius1": r1.radius,
           "radius2": r2.radius, "found1": sorted(map(str, r1.extensions)),
           "found2": sorted(map(str, r2.extensions)), "missing_in_2": [], "missing_in_1": [],
           "common": [], "only_1_outside_2": [], "only_2_outside_1": []}
    for x in r1.extensions:
        h2 = height_on(r2.mw, x)
        assert h2 is not None
        if h2 <= r2.radius:
            if x not in r2.extensions:
                rep["missing_in_2"].append(str(x))
            else:
                rep["common"].append(str(x))
        else:
            rep["only_1_outside_2"].append((str(x), h2))
    for x in r2.extensions:
        h1 = height_on(r1.mw, x)
        assert h1 is not None
        if h1 <= r1.radius:
            if x not in r1.extensions:
                rep["missing_in_1"].append(str(x))
        else:
            rep["only_2_outside_1"].append((str(x), h1))
    rep["common"].sort()
    rep["agree"] = (not rep["missing_in_1"] and not rep["missing_in_2"]
                    and r1.certified and r2.certified)
    return rep


def cross_check(elements: Sequence, triple1, triple2, height1: float, height2: float,
                pari=None, **kw) -> dict:
    """Run the engine (ellipsoid regions) on two triples and compare (compare_results)."""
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
    and a final _is_diophantine check.  Independent of mw.py and PARI.
    """
    import numpy as np

    xs = [Fraction(x) for x in elements]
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
                assert _is_diophantine(xs + [x], strict=strict)
                out.append(x)
    return sorted(out)


def brute_force_check(res: ExtensionResult, N: int) -> dict:
    """Compare an engine result with brute_force_extensions(N) (both directions).

    (a) every engine extension with max(|p|, q) <= N is found by brute force;
    (b) every brute-force x whose point has hhat <= res.radius is found by the engine.
    """
    brute = brute_force_extensions(res.elements, N, strict=res.strict)
    rep = {"N": N, "brute": [str(x) for x in brute], "engine": sorted(map(str, res.extensions)),
           "engine_small_missing_in_brute": [], "brute_in_coverage_missing_in_engine": [],
           "brute_outside_coverage": []}
    bset = set(brute)
    for x in res.extensions:
        if max(abs(x.numerator), x.denominator) <= N and x not in bset:
            rep["engine_small_missing_in_brute"].append(str(x))
    for x in brute:
        h = height_on(res.mw, x)
        assert h is not None
        if h <= res.radius:
            if x not in res.extensions:
                rep["brute_in_coverage_missing_in_engine"].append(str(x))
        else:
            rep["brute_outside_coverage"].append((str(x), h))
    rep["agree"] = (not rep["engine_small_missing_in_brute"]
                    and not rep["brute_in_coverage_missing_in_engine"])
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
        assert all(_sqrt_q(s * e + 1) is not None for s in xs), "regular identity failed"
    return out


def regular_check(res: ExtensionResult) -> dict:
    """The genuine regular extensions of S (k = 3 or 4) that lie in coverage must be found.

    Also compares regular_extensions_own with src/p02/regular.py (if importable).
    """
    xs = res.elements
    own = regular_extensions_own(xs)
    rep = {"regular": [str(e) for e in own], "in_coverage": [], "outside": [], "missing": [],
           "excluded": [], "regular_py": None}
    try:
        from . import regular as REG
        other = REG.triple_ext(*xs) if len(xs) == 3 else REG.quad_ext(*xs)
        rep["regular_py"] = sorted(map(str, other)) == sorted(map(str, own))
    except Exception as ex:  # pragma: no cover - module absent or changed
        rep["regular_py"] = "unavailable: %s" % ex
    for e in own:
        if e == 0 or e in xs or not _is_diophantine(xs + [e], strict=res.strict):
            rep["excluded"].append(str(e))
            continue
        h = height_on(res.mw, e)
        if h <= res.radius:
            rep["in_coverage"].append((str(e), h))
            if e not in res.extensions:
                rep["missing"].append(str(e))
        else:
            rep["outside"].append((str(e), h))
    rep["agree"] = not rep["missing"] and rep["regular_py"] is not False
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
        mw = TripleMW(*(xs[i] for i in tri), pari=pari)
        assert mw.r == r
        for L in Ls:
            if (L + 1) ** r // 2 > max_points:
                break
            box = extend(xs, triple=tri, mw=mw, pari=pari, check_triple="none", L=L)
            ell = extend(xs, triple=tri, mw=mw, pari=pari, check_triple="none",
                         height=box.radius)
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
def _print_result(res: ExtensionResult) -> None:
    md = res.mw
    print("tuple           %s" % [str(x) for x in res.elements])
    print("triple          %s = %s" % (res.triple, [str(res.elements[i]) for i in res.triple]))
    print("curve ainvs     %s" % [str(v) for v in md.ainvs])
    print("rank            [%d, %d] certified=%s  torsion %s  saturation < %d"
          % (md.rank_lower, md.rank_upper, md.rank_certified, md.torsion_structure,
             md.saturation_bound))
    print("lambda_min      %.6f   max (H^-1)_ii %.6f   regulator %.6g"
          % (md.lambda_min, max(md.Hinv_diag) if md.Hinv_diag else 0.0, md.regulator))
    print("P coords        %s (+ torsion #%d); coset torsion %s"
          % (md.p_coords, md.tP_index, md.coset_torsion))
    print("region          %s %s  radius %.4f%s" % (res.region, res.bound, res.radius,
          "" if res.radius_eig is None else "  (eigenvalue form %.4f)" % res.radius_eig))
    print("points          %d in %.2fs (%.0f/s) complete=%s certified=%s"
          % (res.points, res.seconds, res.points / max(res.seconds, 1e-9), res.complete,
             res.certified))
    print("extensions      %d" % len(res.extensions))
    for e in res.sorted_extensions():
        print("   %-40s hhat=%9.4f v=%s t=%d%s" % (e.x, e.height, list(e.v), e.t_index,
                                                   "  ZERO_SQUARE" if e.zero_square else ""))
    for s in res.assumptions():
        print("assumption      %s" % s)
    print(res.coverage_statement())


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("elements", nargs="*")
    ap.add_argument("--triple", help="indices, e.g. 0,1,2 (default: choose_triple)")
    ap.add_argument("--box", type=int, help="box |v_i| <= L")
    ap.add_argument("--height", type=float, help="ellipsoid hhat <= B")
    ap.add_argument("--saturation", type=int, default=1000)
    ap.add_argument("--strict", action="store_true", help="reject zero squares")
    ap.add_argument("--check-triple", default="sample", choices=("all", "sample", "none"))
    ap.add_argument("--cross", help="second triple for cross-check (i), e.g. 1,2,3")
    ap.add_argument("--cross-height", type=float, help="height for the second triple")
    ap.add_argument("--brute", type=int, help="brute-force cross-check (ii) with |p|,q <= N")
    ap.add_argument("--json", help="write the result (and checks) as JSON")
    ap.add_argument("--bench", action="store_true", help="points/second table")
    args = ap.parse_args(argv)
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
    xs = [Fraction(s) for s in args.elements]
    tri = tuple(int(i) for i in args.triple.split(",")) if args.triple else None
    if args.box is None and args.height is None:
        args.height = 30.0
    res = extend(xs, triple=tri, L=args.box, height=args.height, strict=args.strict,
                 saturation_bound=args.saturation, check_triple=args.check_triple)
    _print_result(res)
    out = {"result": res.as_json()}
    if len(xs) in (3, 4):
        rc = regular_check(res)
        print("regular check   %s" % {k: rc[k] for k in ("regular", "missing", "outside", "agree")})
        out["regular_check"] = rc
    if args.cross:
        t2 = tuple(int(i) for i in args.cross.split(","))
        r2 = extend(xs, triple=t2, height=args.cross_height or args.height or 30.0,
                    strict=args.strict, saturation_bound=args.saturation)
        rep = compare_results(res, r2)
        print("cross check     triple %s radius %.3f: agree=%s common=%s missing1=%s missing2=%s"
              % (t2, r2.radius, rep["agree"], rep["common"], rep["missing_in_1"],
                 rep["missing_in_2"]))
        out["cross_check"] = rep
    if args.brute:
        rep = brute_force_check(res, args.brute)
        print("brute check     N=%d brute=%s agree=%s" % (args.brute, rep["brute"], rep["agree"]))
        out["brute_check"] = rep
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(out, fh, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
