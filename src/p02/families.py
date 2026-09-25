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


# ============================================================================
# 4. symbolic checks of the P4 reduction (sympy)
# ============================================================================
def p4_symbolic_checks() -> Dict[str, bool]:
    """Sympy proofs of the identities of section 2 of the module docstring (about 3 s).

    walk_step        d_+(p,q,u) is the x-value of M (alpha, beta) (conic relation used)
    octic_factor     R5{q, v-1, v0, v1, v2} as an octic in S = v0 + v1 is divisible by f(S; p, rho)
                     and by f(S; p, -rho) (quotient of degree 4)
    disc             disc_S f = 16 p^2 rho^2 (rho^2-1)(rho^2+p rho-1)^2 [(rho^2-1)p^2 + 2 rho^3 p + rho^2(rho^2-1)]
    conic_param      f(p4_S(rho,u); p4_p(rho,u), rho) = 0 identically
    D2               D2 * 4u^2(rho^2-1)^2(rho+u)^2(2rho^3-rho+u)^2 = h1 h2
    gamma            (p v0 + 1)(p v1 + 1) = c^2 with c explicit, and 2(a + c) = h2/(4u^2(rho^2-1)^2),
                     2(a - c) = h1/(4u^2(rho^2-1)^2) with a = p S/2 + 1; hence (p v0 + 1) h2 is a square
                     whenever v0 is rational: p v0 + 1 = a + (p/2) z and (a + c + (p/2) z)^2 = 2(a+c)(p v0 + 1).
    """
    import sympy as sp

    out: Dict[str, bool] = {}
    p, r, S, u, al, be = sp.symbols("p rho S u alpha beta")
    q = (r ** 2 - 1) / p
    # walk step: with u = (alpha^2 - 1)/p and q alpha^2 - p beta^2 = q - p
    uu = (al ** 2 - 1) / p
    a1 = r * al + p * be
    dplus = p + q + uu + 2 * p * q * uu + 2 * r * al * be
    expr = sp.together((a1 ** 2 - 1) / p - dplus)
    num = sp.expand(sp.numer(expr))
    num = sp.rem(sp.Poly(num, be), sp.Poly(be ** 2 - (q * al ** 2 - q + p) / p, be)).as_expr()
    out["walk_step"] = sp.simplify(num) == 0
    sg = p + q
    L = 4 * r ** 2 - 2
    P01 = (S - sg) ** 2 / (4 * r ** 2) - 1
    sumE = 4 * sg + (4 * r ** 2 - 3) * S
    prodE = 4 * sg ** 2 + 2 * sg * (L - 1) * S + (L + 1) ** 2 * P01 - L * S ** 2
    abc = q * P01
    LHS = abc * prodE + 2 * abc + q + S - sumE
    RHS = 4 * (q ** 2 * P01 + q * S + 1) * (P01 + 1) * (prodE + 1)
    N = sp.Poly(sp.expand(sp.numer(sp.together(LHS ** 2 - RHS))), S)
    c2, c1, c0 = (sp.sympify(str(c)) for c in ("p**2*(rho**2 - 1)",
        "-4*p*rho**6 - 8*p**2*rho**5 + (-4*p**3 + 6*p)*rho**4 + 12*p**2*rho**3 + 2*p**3*rho**2 - 4*p**2*rho + 2*p**3 - 2*p",
        "4*rho**8 + (-8*p**2 - 11)*rho**6 - 4*p*rho**5 + (4*p**4 + 2*p**2 + 9)*rho**4 + (-12*p**3 + 8*p)*rho**3"
        " + (-3*p**4 + 4*p**2 - 1)*rho**2 + (4*p**3 - 4*p)*rho - (p**2 - 1)**2"))
    fS = c2 * S ** 2 + c1 * S + c0
    Q1, R1 = sp.div(N, sp.Poly(fS, S))
    Q2, R2 = sp.div(Q1, sp.Poly(fS.subs(r, -r), S))
    out["octic_factor"] = R1.is_zero and R2.is_zero and Q2.degree() == 4
    disc = sp.discriminant(fS, S)
    target = 16 * p ** 2 * r ** 2 * (r ** 2 - 1) * (r ** 2 + p * r - 1) ** 2 * (
        (r ** 2 - 1) * p ** 2 + 2 * r ** 3 * p + r ** 2 * (r ** 2 - 1))
    out["disc"] = sp.expand(disc - target) == 0
    pu = (2 * r ** 4 + 2 * u * r ** 3 - r ** 2 + u ** 2) / (2 * u * (1 - r ** 2))
    Su = (-16 * r ** 10 + 12 * r ** 8 - 48 * u * r ** 7 - 16 * u ** 2 * r ** 6 + 40 * u * r ** 5
          + (-4 * u ** 2 - 1) * r ** 4 + (-8 * u ** 3 - 8 * u) * r ** 3 - 2 * u ** 2 * r ** 2
          + (-u ** 4 + 4 * u ** 2)) / (2 * u * (r ** 2 - 1) * (2 * r ** 4 + 2 * u * r ** 3 - r ** 2 + u ** 2))
    out["conic_param"] = sp.expand(sp.numer(sp.together(fS.subs({p: pu, S: Su}, simultaneous=True)))) == 0
    h1 = (16 * r ** 10 - 16 * r ** 9 - 12 * r ** 8 + (48 * u + 16) * r ** 7 + (16 * u ** 2 - 40 * u) * r ** 6
          + (-16 * u ** 2 - 40 * u - 4) * r ** 5 + (12 * u ** 2 + 36 * u + 1) * r ** 4
          + (8 * u ** 3 + 4 * u ** 2 + 8 * u) * r ** 3 + (-4 * u ** 3 - 14 * u ** 2 - 8 * u) * r ** 2
          + (u ** 4 + 4 * u ** 2))
    h2 = h1.subs({r: -r, u: -u}, simultaneous=True)
    qu = (r ** 2 - 1) / pu
    P01u = (Su - pu - qu) ** 2 / (4 * r ** 2) - 1
    D2 = Su ** 2 - 4 * P01u
    den = 4 * u ** 2 * (r ** 2 - 1) ** 2 * (r + u) ** 2 * (2 * r ** 3 - r + u) ** 2
    out["D2"] = sp.expand(sp.numer(sp.together(D2 * den - h1 * h2))) == 0
    Ng = pu ** 2 * P01u + pu * Su + 1
    cc = r ** 2 * (4 * r ** 7 - 4 * r ** 5 + 10 * u * r ** 4 + (4 * u ** 2 + 1) * r ** 3 - 9 * u * r ** 2
                   - u ** 2 * r + (u ** 3 + 2 * u)) / (2 * u ** 2 * (r ** 2 - 1) ** 2)
    aa = pu * Su / 2 + 1
    out["gamma"] = (sp.expand(sp.numer(sp.together(Ng - cc ** 2))) == 0
                    and sp.expand(sp.numer(sp.together(2 * (aa + cc) - h2 / (4 * u ** 2 * (r ** 2 - 1) ** 2)))) == 0
                    and sp.expand(sp.numer(sp.together(2 * (aa - cc) - h1 / (4 * u ** 2 * (r ** 2 - 1) ** 2)))) == 0)
    return out


