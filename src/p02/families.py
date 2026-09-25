#!/usr/bin/env python3
"""SG3: parametric families behind the known almost-septuples (P02).

Research note: research/P02_FAMILIES.md.  Tests: tests/p02/test_families.py.  Everything here is
exact (``Fraction``); PARI (cypari2) is used only for the optional point searches, rank
computations and symbolic eliminations, Singular only for the recorded genus computations (see
the note), sympy only for the optional symbolic checks.

1. Pair-walk coordinates (derived here; exact identities tested)
----------------------------------------------------------------
Fix a Diophantine pair {p, q}, pq + 1 = rho^2.  The rationals u with pu + 1 = alpha^2 and
qu + 1 = beta^2 are the points (alpha, beta) of the conic q alpha^2 - p beta^2 = q - p, with
u = (alpha^2 - 1)/p.  The matrix M = [[rho, p], [q, rho]] (det 1) preserves the conic, and
    d_+(p, q, u) = x-value of M (alpha, beta),   d_-(p, q, u) = x-value of M^{-1} (alpha, beta)
(regular.triple_ext), because p d_+ + 1 = (rho alpha + p beta)^2 and q d_+ + 1 = (q alpha +
rho beta)^2.  So the regular quadruples {p, q, u, v} are the edges of the orbits of M: a "walk"
v_n = x(M^n (alpha_0, beta_0)).  Consecutive walk elements satisfy v_n v_{n+1} + 1 =
(rho v_n + alpha_n beta_n)^2, and v_{n-1} + v_{n+1} = 2(p + q) + (4 rho^2 - 2) v_n.

2. The P4 core of seeds 1 and 2 (derived here)
----------------------------------------------
Seed 1 and seed 2 both contain a "P4 sextuple" K = {p, q, v_{-1}, v_0, v_1, v_2}: a pair {p, q}, a
walk of length 4 around it, and the regular quintuple R5{q, v_{-1}, v_0, v_1, v_2}.
    seed 1: {p, q} = {a5, x},  walk (a3, a1, a2, a4),  and y = d(a1,a2,a4) = d(a2,a3,a5);
    seed 2: {p, q} = {a2, a3}, walk (a5, a1, x, a4),   and y = e(a1,a2,a3,a4) (y*a5 accidental).
With S = v_0 + v_1 the relation R5 becomes an octic in S over Q(p, rho) that factors as
f(S; p, rho) f(S; p, -rho) g(S) (Singular; the seeds lie on f), f quadratic in S:
    f = p^2 (rho^2 - 1) S^2 + f_1 S + f_0      (P4_COEFFS below).
disc_S f = 16 p^2 rho^2 (rho^2 + p rho - 1)^2 (rho^2 - 1) [(rho^2 - 1) p^2 + 2 rho^3 p +
rho^2 (rho^2 - 1)], a conic in (p, w) for fixed rho, parametrised by u:
    p = (2 rho^4 + 2 u rho^3 - rho^2 + u^2) / (2 u (1 - rho^2)).
So the S-level surface is RATIONAL with coordinates (rho, u) (p4_S).  The P4 sextuples are the
points (rho, u) with h1(rho, u) and h2(rho, u) = h1(-rho, -u) both squares (p4_from_ru):
    v_0 - v_1 = sqrt(D2),   D2 = h1 h2 / (4 u^2 (rho^2-1)^2 (rho + u)^2 (2 rho^3 - rho + u)^2),
    (p v_0 + 1) h2 = square   (the Diophantine class of v_0 over the pair).
h1 is monic quartic in u, so w^2 = h1(rho, u) is an elliptic surface over the rho-line (a K3
surface: after minimalisation its singular fibres are I4, IV, IV, 2 I2, 4 I1, I4) and the
P4 sextuples are the rational points of the fibre product of two such K3 surfaces over the
(rho, u)-plane, fibred over the rho-line in genus-5 curves.

Usage:
    python3 -m src.p02.families                      # exact checks, seeds, P4 census summary
    python3 -m src.p02.families --verify-all OUT     # certificates + both verifiers
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

try:  # package import (python3 -m src.p02.families, tests)
    from .regular import (is_diophantine_tuple, is_regular_quadruple, pair_ext, quad_ext,
                          rational_sqrt, regular_quintuple_relation, triple_ext)
except ImportError:  # pragma: no cover - executed as a plain script from src/p02
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from regular import (is_diophantine_tuple, is_regular_quadruple, pair_ext,  # type: ignore
                         quad_ext, rational_sqrt, regular_quintuple_relation, triple_ext)

F = Fraction
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def fmt(x: Fraction) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def is_square(v) -> bool:
    return rational_sqrt(Fraction(v)) is not None


# ============================================================================
# 1. pair-walk coordinates
# ============================================================================
def walk(p, rho, alpha0, beta0, lo: int = -1, hi: int = 2) -> Dict[int, Fraction]:
    """{n: v_n} for lo <= n <= hi, v_n = (alpha_n^2 - 1)/p with (alpha_n, beta_n) = M^n (alpha0, beta0).

    (alpha0, beta0) must lie on q alpha^2 - p beta^2 = q - p with q = (rho^2 - 1)/p.
    """
    p, rho, a0, b0 = map(Fraction, (p, rho, alpha0, beta0))
    q = (rho * rho - 1) / p
    if q * a0 * a0 - p * b0 * b0 != q - p:
        raise ValueError("(alpha0, beta0) is not on the conic of the pair")
    out = {0: (a0 * a0 - 1) / p}
    a, b = a0, b0
    for n in range(1, hi + 1):
        a, b = rho * a + p * b, q * a + rho * b
        out[n] = (a * a - 1) / p
    a, b = a0, b0
    for n in range(-1, lo - 1, -1):
        a, b = rho * a - p * b, -q * a + rho * b
        out[n] = (a * a - 1) / p
    return out


def walk_from_elements(p, q, v0, v1) -> Optional[Tuple[Fraction, Fraction, Fraction]]:
    """(rho, alpha0, beta0) with rho^2 = pq+1 >= 0 such that M (alpha0, beta0) gives v1, or None."""
    p, q, v0, v1 = map(Fraction, (p, q, v0, v1))
    rho = rational_sqrt(p * q + 1)
    a0, b0 = rational_sqrt(p * v0 + 1), rational_sqrt(q * v0 + 1)
    if None in (rho, a0, b0):
        return None
    for r in (rho, -rho):
        for sa in (1, -1):
            A, B = sa * a0, b0
            A1 = r * A + p * B
            if (A1 * A1 - 1) / p == v1:
                return r, A, B
    return None


# ============================================================================
# 2. the P4 core
# ============================================================================
def p4_coeffs(p, rho) -> Tuple[Fraction, Fraction, Fraction]:
    """(c2, c1, c0) of the quadratic f(S) = c2 S^2 + c1 S + c0 whose roots S = v0 + v1 give P4s."""
    p, r = Fraction(p), Fraction(rho)
    c2 = p * p * (r * r - 1)
    c1 = (-4 * p * r ** 6 - 8 * p * p * r ** 5 + (-4 * p ** 3 + 6 * p) * r ** 4 + 12 * p * p * r ** 3
          + 2 * p ** 3 * r * r - 4 * p * p * r + 2 * p ** 3 - 2 * p)
    c0 = (4 * r ** 8 + (-8 * p * p - 11) * r ** 6 - 4 * p * r ** 5 + (4 * p ** 4 + 2 * p * p + 9) * r ** 4
          + (-12 * p ** 3 + 8 * p) * r ** 3 + (-3 * p ** 4 + 4 * p * p - 1) * r * r
          + (4 * p ** 3 - 4 * p) * r - (p * p - 1) ** 2)
    return c2, c1, c0


def p4_h1(rho, u) -> Fraction:
    r, u = Fraction(rho), Fraction(u)
    return (16 * r ** 10 - 16 * r ** 9 - 12 * r ** 8 + (48 * u + 16) * r ** 7 + (16 * u * u - 40 * u) * r ** 6
            + (-16 * u * u - 40 * u - 4) * r ** 5 + (12 * u * u + 36 * u + 1) * r ** 4
            + (8 * u ** 3 + 4 * u * u + 8 * u) * r ** 3 + (-4 * u ** 3 - 14 * u * u - 8 * u) * r * r
            + (u ** 4 + 4 * u * u))


def p4_h2(rho, u) -> Fraction:
    return p4_h1(-Fraction(rho), -Fraction(u))


def p4_p(rho, u) -> Fraction:
    r, u = Fraction(rho), Fraction(u)
    return (2 * r ** 4 + 2 * u * r ** 3 - r * r + u * u) / (2 * u * (1 - r * r))


def p4_S(rho, u) -> Fraction:
    """The root S = v0 + v1 of p4_coeffs(p4_p(rho,u), rho) selected by u."""
    r, u = Fraction(rho), Fraction(u)
    num = (-16 * r ** 10 + 12 * r ** 8 - 48 * u * r ** 7 - 16 * u * u * r ** 6 + 40 * u * r ** 5
           + (-4 * u * u - 1) * r ** 4 + (-8 * u ** 3 - 8 * u) * r ** 3 - 2 * u * u * r * r
           + (-u ** 4 + 4 * u * u))
    den = 2 * u * (r * r - 1) * (2 * r ** 4 + 2 * u * r ** 3 - r * r + u * u)
    return num / den


@dataclass
class P4Data:
    rho: Fraction
    u: Fraction
    p: Fraction
    q: Fraction
    S: Fraction
    D2: Fraction
    h1: Fraction
    h2: Fraction
    elements: Optional[Tuple[Fraction, ...]] = None   # (p, q, v_-1, v_0, v_1, v_2) if rational
    reason: str = ""


def p4_from_ru(rho, u) -> P4Data:
    """The P4 configuration over the point (rho, u) of the rational S-surface.

    elements is set iff D2 and p v0 + 1 are squares (equivalently h1 and h2 are squares) and the
    six numbers are nonzero and distinct and form a Diophantine sextuple.
    """
    r, u = Fraction(rho), Fraction(u)
    if u == 0 or r * r == 1 or r == 0:
        raise ValueError("degenerate (rho, u)")
    p = p4_p(r, u)
    if p == 0:
        raise ValueError("p = 0")
    q = (r * r - 1) / p
    S = p4_S(r, u)
    sg = p + q
    P01 = (S - sg) ** 2 / (4 * r * r) - 1
    D2 = S * S - 4 * P01
    d = P4Data(r, u, p, q, S, D2, p4_h1(r, u), p4_h2(r, u))
    z = rational_sqrt(D2)
    if z is None:
        d.reason = "D2 not a square"
        return d
    v0, v1 = (S + z) / 2, (S - z) / 2
    if not is_square(p * v0 + 1):
        d.reason = "p v0 + 1 not a square"
        return d
    vm1 = 2 * sg + (4 * r * r - 2) * v0 - v1
    v2 = 2 * sg + (4 * r * r - 2) * v1 - v0
    els = (p, q, vm1, v0, v1, v2)
    if not is_diophantine_tuple(els):
        d.reason = "not a Diophantine sextuple (degenerate)"
        return d
    d.elements = els
    return d


def is_p4_sextuple(els: Sequence) -> bool:
    """(p, q, v-1, v0, v1, v2): Diophantine, walk around {p,q}, and R5{q, v-1, v0, v1, v2}."""
    p, q, vm1, v0, v1, v2 = map(Fraction, els)
    w = (vm1, v0, v1, v2)
    return (is_diophantine_tuple(els)
            and all(is_regular_quadruple(p, q, w[i], w[i + 1]) for i in range(3))
            and regular_quintuple_relation(q, *w))


# ============================================================================
# 3. regular closure: cheap seventh elements of a sextuple
# ============================================================================
def regular_candidates(K: Sequence) -> Dict[Fraction, List[Tuple[str, Tuple[Fraction, ...]]]]:
    """Every regular extension of every Diophantine sub-pair, sub-triple and sub-quadruple of K."""
    K = [Fraction(x) for x in K]
    out: Dict[Fraction, List[Tuple[str, Tuple[Fraction, ...]]]] = {}
    for a, b in combinations(K, 2):
        if is_square(a * b + 1):
            for z in pair_ext(a, b):
                out.setdefault(z, []).append(("R3", (a, b)))
    for T in combinations(K, 3):
        if all(is_square(x * y + 1) for x, y in combinations(T, 2)):
            for z in triple_ext(*T):
                out.setdefault(z, []).append(("R4", T))
    for Q4 in combinations(K, 4):
        if all(is_square(x * y + 1) for x, y in combinations(Q4, 2)):
            try:
                for z in quad_ext(*Q4):
                    out.setdefault(z, []).append(("R5", Q4))
            except ValueError:
                pass
    return out


def closure_extensions(K: Sequence, max_missing: int = 1) -> List[Tuple[Fraction, List[Fraction], list]]:
    """[(z, incompatible elements of K, reasons)] for regular candidates z missing <= max_missing pairs."""
    K = [Fraction(x) for x in K]
    res = []
    for z, why in sorted(regular_candidates(K).items()):
        if z == 0 or z in K:
            continue
        bad = [k for k in K if not is_square(z * k + 1)]
        if len(bad) <= max_missing:
            res.append((z, bad, why))
    return res
