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
So the S-level surface is RATIONAL with coordinates (rho, u) (p4_S).  The B-type P4 sextuples (the
factor f, which carries the seeds; the A-type configurations over g are not treated) are the
points (rho, u) with h1(rho, u) and h2(rho, u) = h1(-rho, -u) both squares (p4_from_ru):
    v_0 - v_1 = sqrt(D2),   D2 = h1 h2 / (4 u^2 (rho^2-1)^2 (rho + u)^2 (2 rho^3 - rho + u)^2),
    (p v_0 + 1) h2 = square   (the Diophantine class of v_0 over the pair).
h1 is monic quartic in u, so w^2 = h1(rho, u) is an elliptic surface over the rho-line (a K3
surface: after minimalisation its singular fibres are I4, IV, IV, 2 I2, 4 I1, I4) and the
B-type P4 sextuples are the rational points of the fibre product of two such K3 surfaces over the
(rho, u)-plane, fibred over the rho-line in genus-5 curves.  In theta = alpha_0/beta_0 the second
B-type factor of the P4 relation is B(-theta, -rho, p), not B(theta, -rho, p) (referee F5).

3.-7. Regular closure, sympy checks of the P4 reduction, the P4 census (B-type component), the
component C1 of the seed-1 curve through seed 1 (genus >= 16; other components not covered) and
seed 2 on the P4 surface (research note sections 3-6).

8. Apex-root coordinates (derived here; identities checked in sympy and exactly)
-------------------------------------------------------------------------------
For a fixed apex a write each partner x = (X^2 - 1)/a.  Then a^2 F_3 = (Y^2-(X+a)^2)(Y^2-(X-a)^2),
a^2 F_4 = M_+ M_- with M_+- = X^2+Y^2+Z^2 -+ 2XYZ - 1 - a^2 (Markov-type cubic), and a^6 F_5 = P_+ P_-
with P_+- = (X^2-1)(Y^2-1)(Z^2-1)(W^2-1) + a^2 (a^2 + 2 - X^2 - Y^2 - Z^2 - W^2 -+ 2XYZW).

9. The DKP surfaces (derived here)
---------------------------------
A twin-d quintuple {a; b, c; e, f} has apex roots u, v, m, n with u + v = 2mn and
uv = m^2 + n^2 - 1 - a^2; with s = (u - v)/2 and lambda = s - a it is the double cover
t^2 = ((m-n)^2 - a^2)((m+n)^2 - a^2) + a^2 of the rational (m, n, lambda)-space.  DKP a and DKP b add
two regular extensions and one relation each (dkpa_configurations, dkpb_configurations); their
fibre polynomials over the (m, n)-plane (dkp_fibre_polynomial) drive an exact search (dkp_search).
This model is not the only rational description: both surfaces also have rational builds with two
equations in a rational 4-fold and no square root (section 12, rational_builds).

10.-12. R-chains c_k = x(S + kR) on a triple curve; period-3 pair walks (pq = -3/4), a rational
two-parameter family of quintuples; DKMS sextuples with regular extensions; relation classes
(common apexes, rational builds with at most two equations).  13.-14. Certificates, both verifiers,
command line.

Usage:
    python3 -m src.p02.families                      # seeds in P4 coordinates, DKP a/b in Markov coordinates
    python3 -m src.p02.families --symbolic --chain   # sympy and PARI identities
    python3 -m src.p02.families --verify             # certificates + both verifiers
    (see --help and research/P02_FAMILIES.md for the searches)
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
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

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


P4_DEGENERATE_RHO = (Fraction(0), Fraction(1), Fraction(-1), Fraction(1, 2), Fraction(-1, 2))


def p4_census(height: int, bound: int, checkpoint: Optional[str] = None, log=None,
              budget: Optional[float] = None) -> dict:
    """All B-type P4 sextuples found on the fibres rho of height <= height with h1-points of height <= bound.

    (The A-type components of the P4 relation also carry non-degenerate P4 configurations; they are
    not searched here.)

    Resumable through ``checkpoint`` (JSON; only the list ``done`` and the hits are reused, the
    requested height is always the argument).  ``budget``: stop after about that many seconds
    (the state is saved; call again to resume).  Skips rho in {0, +-1, +-1/2} (degenerate
    fibres: pq = -1, 0, -3/4 give walks of period 2 or 3).  Returns {"height", "bound", "done",
    "hits", "complete_height"}; complete_height is the largest h such that every rho of height
    <= h has been searched.
    """
    import time
    import cypari2
    pari = cypari2.Pari()
    t0 = time.time()
    state = {"height": height, "bound": bound, "done": [], "hits": []}
    if checkpoint and os.path.exists(checkpoint):
        with open(checkpoint) as fh:
            old = json.load(fh)
        if old.get("bound") != bound:
            raise ValueError("checkpoint was made with bound %s" % old.get("bound"))
        state["done"], state["hits"] = old["done"], old["hits"]
    done = set(state["done"])
    for r in _rationals_by_height(height):
        if r in P4_DEGENERATE_RHO or fmt(r) in done:
            continue
        if budget is not None and time.time() - t0 > budget:
            break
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
        done.add(fmt(r))
        if checkpoint and len(state["done"]) % 25 == 0:
            _atomic_json(checkpoint, state)
    comp = 0
    for h in range(1, height + 1):
        if all(r in P4_DEGENERATE_RHO or fmt(r) in done for r in _rationals_by_height(h)
               if max(abs(r.numerator), r.denominator) == h):
            comp = h
        else:
            break
    state["complete_height"] = comp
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
    seed_on_curve: seed 1 lies on g; g_irreducible; genus_lower_bound: from the simple roots, coprime
    to lc_p(g), of Res_p(g, d g/d p) = -lc_p(g) disc_p(g) (Riemann-Hurwitz for the degree-10 projection to
    the rho-line; the resultant and the discriminant differ only at the factors of lc_p(g), which are
    not counted, so both give 49 simple branch points);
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
    # Res_p(g, g_p) = -lc_p(g) disc_p(g): the printed "disc_p g" of the first version of the note was this
    # resultant (referee F11); both give the same simple roots coprime to lc_p(g).
    D = pari.polresultant(g, pari.deriv(g, "p"), "p")
    lc = pari.pollead(g, "p")
    Dtrue = pari.poldisc(g, "p")
    out["resultant_is_minus_lc_times_disc"] = D == -lc * Dtrue

    def _simple(poly):
        fac = pari.factor(poly)
        cnt = 0
        for i in range(len(fac[0])):
            f, m = fac[0][i], int(fac[1][i])
            if m == 1 and pari.poldegree(f, "r") > 0 and pari.poldegree(pari.gcd(f, lc), "r") == 0:
                cnt += int(pari.poldegree(f, "r"))
        return cnt

    simple = _simple(D)
    out["simple_branch_points_from_disc"] = _simple(Dtrue)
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
# 8. apex-root coordinates: every regular relation through one element is polynomial
# ============================================================================
# Fix a != 0 (the "apex") and write every partner x of a (a x + 1 a square) as x = (X^2 - 1)/a.
# With F_k the regularity form of research/P02_STRUCTURE.md section 1.1 (exact identities,
# apex_symbolic_checks):
#   a^2 F_3(a, x, y)       = (Y^2 - (X + a)^2)(Y^2 - (X - a)^2)
#   a^2 F_4(a, x, y, z)    = M_+ M_-,  M_+- = X^2 + Y^2 + Z^2 -+ 2XYZ - 1 - a^2
#   a^6 F_5(a, x, y, z, w) = P_+ P_-,  P_+- = (X^2-1)(Y^2-1)(Z^2-1)(W^2-1)
#                                            + a^2 (a^2 + 2 - X^2 - Y^2 - Z^2 - W^2 -+ 2XYZW).
# So a regular triple through a is a translation Y = +-X +- a of the root, a regular quadruple
# through a is a point of the Markov-type cubic surface M_+ = 0 (the sign is absorbed by X -> -X),
# and a regular quintuple through a is a point of the quartic-type hypersurface P_+ = 0.
def apex_root(a, x) -> Optional[Fraction]:
    """sqrt(a x + 1) >= 0, or None if a x + 1 is not a rational square."""
    return rational_sqrt(Fraction(a) * Fraction(x) + 1)