# ============================================================================
# 5. P4 census (PARI): points of w^2 = h1(rho, u) on each rho-fibre, filtered by h2 = square
# ============================================================================
def _rationals_by_height(h: int) -> List[Fraction]:
    from math import gcd
    s = set()
    for d in range(1, h + 1):
        for n in range(-h, h + 1):
            if gcd(n, d) == 1:
                s.add(Fraction(n, d))
    return sorted(s, key=lambda t: (max(abs(t.numerator), t.denominator), t))


def p4_fibre_points(rho, bound: int, pari=None) -> List[Fraction]:
    """u with h1(rho, u) and h2(rho, u) both squares, h1-point of naive height <= bound (hyperellratpoints)."""
    if pari is None:
        import cypari2
        pari = cypari2.Pari()
    r = Fraction(rho)
    # h1(rho, u) as an integral polynomial in u
    coeffs = [p4_h1_coeff(r, k) for k in range(5)]
    from math import lcm
    D = 1
    for c in coeffs:
        D = lcm(D, c.denominator)
    pol = pari("Pol([%s], 'u)" % ",".join(str(int(c * D)) for c in reversed(coeffs)))
    pts = pari.hyperellratpoints(pol, bound)
    out = set()
    for P in pts:
        u0 = Fraction(str(P[0]))
        if is_square(p4_h2(r, u0)) and is_square(p4_h1(r, u0)):
            out.add(u0)
    return sorted(out)


def p4_h1_coeff(rho, k: int) -> Fraction:
    """Coefficient of u^k in h1(rho, u)."""
    r = Fraction(rho)
    c = {4: Fraction(1), 3: 8 * r ** 3 - 4 * r * r,
         2: 16 * r ** 6 - 16 * r ** 5 + 12 * r ** 4 + 4 * r ** 3 - 14 * r * r + 4,
         1: 48 * r ** 7 - 40 * r ** 6 - 40 * r ** 5 + 36 * r ** 4 + 8 * r ** 3 - 8 * r * r,
         0: 16 * r ** 10 - 16 * r ** 9 - 12 * r ** 8 + 16 * r ** 7 - 4 * r ** 5 + r ** 4}
    return c[k]


def p4_census(height: int, bound: int, checkpoint: Optional[str] = None, log=None) -> dict:
    """All P4 sextuples found on the fibres rho of height <= height with h1-points of height <= bound.

    Resumable through ``checkpoint`` (JSON).  Skips rho in {0, +-1, +-1/2} (degenerate fibres:
    pq = -1, 0, -3/4 give walks of period 2 or 3).  Returns {"height", "bound", "done", "hits"}.
    """
    import cypari2
    pari = cypari2.Pari()
    state = {"height": height, "bound": bound, "done": [], "hits": []}
    if checkpoint and os.path.exists(checkpoint):
        with open(checkpoint) as fh:
            state = json.load(fh)
    done = set(state["done"])
    for k, r in enumerate(_rationals_by_height(height)):
        if r in (0, 1, -1, Fraction(1, 2), Fraction(-1, 2)) or fmt(r) in done:
            continue
        for u0 in p4_fibre_points(r, bound, pari):
            try:
                d = p4_from_ru(r, u0)
            except (ValueError, ZeroDivisionError):
                continue
            if d.elements is not None:
                rec = {"rho": fmt(r), "u": fmt(u0), "elements": [fmt(x) for x in d.elements]}
                state["hits"].append(rec)
                if log:
                    print("P4", rec, file=log, flush=True)
        state["done"].append(fmt(r))
        if checkpoint and len(state["done"]) % 25 == 0:
            _atomic_json(checkpoint, state)
    if checkpoint:
        _atomic_json(checkpoint, state)
    return state


def _atomic_json(path: str, obj) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1)
    os.replace(tmp, path)


# ============================================================================
# 6. the seed-1 curve C1 (derived here; see research/P02_FAMILIES.md section 4)
# ============================================================================
RESULTS_DIR = os.path.join(REPO, "results", "P02", "families")
P4_B_FILE = os.path.join(RESULTS_DIR, "p4_component_B.txt")          # B(th, r, p): the P4 component
SEED1_RM_FILE = os.path.join(RESULTS_DIR, "seed1_resultant_factor_Rm.txt")  # Rm(th, r, p)
SEED1_G_FILE = os.path.join(RESULTS_DIR, "seed1_curve_g.txt")        # g(r, p): image of C1


def _read_text(path: str) -> str:
    with open(path) as fh:
        return fh.read().strip()


def seed1_config(rho, p, theta) -> Optional[Tuple[Fraction, ...]]:
    """(p, q, v-1, v0, v1, v2, y) for the walk (rho, p, theta), y = the d(v0,v1,v2) regular with {v1, v-1, p}.

    Returns None if beta0 is irrational, the walk is degenerate, or no such y exists.
    """
    r, p, th = Fraction(rho), Fraction(p), Fraction(theta)
    q = (r * r - 1) / p
    if q * th * th == p or p == 0:
        return None
    b0 = rational_sqrt((q - p) / (q * th * th - p))
    if b0 is None:
        return None
    w = walk(p, r, th * b0, b0, -1, 2)
    vm1, v0, v1, v2 = w[-1], w[0], w[1], w[2]
    try:
        ys = triple_ext(v0, v1, v2)
    except ValueError:
        return None
    for y in ys:
        if is_regular_quadruple(v1, vm1, p, y):
            return (p, q, vm1, v0, v1, v2, y)
    return None


def seed1_relations_hold(els: Sequence) -> bool:
    """The six relations of the seed-1 type on (p, q, v-1, v0, v1, v2, y) (research/P02_STRUCTURE.md)."""
    p, q, vm1, v0, v1, v2, y = map(Fraction, els)
    return (is_regular_quadruple(p, q, vm1, v0) and is_regular_quadruple(p, q, v0, v1)
            and is_regular_quadruple(p, q, v1, v2) and regular_quintuple_relation(q, vm1, v0, v1, v2)
            and is_regular_quadruple(v0, v1, v2, y) and is_regular_quadruple(v1, vm1, p, y))