def apex_partner(a, X) -> Fraction:
    """The partner x = (X^2 - 1)/a with apex root X."""
    return (Fraction(X) ** 2 - 1) / Fraction(a)


def apex_r4(a, X, Y, Z, sign: int = 1) -> Fraction:
    """M_sign = X^2 + Y^2 + Z^2 - 2 sign XYZ - 1 - a^2."""
    a, X, Y, Z = map(Fraction, (a, X, Y, Z))
    return X * X + Y * Y + Z * Z - 2 * sign * X * Y * Z - 1 - a * a


def apex_r5(a, X, Y, Z, W, sign: int = 1) -> Fraction:
    """P_sign = (X^2-1)(Y^2-1)(Z^2-1)(W^2-1) + a^2 (a^2 + 2 - X^2 - Y^2 - Z^2 - W^2 - 2 sign XYZW)."""
    a, X, Y, Z, W = map(Fraction, (a, X, Y, Z, W))
    return ((X * X - 1) * (Y * Y - 1) * (Z * Z - 1) * (W * W - 1)
            + a * a * (a * a + 2 - X * X - Y * Y - Z * Z - W * W - 2 * sign * X * Y * Z * W))


def regularity_form(vals: Sequence) -> Fraction:
    """F_k = (s1 - s5)^2 - 4(s2 + s4 + 1) for k = 3, 4, 5 values (research/P02_STRUCTURE.md 1.1)."""
    vals = [Fraction(v) for v in vals]
    e = [Fraction(1)] + [Fraction(0)] * 5
    for v in vals:
        e = [e[0]] + [e[k] + v * e[k - 1] for k in range(1, 6)]
    return (e[1] - e[5]) ** 2 - 4 * (e[2] + e[4] + 1)


def apex_symbolic_checks() -> Dict[str, bool]:
    """Sympy proofs of the three apex-root identities above (about 2 s)."""
    import sympy as sp
    a, X, Y, Z, W = sp.symbols("a X Y Z W")

    def Fk(vals):
        e = [sp.Integer(1)] + [sp.Integer(0)] * 5
        for v in vals:
            e = [e[0]] + [e[k] + v * e[k - 1] for k in range(1, 6)]
        return (e[1] - e[5]) ** 2 - 4 * (e[2] + e[4] + 1)

    x, y, z, w = [(T ** 2 - 1) / a for T in (X, Y, Z, W)]
    out = {}
    lhs = sp.numer(sp.together(Fk([a, x, y]) * a ** 2))
    out["r3"] = sp.expand(lhs - (Y ** 2 - (X + a) ** 2) * (Y ** 2 - (X - a) ** 2)) == 0
    m = lambda s: X ** 2 + Y ** 2 + Z ** 2 - 2 * s * X * Y * Z - 1 - a ** 2
    lhs = sp.numer(sp.together(Fk([a, x, y, z]) * a ** 2))
    out["r4"] = sp.expand(lhs - m(1) * m(-1)) == 0
    P = (X ** 2 - 1) * (Y ** 2 - 1) * (Z ** 2 - 1) * (W ** 2 - 1)
    p = lambda s: P + a ** 2 * (a ** 2 + 2 - X ** 2 - Y ** 2 - Z ** 2 - W ** 2 - 2 * s * X * Y * Z * W)
    lhs = sp.numer(sp.together(Fk([a, x, y, z, w]) * a ** 6))
    out["r5"] = sp.expand(lhs - p(1) * p(-1)) == 0
    return out


# ============================================================================
# 9. twin-d quintuples and the DKP surfaces in apex-root coordinates
# ============================================================================
# Twin-d quintuple {a; b, c; e, f}: R4{a,b,e,f} and R4{a,c,e,f}, i.e. {b, c} = d+-(a, e, f).
# With apex roots u, v, m, n of b, c, e, f, subtracting the two Markov relations gives
# (u - v)(u + v - 2mn) = 0, so (b != c, signs chosen)
#     u + v = 2mn,  uv = m^2 + n^2 - 1 - a^2,  s := (u - v)/2,  s^2 = (m^2-1)(n^2-1) + a^2 = a^2 (ef+1),
#     t^2 := a^2 (bc + 1) = (uv + 1)^2 - (u + v)^2 + a^2 = ((m-n)^2 - a^2)((m+n)^2 - a^2) + a^2.
# The conic s^2 - a^2 = K := (m^2-1)(n^2-1) is rational: lambda = s - a, a = (K/lambda - lambda)/2,
# s = (K/lambda + lambda)/2.  So the twin-d quintuples are the double cover t^2 = ... of the
# rational 3-space (m, n, lambda); t is the only square root (the twin-d square b c + 1).
# DKP a (apex b1): {b, c} = {b2, b3}, e = e3, f = x = e4, y = e2 = e(a,b,c,e), b4 = e(a,b,c,f),
#     and the one extra relation R4{b, b4, e, y}.  Q = {a, b, c, b4, e}.
# DKP b (apex b4): {b, c} = {b3, e2}, e = y = e1, f = b1, z = b2 = e(a,b,c,e), x = e3 = d(a, z, c),
#     and the one extra relation R5{f, z, b, c, x}.  Q = {a, b, c, f, z}.
# Both relation surfaces are self-squaring (research/P02_STRUCTURE.md): every rational point with
# nonzero, distinct values is an almost-septuple (missing pair (x, y)).
DKP_MARKOV = {
    # kind: (m, n, lambda) of the known almost-septuple (apex a, s from lambda)
    "DKP a": (F(481, 336), F(247, 32), F(126635, 32256)),
    "DKP b": (F(247, 176), F(143, 72), F(-143491, 63360)),
}


def twind_point(m, n, lam) -> Tuple[Fraction, Fraction]:
    """(a, s) on the conic s^2 - a^2 = (m^2-1)(n^2-1), from lambda = s - a."""
    m, n, lam = map(Fraction, (m, n, lam))
    K = (m * m - 1) * (n * n - 1)
    return (K / lam - lam) / 2, (K / lam + lam) / 2


def twind_quintuple(a, m, n, s) -> Tuple[Fraction, ...]:
    """(a, b, c, e, f) with apex roots u = mn + s, v = mn - s, m, n."""
    a, m, n, s = map(Fraction, (a, m, n, s))
    u, v = m * n + s, m * n - s
    return a, (u * u - 1) / a, (v * v - 1) / a, (m * m - 1) / a, (n * n - 1) / a