def almost_septuple_status(Q: Sequence, x, y) -> dict:
    """Exact status of Q + {x, y}: 'septuple', 'almost' (only x*y fails), or 'other' (with the failures)."""
    els = [Fraction(v) for v in list(Q) + [x, y]]
    fails = [(i, j) for i, j in combinations(range(7), 2) if not is_square(els[i] * els[j] + 1)]
    nonzero = all(v != 0 for v in els) and len(set(els)) == 7
    if not nonzero:
        kind = "degenerate"
    elif not fails:
        kind = "septuple"
    elif fails == [(5, 6)]:
        kind = "almost"
    else:
        kind = "other"
    return {"kind": kind, "fails": fails, "elements": [fmt(v) for v in els]}


def seed1_curve_points(height: int, pari=None) -> List[dict]:
    """All rational points (rho, p) of g(rho, p) = 0 with rho = n/d, |n|, d <= height, and their configurations.

    For each rho the rational roots p of g(rho, p) are exact (nfroots), so the list is complete for the box.
    """
    if pari is None:
        import cypari2
        pari = cypari2.Pari()
    g = pari(_read_text(SEED1_G_FILE))
    B = pari(_read_text(P4_B_FILE))
    out = []
    from math import gcd
    for d in range(1, height + 1):
        for n in range(-height, height + 1):
            if gcd(n, d) != 1:
                continue
            r0 = pari("%d/%d" % (n, d))
            f = pari.subst(g, "r", r0)
            if f == 0:
                out.append({"rho": fmt(Fraction(n, d)), "p": None, "note": "whole fibre"})
                continue
            for pr in pari.nfroots(None, f):
                p0 = Fraction(str(pr))
                rec = {"rho": fmt(Fraction(n, d)), "p": fmt(p0), "configs": []}
                if p0 != 0:
                    bt = pari.substvec(B, ["r", "p"], [r0, pari(fmt(p0))])
                    if bt != 0:
                        for t in pari.nfroots(None, bt):
                            c = seed1_config(Fraction(n, d), p0, Fraction(str(t)))
                            if c is None:
                                continue
                            st = almost_septuple_status([c[0], c[2], c[3], c[4], c[5]], c[1], c[6])
                            rec["configs"].append({"theta": str(t), "status": st["kind"],
                                                   "elements": [fmt(v) for v in c]})
                out.append(rec)
    return out