def twind_t2(a, m, n) -> Fraction:
    """a^2 (b c + 1) = ((m-n)^2 - a^2)((m+n)^2 - a^2) + a^2 (the twin-d square)."""
    a, m, n = map(Fraction, (a, m, n))
    return ((m - n) ** 2 - a * a) * ((m + n) ** 2 - a * a) + a * a


def _seven_status(els: Sequence[Fraction]) -> List[Tuple[int, int]]:
    return [(i, j) for i, j in combinations(range(7), 2) if not is_square(els[i] * els[j] + 1)]


def dkpa_configurations(a, m, n, s) -> List[dict]:
    """Every DKP-a configuration over the twin-d point (a, m, n, s), checked exactly.

    Returns dicts {"Q": [a, b, c, b4, e], "x": f, "y": y, "fails": [...]} (7-sets with nonzero,
    distinct values only); fails lists the non-square pairs (indices into Q + [x, y]).
    Degenerate 7-sets (a zero or repeated value) are dropped: e.g. the V_a point (m, n, lambda) =
    (17/12, 17/7, -50/21) satisfies all five relations but has b1 = b4 = y = 13/84.  Caveat (referee
    F22): a base with abce = 1 or abcf = 1 (one regular extension at infinity, the other finite) is
    skipped, because regular.quad_ext raises ValueError there.
    """
    a, m, n, s = map(Fraction, (a, m, n, s))
    out = []
    if a == 0:
        return out
    a_, b, c, e, f = twind_quintuple(a, m, n, s)
    base = [a, b, c, e, f]
    if 0 in base or len(set(base)) < 5 or not all(is_square(p * q + 1) for p, q in combinations(base, 2)):
        return out
    try:
        ys, b4s = quad_ext(a, b, c, e), quad_ext(a, b, c, f)
    except ValueError:
        return out
    for bb, cc in ((b, c), (c, b)):
        for y in ys:
            for b4 in b4s:
                if is_regular_quadruple(bb, b4, e, y):
                    els = [a, bb, cc, b4, e, f, y]
                    if 0 in els or len(set(els)) < 7:
                        continue
                    out.append({"Q": els[:5], "x": f, "y": y, "fails": _seven_status(els)})
    return out


def dkpb_configurations(a, m, n, s) -> List[dict]:
    """Every DKP-b configuration over the twin-d point (a, m, n, s), checked exactly.

    Returns dicts {"Q": [a, b, c, f, z], "x": x, "y": e, "fails": [...]} (7-sets with nonzero,
    distinct values only).  Caveat (referee F22): a base with abce = 1 is skipped (regular.quad_ext
    raises ValueError there).
    """
    a, m, n, s = map(Fraction, (a, m, n, s))
    out = []
    if a == 0:
        return out
    a_, b, c, e, f = twind_quintuple(a, m, n, s)
    base = [a, b, c, e, f]
    if 0 in base or len(set(base)) < 5 or not all(is_square(p * q + 1) for p, q in combinations(base, 2)):
        return out
    try:
        zs = quad_ext(a, b, c, e)
    except ValueError:
        return out
    for bb, cc in ((b, c), (c, b)):
        for z in zs:
            if z == 0 or not is_square(z * cc + 1):
                continue
            try:
                xs = triple_ext(a, z, cc)
            except ValueError:
                continue
            for x in xs:
                if regular_quintuple_relation(f, z, bb, cc, x):
                    els = [a, bb, cc, f, z, x, e]
                    if 0 in els or len(set(els)) < 7:
                        continue
                    out.append({"Q": els[:5], "x": x, "y": e, "fails": _seven_status(els)})
    return out


# PARI code: fibre polynomials of the DKP surfaces over a Markov point (m0, n0), in lambda = 'L,
# by eliminating the added elements with resultants (so no sign bookkeeping is needed).
DKP_GP = r"""
fam_esf(L, k) = polcoef(prod(i = 1, #L, 1 + L[i]*'TT), k, 'TT);
fam_Fk(L) = (fam_esf(L,1) - fam_esf(L,5))^2 - 4*(fam_esf(L,2) + fam_esf(L,4) + 1);
fam_wbase(m0, n0) = {
  my(K = (m0^2-1)*(n0^2-1), a = (K/'L - 'L)/2, s = (K/'L + 'L)/2, u = m0*n0 + s, v = m0*n0 - s);
  [a, (u^2-1)/a, (v^2-1)/a, (m0^2-1)/a, (n0^2-1)/a];
}
fam_dkpa(m0, n0) = {
  my(W = fam_wbase(m0, n0), a = W[1], b = W[2], c = W[3], e = W[4], f = W[5]);
  my(FY = numerator(fam_Fk([a, b, c, e, 'Y])), FB = numerator(fam_Fk([a, b, c, f, 'Bq])));
  my(Feq = numerator(fam_Fk([b, 'Bq, e, 'Y])));
  numerator(polresultant(FY, polresultant(FB, Feq, 'Bq), 'Y));
}
fam_dkpb(m0, n0) = {
  my(W = fam_wbase(m0, n0), a = W[1], b = W[2], c = W[3], e = W[4], f = W[5]);
  my(FZ = numerator(fam_Fk([a, b, c, e, 'Z])), FX = numerator(fam_Fk([a, 'Z, c, 'X])));
  my(Feq = numerator(fam_Fk([f, 'Z, b, c, 'X])));
  numerator(polresultant(FZ, polresultant(FX, Feq, 'X), 'Z));
}
"""


def _pari_with(code: str, pari=None):
    """A PARI instance (new if None) in which the GP source ``code`` has been read."""
    import tempfile
    if pari is None:
        import cypari2
        pari = cypari2.Pari()
        try:
            pari.allocatemem(2 * 10 ** 9)
        except Exception:  # pragma: no cover
            pass
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as fh:
        fh.write(code)
        path = fh.name
    try:
        pari('read("%s")' % path)
    finally:
        os.unlink(path)
    return pari


def dkp_pari(pari=None):
    """A PARI instance with the DKP fibre functions (fam_dkpa, fam_dkpb) defined."""
    return _pari_with(DKP_GP, pari)


def dkp_fibre_polynomial(kind: str, m, n, pari):
    """The fibre polynomial in 'L of the DKP-a ("DKP a") or DKP-b ("DKP b") surface over (m, n)."""
    fn = {"DKP a": "fam_dkpa", "DKP b": "fam_dkpb"}[kind]
    return pari("%s(%s, %s)" % (fn, fmt(Fraction(m)), fmt(Fraction(n))))


def dkp_fibre_configurations(kind: str, m, n, pari) -> List[dict]:
    """All configurations of the given DKP surface over (m, n) with rational lambda (exact)."""
    m, n = Fraction(m), Fraction(n)
    N = dkp_fibre_polynomial(kind, m, n, pari)
    if N == 0:
        return []
    build = dkpa_configurations if kind == "DKP a" else dkpb_configurations
    out = []
    for r in pari.nfroots(None, N):
        lam = Fraction(str(r))
        if lam == 0:
            continue
        a, s = twind_point(m, n, lam)
        if a == 0 or not is_square(twind_t2(a, m, n)):
            continue
        for rec in build(a, m, n, s):
            rec.update({"m": m, "n": n, "lambda": lam})
            out.append(rec)
    return out