def seed1_curve_checks(pari=None, n_certificate: int = 0) -> Dict[str, object]:
    """Exact checks behind section 4 of the note.

    B_divides_F5, Rm_divides_resultant: the stored factors divide the P4 relation and the y-resultant;
    seed_on_curve: seed 1 lies on g; g_irreducible; genus_lower_bound: from the simple roots of
    disc_p(g) coprime to lc_p(g) (Riemann-Hurwitz for the degree-10 projection to the rho-line);
    certificate (if n_certificate > 5048): g(x, .) divides Res_th(B, Rm)(x, .) for n distinct x, which
    proves g | Res_th(B, Rm) in Q[rho, p] (pseudo-remainder degree bound 5048).
    """
    if pari is None:
        import cypari2
        pari = cypari2.Pari()
        try:
            pari.allocatemem(2 * 10 ** 9)
        except Exception:  # pragma: no cover
            pass
    out: Dict[str, object] = {}
    pari("q = (r^2-1)/p; M = [r, p; q, r]; b0sq = (q-p)/(q*th^2-p)")
    pari("fam_vv(n) = my(ab = (M^n) * [th; 1]); (b0sq*ab[1,1]^2 - 1)/p")
    pari("fam_es(L,k) = polcoef(prod(i=1,#L,1+L[i]*'T), k, 'T)")
    pari("fam_F5(L) = (fam_es(L,1)-fam_es(L,5))^2 - 4*(fam_es(L,2)+fam_es(L,4)+1)")
    pari("fam_F4(L) = (fam_es(L,1))^2 - 4*(fam_es(L,2)+fam_es(L,4)+1)")
    B = pari(_read_text(P4_B_FILE))
    Rm = pari(_read_text(SEED1_RM_FILE))
    g = pari(_read_text(SEED1_G_FILE))
    N5 = pari("numerator(fam_F5([q, fam_vv(-1), fam_vv(0), fam_vv(1), fam_vv(2)]))")
    out["B_divides_F5"] = pari.divrem(N5, B, "th")[1] == 0
    Rs = pari("numerator(polresultant(numerator(fam_F4([fam_vv(0), fam_vv(1), fam_vv(2), 'Y])),"
              " numerator(fam_F4([fam_vv(1), fam_vv(-1), p, 'Y])), 'Y))")
    out["Rm_divides_resultant"] = pari.divrem(Rs, Rm, "th")[1] == 0
    seed = {"th": "-655/952", "r": "13/6", "p": "95/112"}
    out["seed_on_B"] = pari.substvec(B, ["th", "r", "p"], [pari(seed["th"]), pari(seed["r"]), pari(seed["p"])]) == 0
    out["seed_on_Rm"] = pari.substvec(Rm, ["th", "r", "p"], [pari(seed["th"]), pari(seed["r"]), pari(seed["p"])]) == 0
    out["seed_on_curve"] = pari.substvec(g, ["r", "p"], [pari(seed["r"]), pari(seed["p"])]) == 0
    out["g_irreducible"] = bool(pari.polisirreducible(g))
    out["g_degrees"] = (int(pari.poldegree(g, "r")), int(pari.poldegree(g, "p")))
    D = pari.polresultant(g, pari.deriv(g, "p"), "p")
    lc = pari.pollead(g, "p")
    fac = pari.factor(D)
    simple = 0
    for i in range(len(fac[0])):
        f, m = fac[0][i], int(fac[1][i])
        if m == 1 and pari.poldegree(pari.gcd(f, lc), "r") == 0:
            simple += int(pari.poldegree(f, "r"))
    n = int(pari.poldegree(g, "p"))
    out["simple_branch_points"] = simple
    # 2g - 2 = -2n + R, R >= simple
    out["genus_lower_bound"] = (simple - 2 * n + 2 + 1) // 2
    if n_certificate:
        pari("fam_B = %s; fam_R = %s; fam_g = %s; fam_lc = pollead(fam_g, p)" % (B, Rm, g))
        res = pari("""my(S = Map(), cnt = 0, bad = 0, k = 0, rs, gr);
            while (cnt < %d, k++;
              foreach([k, -k, 1/k, -1/k, k + 1/2, -k - 1/2, 1/(k + 1/2)], x,
                if (mapisdefined(S, x), next); mapput(S, x, 1);
                if (subst(fam_lc, r, x) == 0, next);
                rs = polresultant(subst(fam_B, r, x), subst(fam_R, r, x), th);
                gr = subst(fam_g, r, x);
                if (rs %% gr != 0, bad++);
                cnt++));
            [cnt, bad]""" % n_certificate)
        out["certificate_values"] = int(res[0])
        out["certificate_failures"] = int(res[1])
        out["certificate_proves_divisibility"] = int(res[0]) > 5048 and int(res[1]) == 0
    return out


# ============================================================================
# 7. seed 2 on the P4 surface, and the known seeds in these coordinates
# ============================================================================
SEED_POINTS = {
    # name: (rho, u, theta) with p4_from_ru(rho, u).elements = (p, q, v-1, v0, v1, v2)
    "seed1": (F(13, 6), F(-676, 27)),
    "seed2": (F(-41, 13), F(-52111, 2197)),
}


def seed2_extensions(K: Sequence) -> List[dict]:
    """Seed-2-type seventh elements of a P4 sextuple K = (p, q, v-1, v0, v1, v2).

    y = e_+-(v0, p, q, v2) (and the mirror y = e_+-(v1, p, q, v-1)) is compatible with p, q, v0, v2
    (resp. v1, v-1) automatically; the 7-set K + {y} is an almost-septuple iff y*v-1 + 1 (resp. y*v2 + 1)
    is a square, with missing pair (y, v1) (resp. (y, v0)), and a septuple iff also y*v1 + 1 (resp. y*v0 + 1)
    is a square.
    """
    p, q, vm1, v0, v1, v2 = map(Fraction, K)
    out = []
    for base, other, x in (((v0, p, q, v2), vm1, v1), ((v1, p, q, vm1), v2, v0)):
        try:
            ys = quad_ext(*base)
        except ValueError:
            continue
        for y in ys:
            if y == 0 or y in (p, q, vm1, v0, v1, v2):
                continue
            out.append({"y": fmt(y), "base": [fmt(b) for b in base],
                        "almost": is_square(y * other + 1), "septuple": is_square(y * other + 1) and is_square(y * x + 1)})
    return out


# ============================================================================
# 8. certificates and the two repository verifiers
# ============================================================================
def certificate(elements: Sequence, note: str = "") -> dict:
    return {"elements": [fmt(Fraction(x)) for x in elements], "note": note}


def run_verifiers(cert_path: str, size: int, strict: bool = True, c_binary: Optional[str] = None) -> Dict[str, dict]:
    """Run verifiers/p02_verify.py and the C verifier (built on demand) in --stream mode.

    Returns {verifier: {"exit": code, "verdicts": [...], "raw": stdout}}.
    """
    out: Dict[str, dict] = {}
    if c_binary is None:
        c_binary = os.path.join(RESULTS_DIR, ".p02_verify_bin")
        src = os.path.join(REPO, "verifiers", "p02_verify.c")
        if not os.path.exists(c_binary) or os.path.getmtime(c_binary) < os.path.getmtime(src):
            subprocess.run(["gcc", "-O2", "-std=c99", "-o", c_binary, src, "-lgmp"], check=True)
    cmds = {"python": [sys.executable, os.path.join(REPO, "verifiers", "p02_verify.py")],
            "c": [c_binary]}
    for name, cmd in cmds.items():
        args = cmd + ["--stream", "--size", str(size)] + (["--strict"] if strict else []) + [cert_path]
        pr = subprocess.run(args, capture_output=True, text=True)
        verdicts = []
        for line in pr.stdout.splitlines():
            if line.startswith("P02_SUMMARY "):
                verdicts.append(json.loads(line[len("P02_SUMMARY "):]))
        out[name] = {"exit": pr.returncode, "verdicts": verdicts, "raw": pr.stdout}
    return out


def summarize_verdicts(res: Dict[str, dict]) -> List[Tuple[str, str]]:
    """[(python verdict, C verdict)] per certificate."""
    py = [v.get("verdict") for v in res["python"]["verdicts"]]
    cc = [v.get("verdict") for v in res["c"]["verdicts"]]
    return list(zip(py, cc))


# ============================================================================
# 9. command line
# ============================================================================
P4_CENSUS_FILE = os.path.join(RESULTS_DIR, "p4_census.json")
SEED1_POINTS_FILE = os.path.join(RESULTS_DIR, "seed1_curve_points.json")


def distinct_p4_sextuples(census: dict) -> List[Tuple[Fraction, ...]]:
    """Distinct P4 sextuples of a census (as ordered (p, q, v-1, v0, v1, v2)), first occurrence kept."""
    seen, out = set(), []
    for h in census["hits"]:
        els = tuple(Fraction(x) for x in h["elements"])
        key = frozenset(els)
        if key not in seen:
            seen.add(key)
            out.append(els)
    return out


def build_certificates(census: Optional[dict] = None) -> Dict[str, List[dict]]:
    """Certificates of every numerical object of research/P02_FAMILIES.md, grouped by size."""
    certs: Dict[str, List[dict]] = {"6": [], "7": []}
    if census is None and os.path.exists(P4_CENSUS_FILE):
        with open(P4_CENSUS_FILE) as fh:
            census = json.load(fh)
    if census:
        for els in distinct_p4_sextuples(census):
            certs["6"].append(certificate(els, "P4 sextuple (p, q, v-1, v0, v1, v2); families.p4_census"))
    for name, (r, u) in SEED_POINTS.items():
        K = p4_from_ru(r, u).elements
        if name == "seed1":
            c = seed1_config(r, K[0], _theta_of(K))
            Q = [c[0], c[2], c[3], c[4], c[5]]
            certs["7"].append(certificate(Q + [c[1], c[6]], "seed 1 rebuilt from (rho, u) = (13/6, -676/27) "
                                          "via the P4 walk and y = d(v0,v1,v2) = d(v1,v-1,p); Q + x + y"))
        else:
            ys = [e for e in seed2_extensions(K) if e["almost"]]
            y = Fraction(ys[0]["y"])
            p, q, vm1, v0, v1, v2 = K
            certs["7"].append(certificate([v0, p, q, v2, vm1, v1, y], "seed 2 rebuilt from (rho, u) = "
                                          "(-41/13, -52111/2197) via the P4 walk and y = e(v0,p,q,v2); Q + x + y"))
    return certs