def dkp_slice_genus_bound(kind: str, fixed: str, ell: int = 1000003, pari=None) -> dict:
    """Genus lower bound, modulo ell, for the curve cut out on a DKP surface by fixing one Markov
    coordinate at the value of the known object (fixed = "m" or "n").

    The slice N(L, v) (v the other coordinate) is computed over F_ell by PARI, factored by Singular
    (needed; returns {"skipped": ...} without it), and the factor through the reduction of the known
    point gets the Riemann-Hurwitz bound from the simple roots of its discriminants (both
    projections).  The bound is for the reduction mod ell; it bounds the rational component through
    the known point if that component reduces to this factor (not checked).
    """
    import shutil
    import tempfile
    if shutil.which("Singular") is None:
        return {"skipped": "Singular not installed"}
    pari = dkp_pari(pari)
    m0, n0, lam0 = DKP_MARKOV[kind]
    fn = {"DKP a": "fam_dkpa", "DKP b": "fam_dkpb"}[kind]
    if fixed == "m":
        N = pari("%s(%s*Mod(1,%d), 'n)" % (fn, fmt(m0), ell))
        var, val = "n", n0
    else:
        N = pari("%s('m, %s*Mod(1,%d))" % (fn, fmt(n0), ell))
        var, val = "m", m0
    tmp = tempfile.mkdtemp(prefix="p02_slice_")
    try:
        with open(os.path.join(tmp, "N.txt"), "w") as fh:
            fh.write(str(pari.lift(N)).replace(" ", ""))
        script = """ring R = %d, (L, %s), dp; short = 0;
execute("poly N = " + read("%s/N.txt") + ";");
list F = factorize(N);
int i; int k = 0;
number Ls = %s; number vs = %s;
for (i = 1; i <= size(F[1]); i++) {
  poly g = F[1][i];
  number v = number(subst(subst(g, L, Ls), %s, vs));
  if (v == 0 && deg(g) > 0) { write(":w %s/G.txt", g); k = k + 1; }
  kill g; kill v;
}
print("FACTORS " + string(size(F[1])) + " THROUGH " + string(k));
quit;
""" % (ell, var, tmp, fmt(lam0), fmt(val), var, tmp)
        with open(os.path.join(tmp, "f.sing"), "w") as fh:
            fh.write(script)
        pr = subprocess.run(["Singular", "-q", os.path.join(tmp, "f.sing")], capture_output=True, text=True, timeout=1800)
        through = [l for l in pr.stdout.splitlines() if l.startswith("FACTORS")]
        if not through or through[0].split()[-1] != "1":
            return {"error": "no unique factor through the point", "singular": pr.stdout[-500:]}
        with open(os.path.join(tmp, "G.txt")) as fh:
            g = pari(fh.read().strip()) * pari("Mod(1,%d)" % ell)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    out = {"kind": kind, "fixed": fixed, "ell": ell,
           "bidegree_L_%s" % var: (int(pari.poldegree(g, "L")), int(pari.poldegree(g, var)))}
    for a, b in (("L", var), (var, "L")):
        D = pari.polresultant(g, pari.deriv(g, a), a)
        lc = pari.polcoef(g, pari.poldegree(g, a), a)
        fac = pari.factor(D)
        simple = sum(int(pari.poldegree(fac[0][j], b)) for j in range(len(fac[0]))
                     if int(fac[1][j]) == 1 and pari.poldegree(pari.gcd(fac[0][j], lc), b) == 0)
        n = int(pari.poldegree(g, a))
        out["projection_to_%s" % b] = {"degree": n, "simple_branch_points": simple,
                                       "genus_at_least": (simple - 2 * n + 3) // 2}
    return out


def _positive_rationals(h: int) -> List[Fraction]:
    from math import gcd
    out = {Fraction(p, q) for q in range(1, h + 1) for p in range(1, h + 1) if gcd(p, q) == 1}
    out.discard(Fraction(1))
    return sorted(out, key=lambda x: (max(x.numerator, x.denominator), x))


def dkp_search(kind: str, height: int, checkpoint: Optional[str] = None, budget: Optional[float] = None,
               log=None) -> dict:
    """Every point with nonzero, pairwise distinct values of the DKP surface with Markov coordinates
    0 < m, n, m != n, of height <= height.

    The pairs (m, n) are taken by increasing max height; the state records the last complete
    height ("done_height").  m, n > 0 loses nothing: (m, n, s) and (-m, -n, s) give the same
    configurations, and (-m, n) exchanges b and c.  Hits are 7-sets with nonzero distinct values
    (fails = [(5, 6)] for an almost-septuple, [] for a septuple).  Rational points of the surface
    with a zero or repeated value are not hits (the fibre polynomials do have such roots, e.g. the
    V_a point (17/12, 17/7, -50/21)); see also the abce = 1 / abcf = 1 caveat of dkpa_configurations.
    """
    import time
    t0 = time.time()
    pari = dkp_pari()
    state = {"kind": kind, "height": height, "done_height": 0, "hits": []}
    if checkpoint and os.path.exists(checkpoint):
        with open(checkpoint) as fh:
            old = json.load(fh)
        if old.get("kind") == kind:
            state["done_height"], state["hits"] = old["done_height"], old["hits"]
    R = _positive_rationals(height)
    ht = lambda x: max(x.numerator, x.denominator)
    for h in range(state["done_height"] + 1, height + 1):
        if budget is not None and time.time() - t0 > budget:
            break
        for m in R:
            for n in R:
                if max(ht(m), ht(n)) != h or m == n:
                    continue
                for rec in dkp_fibre_configurations(kind, m, n, pari):
                    js = {k: (fmt(v) if isinstance(v, Fraction) else
                              [fmt(z) for z in v] if k == "Q" else v) for k, v in rec.items()}
                    state["hits"].append(js)
                    if log:
                        print("DKP-HIT", js, file=log, flush=True)
        state["done_height"] = h
        if checkpoint:
            _atomic_json(checkpoint, state)
    return state


def twind_symbolic_checks() -> Dict[str, bool]:
    """Sympy proofs of the twin-d formulas of this section (about 2 s).

    vieta   the two Markov relations of R4{a,b,e,f}, R4{a,c,e,f} with u + v = 2mn,
            uv = m^2 + n^2 - 1 - a^2 hold identically (u, v the roots of X^2 - 2mnX + uv)
    s2      ((u - v)/2)^2 = (m^2-1)(n^2-1) + a^2
    t2      (u^2-1)(v^2-1) + a^2 = ((m-n)^2 - a^2)((m+n)^2 - a^2) + a^2
    dplus   b + c = 2(a + e + f + 2aef) and bc = F_3(a, e, f) (so {b, c} = d+-(a, e, f))
    conic   the lambda parametrisation satisfies s^2 - a^2 = K
    """
    import sympy as sp
    a, m, n, s, lam = sp.symbols("a m n s lam")
    u, v = m * n + s, m * n - s
    s2 = (m ** 2 - 1) * (n ** 2 - 1) + a ** 2

    def reduce_s(ex):
        p = sp.Poly(sp.expand(ex), s)
        out = 0
        for (k,), c in p.terms():
            out += c * (s2 ** (k // 2)) * (s ** (k % 2))
        return sp.expand(out)

    out = {}
    out["vieta"] = (reduce_s(u ** 2 + m ** 2 + n ** 2 - 2 * u * m * n - 1 - a ** 2) == 0
                    and reduce_s(v ** 2 + m ** 2 + n ** 2 - 2 * v * m * n - 1 - a ** 2) == 0)
    out["s2"] = reduce_s(((u - v) / 2) ** 2 - s2) == 0
    t2 = ((m - n) ** 2 - a ** 2) * ((m + n) ** 2 - a ** 2) + a ** 2
    out["t2"] = reduce_s((u ** 2 - 1) * (v ** 2 - 1) + a ** 2 - t2) == 0
    b, c, e, f = (u ** 2 - 1) / a, (v ** 2 - 1) / a, (m ** 2 - 1) / a, (n ** 2 - 1) / a
    ok1 = reduce_s(sp.numer(sp.together(b + c - 2 * (a + e + f + 2 * a * e * f)))) == 0
    F3 = (a + e + f) ** 2 - 4 * (a * e + a * f + e * f + 1)
    ok2 = reduce_s(sp.numer(sp.together(b * c - F3))) == 0
    out["dplus"] = ok1 and ok2
    K = (m ** 2 - 1) * (n ** 2 - 1)
    aa, ss = (K / lam - lam) / 2, (K / lam + lam) / 2
    out["conic"] = sp.simplify(ss ** 2 - aa ** 2 - K) == 0
    return out


# ============================================================================
# 10. R-chains on a triple curve: c_k = x(S + kR)
# ============================================================================
# On E_T (T = {a, b, c}, A = abc, B = ab+ac+bc, C = a+b+c, rho = rst) the points S + kR all lie in
# the coset S + 2E(Q), so every c_k extends T, and T u {c_k, c_{k+1}} is a regular quintuple.
# c_0 = 0, c_{+-1} = d_+-(T), and the translation by R acts on x-coordinates by the recurrence
#     c_{k+1} + c_{k-1} = sigma_T(c_k) := e_+ + e_- of T u {c_k}
#                       = 2[(C + c)(A c + 1) + 2(A + B c)] / (A c - 1)^2,
#     c_{k-1} c_{k+1} + 1 = G(T u {c_k}) / (A c_k - 1)^2      (G = regular.sextuple_discriminant),
# so the chain depends on (A, C, rho) only (B = rho^2 - A^2 - AC - 1).  The 7-set T u {c_1..c_4}
# has 18 of its 21 squares automatically; the other three are c1c3 + 1 (the "chain sextuple"
# T u {c_1, c_2, c_3}), c2c4 + 1 and c1c4 + 1.
def chain(T: Sequence, kmin: int = -1, kmax: int = 4) -> Dict[int, Fraction]:
    """{k: c_k} for kmin <= k <= kmax: c_0 = 0, c_1 = d_+(T), c_-1 = d_-(T) (roots r, s, t >= 0) and
    c_{k+1} + c_{k-1} = sigma_T(c_k).  These are x(S + kR) or x(S - kR) (the sign of y(R) decides;
    tested against the group law).  ValueError if some A c_k = 1."""
    a, b, c = map(Fraction, T)
    dp, dm = triple_ext(a, b, c)
    out = {0: Fraction(0), 1: dp, -1: dm}
    for k in range(1, kmax):
        if a * b * c * out[k] == 1:
            raise ValueError("A c_%d = 1" % k)
        out[k + 1] = chain_sigma(T, out[k]) - out[k - 1]
    for k in range(-1, kmin, -1):
        if a * b * c * out[k] == 1:
            raise ValueError("A c_%d = 1" % k)
        out[k - 1] = chain_sigma(T, out[k]) - out[k + 1]
    return {k: v for k, v in out.items() if kmin <= k <= kmax}


def chain_group_law(T: Sequence, kmax: int = 4) -> List[Fraction]:
    """[x(S + kR) for k = 1..kmax] by the exact group law on E_T (R = (1/abc, rst/abc))."""
    from .regular import InducedCurve
    a, b, c = map(Fraction, T)
    E = InducedCurve(a, b, c)
    r, s, t = rational_sqrt(a * b + 1), rational_sqrt(a * c + 1), rational_sqrt(b * c + 1)
    R = (1 / (a * b * c), r * s * t / (a * b * c))
    out, P = [], E.S
    for _ in range(kmax):
        P = E.add(P, R)
        out.append(None if P is None else P[0])
    return out


def chain_sigma(T: Sequence, z) -> Fraction:
    """e_+ + e_- of the quadruple T u {z} (no square roots)."""
    a, b, c = map(Fraction, T)
    return quad_ext_sum(a, b, c, Fraction(z))


def quad_ext_sum(a, b, c, d) -> Fraction:
    p = a * b * c * d
    s1 = a + b + c + d
    s3 = a * b * c + a * b * d + a * c * d + b * c * d
    return 2 * (s1 * (p + 1) + 2 * s3) / (p - 1) ** 2


def chain_conditions(T: Sequence) -> Dict[str, bool]:
    """Which of the three non-automatic squares of T u {c_1, ..., c_4} hold (exact)."""
    c = chain(T, 1, 4)
    return {"c1c3": is_square(c[1] * c[3] + 1), "c2c4": is_square(c[2] * c[4] + 1),
            "c1c4": is_square(c[1] * c[4] + 1)}


CHAIN_GP = r"""
fam_sig(z, A, B, C) = 2*((C+z)*(A*z+1) + 2*(A + B*z))/(A*z-1)^2;
fam_G(z, A, B, C) = (A^2+1)*z^2 - 2*(C+3*A)*z + (C^2 - 4*B - 3);
"""


def chain_symbolic(pari=None) -> Dict[str, object]:
    """PARI facts about the chain in the coordinates (A, C, rho), B = rho^2 - A^2 - AC - 1 (a few s).

    c2_closed_form: c_2 = 4 rho (2 rho^2 + (4A + C) rho + 2A^2 + AC - 1) / (2 A rho + 2A^2 + AC - 1)^2;
    c1c3_identity:  c_1 c_3 + 1 = G(c_2) / (A c_2 - 1)^2;
    G_c2_numerator: degrees in (A, C, rho) and number of irreducible factors of numerator(G(c_2)).
    """
    pari = _pari_with(CHAIN_GP, pari)
    pari("fam_B = rho^2 - A^2 - A*C - 1")
    pari("fam_c1 = C + 2*A + 2*rho; fam_c2 = fam_sig(fam_c1, A, fam_B, C); "
         "fam_c3 = fam_sig(fam_c2, A, fam_B, C) - fam_c1")
    out: Dict[str, object] = {}
    out["c2_closed_form"] = pari("numerator(fam_c2 - 4*rho*(2*rho^2 + (4*A + C)*rho + 2*A^2 + A*C - 1)"
                                 "/(2*A*rho + 2*A^2 + A*C - 1)^2) == 0") == 1
    out["c1c3_identity"] = pari("numerator(fam_c1*fam_c3 + 1 - fam_G(fam_c2, A, fam_B, C)"
                                "/(A*fam_c2 - 1)^2) == 0") == 1
    g = pari("numerator(fam_G(fam_c2, A, fam_B, C))")
    f = pari.factor(g)
    out["G_c2_numerator_degrees"] = (int(pari.poldegree(g, "A")), int(pari.poldegree(g, "C")),
                                     int(pari.poldegree(g, "rho")))
    out["G_c2_numerator_irreducible"] = len(f[0]) == 1 and int(f[1][0]) == 1
    return out


def chain_search(height: int) -> dict:
    """Every triple T = {a, (r^2-1)/a, c(m)} with a, r, m of height <= height (c on the conic of
    the pair through c = 0) is tested for the three chain squares.  Returns counts and hits."""
    from math import gcd
    rats = sorted({Fraction(n, d) for d in range(1, height + 1) for n in range(-height, height + 1)
                   if n and gcd(n, d) == 1})
    seen, hits, n_tested = set(), [], 0
    for a in rats:
        for r in rats:
            if r * r == 1:
                continue
            b = (r * r - 1) / a
            if b in (0, a):
                continue
            for m in rats:
                den = b - a * m * m
                if den == 0:
                    continue
                k = 2 * (a * m - b) / den
                c = k * (k + 2) / a
                if c in (0, a, b):
                    continue
                T = tuple(sorted((a, b, c)))
                if T in seen:
                    continue
                seen.add(T)
                try:
                    ch = chain(T, 1, 4)
                except (ValueError, ZeroDivisionError):
                    continue
                vals = [ch[k] for k in (1, 2, 3, 4)]
                if 0 in vals or len(set(vals) | set(T)) < 7:
                    continue
                n_tested += 1
                cond = {"c1c3": is_square(vals[0] * vals[2] + 1), "c2c4": is_square(vals[1] * vals[3] + 1),
                        "c1c4": is_square(vals[0] * vals[3] + 1)}
                if any(cond.values()):
                    hits.append({"T": [fmt(x) for x in T], "chain": [fmt(x) for x in vals], **cond})
    return {"height": height, "tested": n_tested, "hits": hits}


# ============================================================================
# 11. period-3 pair walks (pq = -3/4): a rational two-parameter family of quintuples
# ============================================================================
# If pq + 1 = 1/4 (rho = 1/2) the walk matrix M = [[1/2, p], [q, 1/2]] satisfies M^3 = -I, so the
# walk around {p, q} closes after three steps: v_3 = v_0.  Hence {p, q, v_0, v_1, v_2} is a
# Diophantine quintuple for every point of the conic (all ten squares automatic), with the three
# regular quadruples {p, q, v_i, v_{i+1}}.  (Derived here; presumably known.)
def period3_quintuple(p, mm) -> Tuple[Fraction, ...]:
    """(p, q, v0, v1, v2) with q = -3/(4p) and the conic point of slope mm through (1, 1)."""
    p, mm = Fraction(p), Fraction(mm)
    q = Fraction(-3, 4) / p
    den = q - p * mm * mm
    if den == 0:
        raise ValueError("degenerate slope")
    t = 2 * (p * mm - q) / den
    w = walk(p, Fraction(1, 2), 1 + t, 1 + mm * t, 0, 3)
    if w[3] != w[0]:
        raise AssertionError("period-3 walk did not close")
    return p, q, w[0], w[1], w[2]


def period3_sextuple_condition(pari=None) -> Dict[str, object]:
    """The sextuple condition z v2 + 1 = square for z = e*(p, q, v0, v1) (the nonzero regular extension
    of the regular quadruple {p, q, v0, v1}) on the period-3 family, as a rational function of
    (p, slope): degrees and irreducible factors of odd multiplicity (PARI, well under 1 s)."""
    if pari is None:
        import cypari2
        pari = cypari2.Pari()
    pari("fam_q = -3/(4*p); fam_t = 2*(p*m - fam_q)/(fam_q - p*m^2); fam_al0 = 1 + fam_t; fam_be0 = 1 + m*fam_t")
    pari("fam_al1 = fam_al0/2 + p*fam_be0; fam_be1 = fam_q*fam_al0 + fam_be0/2; "
         "fam_al2 = fam_al1/2 + p*fam_be1")
    pari("fam_v0 = (fam_al0^2-1)/p; fam_v1 = (fam_al1^2-1)/p; fam_v2 = (fam_al2^2-1)/p")
    pari("fam_esum(L) = my(P = L[1]*L[2]*L[3]*L[4], s1 = vecsum(L), s3 = L[1]*L[2]*L[3] + L[1]*L[2]*L[4] "
         "+ L[1]*L[3]*L[4] + L[2]*L[3]*L[4]); 2*(s1*(P+1) + 2*s3)/(P-1)^2")
    f1 = pari("fam_esum([p, fam_q, fam_v0, fam_v1])*fam_v2 + 1")
    odd = []
    for P in (pari.numerator(f1), pari.denominator(f1)):
        fac = pari.factor(P)
        for i in range(len(fac[0])):
            if int(fac[1][i]) % 2:
                odd.append((int(pari.poldegree(fac[0][i], "p")), int(pari.poldegree(fac[0][i], "m"))))
    return {"odd_factor_degrees_p_m": odd}


def dkms_candidate_census(ks: Sequence[int] = tuple(range(-5, 6))) -> Dict[str, object]:
    """Regular candidates (families.regular_candidates) of the DKMS sextuples T(t) u {d, e+, e-},
    d = x(P) for P = B + 2kG (B in {S, S + R, S + 2R}, G the stored generator, k in ks), for the five
    rank-one t of known.FAMILY_GENERATORS: how many elements each candidate misses.  An almost-septuple
    would be a candidate missing exactly one element."""
    from collections import Counter
    from . import known as K
    from .regular import InducedCurve
    stats: Counter = Counter()
    n_sext, hits = 0, []
    for t, G in K.FAMILY_GENERATORS.items():
        T = K.family_triple(t)
        E = InducedCurve(*T)
        a, b, c = T
        r, s_, u = rational_sqrt(a * b + 1), rational_sqrt(a * c + 1), rational_sqrt(b * c + 1)
        R = (1 / (a * b * c), r * s_ * u / (a * b * c))
        for base in (E.S, E.add(E.S, R), E.add(E.S, E.add(R, R))):
            for k in ks:
                if k == 0:
                    continue
                P = E.add(base, E.mul(2 * k, G))
                if P is None:
                    continue
                sx = K.family_sextuple(t, P[0])
                if sx is None:
                    continue
                n_sext += 1
                els = list(sx)
                for z in regular_candidates(els):
                    if z == 0 or z in els:
                        continue
                    miss = sum(1 for w in els if not is_square(z * w + 1))
                    stats[miss] += 1
                    if miss <= 1:
                        hits.append({"t": fmt(t), "sextuple": [fmt(w) for w in els], "z": fmt(z), "missing": miss})
    return {"sextuples": n_sext, "missing_counts": dict(sorted(stats.items())), "hits": hits}


# ============================================================================
# 12. relation classes: common apexes and rational builds (research/P02_FAMILIES.md section 9)
# ============================================================================
# A "build" adds the seven vertices of a relation class (vertices 0..4 = Q, 5 = x, 6 = y, missing
# pair (5, 6)) one at a time.  A free vertex constrained by <= 2 known squares with built vertices is
# a rational parameter (a conic through 0); a determined vertex (the last vertex of a relation whose
# other vertices are built) is rational when the determining set is known to be Diophantine
# (otherwise it needs a double cover); relations whose vertices are all built are equations.  Known
# squares propagate through the square-class identities of the active relations (F_k = 0 makes them
# identities of functions).  A class has a *rational build with e equations* if some build uses no
# double cover, no elliptic step, and 2 + e free vertices.
#
# Scope (corrected after the referee report research/P02_FAMILIES_REFEREE.md, F31).  Only the minimum
# number of equations is meaningful: every class has the trivial build in which all seven vertices
# are free and the five relations are equations (e = 5).  An empty result of rational_builds(pattern,
# max_free) therefore means "no rational build with at most max_free - 2 equations", never "no
# rational build".  With max_free = 3 (the cap of the first version) DKP a and DKP b had none; with the
# default max_free = 4 both have one with two equations (4 free vertices, no square root adjoined).
PATTERN_MISSING = (5, 6)
BUILD_MAX_FREE = 4   # default cap on free vertices: builds with at most two equations


def _closure(known: FrozenSet, active: Iterable) -> FrozenSet:
    from .structure import square_identities
    K = set(known)
    ids = [frozenset(idn) for h in active for idn in square_identities(tuple(sorted(h)))]
    changed = True
    while changed:
        changed = False
        for idn in ids:
            unk = [p for p in idn if p not in K]
            if len(unk) == 1:
                K.add(unk[0])
                changed = True
    return frozenset(K)


def rational_builds(pattern: Sequence[Sequence[int]], max_free: int = BUILD_MAX_FREE) -> Dict[int, list]:
    """{number of free vertices: one build} over builds with no double cover and no elliptic step.

    Only builds with at most ``max_free`` free vertices (at most max_free - 2 equations) are
    searched; ``{}`` means "none with at most max_free - 2 equations", not "no rational build"
    (with max_free = 7 every self-squaring class has the trivial build with five equations).
    """
    rels = [tuple(sorted(h)) for h in pattern]
    best: Dict[int, list] = {}
    memo: Dict[tuple, int] = {}

    def rec(B, K, active, nfree, steps):
        key = (B, K, active)
        if memo.get(key, 99) <= nfree or nfree > max_free:
            return
        memo[key] = nfree
        if len(B) == 7:
            if all(h in active for h in rels) and nfree not in best:
                best[nfree] = list(steps)
            return
        for h in rels:
            if h in active:
                continue
            outside = [z for z in h if z not in B]
            if len(outside) != 1:
                continue
            z = outside[0]
            base = [w for w in h if w != z]
            if any(p not in K for p in combinations(base, 2)):
                continue
            B2 = B | {z}
            act = set(active) | {h}
            neweq = [g for g in rels if g not in act and set(g) <= B2]
            act = frozenset(act | set(neweq))
            K2 = set(K) | {tuple(sorted((z, w))) for w in base}
            rec(frozenset(B2), _closure(frozenset(K2), act), act, nfree,
                steps + [("det", z, h)] + [("eq", g) for g in neweq])
        for z in range(7):
            if z in B:
                continue
            partners = [w for w in B if tuple(sorted((z, w))) != PATTERN_MISSING]
            for k in range(0, min(2, len(partners)) + 1):
                for W in combinations(partners, k):
                    B2 = B | {z}
                    neweq = [g for g in rels if g not in active and set(g) <= B2]
                    act = frozenset(set(active) | set(neweq))
                    K2 = set(K) | {tuple(sorted((z, w))) for w in W}
                    rec(frozenset(B2), _closure(frozenset(K2), act), act, nfree + 1,
                        steps + [("free", z, W)] + [("eq", g) for g in neweq])

    rec(frozenset(), frozenset(), frozenset(), 0, [])
    return best


def common_apexes(pattern: Sequence[Sequence[int]]) -> List[int]:
    """Vertices contained in every relation of the pattern."""
    common = set(range(7))
    for h in pattern:
        common &= set(h)
    return sorted(common)


CLASSES_FILE = os.path.join(RESULTS_DIR, "self_squaring_classes.json")


def self_squaring_class_table(patterns: Optional[Sequence] = None, max_free: int = BUILD_MAX_FREE) -> List[dict]:
    """The self-squaring classes (5 relations, k = 0) with their apexes and rational builds.

    ``patterns``: iterable of (pattern, dims) as produced by structure.enumerate_patterns(5,
    sizes=(3, 4, 5)) (about 2 minutes); by default that enumeration is run.  Each row records the
    least number of free vertices of a rational build found with at most ``max_free`` free vertices
    ("rational_build_free"; None = none with at most max_free - 2 equations) and the cap itself
    ("rational_build_max_free").
    """
    if patterns is None:
        from .structure import enumerate_patterns
        pats = enumerate_patterns(5, sizes=(3, 4, 5))
        patterns = list(pats.items())
    out = []
    for rep, dd in patterns:
        if len(rep) != 5 or dd["free"] != 0:
            continue
        builds = rational_builds(rep, max_free=max_free)
        nfree = min(builds) if builds else None
        out.append({"pattern": [list(h) for h in rep], "r3": dd["r3"], "apexes": common_apexes(rep),
                    "rational_build_free": nfree, "rational_build_max_free": max_free,
                    "rational_build": [[st[0]] + [list(x) if isinstance(x, (tuple, list)) else x for x in st[1:]]
                                       for st in builds[nfree]] if nfree else None})
    return out


def build_summary(table: Sequence[dict]) -> Dict[str, int]:
    """Counts of a class table by the least number of equations of a rational build."""
    out: Dict[str, int] = {}
    for t in table:
        nf = t["rational_build_free"]
        key = "none with <= %d equations" % (t.get("rational_build_max_free", 3) - 2) if nf is None \
            else "%d equation%s" % (nf - 2, "" if nf == 3 else "s")
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


# ============================================================================
# 13. certificates and the two repository verifiers
# ============================================================================
def certificate(elements: Sequence, note: str = "") -> dict:
    return {"elements": [fmt(Fraction(x)) for x in elements], "note": note}


def run_verifiers(cert_path: str, size: int, strict: bool = True, c_binary: Optional[str] = None) -> Dict[str, dict]:
    """Run verifiers/p02_verify.py and the C verifier (built on demand) in --stream mode.

    Returns {verifier: {"exit": code, "verdicts": [...], "raw": stdout}}.
    """
    import tempfile
    out: Dict[str, dict] = {}
    if c_binary is None:
        c_binary = os.path.join(tempfile.gettempdir(), "p02_families_verify_bin")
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
# 14. command line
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


PERIOD3_SAMPLES = [(Fraction(p), Fraction(k, 7)) for p in (2, Fraction(3, 2), Fraction(5, 3), Fraction(-7, 4),
                                                             Fraction(9, 5), Fraction(-11, 3))
                   for k in range(-12, 13) if k]


def period3_certificates(samples=None) -> List[dict]:
    """Certificates of period-3 walk quintuples at the given (p, slope) samples (default: 144)."""
    out = []
    for p, mm in (PERIOD3_SAMPLES if samples is None else samples):
        try:
            els = period3_quintuple(p, mm)
        except (ValueError, ZeroDivisionError):
            continue
        if not is_diophantine_tuple(els):
            continue
        out.append(certificate(els, "period-3 walk quintuple (p, q, v0, v1, v2), p = %s, slope %s; "
                                    "families.period3_quintuple" % (fmt(p), fmt(mm))))
    return out


DKP_SEARCH_FILES = {"DKP a": os.path.join(RESULTS_DIR, "dkpa_search.json"),
                    "DKP b": os.path.join(RESULTS_DIR, "dkpb_search.json")}


def build_certificates(census: Optional[dict] = None) -> Dict[str, List[dict]]:
    """Certificates of every numerical object of research/P02_FAMILIES.md, grouped by size."""
    certs: Dict[str, List[dict]] = {"5": [], "6": [], "7": []}
    certs["5"] = period3_certificates()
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
    for kind, (m, n, lam) in DKP_MARKOV.items():
        a, s_ = twind_point(m, n, lam)
        build = dkpa_configurations if kind == "DKP a" else dkpb_configurations
        for rec in build(a, m, n, s_):
            certs["7"].append(certificate(list(rec["Q"]) + [rec["x"], rec["y"]],
                                          "%s rebuilt from the Markov point (m, n, lambda) = (%s, %s, %s); Q + x + y"
                                          % (kind, fmt(m), fmt(n), fmt(lam))))
    for kind, path in DKP_SEARCH_FILES.items():
        if os.path.exists(path):
            with open(path) as fh:
                st = json.load(fh)
            for h in st.get("hits", []):
                certs["7"].append(certificate(list(h["Q"]) + [h["x"], h["y"]],
                                              "%s search hit at (m, n) = (%s, %s)" % (kind, h["m"], h["n"])))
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
    ap.add_argument("--symbolic", action="store_true",
                    help="sympy checks: P4 reduction, apex-root identities, twin-d formulas (~8 s)")
    ap.add_argument("--seed1-checks", action="store_true", help="PARI checks of the seed-1 curve (~5 s)")
    ap.add_argument("--seed1-certificate", type=int, default=0, metavar="N",
                    help="also check g(x,.) | Res(x,.) at N > 5048 values (~3 min)")
    ap.add_argument("--seed1-points", type=int, default=0, metavar="H",
                    help="rational points of the seed-1 curve with rho-height <= H (writes the results file)")
    ap.add_argument("--p4-census", nargs=2, type=int, metavar=("H", "B"),
                    help="P4 census over rho-height <= H, fibre point height <= B (resumable)")
    ap.add_argument("--dkp-search", nargs=2, metavar=("KIND", "H"),
                    help="search the DKP-a (KIND = a) or DKP-b (KIND = b) surface over Markov points of "
                         "height <= H (resumable with --checkpoint; writes the results file when complete)")
    ap.add_argument("--dkp-slices", action="store_true",
                    help="genus bounds mod 1000003 of the m- and n-slices of V_a, V_b through DKP a, b (needs Singular; ~20 s)")
    ap.add_argument("--chain", action="store_true", help="PARI facts about R-chains (~20 s)")
    ap.add_argument("--chain-search", type=int, default=0, metavar="H",
                    help="test T u {c1..c4} for every triple with parameters of height <= H")
    ap.add_argument("--classes", action="store_true",
                    help="enumerate the self-squaring classes and their rational builds with <= 4 free vertices, "
                         "i.e. <= 2 equations (~5 min; writes the results file)")
    ap.add_argument("--checkpoint", default=None)
    ap.add_argument("--budget", type=float, default=None, help="seconds per resumable run")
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
    print("# Markov (apex-root) coordinates of DKP a and DKP b")
    for kind, (m, n, lam) in DKP_MARKOV.items():
        a, s_ = twind_point(m, n, lam)
        build = dkpa_configurations if kind == "DKP a" else dkpb_configurations
        recs = build(a, m, n, s_)
        ok = any(r["fails"] == [(5, 6)] for r in recs)
        print("%s: (m, n, lambda) = (%s, %s, %s), apex a = %s: %s" % (
            kind, fmt(m), fmt(n), fmt(lam), fmt(a),
            ["Q = %s, x = %s, y = %s, fails %s" % ([fmt(z) for z in r["Q"]], fmt(r["x"]), fmt(r["y"]), r["fails"])
             for r in recs]))
        status |= 0 if ok else 1
    if args.symbolic:
        res = {"p4": p4_symbolic_checks(), "apex": apex_symbolic_checks(), "twind": twind_symbolic_checks()}
        print("# sympy:", res)
        status |= 0 if all(all(v.values()) for v in res.values()) else 1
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
        st = p4_census(H, B, checkpoint=args.checkpoint, log=sys.stdout, budget=args.budget)
        print("# P4 census: %d rho values, complete to height %d, %d hits"
              % (len(st["done"]), st["complete_height"], len(st["hits"])))
        if st["complete_height"] == H:
            _atomic_json(P4_CENSUS_FILE, dict(st, height=H))
    if args.dkp_search:
        kind = {"a": "DKP a", "b": "DKP b"}[args.dkp_search[0]]
        H = int(args.dkp_search[1])
        st = dkp_search(kind, H, checkpoint=args.checkpoint, budget=args.budget, log=sys.stdout)
        print("# %s search: complete to height %d of %d, %d hits" % (kind, st["done_height"], H, len(st["hits"])))
        if any(h["fails"] == [] for h in st["hits"]):
            print("!!! SEPTUPLE CANDIDATE: check with both verifiers")
            status |= 2
        if st["done_height"] == H:
            R = _positive_rationals(H)
            st["pairs"] = len(R) * (len(R) - 1)
            st["note"] = ("families.dkp_search: every Markov pair 0 < m, n, m != n, of height <= %d; all rational "
                          "roots lambda of the fibre polynomial; every configuration rebuilt and checked exactly" % H)
            _atomic_json(DKP_SEARCH_FILES[kind], st)
    if args.dkp_slices:
        for kind in ("DKP a", "DKP b"):
            for fixed in ("m", "n"):
                print("# slice:", dkp_slice_genus_bound(kind, fixed))
    if args.chain:
        res = chain_symbolic()
        print("# chain:", res)
        status |= 0 if res["c2_closed_form"] and res["c1c3_identity"] else 1
    if args.chain_search:
        res = chain_search(args.chain_search)
        print("# chain search, height %d: %d triples tested, hits: %s" % (res["height"], res["tested"], res["hits"]))
    if args.classes:
        table = self_squaring_class_table()
        _atomic_json(CLASSES_FILE, table)
        print("# self-squaring classes: %d; with a common apex: %d; least number of equations of a rational "
              "build (builds with <= %d free vertices searched): %s"
              % (len(table), sum(1 for t in table if t["apexes"]), BUILD_MAX_FREE, build_summary(table)))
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
                for v in res["python"]["verdicts"] + res["c"]["verdicts"]:
                    if v.get("verdict") in ("ACCEPT", "ACCEPT_ZERO_SQUARE"):
                        print("!!! SEVEN ELEMENTS ACCEPTED: stop and report")
                        status |= 2
            status |= 0 if agree else 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