def _theta_of(K: Sequence) -> Fraction:
    p, q, vm1, v0, v1, v2 = map(Fraction, K)
    res = walk_from_elements(p, q, v0, v1)
    if res is None:
        raise ValueError("not a walk")
    r, a0, b0 = res
    return a0 / b0


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--symbolic", action="store_true", help="sympy checks of the P4 reduction (~3 s)")
    ap.add_argument("--seed1-checks", action="store_true", help="PARI checks of the seed-1 curve (~5 s)")
    ap.add_argument("--seed1-certificate", type=int, default=0, metavar="N",
                    help="also check g(x,.) | Res(x,.) at N > 5048 values (~3 min)")
    ap.add_argument("--seed1-points", type=int, default=0, metavar="H",
                    help="rational points of the seed-1 curve with rho-height <= H (writes the results file)")
    ap.add_argument("--p4-census", nargs=2, type=int, metavar=("H", "B"),
                    help="P4 census over rho-height <= H, fibre point height <= B (resumable)")
    ap.add_argument("--checkpoint", default=None)
    ap.add_argument("--verify", action="store_true", help="write certificates and run both verifiers")
    args = ap.parse_args(list(argv))
    status = 0
    print("# P4 coordinates of the seeds")
    for name, (r, u) in SEED_POINTS.items():
        d = p4_from_ru(r, u)
        ok = d.elements is not None and is_p4_sextuple(d.elements)
        print("%s: (rho, u) = (%s, %s)  P4 sextuple %s  h1, h2 squares: %s, %s" % (
            name, fmt(r), fmt(u), [fmt(x) for x in d.elements] if d.elements else d.reason,
            is_square(d.h1), is_square(d.h2)))
        status |= 0 if ok else 1
    if args.symbolic:
        res = p4_symbolic_checks()
        print("# sympy:", res)
        status |= 0 if all(res.values()) else 1
    if args.seed1_checks or args.seed1_certificate:
        res = seed1_curve_checks(n_certificate=args.seed1_certificate)
        print("# seed-1 curve:", res)
        keys = [k for k in res if k.startswith(("B_", "Rm_", "seed_", "g_irr", "certificate_proves"))]
        status |= 0 if all(res[k] for k in keys) else 1
    if args.seed1_points:
        pts = seed1_curve_points(args.seed1_points)
        new = [c for p_ in pts for c in p_.get("configs", []) if c["status"] in ("almost", "septuple")]
        print("# seed-1 curve: %d rational points with rho-height <= %d; non-degenerate almost-septuples: %s"
              % (len(pts), args.seed1_points, [c["elements"] for c in new]))
        if any(c["status"] == "septuple" for c in new):
            print("!!! SEPTUPLE CANDIDATE: check with both verifiers")
            status |= 2
        _atomic_json(SEED1_POINTS_FILE, {"height": args.seed1_points, "points": pts})
    if args.p4_census:
        H, B = args.p4_census
        st = p4_census(H, B, checkpoint=args.checkpoint, log=sys.stdout)
        print("# P4 census: %d rho values, %d hits" % (len(st["done"]), len(st["hits"])))
    if args.verify:
        certs = build_certificates()
        for size, lst in certs.items():
            path = os.path.join(RESULTS_DIR, "certs_%s.jsonl" % size)
            with open(path, "w") as fh:
                for c in lst:
                    fh.write(json.dumps(c) + "\n")
            res = run_verifiers(path, int(size), strict=True)
            pairs = summarize_verdicts(res)
            agree = all(a == b for a, b in pairs) and len(pairs) == len(lst)
            print("# size %s: %d certificates, verdicts (python, C): %s; agree: %s" % (
                size, len(lst), sorted(set(pairs)), agree))
            with open(os.path.join(RESULTS_DIR, "verify_%s_python.out" % size), "w") as fh:
                fh.write(res["python"]["raw"])
            with open(os.path.join(RESULTS_DIR, "verify_%s_c.out" % size), "w") as fh:
                fh.write(res["c"]["raw"])
            if size == "7":
                for v in res["python"]["verdicts"]:
                    if v.get("verdict") in ("ACCEPT", "ACCEPT_ZERO_SQUARE"):
                        print("!!! SEVEN ELEMENTS ACCEPTED: stop and report")
                        status |= 2
            status |= 0 if agree else 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
