#!/usr/bin/env python3
"""P02 order-4 R-cycles: all triples with R of order 4, their 4-cycles and the diagonal search.

Documentation: ``src/p02/ORDER4_README.md``.  Tests: ``tests/p02/test_order4.py``.  Results:
``results/P02/order4/``.  Needs PARI/GP 2.15 through cypari2, and gmpy2; verifier B needs gcc and GMP.

Reused, not reimplemented: ``mw.TripleMW`` (rank certification, isogeny class, torsion, saturation,
2-saturation check, heights, the ellipsoid coset enumerator with every torsion translate), ``hub``
(the lattice-point count used for point budgets, the hub-list format), ``corpus`` (canonical keys,
both verifiers, novelty against ``known.py``, the verified stores, septuple-candidate files),
``regular.InducedCurve`` and ``structure.r_point`` (an independent exact group law).

Mathematics (re-derived here; every numbered statement is checked in the tests)
-------------------------------------------------------------------------------
Notation.  T = {a, b, c} is a rational Diophantine triple, E_T: y^2 = (ax+1)(bx+1)(cx+1), S = (0, 1),
R = (1/abc, rst/abc) with r, s, t >= 0 the roots of ab+1, ac+1, bc+1.  R lies in 2E_T(Q), and for every
point P of the coset S + 2E_T(Q) the two values x(P +- R) are the regular quintuple extensions of
T u {x(P)} ("R-edges"; research/P02_STRUCTURE.md, section 1.2).

(L1) Order 4.  For a labelling T = {A, B, C}: 2R = (-1/A, 0) iff (1 + BC)^2 = BC (A-B)(A-C).  R has order
     4 iff this holds for one labelling; then <R> = Z/4 lies in 2E_T(Q), so E_T(Q)_tors = Z/2 x Z/8
     (Mazur) and R = +-2 G8 for a point G8 of order 8.  The torsion translates of the coset,
     t_P + 2E_tors, are then exactly P + <R>: every coset point P lies on the 4-cycle
     {P, P+R, P+2R, P+3R}, all of the same canonical height.

(L2) The 4-cycle lemma.  Let P be a coset point and d_i = x(P + iR) (i mod 4), distinct, nonzero and not
     in T.  Then T u {d_i, d_{i+1}} is a regular quintuple for each i, so the 7-set T u {d0, d1, d2, d3}
     has at least 19 of its 21 squares: the only pairs that can fail are the diagonals (d0, d2) and
     (d1, d3).  Hence
       * d1 d3 + 1 a square (and d0 d2 + 1 not): Q = T u {d1, d3} is a quintuple and (Q; d0, d2) is an
         almost-septuple; symmetrically for d0 d2 + 1 (Q = T u {d0, d2}; x, y = d1, d3);
       * both diagonals squares: the 7-set is a septuple.

(L3) Closed form.  Translation by 2R = (-1/A, 0) sends x to -1/A + (A-B)(A-C)/(ABC(Ax+1)), so
         d0 d2 + 1 = N(d0) / (BC (A d0 + 1)),     N(x) = BC + (ABC + A - B - C) x - BC x^2.

(L4) Diagonal curves.  For a coset point with A d0 + 1 != 0, d0 d2 + 1 is a rational square iff
     (d0, z) is a rational point of the elliptic curve
         C_T:  z^2 = BC (A x + 1) N(x)              (a cubic; (-1/A, 0) is a rational 2-torsion point),
     and, because (Ax+1)(Bx+1)(Cx+1) is a nonzero square at coset points, iff (d0, v) lies on
         D_T:  v^2 = BC (B x + 1)(C x + 1) N(x)     (a quartic with the rational point x = -1/B).
     The curve X_T: w^2 = d(P) d(P+2R) + 1 over E_T is the fibre product E_T x_{P^1} C_T, a
     (Z/2)^2-cover of the x-line with quotients E_T, C_T and D_T, so it has genus 1 + 1 + 1 = 3 and
     J(X_T) ~ E_T x C_T x D_T (Kani-Rosen).  The involutions sigma: (P, w) -> (P + 2R, -w) and tau sigma
     used in the orchestrator's derivation also act; their genus-2 quotients have the elliptic
     quotient E_T/<2R>, and their complementary factors must then be C_T and D_T up to isogeny.  The
     tests check a_p(X_T) = a_p(E_T) + a_p(C_T) + a_p(D_T) by point counting.  Consequence: if
     rank C_T(Q) = 0 or rank D_T(Q) = 0, every diagonal hit through T has d0 in the finite, explicit
     set x(C_T(Q)_tors) (resp. x(D_T(Q)_tors)), and the 4-cycle objects through T are determined at
     every height.  The point x = 0 (the image of P = S) lies on both curves; when it has infinite
     order this route cannot apply.

(L5) All triples with R of order 4.  Kubert's family E_t: y^2 + (1-c)xy - by = x^3 - bx^2,
     b = (2t-1)(t-1), c = b/t, has (0, 0) of order 8; it has full rational 2-torsion iff
     8t^2 - 8t + 1 is a square, i.e. iff t = 2(m+4)/(8-m^2) for some m in Q (the conic through
     t = 0).  With R = 2(0, 0) and the 2-torsion abscissae e_i of the completed-square model, the
     numbers X(R) - e_i are squares alpha_i^2 (R is in 2E), and scaling alpha_i = kappa n_i with coprime
     positive integers n_i gives the model
         E_n:  Y^2 = (X + n1^2)(X + n2^2)(X + n3^2),   R = (0, n1 n2 n3),  2R = (-nA^2, 0).
     The multiset {n1, n2, n3} is an isomorphism invariant of the curve (the order-4 points of 2E(Q)
     are +-R), so it is the deduplication key.  The Diophantine triples T with E_T = E_n and R_T = +-R
     correspond, up to the sign T -> -T, to the rational points (W, Y), W not in {0, +-n_i}, of the
     genus-2 curve
         D_n:  Y^2 = (n1^2 - W^2)(n2^2 - W^2)(n3^2 - W^2),     T(W) = { Y / (W (n_i^2 - W^2)) },
     with ab + 1 = (n_c/W)^2 etc. (the point S = (-W^2, Y) of E_n; research/P02_STRUCTURE.md section 1.3).
     D_n maps to E_n by (W, Y) -> (-W^2, Y) and to E''_n: Z^2 = (n1^2 s - 1)(n2^2 s - 1)(n3^2 s - 1) by
     (W, Y) -> (1/W^2, Y/W^3).  So D_n(Q) is finite and explicit when rank E_n(Q) = 0 (torsion S only)
     or rank E''_n(Q) = 0 (torsion points of E''_n with s a square): the triple list of such a curve is
     complete.  Otherwise D_n is searched by ``hyperellratpoints`` on PARI's minimal and reduced model
     (in which the known points have tiny height), and by the points S = sum c_i G_i + t of E_n with
     hhat(S) <= a bound, for the ellrank generators G_i and all 16 torsion points t.

(L6) The Pythagorean form (research/P02_ORDER4.md section 2.1).  The criterion (L1) is equivalent to
     1/(1+AB) + 1/(1+AC) = 1/(1+BC), so (sqrt(1+BC), sqrt(1+AC), sqrt(1+AB)) is proportional to
     (1/H, 1/X1, 1/X2) for a Pythagorean triple X1^2 + X2^2 = H^2, (X1, X2, H) = (p^2-q^2, 2pq, p^2+q^2),
     and the order-4 triples of that curve are the rational points (n, Y), Y != 0, of
         Y^2 = (n^2 - X1^2)(n^2 - X2^2)(n^2 - H^2):   1 + BC = (n/H)^2, 1 + AC = (n/X1)^2, 1 + AB = (n/X2)^2,
         A = H Y/(X1 X2 (n^2 - H^2)),  B = (n^2/X2^2 - 1)/A,  C = (n^2/X1^2 - 1)/A.
     This sextic is a much smaller model of D_n than the one in n_i^2 (coefficients of size p^4 instead of
     p^8), so a plain height search on it is cheap ("stage 1b", run_mubox).  mu = q/p is related to Kubert's
     parameter by m = 4 mu/(1 - mu) (up to the 8 symmetries of mu), which m_orbit_of_triple inverts.

Coverage semantics
------------------
* Triples: per curve, "complete" only when rank E_n = 0 or rank E''_n = 0 is certified by ellrank's
  upper bound; otherwise the list is complete only for the searched heights.  The m-range is a finite
  box, so no statement about all order-4 triples is made.  Stage 1b (the mu-box and file imports) adds
  curves outside the m-box: they have no ``index`` and an ``origin``, and the m-box statistics exclude them.
* Cycles: for a triple whose rank is certified (A1 of mw.py) and whose enumeration is complete, every
  4-cycle whose points have canonical height <= the recorded radius is tested (both diagonals), under
  the assumptions (A1)-(A3) of mw.py (and saturation only at primes < Bsat).  Otherwise no coverage
  claim (``coverage_radius`` None).  A rank-0 triple has a finite coset, which is tested completely.
* Novelty: only "not in known.py / the corpus" (a web prior-art check is required later).

Usage (repository root):
    python3 -m src.p02.order4 curve 3                      # one m: curve, ranks, triples
    python3 -m src.p02.order4 triple -64/255 119/120 225/136 --height 3000 --no-corpus
    nice -n 5 python3 -m src.p02.order4 curves --hmax 40 --budget-seconds 2400
    nice -n 5 python3 -m src.p02.order4 mubox --pmax 200 --hbound 200000 --budget-seconds 1800
    python3 -m src.p02.order4 import results/P02/order4_theory/triples_certs.jsonl --kind theory
    nice -n 5 python3 -m src.p02.order4 search --follow --budget-seconds 2400
    python3 -m src.p02.order4 hubs          # results/P02/order4/hubs_order4k.jsonl (rank >= 2)
    python3 -m src.p02.order4 summary       # results/P02/order4/summary.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from fractions import Fraction
from itertools import combinations
from math import gcd, lcm
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple

import gmpy2

from . import corpus as C
from .mw import HEIGHT_BITS, TripleMW, default_pari, fraction_to_gen, gen_to_fraction, json_float
from .regular import InducedCurve, rational_sqrt

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

REPO = Path(__file__).resolve().parents[2]
DEFAULT_ROOT = REPO / "results" / "P02" / "order4"
CORPUS_ROOT = REPO / "results" / "P02"
CODE_FILES = ("src/p02/order4.py", "src/p02/mw.py", "src/p02/corpus.py", "src/p02/hub.py",
              "src/p02/regular.py", "verifiers/p02_verify.py", "verifiers/p02_verify.c")

NEAR_MISS_DEPTH = 30      # a non-square diagonal that is a square mod the first 30 test primes is recorded
# the first 40 odd primes (local-square statistics of the diagonal values)
SMALL_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83,
                89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179)

DEFAULT_CURVE_PARAMS = {
    "d_height": 20000,        # hyperellratpoints bound on the reduced model of D_n (minimum) ...
    "d_factor": 30,           # ... raised to d_factor x the largest reduced height of the trivial points
    "d_cap": 3000000,         # ... and capped here
    "s_height": 60.0,         # canonical-height bound for S = sum c_i G_i + t on E_n
    "s_max_vectors": 4000,    # cap on the lattice vectors c for that search (bound lowered if needed)
    "effort": 1, "max_effort": 2,   # ellrank on E_n and E''_n
    "curve_timeout": 60.0,    # seconds per PARI stage (ellrank, reduction, point search)
}
DEFAULT_SEARCH_PARAMS = {
    "height1": 5000.0,        # rank 1: every coset point with hhat <= height1
    "points": 20000,          # rank >= 2: point budget (4 points per cycle)
    "height_cap": 20000.0,    # cap on the radius for rank >= 2
    "saturation_bound": 1000, "max_effort": 3,
    "mw_timeout": 300.0, "quotient_timeout": 60.0,
    "sample_full": 64,        # cycles checked pair by pair (19/21) and against (L3)
}


# ============================================================================ small exact helpers
def fq(x) -> Fraction:
    return x if isinstance(x, Fraction) else C.to_fraction(x) if isinstance(x, str) else Fraction(x)


def fmt(x) -> str:
    return C.fmt(x)


def is_sq(q) -> bool:
    return C.is_square_q(q)


def mpq_of(x) -> "gmpy2.mpq":
    """gmpy2.mpq of a PARI t_INT/t_FRAC or a Fraction (exact)."""
    if isinstance(x, Fraction):
        return gmpy2.mpq(x.numerator, x.denominator)
    return gmpy2.mpq(int(x.numerator()), int(x.denominator()))


def mpq_is_square(q) -> bool:
    """q a rational square (0 = 0^2 included); mpq is kept reduced with a positive denominator."""
    n, d = gmpy2.numer(q), gmpy2.denom(q)
    return n >= 0 and gmpy2.is_square(n) and gmpy2.is_square(d)


def mpq_to_fraction(q) -> Fraction:
    return Fraction(int(gmpy2.numer(q)), int(gmpy2.denom(q)))


def local_square_depth(q, primes: Sequence[int] = SMALL_PRIMES) -> int:
    """Number of leading primes l of ``primes`` (odd) at which q is a square in Q_l: the l-adic valuation
    is even and the unit part is a quadratic residue mod l.  Stops at the first l where it is not.
    q <= 0 gives 0.  A nonzero rational square passes all of them."""
    n, d = gmpy2.numer(q), gmpy2.denom(q)
    if n <= 0:
        return 0
    k = 0
    for l in primes:
        n1, e1 = gmpy2.remove(n, l)
        d1, e2 = gmpy2.remove(d, l)
        if (e1 - e2) % 2 or gmpy2.legendre((n1 % l) * (d1 % l) % l, l) != 1:
            break
        k += 1
    return k


def utc_now() -> str:
    return C.utc_now()


def timed(seconds: Optional[float], fn, *args, **kw):
    """fn(*args, **kw) under a cysignals alarm (interrupts PARI too); raises TimeoutError."""
    if not seconds:
        return fn(*args, **kw)
    from cysignals.alarm import AlarmInterrupt, alarm, cancel_alarm
    try:
        alarm(float(seconds))
        return fn(*args, **kw)
    except AlarmInterrupt:
        raise TimeoutError("no result within %s s" % seconds) from None
    finally:
        cancel_alarm()


def _poly_mul(p: Sequence[Fraction], q: Sequence[Fraction]) -> List[Fraction]:
    """Product of coefficient lists (index = degree)."""
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, u in enumerate(p):
        for j, v in enumerate(q):
            out[i + j] += u * v
    return out


def cubic_ainvs(c3, c2, c1, c0) -> List[Fraction]:
    """a-invariants of Y^2 = X^3 + c2 X^2 + c1 c3 X + c0 c3^2, the monic model of z^2 = c3 x^3 + c2 x^2 +
    c1 x + c0 via X = c3 x, Y = c3 z (c3 != 0)."""
    c3, c2, c1, c0 = (Fraction(v) for v in (c3, c2, c1, c0))
    if c3 == 0:
        raise ValueError("not a cubic")
    return [Fraction(0), c2, Fraction(0), c1 * c3, c0 * c3 * c3]


def ellinit_q(pari, ainvs: Sequence[Fraction]):
    return pari.ellinit([fraction_to_gen(pari, Fraction(v)) for v in ainvs])


def point_is_O(P) -> bool:
    return len(P) == 1


def pt_str(P) -> Optional[List[str]]:
    return None if point_is_O(P) else [str(P[0]), str(P[1])]


# ============================================================================ (L1)-(L3) on a triple
def order4_labelling(T: Sequence) -> Optional[Tuple[Fraction, Fraction, Fraction]]:
    """(A, B, C) with (1 + BC)^2 = BC (A-B)(A-C) (2R = (-1/A, 0)), or None."""
    a, b, c = (fq(v) for v in T)
    for A, B, Cc in ((a, b, c), (b, a, c), (c, a, b)):
        if (1 + B * Cc) ** 2 == B * Cc * (A - B) * (A - Cc):
            return A, B, Cc
    return None


def r_point(T: Sequence) -> Tuple[Fraction, Fraction]:
    """R = (1/abc, rst/abc) on y^2 = (ax+1)(bx+1)(cx+1) (exact; r, s, t >= 0)."""
    a, b, c = (fq(v) for v in T)
    r, s, t = (rational_sqrt(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
    if None in (r, s, t):
        raise ValueError("not a Diophantine triple")
    return (1 / (a * b * c), r * s * t / (a * b * c))


def check_order4_triple(T: Sequence) -> dict:
    """Exact checks of a triple with R of order 4, with an independent group law (regular.InducedCurve):
    Diophantine, no zero square, the criterion (L1) for exactly one labelling, 4R = O, 2R = (-1/A, 0)."""
    xs = [fq(v) for v in T]
    out = {"diophantine": C.is_diophantine(xs),
           "zero_square": any(u * v == -1 for u, v in combinations(xs, 2)),
           "labellings": 0, "A": None, "order_R": None, "twoR_is_minus_inv_A": False}
    if not out["diophantine"]:
        return out
    labs = [lab for lab in ((xs[0], xs[1], xs[2]), (xs[1], xs[0], xs[2]), (xs[2], xs[0], xs[1]))
            if (1 + lab[1] * lab[2]) ** 2 == lab[1] * lab[2] * (lab[0] - lab[1]) * (lab[0] - lab[2])]
    out["labellings"] = len(labs)
    E = InducedCurve(*xs)
    R = r_point(xs)
    Q, n = R, 1
    while Q is not None and n <= 12:
        Q = E.add(Q, R)
        n += 1
    out["order_R"] = n if Q is None else None
    R2 = E.add(R, R)
    if labs:
        A = labs[0][0]
        out["A"] = fmt(A)
        out["twoR_is_minus_inv_A"] = R2 is not None and R2 == (-1 / A, Fraction(0))
    out["ok"] = (out["diophantine"] and not out["zero_square"] and out["labellings"] == 1
                 and out["order_R"] == 4 and out["twoR_is_minus_inv_A"])
    return out


def diagonal_closed_form(A, B, Cc, d0) -> Optional[Fraction]:
    """(L3): d0 d2 + 1 = N(d0) / (BC (A d0 + 1)) (None if A d0 + 1 = 0)."""
    A, B, Cc, d0 = (fq(v) for v in (A, B, Cc, d0))
    den = B * Cc * (A * d0 + 1)
    if den == 0:
        return None
    return (B * Cc + (A * B * Cc + A - B - Cc) * d0 - B * Cc * d0 * d0) / den


def translate_2R(A, B, Cc, x) -> Optional[Fraction]:
    """x(P + 2R) = -1/A + (A-B)(A-C)/(ABC (Ax+1)) (research/P02_STRUCTURE.md 1.2)."""
    A, B, Cc, x = (fq(v) for v in (A, B, Cc, x))
    if A * x + 1 == 0:
        return None
    return -1 / A + (A - B) * (A - Cc) / (A * B * Cc * (A * x + 1))


def diagonal_curve_ainvs(A, B, Cc) -> Dict[str, dict]:
    """Monic models of C_T: z^2 = BC(Ax+1)N(x) and D_T: v^2 = BC(Bx+1)(Cx+1)N(x) (L4).

    C_T: X = c3 x, Y = c3 z.  D_T: x = -1/B + 1/s, w = v s^2 turns it into the cubic w^2 = q(s), then
    X = q3 s, Y = q3 w.  Returns {"C": {...}, "D": {...}} with the a-invariants, the cubic's
    coefficients and the maps back to x.
    """
    A, B, Cc = (fq(v) for v in (A, B, Cc))
    BC = B * Cc
    k = A * BC + A - B - Cc
    # C_T: BC (A x + 1)(-BC x^2 + k x + BC)
    cub = _poly_mul([BC], _poly_mul([Fraction(1), A], [BC, k, -BC]))
    c0, c1, c2, c3 = cub
    outC = {"cubic": [c3, c2, c1, c0], "ainvs": cubic_ainvs(c3, c2, c1, c0)}
    # D_T at x = -1/B + 1/s = (1 - s/B)/s:
    #   Bx + 1 = B/s;  Cx + 1 = ((1 - C/B) s + C)/s;
    #   N(x) s^2 = -BC (1 - s/B)^2 + k s (1 - s/B) + BC s^2
    one_m = [Fraction(1), -1 / B]                        # 1 - s/B
    Ns2 = [Fraction(0)] * 3
    for i, v in enumerate(_poly_mul(one_m, one_m)):
        Ns2[i] += -BC * v
    for i, v in enumerate(_poly_mul([Fraction(0), k], one_m)):
        Ns2[i] += v
    Ns2[2] += BC
    q = _poly_mul([BC * B], _poly_mul([Cc, 1 - Cc / B], Ns2))   # q(s) = v^2 s^4
    q = q + [Fraction(0)] * (4 - len(q))
    d0, d1, d2, d3 = q[:4]
    outD = {"cubic": [d3, d2, d1, d0], "ainvs": cubic_ainvs(d3, d2, d1, d0)}
    return {"C": outC, "D": outD, "k": k}


def _cubic_value(cub: Sequence[Fraction], x: Fraction) -> Fraction:
    c3, c2, c1, c0 = cub
    return ((c3 * x + c2) * x + c1) * x + c0


# ============================================================================ (L5) Kubert family
def t_of_m(m) -> Optional[Fraction]:
    """t = 2(m+4)/(8-m^2): the t with 8t^2 - 8t + 1 = ((m^2+8m+8)/(8-m^2))^2 (None if m^2 = 8)."""
    m = fq(m)
    den = 8 - m * m
    if den == 0:
        return None
    return 2 * (m + 4) / den


def kubert_ainvs(t) -> List[Fraction]:
    """Kubert's Z/8 family: y^2 + (1-c)xy - by = x^3 - bx^2, b = (2t-1)(t-1), c = b/t."""
    t = fq(t)
    b = (2 * t - 1) * (t - 1)
    c = b / t
    return [1 - c, -b, -b, Fraction(0), Fraction(0)]


def m_values(hmax: int) -> List[Fraction]:
    """Every rational m = p/q (lowest terms, q >= 1) with height max(|p|, q) <= hmax, ordered by
    (height, q, p).  The order is stable: the list for hmax is a prefix of the list for hmax + 1."""
    out = []
    for h in range(1, hmax + 1):
        cand = set()
        for q in range(1, h + 1):
            for p in (h, -h) if q < h else range(-h, h + 1):
                if gcd(p, q) == 1 and max(abs(p), q) == h:
                    cand.add((q, p))
        for q, p in sorted(cand):
            out.append(Fraction(p, q))
    return out


def kubert_to_n(m, pari) -> Tuple[Optional[dict], Optional[str]]:
    """From m to the invariant (n1, n2, n3) and the index of A (L5).  Returns (data, None) or
    (None, reason) for degenerate m."""
    t = t_of_m(m)
    if t is None:
        return None, "m^2 = 8"
    if t in (0, 1, Fraction(1, 2)):
        return None, "degenerate t = %s" % fmt(t)
    ai = kubert_ainvs(t)
    E = ellinit_q(pari, ai)
    if E[11] == 0:
        return None, "singular"
    tors = pari.elltors(E)
    struct = [int(v) for v in tors[1]]
    if struct != [8, 2]:
        return None, "torsion %s" % struct
    G8 = pari([0, 0])
    if not pari.ellisoncurve(E, G8) or int(pari.ellorder(E, G8)) != 8:
        raise AssertionError("(0, 0) is not of order 8 on Kubert's curve, t = %s" % t)
    R = pari.ellmul(E, G8, 2)
    XR = gen_to_fraction(R[0])
    g1, g2 = tors[2][0], tors[2][1]
    pts = [pari.elladd(E, pari.ellmul(E, g1, i), pari.ellmul(E, g2, j)) for i in range(8) for j in range(2)]
    two = [P for P in pts if not point_is_O(P) and point_is_O(pari.ellmul(E, P, 2))]
    if len(two) != 3:
        raise AssertionError("expected 3 points of order 2")
    e = [gen_to_fraction(P[0]) for P in two]
    eA = gen_to_fraction(pari.ellmul(E, G8, 4)[0])
    alpha = [rational_sqrt(XR - ei) for ei in e]
    if None in alpha or 0 in alpha:
        raise AssertionError("X(R) - e_i not a nonzero square (R not in 2E?)")
    L = lcm(*[a.denominator for a in alpha])
    N = [int(a * L) for a in alpha]
    g = gcd(*N)
    n = [v // g for v in N]
    return {"m": m, "t": t, "kubert_ainvs": ai, "n": n, "iA": e.index(eA), "kappa": Fraction(g, L)}, None


def curve_key(n: Sequence[int]) -> str:
    return ",".join(str(v) for v in sorted(int(x) for x in n))


# genus-2 reduction helper (PARI closure, created once per PARI instance)
_HYP = {}


def _hyp_reduce(pari):
    f = _HYP.get(id(pari))
    if f is None:
        f = pari("(P)->my(m1,m2,C1=hyperellminimalmodel(P,&m1),C2=hyperellred(C1,&m2));[C1,m1,C2,m2]")
        _HYP[id(pari)] = f
    return f


def _mobius_inverse(M, W: Fraction) -> Optional[Fraction]:
    """X with (aX + b)/(cX + d) = W (None if X is infinity)."""
    a, b = gen_to_fraction(M[0, 0]), gen_to_fraction(M[0, 1])
    c, d = gen_to_fraction(M[1, 0]), gen_to_fraction(M[1, 1])
    den = c * W - a
    return None if den == 0 else (b - d * W) / den


def _naive_height_int(x: Optional[Fraction]) -> int:
    return 0 if x is None else max(abs(x.numerator), x.denominator)


def _mobius(M, X: Optional[Fraction]) -> Optional[Fraction]:
    """(aX + b)/(cX + d) for M = [a, b; c, d] (PARI t_MAT); X = None is infinity; None if the image
    is infinity."""
    a, b = gen_to_fraction(M[0, 0]), gen_to_fraction(M[0, 1])
    c, d = gen_to_fraction(M[1, 0]), gen_to_fraction(M[1, 1])
    if X is None:
        return None if c == 0 else a / c
    den = c * X + d
    return None if den == 0 else (a * X + b) / den


class Order4Curve:
    """E_n: Y^2 = (X + n1^2)(X + n2^2)(X + n3^2) with R = (0, n1 n2 n3) of order 4 and 2R = (-nA^2, 0).

    The triples with E_T = E_n are T(W) = {Y/(W(n_i^2 - W^2))} for the points (W, Y) of D_n (L5).
    """

    def __init__(self, n: Sequence[int], iA: int, pari=None):
        self.pari = pari = pari if pari is not None else default_pari()
        self.n = [int(v) for v in n]
        if len(self.n) != 3 or len(set(self.n)) != 3 or min(self.n) <= 0 or gcd(*self.n) != 1:
            raise ValueError("n must be three distinct coprime positive integers")
        self.iA = int(iA)
        self.key = curve_key(self.n)
        n1, n2, n3 = (v * v for v in self.n)
        self.ainvs = [0, n1 + n2 + n3, 0, n1 * n2 + n1 * n3 + n2 * n3, n1 * n2 * n3]
        self.E = E = pari.ellinit(self.ainvs)
        self.R = pari([0, self.n[0] * self.n[1] * self.n[2]])
        if not pari.ellisoncurve(E, self.R):
            raise AssertionError("R not on E_n")
        R2 = pari.ellmul(E, self.R, 2)
        if int(pari.ellorder(E, self.R)) != 4 or point_is_O(R2) or \
                gen_to_fraction(R2[0]) != -self.n[self.iA] ** 2:
            raise AssertionError("R does not have order 4 with 2R = (-nA^2, 0) on E_n %s" % self.n)
        tors = pari.elltors(E)
        self.torsion_structure = [int(v) for v in tors[1]]
        if self.torsion_structure != [8, 2]:
            raise AssertionError("E_n torsion %s" % self.torsion_structure)
        g1, g2 = tors[2][0], tors[2][1]
        self.torsion = [pari.elladd(E, pari.ellmul(E, g1, i), pari.ellmul(E, g2, j))
                        for i in range(8) for j in range(2)]
        self.rank_info: Optional[dict] = None
        self.gens: list = []
        self.rank2_info: Optional[dict] = None

    # ---------------------------------------------------------------- triples
    def triple_from_W(self, W) -> Optional[dict]:
        """T(W) for a rational W (None unless (W, Y) is a nontrivial point of D_n).  Y > 0, W > 0 is
        used; the triple is returned in the orientation of Y/(W(n_i^2 - W^2)) and canonically."""
        W = abs(fq(W))
        if W == 0 or W in [Fraction(v) for v in self.n]:
            return None
        F = Fraction(1)
        for v in self.n:
            F *= v * v - W * W
        Y = rational_sqrt(F)
        if Y is None or Y == 0:
            return None
        T = [Y / (W * (v * v - W * W)) for v in self.n]
        s = C.canonical_sign(T)
        Tc = sorted(s * z for z in T)
        return {"W": W, "Y": Y, "T_raw": T, "sign": s, "triple": Tc, "A": s * T[self.iA],
                "key": C.key_of(T)}

    def x_on_triple(self, W: Fraction, Y: Fraction, sign: int, P) -> Optional[Fraction]:
        """x-coordinate on E_{sign*T(W)} of a point P of E_n: x = sign * W (X + W^2)/Y (the
        isomorphism E_n -> E_T sending S = (-W^2, Y) to (0, 1))."""
        if point_is_O(P):
            return None
        X = gen_to_fraction(P[0])
        return sign * W * (X + W * W) / Y

    # ---------------------------------------------------------------- ranks
    def compute_rank(self, effort: int = 1, max_effort: int = 2, timeout: Optional[float] = 60.0,
                     rand_seed: int = 1) -> dict:
        """ellrank on E_n (effort raised until #points = upper bound or max_effort), saturation
        at primes < 100 and LLL; fills self.gens and self.rank_info."""
        pari, E = self.pari, self.E
        t0 = time.time()
        info = {"status": "ok"}
        try:
            pari.setrand(rand_seed)
            rk = timed(timeout, pari.ellrank, E, effort)
            eff = effort
            while len(rk[3]) < int(rk[1]) and eff < max_effort:
                eff += 1
                pari.setrand(rand_seed)
                rk = timed(timeout, pari.ellrank, E, eff, rk[3])
            gens = list(rk[3])
            if gens:
                gens = list(pari.ellsaturation(E, gens, 100))
                H0 = pari.ellheightmatrix(E, gens, precision=HEIGHT_BITS)
                U = pari.qflllgram(H0)
                r = len(gens)
                red = []
                for j in range(r):
                    P = pari([0])
                    for i in range(r):
                        cij = int(U[i, j])
                        if cij:
                            P = pari.elladd(E, P, pari.ellmul(E, gens[i], cij))
                    red.append(P)
                gens = red
            self.gens = gens
            info.update({"lower": int(rk[0]), "upper": int(rk[1]), "found": len(gens), "effort": eff,
                         "certified": len(gens) == int(rk[1]),
                         "gens": [pt_str(P) for P in gens],
                         "gen_heights": [float(pari.ellheight(E, P, precision=HEIGHT_BITS)) for P in gens]})
        except TimeoutError as ex:
            info = {"status": "timeout", "error": str(ex)}
        except Exception as ex:  # PARI errors
            info = {"status": "error", "error": str(ex)[:300]}
        info["seconds"] = round(time.time() - t0, 3)
        self.rank_info = info
        return info

    def e2_ainvs(self) -> List[Fraction]:
        """E''_n: Z^2 = prod(n_i^2 s - 1), monic via X = c3 s, Y = c3 Z (c3 = n1^2 n2^2 n3^2)."""
        a1, a2, a3 = (v * v for v in self.n)
        c3 = Fraction(a1 * a2 * a3)
        c2 = Fraction(-(a1 * a2 + a1 * a3 + a2 * a3))
        c1 = Fraction(a1 + a2 + a3)
        return cubic_ainvs(c3, c2, c1, -1)

    def compute_rank2(self, effort: int = 1, timeout: Optional[float] = 60.0, rand_seed: int = 1) -> dict:
        """Rank bounds and torsion of E''_n; with an upper bound 0, the complete list of W from its
        torsion points (L5)."""
        pari = self.pari
        t0 = time.time()
        info = {"status": "ok"}
        try:
            E2 = ellinit_q(pari, self.e2_ainvs())
            pari.setrand(rand_seed)
            rk = timed(timeout, pari.ellrank, E2, effort)
            info.update({"lower": int(rk[0]), "upper": int(rk[1])})
            tors = pari.elltors(E2)
            info["torsion_structure"] = [int(v) for v in tors[1]]
            if int(rk[1]) == 0:
                c3 = Fraction(1)
                for v in self.n:
                    c3 *= v * v
                pts = _all_torsion_points(pari, E2, tors)
                Ws = []
                for P in pts:
                    if point_is_O(P):
                        continue
                    s = gen_to_fraction(P[0]) / c3
                    if s > 0:
                        w = rational_sqrt(1 / s)
                        if w is not None:
                            Ws.append(w)
                info["torsion_W"] = sorted(set(Ws))
        except TimeoutError as ex:
            info = {"status": "timeout", "error": str(ex)}
        except Exception as ex:
            info = {"status": "error", "error": str(ex)[:300]}
        info["seconds"] = round(time.time() - t0, 3)
        self.rank2_info = info
        return info

    # ---------------------------------------------------------------- point searches on D_n
    def d_curve_poly(self):
        x = self.pari("x")
        pol = self.pari(1)
        for v in self.n:
            pol = pol * (v * v - x ** 2)
        return pol

    def search_d(self, height: int, timeout: Optional[float] = 60.0, factor: float = 0.0,
                 cap: Optional[int] = None) -> dict:
        """hyperellratpoints on PARI's minimal + reduced model of D_n (affine points and the
        points at infinity), mapped back to W by the Mobius maps and checked on D_n exactly.

        The bound is max(height, factor * h_triv), capped at ``cap``, where h_triv is the largest
        naive height on the reduced model of the trivial points W = 0, +-n_i (the reduced model
        does not make every point small on larger curves).  The bound used is recorded."""
        pari = self.pari
        t0 = time.time()
        out = {"height_min": int(height), "status": "ok", "model": "reduced"}
        Ws = set()
        try:
            C1, m1, C2, m2 = timed(timeout, _hyp_reduce(pari), self.d_curve_poly())
            h_triv = 0
            for W0 in [Fraction(0)] + [Fraction(s * v) for v in self.n for s in (1, -1)]:
                X1 = _mobius_inverse(m1[1], W0)
                X2 = None if X1 is None else _mobius_inverse(m2[1], X1)
                h_triv = max(h_triv, _naive_height_int(X2))
            bound = max(int(height), int(factor * h_triv))
            if cap is not None:
                bound = min(bound, int(cap))
            out.update({"h_trivial": h_triv, "height": bound})
            pts = timed(timeout, pari.hyperellratpoints, C2, bound)
            out["points_reduced_model"] = len(pts)
            xs = [gen_to_fraction(P[0]) for P in pts] + [None]      # None: the points at infinity
            for X2 in xs:
                # x_old = (a x_new + b)/(c x_new + d) for each change of variables [e, [a,b;c,d], H]
                W = _mobius(m1[1], _mobius(m2[1], X2))
                F = None
                if W is not None:
                    F = Fraction(1)
                    for v in self.n:
                        F *= v * v - W * W
                if F is not None and F >= 0 and rational_sqrt(F) is not None:
                    Ws.add(abs(W))
                elif X2 is not None:
                    # D_n has no rational point at infinity (leading coefficient -1), so every affine
                    # rational point of the reduced model must map to an affine point of D_n
                    raise AssertionError("reduced-model point does not map to D_n (W = %s)" % W)
        except TimeoutError as ex:
            out.update({"status": "timeout", "error": str(ex)})
        except AssertionError:
            raise
        except Exception as ex:
            out.update({"status": "error", "error": str(ex)[:300]})
        trivial = {Fraction(0)} | {Fraction(v) for v in self.n}
        out["W"] = sorted(Ws - trivial)
        out["seconds"] = round(time.time() - t0, 3)
        return out

    def search_lattice(self, s_height: float, max_vectors: int = 4000) -> dict:
        """Points S = sum c_i G_i + t of E_n (c up to sign, all 16 torsion t) with hhat(S) <= bound;
        every S with -X(S) a nonzero square gives W = sqrt(-X(S)).  The bound is lowered until at most
        ``max_vectors`` vectors c lie in the ellipsoid (recorded)."""
        pari, E = self.pari, self.E
        t0 = time.time()
        r = len(self.gens)
        out = {"rank_used": r, "status": "ok"}
        Ws = set()
        vecs: List[Tuple[int, ...]] = [tuple([0] * r)]
        B = float(s_height)
        if r:
            Hp = pari.ellheightmatrix(E, self.gens, precision=HEIGHT_BITS)
            form = TripleMW._fincke_pohst_form(Hp, r)
            for _ in range(20):
                vecs = list(_ellipsoid_vectors(form, r, B, positive=True))
                if len(vecs) <= max_vectors:
                    break
                B *= 0.7
        out["bound"] = B
        out["vectors"] = len(vecs)
        npts = 0
        for c in vecs:
            base = pari([0])
            for i, ci in enumerate(c):
                if ci:
                    base = pari.elladd(E, base, pari.ellmul(E, self.gens[i], ci))
            for tp in self.torsion:
                S = pari.elladd(E, base, tp)
                npts += 1
                if point_is_O(S):
                    continue
                X = gen_to_fraction(S[0])
                if X < 0:
                    w = rational_sqrt(-X)
                    if w is not None and w != 0 and gen_to_fraction(S[1]) != 0:
                        Ws.add(w)
        out["points"] = npts
        out["W"] = sorted(Ws - {Fraction(v) for v in self.n})
        out["seconds"] = round(time.time() - t0, 3)
        return out


def _all_torsion_points(pari, E, tors) -> list:
    cyc = [int(v) for v in tors[1]]
    gens = list(tors[2])
    if not cyc:
        return [pari([0])]
    if len(cyc) == 1:
        return [pari.ellmul(E, gens[0], i) for i in range(cyc[0])]
    return [pari.elladd(E, pari.ellmul(E, gens[0], i), pari.ellmul(E, gens[1], j))
            for i in range(cyc[0]) for j in range(cyc[1])]


def _ellipsoid_vectors(form: Sequence[Sequence[float]], r: int, B: float, positive: bool = True
                       ) -> Iterator[Tuple[int, ...]]:
    """Integer vectors v with v^T H v <= B (Fincke-Pohst form of H, margins 1e-9), one of each pair
    +-v when ``positive`` (the first nonzero of v_r, ..., v_1 is > 0) plus v = 0."""
    B = B * (1 + 1e-9) + 1e-9
    v = [0] * r

    def rec(j: int, rem: float, sign_free: bool):
        cj = sum(form[j][i] * v[i] for i in range(j + 1, r))
        if rem < 0:
            return
        w = math.sqrt(rem / form[j][j]) * (1 + 1e-9) + 1e-9
        lo, hi = math.ceil(-cj - w), math.floor(-cj + w)
        if positive and sign_free and lo < 0:
            lo = 0
        for val in range(lo, hi + 1):
            v[j] = val
            rem2 = rem - form[j][j] * (val + cj) ** 2
            if j == 0:
                if rem2 >= -1e-9 * (1 + B):
                    yield tuple(v)
            else:
                yield from rec(j - 1, rem2, sign_free and val == 0)
        v[j] = 0

    yield from rec(r - 1, B, positive)


def process_curve(m, params: Optional[dict] = None, pari=None, want_rank: bool = True) -> dict:
    """Stage 1 for one m: the curve, its ranks, and every order-4 triple found on it (L5)."""
    pari = pari if pari is not None else default_pari()
    t0 = time.time()
    data, why = kubert_to_n(m, pari)
    if data is None:
        return {"type": "skip", "m": fmt(fq(m)), "reason": why}
    info = {"m": fmt(data["m"]), "t": fmt(data["t"]), "kappa": fmt(data["kappa"]),
            "kubert_ainvs": [fmt(v) for v in data["kubert_ainvs"]]}
    return process_curve_n(data["n"], data["iA"], params, pari, want_rank, info=info, t0=t0)


def process_curve_n(n: Sequence[int], iA: int, params: Optional[dict] = None, pari=None, want_rank: bool = True,
                    info: Optional[dict] = None, extra_W: Sequence[Tuple[Fraction, str]] = (),
                    t0: Optional[float] = None) -> dict:
    """Stage 1 for the curve E_n (L5): ranks of E_n and E''_n, the searches of D_n, and every order-4 triple
    found.  ``info`` supplies the provenance fields m, t, kappa, kubert_ainvs; ``extra_W`` adds known W values
    (W, source tag), e.g. the W of an imported triple, which are checked like every other W."""
    p = dict(DEFAULT_CURVE_PARAMS)
    if params:
        p.update(params)
    pari = pari if pari is not None else default_pari()
    t0 = time.time() if t0 is None else t0
    info = dict(info or {})
    cv = Order4Curve(n, iA, pari)
    rec = {"type": "curve", "m": info.get("m"), "t": info.get("t"), "key": cv.key, "n": cv.n,
           "iA": cv.iA, "nA": cv.n[cv.iA], "kappa": info.get("kappa"),
           "kubert_ainvs": info.get("kubert_ainvs"), "ainvs_n": [str(v) for v in cv.ainvs]}
    try:
        mm = pari.ellminimalmodel(cv.E)
        rec["minimal_ainvs"] = [str(mm[i]) for i in range(5)]
    except Exception:  # pragma: no cover
        rec["minimal_ainvs"] = None
    W_sources: Dict[Fraction, List[str]] = {}
    trivial = {Fraction(0)} | {Fraction(v) for v in cv.n}      # W = 0 and W = +-n_i: no triple

    def add_W(ws, tag):
        for w in ws:
            w = abs(fq(w))
            if w not in trivial:
                W_sources.setdefault(w, []).append(tag)

    # torsion S (16 points)
    tw = []
    for P in cv.torsion:
        if point_is_O(P) or gen_to_fraction(P[1]) == 0:
            continue
        X = gen_to_fraction(P[0])
        if X < 0:
            w = rational_sqrt(-X)
            if w is not None:
                tw.append(w)
    add_W(tw, "torsion_S")
    for w, tag in extra_W:
        add_W([w], tag)
    rk = cv.compute_rank(p["effort"], p["max_effort"], p["curve_timeout"]) if want_rank else None
    rec["rank"] = rk
    rk2 = cv.compute_rank2(p["effort"], p["curve_timeout"]) if want_rank else None
    rec["rank_E2"] = None if rk2 is None else {k: (v if k != "torsion_W" else [fmt(w) for w in v])
                                               for k, v in rk2.items()}
    if rk2 and rk2.get("status") == "ok" and rk2.get("upper") == 0:
        add_W(rk2.get("torsion_W", []), "E2_torsion")
    ds = cv.search_d(p["d_height"], p["curve_timeout"], p.get("d_factor", 0.0), p.get("d_cap"))
    add_W(ds["W"], "D_reduced_height")
    rec["d_search"] = {k: (v if k != "W" else [fmt(w) for w in v]) for k, v in ds.items()}
    if cv.gens:
        ls = cv.search_lattice(p["s_height"], p["s_max_vectors"])
        add_W(ls["W"], "lattice_S")
        rec["lattice_search"] = {k: (v if k != "W" else [fmt(w) for w in v]) for k, v in ls.items()}
    else:
        rec["lattice_search"] = None
    complete = []
    if rk and rk.get("status") == "ok" and rk.get("upper") == 0:
        complete.append("rank E_n = 0 (torsion S only)")
    if rk2 and rk2.get("status") == "ok" and rk2.get("upper") == 0:
        complete.append("rank E''_n = 0 (torsion of E''_n)")
    rec["triples_complete"] = bool(complete)
    rec["complete_reason"] = complete
    triples = []
    seen = set()
    for W in sorted(W_sources):
        tr = cv.triple_from_W(W)
        if tr is None or tr["key"] in seen:
            continue
        seen.add(tr["key"])
        chk = check_order4_triple(tr["triple"])
        if not chk.get("ok"):
            raise AssertionError("triple from W = %s fails the order-4 checks: %s" % (W, chk))
        S = pari([fraction_to_gen(pari, -W * W), fraction_to_gen(pari, tr["Y"])])
        if not pari.ellisoncurve(cv.E, S):
            raise AssertionError("S not on E_n")
        hS = float(pari.ellheight(cv.E, S, precision=HEIGHT_BITS))
        ords = int(pari.ellorder(cv.E, S))
        extra = []
        for G in cv.gens:
            xg = cv.x_on_triple(W, tr["Y"], tr["sign"], G)
            if xg is not None:
                extra.append(fmt(xg))
        triples.append({"type": "triple", "key": tr["key"], "id": C.short_id(tr["key"]),
                        "triple": [fmt(z) for z in tr["triple"]], "A": fmt(tr["A"]),
                        "curve_key": cv.key, "n": cv.n, "m": rec["m"], "t": rec["t"],
                        "W": fmt(W), "sources": sorted(set(W_sources[W])),
                        "S_height": hS, "S_order": ords, "S_torsion": ords != 0,
                        "rank_bounds": None if not rk or rk.get("status") != "ok" else [rk["lower"], rk["upper"]],
                        "rank_certified": bool(rk and rk.get("certified")),
                        "max_naive_height": round(C.max_naive_height(tr["triple"]), 4),
                        "regular": _is_regular_triple(tr["triple"]),
                        "extra_x": extra, "checks": chk})
    rec["triples"] = [t["key"] for t in triples]
    rec["n_triples"] = len(triples)
    rec["seconds"] = round(time.time() - t0, 3)
    return {"curve": rec, "triples": triples}


def _is_regular_triple(T: Sequence) -> bool:
    a, b, c = (fq(v) for v in T)
    return any((z - x - y) ** 2 == 4 * (x * y + 1) for x, y, z in ((a, b, c), (a, c, b), (b, c, a)))


# ============================================================================ stage 1b: triples found elsewhere
def _height(x: Fraction) -> int:
    return max(abs(x.numerator), x.denominator)


def m_orbit_of_triple(T: Sequence) -> List[Fraction]:
    """The Kubert parameters m of the curve of an order-4 triple, over the 8 symmetric choices (L6): with
    (A, B, C) the labelling of (L1), beta = +-sqrt(1+AC)/sqrt(1+BC), gamma = +-sqrt(1+AB)/sqrt(1+BC) (and
    beta <-> gamma), mu = (1/gamma)/(1 + 1/beta) and m = 4 mu/(1 - mu).  Ordered like m_values (height,
    denominator, numerator), so the first entry is the one the m-box enumeration reaches first."""
    lab = order4_labelling(T)
    if lab is None:
        raise ValueError("R does not have order 4 on %s" % ([fmt(fq(v)) for v in T],))
    A, B, Cc = lab
    t, s, r = (rational_sqrt(1 + u * v) for u, v in ((B, Cc), (A, Cc), (A, B)))
    if None in (t, s, r) or 0 in (t, s, r):
        raise ValueError("not a Diophantine triple without zero squares")
    ms = set()
    for be, ga in ((s / t, r / t), (r / t, s / t)):
        for sb in (1, -1):
            for sg in (1, -1):
                bb, gg = sb * be, sg * ga
                if bb == -1:
                    continue
                mu = (1 / gg) / (1 + 1 / bb)
                if mu != 1:
                    ms.add(4 * mu / (1 - mu))
    return sorted(ms, key=lambda m: (_height(m), m.denominator, m.numerator))


def curve_data_of_triple(T: Sequence, pari=None) -> dict:
    """The curve E_n of an order-4 triple T (L5), without any search.  The invariant n is the vector of
    coprime positive integers proportional to (sqrt(1+BC), sqrt(1+AC), sqrt(1+AB)) for the labelling (A, B, C)
    of (L1), and W = n_A / sqrt(1+BC) (S = (-W^2, Y) is the image of (0, 1), so T(W) = T up to sign).  The
    curve record uses the first m of m_orbit_of_triple whose Kubert curve has the same key (kubert_to_n, so
    the record is the one the m-box would write for that m)."""
    pari = pari if pari is not None else default_pari()
    Tq = [fq(v) for v in T]
    lab = order4_labelling(Tq)
    if lab is None:
        raise ValueError("R does not have order 4 on %s" % ([fmt(z) for z in Tq],))
    A, B, Cc = lab
    rt = [rational_sqrt(1 + B * Cc), rational_sqrt(1 + A * Cc), rational_sqrt(1 + A * B)]
    L = lcm(*[v.denominator for v in rt])
    N = [int(v * L) for v in rt]
    g = gcd(*N)
    n = [v // g for v in N]
    key = curve_key(n)
    W = Fraction(n[0]) / rt[0]
    for m in m_orbit_of_triple(Tq):
        data, _ = kubert_to_n(m, pari)
        if data is not None and curve_key(data["n"]) == key:
            if data["n"][data["iA"]] != n[0]:
                raise AssertionError("n_A differs between the triple and Kubert's curve at m = %s" % fmt(m))
            info = {"m": fmt(data["m"]), "t": fmt(data["t"]), "kappa": fmt(data["kappa"]),
                    "kubert_ainvs": [fmt(v) for v in data["kubert_ainvs"]]}
            return {"key": key, "n": data["n"], "iA": data["iA"], "W": W, "labelling": lab, "info": info,
                    "m_orbit": [fmt(v) for v in m_orbit_of_triple(Tq)]}
    raise AssertionError("no m of the orbit of %s gives the curve %s" % ([fmt(z) for z in Tq], key))


def import_triples(items: Sequence[Tuple[Sequence, dict]], root: Path = DEFAULT_ROOT,
                   params: Optional[dict] = None, pari=None, log_name: str = "import") -> dict:
    """Add order-4 triples found outside the m-box (``items`` = (triple, provenance)) to the store; idempotent.

    For each triple whose canonical key is not in triples.jsonl: exact order-4 checks; its curve E_n
    (curve_data_of_triple); stage 1 on that curve (process_curve_n, with the triple's W added as the source
    "import:<kind>", so every other triple on the curve is found as in the m-box).  A new curve gets a curve
    record with an ``origin`` and no ``index`` (it is outside the m-box; run_curves then treats its key as
    done).  If the curve is already recorded, only the missing triples are appended (the curve record is
    kept).  The new triples are searched by stage 2 like any other."""
    st = Store(root)
    p = dict(DEFAULT_CURVE_PARAMS)
    if params:
        p.update(params)
    pari = pari if pari is not None else default_pari()
    have = {rec["key"] for rec in st.triple_records()}
    curves = {}
    for rec in read_jsonl(st.curves):
        if rec.get("type") == "curve":
            curves.setdefault(rec["key"], rec)
    out = {"new_triples": [], "new_curves": [], "already_present": 0, "rejected": []}
    for T, prov in items:
        Tq = [fq(v) for v in T]
        key = C.key_of(Tq)
        if key in have:
            out["already_present"] += 1
            continue
        chk = check_order4_triple(Tq)
        if not chk.get("ok"):
            out["rejected"].append({"triple": [fmt(z) for z in Tq], "checks": chk})
            st.log(log_name, "not an order-4 triple, skipped: %s" % ([fmt(z) for z in Tq],))
            continue
        cd = curve_data_of_triple(Tq, pari)
        tag = "import:%s" % (prov.get("kind") or "file")
        res = process_curve_n(cd["n"], cd["iA"], p, pari, info=cd["info"], extra_W=[(cd["W"], tag)])
        crec = res["curve"]
        if key not in crec["triples"]:
            raise AssertionError("the imported triple is not T(W) on its curve %s" % crec["key"])
        existing = curves.get(crec["key"])
        if existing is None:
            crec.update({"origin": dict(prov), "m_orbit": cd["m_orbit"], "params": p, "utc": utc_now()})
            st.append(st.curves, [crec])
            curves[crec["key"]] = crec
            out["new_curves"].append(crec["key"])
            cidx, corig = None, "import"
        else:
            cidx, corig = existing.get("index"), ("m-box" if "index" in existing else "import")
        new = [dict(tr, curve_index=cidx, curve_origin=corig, origin=dict(prov), found_utc=utc_now())
               for tr in res["triples"] if tr["key"] not in have]
        if new:
            st.append(st.triples, new)
        for tr in new:
            have.add(tr["key"])
            out["new_triples"].append(tr["key"])
        st.log(log_name, "import %s %s: curve %s (%s), m=%s, rank %s, E'' %s, new triples %d (%.1fs)" % (
            prov.get("kind"), [fmt(z) for z in Tq], crec["key"], "new" if existing is None else "known",
            crec["m"], [(crec.get("rank") or {}).get(k) for k in ("lower", "upper", "found")],
            [(crec.get("rank_E2") or {}).get(k) for k in ("lower", "upper")], len(new), crec["seconds"]))
    return out


def mubox_points(p: int, q: int, hbound: int, pari, timeout: Optional[float] = None
                 ) -> List[Tuple[Fraction, Fraction]]:
    """The affine rational points (n, Y), n > 0, Y != 0, with n of height <= hbound, of
    Y^2 = (n^2 - X1^2)(n^2 - X2^2)(n^2 - H^2), (X1, X2, H) = (p^2 - q^2, 2pq, p^2 + q^2) (hyperellratpoints)."""
    X1, X2, H = p * p - q * q, 2 * p * q, p * p + q * q
    pol = pari("(x^2-%d^2)*(x^2-%d^2)*(x^2-%d^2)" % (X1, X2, H))
    pts = timed(timeout, pari.hyperellratpoints, pol, int(hbound))
    out = []
    for P in pts:
        if len(P) != 2:
            continue
        n, Y = gen_to_fraction(P[0]), gen_to_fraction(P[1])
        if n > 0 and Y != 0:
            out.append((n, Y))
    return out


def mubox_triple(p: int, q: int, n, Y) -> Optional[List[Fraction]]:
    """The triple of a point (n, Y) of the curve of mubox_points (L6): A = H Y/(X1 X2 (n^2 - H^2)),
    B = (n^2/X2^2 - 1)/A, C = (n^2/X1^2 - 1)/A, so 1 + BC = (n/H)^2, 1 + AC = (n/X1)^2, 1 + AB = (n/X2)^2.
    (n, -Y) gives -T and -n gives T.  None if degenerate."""
    X1, X2, H = p * p - q * q, 2 * p * q, p * p + q * q
    n, Y = fq(n), fq(Y)
    den = X1 * X2 * (n * n - H * H)
    if den == 0 or Y == 0:
        return None
    A = H * Y / den
    return [A, (n * n / (X2 * X2) - 1) / A, (n * n / (X1 * X1) - 1) / A]


def run_mubox(pmin: int, pmax: int, hbound: int, root: Path = DEFAULT_ROOT, params: Optional[dict] = None,
              budget_seconds: Optional[float] = None, timeout: Optional[float] = 120.0,
              log_name: str = "mubox") -> dict:
    """Stage 1b (L6): for every coprime 1 <= q < p, pmin <= p <= pmax, the points of the n-sextic of (p, q) with
    n of height <= hbound; every order-4 triple not yet in triples.jsonl is imported (import_triples, which runs
    stage 1 on its curve).  Resumable: <root>/mubox_state.json records, per box (hbound, pmin), the last p done
    (a restart repeats at most one p; imports are idempotent)."""
    st = Store(root)
    spath = st.root / "mubox_state.json"
    try:
        with open(spath) as fh:
            state = json.load(fh)
    except (OSError, ValueError):
        state = {}
    boxes = state.setdefault("boxes", {})
    bkey = "%d:%d" % (int(hbound), int(pmin))
    box = boxes.setdefault(bkey, {"hbound": int(hbound), "pmin": int(pmin), "p_done": int(pmin) - 1, "curves": 0,
                                  "points": 0, "triples_new": 0, "seconds": 0.0, "timeouts": [], "errors": [],
                                  "created_utc": utc_now()})
    pari = default_pari()
    have = {rec["key"] for rec in st.triple_records()}
    t_start = time.time()
    st.log(log_name, "stage 1b (mu-box): p in [%d, %d], n-height <= %d, resuming after p = %d, params %s, code %s, "
           "archive %s" % (pmin, pmax, hbound, box["p_done"], params, CODE_SHA256_AT_IMPORT["src/p02/order4.py"],
                           archive_code(st.root)))
    stopped = False
    for p_ in range(max(int(pmin), box["p_done"] + 1), int(pmax) + 1):
        if budget_seconds is not None and time.time() - t_start > budget_seconds:
            st.log(log_name, "budget reached before p = %d" % p_)
            stopped = True
            break
        tp = time.time()
        ncur = npts = 0
        found = []
        for q in range(1, p_):
            if gcd(p_, q) != 1:
                continue
            ncur += 1
            try:
                pts = mubox_points(p_, q, hbound, pari, timeout)
            except TimeoutError:
                box["timeouts"].append([p_, q])
                st.log(log_name, "timeout at p = %d, q = %d" % (p_, q))
                continue
            npts += len(pts)
            for n, Y in pts:
                T = mubox_triple(p_, q, n, Y)
                if T is None or 0 in T or len(set(T)) < 3 or not C.is_diophantine(T):
                    continue
                k = C.key_of(T)
                if k in have or order4_labelling(T) is None:
                    continue
                have.add(k)
                found.append((T, {"kind": "mubox", "p": p_, "q": q, "n": fmt(n), "hbound": int(hbound)}))
        n_new = 0
        if found:
            try:
                res = import_triples(found, st.root, params, pari, log_name)
                have |= set(res["new_triples"])
                n_new = len(res["new_triples"])
            except Exception as ex:
                box["errors"].append({"p": p_, "error": repr(ex)[:300],
                                      "triples": [[fmt(z) for z in T] for T, _ in found]})
                st.log(log_name, "ERROR importing at p = %d: %r" % (p_, ex))
        box.update({"p_done": p_, "pmax_requested": int(pmax), "curves": box["curves"] + ncur,
                    "points": box["points"] + npts, "triples_new": box["triples_new"] + n_new,
                    "seconds": round(box["seconds"] + time.time() - tp, 3), "updated_utc": utc_now()})
        state["code_sha256"] = CODE_SHA256_AT_IMPORT
        _atomic_json(spath, state)
        if found or p_ % 10 == 0:
            st.log(log_name, "p = %d: %d curves, %d points, %d new triples (%.1fs); box total %d curves, %d new "
                   "triples" % (p_, ncur, npts, n_new, time.time() - tp, box["curves"], box["triples_new"]))
    return {"box": bkey, "p_done": box["p_done"], "finished": (not stopped) and box["p_done"] >= int(pmax),
            "triples_new": box["triples_new"]}


# ============================================================================ stage 2: cycles
class HitSink:
    """Verification and storage of diagonal hits: both verifiers on the exact certificate, then the
    corpus (almost-septuples) or corpus.save_septuple_candidate (septuples), and <root>/hits.jsonl."""

    def __init__(self, root: Path = DEFAULT_ROOT, corpus_root: Optional[Path] = CORPUS_ROOT,
                 run_id: Optional[str] = None, run_info: Optional[dict] = None):
        self.root = Path(root)
        self.corpus_root = None if corpus_root is None else Path(corpus_root)
        self.run_id = run_id or C.new_run_id("order4")
        self.run_info = run_info or {}
        self._corpus = None

    def corpus(self):
        if self._corpus is None and self.corpus_root is not None:
            info = {"source": "order4"}
            info.update(self.run_info)
            self._corpus = C.Corpus(self.corpus_root, run_id=self.run_id, run_info=info)
        return self._corpus

    @staticmethod
    def verify(elements: Sequence[Fraction], expect: dict) -> dict:
        sa = C.verify_py(elements)
        sb = C.verify_c_batch([elements])[0]
        return {"A": sa, "B": sb, "A_ok": C.meets(sa, expect), "B_ok": C.meets(sb, expect),
                "ok": C.meets(sa, expect) and C.meets(sb, expect), "expect": expect}

    def handle(self, kind: str, T: Sequence[Fraction], cycle: Sequence[Fraction], provenance: dict) -> dict:
        """kind "almost13" (d1 d3 + 1 square: Q = T u {d1, d3}; x, y = d0, d2), "almost02"
        (Q = T u {d0, d2}; x, y = d1, d3) or "septuple" (both)."""
        T = [fq(v) for v in T]
        d = [fq(v) for v in cycle]
        rec = {"type": "order4_hit", "kind": kind, "triple": [fmt(z) for z in T],
               "cycle": [fmt(z) for z in d], "found_utc": utc_now(), "provenance": provenance}
        if kind == "septuple":
            seven = T + d
            if self.corpus() is not None:
                cand = self.corpus().save_septuple_candidate(seven, provenance=provenance,
                                                             how="order-4 cycle with both diagonals square")
                rec["candidate"] = cand
                rec["status"] = "SEPTUPLE_CANDIDATE" if cand.get("accepted_by_both") else "rejected_by_verifiers"
            else:
                v = self.verify(seven, {"kind": "accept", "m": 7})
                rec["verification"] = v
                rec["status"] = "SEPTUPLE_CANDIDATE" if v["ok"] else "rejected_by_verifiers"
        else:
            if kind == "almost13":
                Q, x, y = T + [d[1], d[3]], d[0], d[2]
            elif kind == "almost02":
                Q, x, y = T + [d[0], d[2]], d[1], d[3]
            else:
                raise ValueError(kind)
            seven = Q + [x, y]
            v = self.verify(seven, {"kind": "reject_only", "m": 7, "pairs": [[6, 7]]})
            rec.update({"quintuple": [fmt(z) for z in Q], "x": fmt(x), "y": fmt(y), "verification": v,
                        "key": C.key_of(seven)})
            known = C.known_index()
            rec["known_as"] = known.almost.get(rec["key"])
            if not v["ok"]:
                rec["status"] = "rejected_by_verifiers"
            else:
                rec["status"] = "almost_septuple"
                corp = self.corpus()
                if corp is not None:
                    res = corp.add_almost_septuple(Q, x, y, provenance=provenance)
                    fl = corp.flush()
                    rec["corpus"] = {"new": res.new, "key": res.key, "flush": fl}
                    rec["in_corpus_before"] = not res.new
        C.append_lines_locked(self.root / "hits.jsonl", [json.dumps(rec, separators=(",", ":")).encode()])
        return rec


def _group_cycles(mw: TripleMW, B: float, counter: dict) -> Iterator[Tuple[Tuple[int, ...], list, List[int]]]:
    """The coset points of mw.enumerate_coset("ellipsoid", B), grouped by lattice vector v: each group
    is the set of torsion translates t_P + 2E_tors of one point (4 points for Z/2 x Z/8)."""
    cur_v, pts, tis = None, [], []
    for T, v, ti in mw.enumerate_coset("ellipsoid", B, counter):
        if cur_v is not None and v != cur_v:
            yield cur_v, pts, tis
            pts, tis = [], []
        cur_v = v
        pts.append(T)
        tis.append(ti)
    if cur_v is not None:
        yield cur_v, pts, tis


def diagonal_quotients(A, B, Cc, pari, timeout: Optional[float] = 60.0) -> dict:
    """Ranks and torsion of C_T and D_T (L4); the order of the image of S (x = 0); and, when a rank
    upper bound is 0, the complete finite list of candidate d0 = x-coordinates of torsion points."""
    A, B, Cc = (fq(v) for v in (A, B, Cc))
    models = diagonal_curve_ainvs(A, B, Cc)
    out = {}
    for name in ("C", "D"):
        mdl = models[name]
        info = {"status": "ok", "cubic": [fmt(v) for v in mdl["cubic"]]}
        t0 = time.time()
        try:
            E = ellinit_q(pari, mdl["ainvs"])
            if E[11] == 0:
                info["status"] = "singular"
                out[name] = info
                continue
            Em = pari.ellminimalmodel(E)
            pari.setrand(1)
            rk = timed(timeout, pari.ellrank, Em, 1)
            info.update({"lower": int(rk[0]), "upper": int(rk[1]), "points_found": len(rk[3])})
            tors = pari.elltors(E)
            info["torsion_structure"] = [int(v) for v in tors[1]]
            c3 = mdl["cubic"][0]
            # the image of P = S (x = 0): C: X = 0, Y = c3 * BC; D: s = B (x = 0), w^2 = q(B)
            if name == "C":
                Pimg = (Fraction(0), c3 * B * Cc)
            else:
                w = rational_sqrt(_cubic_value(mdl["cubic"], B))
                Pimg = None if w is None else (c3 * B, c3 * w)
            if Pimg is not None:
                Pg = pari([fraction_to_gen(pari, Pimg[0]), fraction_to_gen(pari, Pimg[1])])
                if not pari.ellisoncurve(E, Pg):
                    raise AssertionError("image of S not on %s_T" % name)
                info["S_image_order"] = int(pari.ellorder(E, Pg))   # 0 = infinite order
            else:
                info["S_image_order"] = None
            if name == "D":
                # x = A lies on D_T for every order-4 triple: BC (AB+1)(AC+1) N(A) = (AB+1)(AC+1)(1+BC)^2,
                # since N(A) = (A-B)(A-C) and BC (A-B)(A-C) = (1+BC)^2 (L1); s = 1/(A + 1/B)
                sA = 1 / (A + 1 / B)
                wA = rational_sqrt(_cubic_value(mdl["cubic"], sA))
                if wA is None:
                    raise AssertionError("x = A is not on D_T")
                PA = pari([fraction_to_gen(pari, c3 * sA), fraction_to_gen(pari, c3 * wA)])
                if not pari.ellisoncurve(E, PA):
                    raise AssertionError("the point x = A is not on the model of D_T")
                info["A_point_order"] = int(pari.ellorder(E, PA))
            if int(rk[1]) == 0:
                info["torsion_x"] = [fmt(v) for v in quotient_torsion_x(pari, E, tors, name, B, c3)]
        except TimeoutError as ex:
            info.update({"status": "timeout", "error": str(ex)})
        except AssertionError:
            raise
        except Exception as ex:
            info.update({"status": "error", "error": str(ex)[:300]})
        info["seconds"] = round(time.time() - t0, 3)
        out[name] = info
    out["k"] = fmt(models["k"])
    return out


def quotient_torsion_x(pari, E, tors, name: str, B, c3) -> List[Fraction]:
    """The finite x-values (on the x-line of T) of the torsion points of C_T (``name`` "C") or D_T ("D"),
    for the Weierstrass models of ``diagonal_curve_ainvs`` (``E`` = ellinit of those a-invariants, ``tors``
    = its elltors, ``c3`` = the leading coefficient of the model's cubic).
      C: X = c3 x, so O is the point at infinity of the cubic in x (no finite x).
      D: X = c3 s with x = -1/B + 1/s, so O (s = infinity) is x = -1/B (the rational point v = 0 of the
         quartic), and s = 0 (X = 0) is x = infinity (no finite x).
    The point x = -1/B is on D_T whatever the diagonal does (B x + 1 = 0 there), and a 4-cycle through T_B
    is degenerate (d1 = x(T_B + R) = x(T_B - R) = d3); it is listed so that the candidate list is exactly
    the set of finite x of D_T(Q) (review finding F2, 2026-09-25)."""
    B, c3 = fq(B), fq(c3)
    xs = []
    for P in _all_torsion_points(pari, E, tors):
        if point_is_O(P):
            if name == "D":
                xs.append(-1 / B)
            continue
        X = gen_to_fraction(P[0]) / c3                       # x (C) or s (D)
        if name == "C":
            xs.append(X)
        elif X != 0:
            xs.append(-1 / B + 1 / X)
    return sorted(set(xs))


def rigorous_from_quotients(T: Sequence[Fraction], lab: Tuple[Fraction, Fraction, Fraction],
                            quot: dict) -> Optional[dict]:
    """If C_T or D_T has rank upper bound 0: every 4-cycle through T with a square diagonal has d0 in
    the finite list of torsion x-coordinates (L4).  Test each candidate exactly: coset membership
    (ax+1, bx+1, cx+1 squares), the cycle through it (translation by R on the independent group law),
    nondegeneracy and both diagonals.  Returns None if neither rank bound is 0."""
    names = [nm for nm in ("C", "D") if quot.get(nm, {}).get("status") == "ok" and quot[nm].get("upper") == 0]
    if not names:
        return None
    nm = names[0]
    T = [fq(v) for v in T]
    E = InducedCurve(*T)
    R = r_point(T)
    cands = []
    for xs in quot[nm]["torsion_x"]:
        x = fq(xs)
        entry = {"x": fmt(x), "in_coset": E.extends_triple(x) and E.f(x) != 0}
        if entry["in_coset"]:
            P = E.point(x)
            cyc = [P]
            for _ in range(3):
                cyc.append(E.add(cyc[-1], R))
            if any(Q is None for Q in cyc):
                entry["degenerate"] = "O in cycle"
            else:
                d = [Q[0] for Q in cyc]
                entry["cycle"] = [fmt(v) for v in d]
                entry["degenerate"] = (len(set(d)) < 4 or 0 in d or bool(set(d) & set(T)))
                entry["diag02"] = is_sq(d[0] * d[2] + 1)
                entry["diag13"] = is_sq(d[1] * d[3] + 1)
        cands.append(entry)
    return {"curve": nm, "statement": "every 4-cycle of coset points through T (no zero square with T) with a "
            "square diagonal d0*d2+1 has d0 among the %d finite x-values of the torsion points of %s_T (rank "
            "upper bound 0), at every height; a square d1*d3+1 is the same statement for the cycle started "
            "at d1" % (len(cands), nm),
            "candidates": cands,
            "hits": [c for c in cands if c.get("in_coset") and not c.get("degenerate")
                     and (c.get("diag02") or c.get("diag13"))]}


def cycle_search(T: Sequence, params: Optional[dict] = None, pari=None, extra_x: Sequence = (),
                 sink: Optional[HitSink] = None, provenance: Optional[dict] = None,
                 log=None, rng_seed: int = 1) -> dict:
    """Stage 2 for one triple T with R of order 4: every 4-cycle of coset points up to the height
    radius, both diagonals tested exactly (L2), samples checked pair by pair and against (L3), the
    diagonal quotients C_T, D_T (L4), and every hit verified and stored through ``sink``."""
    p = dict(DEFAULT_SEARCH_PARAMS)
    if params:
        p.update(params)
    pari = pari if pari is not None else default_pari()
    t_start = time.time()
    Tq = [fq(v) for v in T]
    a, b, c = Tq
    key = C.key_of(Tq)
    out = {"type": "order4_search", "key": key, "id": C.short_id(key), "triple": [fmt(z) for z in Tq],
           "params": p, "started_utc": utc_now()}
    chk = check_order4_triple(Tq)
    out["checks"] = chk
    if not chk.get("ok"):
        out["status"] = "not an order-4 triple"
        return out
    lab = order4_labelling(Tq)
    LA, LB, LC = lab                      # the labelling of (L1): 2R = (-1/LA, 0)
    out["labelling"] = {"A": fmt(LA), "B": fmt(LB), "C": fmt(LC)}
    # --- MW data (reused) ---------------------------------------------------------------------
    t0 = time.time()
    try:
        mw = timed(p["mw_timeout"], TripleMW, a, b, c, pari=pari, saturation_bound=p["saturation_bound"],
                   max_effort=p["max_effort"], extra_x=[fq(x) for x in extra_x], isogeny_search=True)
    except TimeoutError as ex:
        out.update({"status": "mw_timeout", "error": str(ex), "seconds": round(time.time() - t_start, 3)})
        return out
    except Exception as ex:
        out.update({"status": "mw_error", "error": str(ex)[:300], "seconds": round(time.time() - t_start, 3)})
        return out
    md = mw.metadata()
    out["mw"] = {k: md[k] for k in ("rank_lower", "rank_upper", "rank_certified", "rank_effort",
                                    "points_added_to_ellrank", "generators", "generator_heights",
                                    "regulator", "torsion_structure", "saturation_bound", "phi_rank",
                                    "P_coords", "coset_torsion_indices", "lambda_min")}
    out["mw"]["isogeny_status"] = None if md["isogeny_info"] is None else md["isogeny_info"].get("status")
    out["mw_seconds"] = round(time.time() - t0, 3)
    r = mw.r
    if mw.torsion_structure != [8, 2] or len(mw.coset_torsion) != 4:
        raise AssertionError("E_T torsion %s / coset translates %d for an order-4 triple"
                             % (mw.torsion_structure, len(mw.coset_torsion)))
    # R on mw's model: X = D^2 abc x, Y = D^3 abc y  ->  R = (D^2, D^3 rst)
    rr, ss, tt = (rational_sqrt(u * v + 1) for u, v in ((a, b), (a, c), (b, c)))
    D = mw.D
    Rm = pari([D * D, fraction_to_gen(pari, D ** 3 * rr * ss * tt)])
    if not pari.ellisoncurve(mw.E, Rm) or int(pari.ellorder(mw.E, Rm)) != 4:
        raise AssertionError("R is not a point of order 4 on the TripleMW model")
    R2 = pari.ellmul(mw.E, Rm, 2)
    if gen_to_fraction(R2[0]) != -D * D * LB * LC or gen_to_fraction(R2[1]) != 0:
        raise AssertionError("2R != (-D^2 BC, 0)")
    k = mpq_of(mw.k)
    Tset = set(Tq)
    # --- radius -------------------------------------------------------------------------------
    from .hub import radius_for_count
    if r == 0:
        B_target = 0.0
    elif r == 1:
        B_target = float(p["height1"])
    else:
        B_target = min(radius_for_count(r, mw.regulator, len(mw.coset_torsion), 1.08 * p["points"]),
                       float(p["height_cap"]))
    cap = None if r <= 1 else 4 * int(p["points"]) + 4000
    stats = {"cycles": 0, "tested": 0, "degenerate": {}, "zero_square_cycles": 0, "diagonals_tested": 0,
             "diag_square": {"02": 0, "13": 0}, "sample_full_checked": 0, "sample_closed_form": 0,
             "translate_set_checks": 0, "depth_hist": {}, "max_height": 0.0, "max_digits": 0}
    hits: List[dict] = []
    near: List[dict] = []
    s_cycle: Optional[dict] = None
    rng = random.Random(rng_seed)
    done_v = set()
    attempts = []
    Brad = B_target                       # the canonical-height radius of the enumeration
    enum_seconds = 0.0
    for attempt in range(4):
        counter = {"points": 0}
        te = time.time()
        stopped = False
        for v, pts, tis in _group_cycles(mw, Brad, counter):
            if cap is not None and counter["points"] > cap:
                stopped = True
                break
            if v in done_v:
                continue
            done_v.add(v)
            h = mw.quad(v) if r else 0.0
            res = _one_cycle(mw, pari, Rm, k, pts, Tq, Tset, lab, stats, rng, p["sample_full"])
            stats["max_height"] = max(stats["max_height"], h)
            if res is None:
                continue
            if res.get("s_cycle"):
                s_cycle = dict(res["s_cycle"], v=list(v), height=h)
            for nm_ in res.get("near_misses", []):
                if len(near) < 50:
                    near.append(dict(nm_, v=list(v), height=h))
            for kind in res.get("hits", []):
                prov = {"source": "order4", "hub": [fmt(z) for z in Tq], "v": list(v), "height": h,
                        "rank": r, "certified": mw.rank_certified, "radius": Brad, "kind": kind}
                if provenance:
                    prov.update(provenance)
                hit = {"kind": kind, "v": list(v), "height": h, "cycle": [fmt(z) for z in res["d"]]}
                if sink is not None:
                    hit["record"] = sink.handle(kind, Tq, res["d"], prov)
                    hit["status"] = hit["record"]["status"]
                hits.append(hit)
                if log:
                    log("HIT %s on %s: %s" % (kind, key, hit.get("status")))
        enum_seconds += time.time() - te
        attempts.append({"B": Brad, "visited": counter["points"], "stopped_by_cap": stopped,
                         "seconds": round(time.time() - te, 3)})
        if not stopped:
            break
        # the point count at Brad exceeds the cap: shrink towards the budget and enumerate again
        # (cycles already tested are skipped; every v inside the final ellipsoid is visited)
        Brad *= (1.08 * p["points"] / max(counter["points"], 1)) ** (2.0 / max(r, 1)) * 0.9
    complete = not attempts[-1]["stopped_by_cap"]
    out["enumeration"] = {"B": Brad, "attempts": attempts, "complete": complete,
                          "seconds": round(enum_seconds, 3), "cycles_visited": len(done_v)}
    radius = None
    if complete and mw.rank_certified:
        radius = float("inf") if r == 0 else Brad * (1 - 1e-9)
    out["coverage_radius"] = json_float(radius)
    out["coverage_statement"] = (
        ("every 4-cycle of coset points with canonical height <= %s is tested (both diagonals); "
         "assumptions (A1)-(A3) of mw.py, saturation at primes < %d" % (json_float(radius), mw.saturation_bound))
        if radius is not None else
        "NO COVERAGE CLAIM (%s)" % ("rank not certified" if not mw.rank_certified else "enumeration incomplete"))
    out["stats"] = stats
    out["hits"] = hits
    out["near_misses"] = near
    out["s_cycle"] = s_cycle
    # --- diagonal quotients (L4) --------------------------------------------------------------
    tq = time.time()
    quot = diagonal_quotients(LA, LB, LC, pari, p["quotient_timeout"])
    out["quotients"] = quot
    out["rigorous"] = rigorous_from_quotients(Tq, lab, quot)
    out["quotient_seconds"] = round(time.time() - tq, 3)
    out["status"] = "done"
    out["seconds"] = round(time.time() - t_start, 3)
    out["finished_utc"] = utc_now()
    return out


def _one_cycle(mw, pari, Rm, k, pts, Tq, Tset, lab, stats, rng, sample_full) -> Optional[dict]:
    """One 4-cycle: the group-law cycle P, P+R, P+2R, P+3R from the first translate, the check that
    it equals the set of torsion translates, degeneracy, both diagonals, and (on samples) all 21
    pairs and the closed form (L3)."""
    E = mw.E
    stats["cycles"] += 1
    P0 = pts[0]
    if any(point_is_O(P) for P in pts):
        stats["degenerate"]["O"] = stats["degenerate"].get("O", 0) + 1
        return None
    cyc = [P0]
    for _ in range(3):
        cyc.append(pari.elladd(E, cyc[-1], Rm))
    back = pari.elladd(E, cyc[-1], Rm)
    if back != P0:
        raise AssertionError("P + 4R != P")
    if any(point_is_O(P) for P in cyc):
        stats["degenerate"]["O"] = stats["degenerate"].get("O", 0) + 1
        return None
    X = [mpq_of(P[0]) / k for P in cyc]
    xs_tr = {mpq_of(P[0]) / k for P in pts}
    if set(X) != xs_tr:
        raise AssertionError("the torsion translates of a coset point are not its R-cycle")
    stats["translate_set_checks"] += 1
    Xf = None
    reason = None
    if gmpy2.mpq(0) in X:
        reason = "zero"
    elif len(set(X)) < 4:
        reason = "repeated"
    else:
        Xf = [mpq_to_fraction(x) for x in X]
        if set(Xf) & Tset:
            reason = "in_T"
    out: dict = {}
    if reason is not None:
        stats["degenerate"][reason] = stats["degenerate"].get(reason, 0) + 1
        if reason == "zero" and X.count(gmpy2.mpq(0)) == 1:
            # the cycle of S: the three nonzero values and T form a sextuple iff their diagonal is a square
            j = X.index(gmpy2.mpq(0))
            u, w = X[(j + 1) % 4], X[(j + 3) % 4]
            sq = mpq_is_square(u * w + 1)
            trio = [mpq_to_fraction(X[(j + i) % 4]) for i in (1, 2, 3)]
            ok6 = sq and len(set(trio) | Tset) == 6 and 0 not in trio
            out["s_cycle"] = {"values": [fmt(z) for z in trio], "diagonal_square": bool(sq),
                              "sextuple": bool(ok6 and C.is_diophantine(list(Tq) + trio))}
        return out
    stats["tested"] += 1
    ndig = max(len(str(abs(gmpy2.numer(x)))) + len(str(gmpy2.denom(x))) for x in X)
    stats["max_digits"] = max(stats["max_digits"], ndig)
    f02 = X[0] * X[2] + 1
    f13 = X[1] * X[3] + 1
    stats["diagonals_tested"] += 2
    s02, s13 = mpq_is_square(f02), mpq_is_square(f13)
    for name, f in (("02", f02), ("13", f13)):
        dd = local_square_depth(f)
        stats["depth_hist"][str(dd)] = stats["depth_hist"].get(str(dd), 0) + 1
        if dd >= NEAR_MISS_DEPTH and not mpq_is_square(f):
            out.setdefault("near_misses", []).append({"diagonal": name, "depth": dd})
    zero_sq = f02 == 0 or f13 == 0 or any(t * x == -1 for t in Tq for x in Xf) or \
        any(X[i] * X[(i + 1) % 4] == -1 for i in range(4))
    if zero_sq:
        stats["zero_square_cycles"] += 1
    # samples: every pair (19/21) and the closed form (L3) with the labelling (A, B, C)
    if stats["tested"] <= sample_full or rng.random() < 0.01:
        seven = list(Tq) + Xf
        fails = C.failing_pairs(seven)
        expect = ([] if s02 else [(3, 5)]) + ([] if s13 else [(4, 6)])
        if sorted(fails) != sorted(expect):
            raise AssertionError("4-cycle lemma violated: failing pairs %s, expected %s" % (fails, expect))
        A, B, Cc = lab
        cf = diagonal_closed_form(A, B, Cc, Xf[0])
        if cf is not None and cf != Xf[0] * Xf[2] + 1:
            raise AssertionError("closed form (L3) disagrees with the group law")
        stats["sample_full_checked"] += 1
        stats["sample_closed_form"] += cf is not None
    kinds = []
    if s02:
        stats["diag_square"]["02"] += 1
    if s13:
        stats["diag_square"]["13"] += 1
    if s02 and s13:
        kinds.append("septuple")
    elif s13:
        kinds.append("almost13")
    elif s02:
        kinds.append("almost02")
    out["hits"] = kinds
    out["d"] = Xf
    if out.get("near_misses"):
        stats["near_misses"] = stats.get("near_misses", 0) + len(out["near_misses"])
    return out


# ============================================================================ driver / storage
def _atomic_json(path: Path, obj) -> None:
    C.atomic_write(Path(path), (json.dumps(obj, indent=1, allow_nan=False, default=str) + "\n").encode())


def read_jsonl(path: Path) -> List[dict]:
    return [rec for _, rec in C.read_jsonl(Path(path))]


class Store:
    """results/P02/order4/: curves.jsonl (one line per m: curve / dup / skip), triples.jsonl, search/<id>.json,
    hits.jsonl, logs/, state.json."""

    def __init__(self, root: Path = DEFAULT_ROOT):
        self.root = Path(root)
        self.curves = self.root / "curves.jsonl"
        self.triples = self.root / "triples.jsonl"
        self.search_dir = self.root / "search"
        self.logs = self.root / "logs"

    def log(self, name: str, msg: str) -> None:
        line = "%s %s" % (utc_now(), msg)
        print(line, flush=True)
        self.logs.mkdir(parents=True, exist_ok=True)
        with open(self.logs / ("%s.log" % name), "a") as fh:
            fh.write(line + "\n")

    def append(self, path: Path, recs: Sequence[dict]) -> None:
        C.append_lines_locked(path, [json.dumps(r, separators=(",", ":"), allow_nan=False, default=str).encode()
                                     for r in recs])

    def triple_records(self) -> List[dict]:
        seen, out = set(), []
        for rec in read_jsonl(self.triples):
            if rec.get("type") == "triple" and rec["key"] not in seen:
                seen.add(rec["key"])
                out.append(rec)
        return out

    def search_path(self, tid: str) -> Path:
        return self.search_dir / ("%s.json" % tid)


def code_hashes() -> Dict[str, str]:
    out = {}
    for f in CODE_FILES:
        try:
            out[f] = hashlib.sha256((REPO / f).read_bytes()).hexdigest()[:16]
        except OSError:
            out[f] = None
    return out


# SHA-256 prefixes of the code files when this module was imported (the code a run actually executes;
# a file edited later by someone else does not change the provenance of this process's records)
CODE_SHA256_AT_IMPORT = code_hashes()


def archive_code(root: Path) -> Dict[str, str]:
    """Copy the code files to <root>/code_archive/<sha16>/<path> (once per content hash)."""
    return C.archive_code(Path(root), CODE_FILES)


def run_curves(hmax: int, root: Path = DEFAULT_ROOT, params: Optional[dict] = None,
               budget_seconds: Optional[float] = None, max_m: Optional[int] = None, log_name: str = "curves") -> dict:
    """Stage 1: every m of height <= hmax in the fixed order of m_values; resumable (the m already in
    curves.jsonl are skipped; isomorphic curves are processed once, by the key {n1, n2, n3})."""
    st = Store(root)
    p = dict(DEFAULT_CURVE_PARAMS)
    if params:
        p.update(params)
    pari = default_pari()
    done_idx, keys, ts = set(), {}, {}
    for rec in read_jsonl(st.curves):
        if "index" in rec:
            done_idx.add(rec["index"])
        idx = rec.get("index", "import")         # curves imported by stage 1b have no index
        if rec.get("type") == "curve":
            keys.setdefault(rec["key"], idx)
        if rec.get("t") is not None:
            ts.setdefault(rec["t"], idx)
    ms = m_values(hmax)
    t_start = time.time()
    n_done = 0
    st.log(log_name, "stage 1: hmax %d, %d m values, %d already done, params %s, code %s, archive %s" % (
        hmax, len(ms), len(done_idx), p, CODE_SHA256_AT_IMPORT["src/p02/order4.py"], archive_code(st.root)))
    for i, m in enumerate(ms):
        if i in done_idx:
            continue
        if budget_seconds is not None and time.time() - t_start > budget_seconds:
            st.log(log_name, "budget reached at index %d" % i)
            break
        if max_m is not None and n_done >= max_m:
            break
        n_done += 1
        t = t_of_m(m)
        base = {"index": i, "m": fmt(m), "t": None if t is None else fmt(t), "params": p}
        if t is not None and fmt(t) in ts:
            st.append(st.curves, [dict(base, type="dup_t", first_index=ts[fmt(t)])])
            continue
        data, why = kubert_to_n(m, pari)
        if data is None:
            st.append(st.curves, [dict(base, type="skip", reason=why)])
            if t is not None:
                ts[fmt(t)] = i
            continue
        key = curve_key(data["n"])
        ts[fmt(t)] = i
        if key in keys:
            st.append(st.curves, [dict(base, type="dup", key=key, first_index=keys[key])])
            continue
        try:
            res = process_curve(m, p, pari)
        except Exception as ex:
            st.log(log_name, "ERROR m=%s: %r" % (fmt(m), ex))
            st.append(st.curves, [dict(base, type="error", key=key, error=repr(ex)[:500])])
            keys[key] = i
            continue
        rec = dict(res["curve"])
        rec.update({"index": i, "params": p, "utc": utc_now()})
        keys[key] = i
        if res["triples"]:
            st.append(st.triples, [dict(tr, curve_index=i, found_utc=utc_now()) for tr in res["triples"]])
        st.append(st.curves, [rec])
        rk = rec.get("rank") or {}
        st.log(log_name, "m=%s t=%s n=%s rank=%s E''=%s triples=%d (%.1fs)" % (
            rec["m"], rec["t"], rec["n"], [rk.get("lower"), rk.get("upper"), rk.get("found")],
            [(rec.get("rank_E2") or {}).get("lower"), (rec.get("rank_E2") or {}).get("upper")],
            rec["n_triples"], rec["seconds"]))
    done = len(done_idx) + n_done >= len(ms)
    state = {"stage1": {"hmax": hmax, "m_values": len(ms), "finished": done, "utc": utc_now()}}
    _update_state(st, state)
    return state


def _update_state(st: Store, upd: dict) -> None:
    path = st.root / "state.json"
    try:
        with open(path) as fh:
            state = json.load(fh)
    except (OSError, ValueError):
        state = {}
    state.update(upd)
    state["code_sha256"] = CODE_SHA256_AT_IMPORT
    _atomic_json(path, state)


def run_search(root: Path = DEFAULT_ROOT, params: Optional[dict] = None, budget_seconds: Optional[float] = None,
               follow: bool = False, corpus_root: Optional[Path] = CORPUS_ROOT, max_triples: Optional[int] = None,
               order: str = "rank", log_name: str = "search") -> dict:
    """Stage 2: the cycle search on every triple of triples.jsonl without a search file (resumable).
    With ``follow``, waits for new triples until stage 1 is finished or the budget ends."""
    st = Store(root)
    p = dict(DEFAULT_SEARCH_PARAMS)
    if params:
        p.update(params)
    pari = default_pari()
    sink = HitSink(root=st.root, corpus_root=corpus_root,
                   run_info={"order4_params": p, "order4_root": str(st.root)})
    t_start = time.time()
    n = 0
    st.log(log_name, "stage 2: params %s, code %s, archive %s" % (
        p, CODE_SHA256_AT_IMPORT["src/p02/order4.py"], archive_code(st.root)))
    while True:
        todo = [tr for tr in st.triple_records() if not st.search_path(tr["id"]).exists()]
        if order == "rank":
            todo.sort(key=lambda tr: (-(tr.get("rank_bounds") or [0, 0])[1], tr["max_naive_height"]))
        if not todo:
            if not follow:
                break
            state = {}
            try:
                with open(st.root / "state.json") as fh:
                    state = json.load(fh)
            except (OSError, ValueError):
                pass
            if (state.get("stage1") or {}).get("finished"):
                break
            if budget_seconds is not None and time.time() - t_start > budget_seconds:
                break
            time.sleep(20)
            continue
        tr = todo[0]
        if budget_seconds is not None and time.time() - t_start > budget_seconds:
            st.log(log_name, "budget reached")
            break
        if max_triples is not None and n >= max_triples:
            break
        n += 1
        st.log(log_name, "search %s %s (rank bounds %s)" % (tr["id"], tr["triple"], tr.get("rank_bounds")))
        prov = {"m": tr.get("m"), "t": tr.get("t"), "curve_key": tr.get("curve_key"), "run_id": sink.run_id}
        try:
            res = cycle_search(tr["triple"], p, pari, extra_x=tr.get("extra_x", ()), sink=sink,
                               provenance=prov, log=lambda s: st.log(log_name, s))
        except Exception as ex:
            st.log(log_name, "ERROR %s: %r" % (tr["id"], ex))
            res = {"type": "order4_search", "key": tr["key"], "id": tr["id"], "triple": tr["triple"],
                   "status": "error", "error": repr(ex)[:500]}
        res["triple_record"] = {k: tr.get(k) for k in ("m", "t", "curve_key", "n", "W", "sources", "S_height",
                                                       "rank_bounds", "regular")}
        res["code_sha256"] = CODE_SHA256_AT_IMPORT
        _atomic_json(st.search_path(tr["id"]), res)
        s = res.get("stats") or {}
        q = res.get("quotients") or {}
        st.log(log_name, "done %s status=%s rank=%s cycles=%s tested=%s hits=%d radius=%s C_T=%s D_T=%s (%.1fs)" % (
            tr["id"], res.get("status"), (res.get("mw") or {}).get("rank_upper"), s.get("cycles"), s.get("tested"),
            len(res.get("hits") or []), res.get("coverage_radius"),
            [(q.get("C") or {}).get("lower"), (q.get("C") or {}).get("upper")],
            [(q.get("D") or {}).get("lower"), (q.get("D") or {}).get("upper")], res.get("seconds") or 0))
    return {"searched": n}


# ============================================================================ hub list / summary
def write_hub_list(root: Path = DEFAULT_ROOT, out: Optional[Path] = None, rank_min: int = 2) -> List[dict]:
    """The triples of rank >= rank_min (certified by the stage-2 TripleMW when available, else the stage-1
    ellrank bounds) as a hub list in the format of hub.read_hub_list (meta line first)."""
    from .hub import radius_for_count
    st = Store(root)
    out = Path(out) if out else st.root / "hubs_order4k.jsonl"
    hubs = []
    for tr in st.triple_records():
        sp = st.search_path(tr["id"])
        rank = cert = reg = None
        if sp.exists():
            with open(sp) as fh:
                s = json.load(fh)
            mwd = s.get("mw") or {}
            if mwd:
                rank, cert, reg = mwd.get("rank_upper"), mwd.get("rank_certified"), mwd.get("regulator")
                if not cert:
                    rank = len(mwd.get("generators") or [])
        if rank is None:
            rb = tr.get("rank_bounds") or [0, 0]
            rank, cert = rb[0], tr.get("rank_certified")
        if rank is None or rank < rank_min:
            continue
        rec = {"hub": tr["triple"], "key": tr["key"], "hub_id": tr["id"], "tier": 3,
               "sources": ["order4k: n=%s, m=%s, W=%s" % (tr["n"], tr["m"], tr["W"])],
               "rank": rank, "rank_certified": bool(cert), "regulator": reg, "torsion": [8, 2],
               "torsion_translates": 4,
               "B_ref": None if not reg else radius_for_count(rank, reg, 4, 1e4)}
        hubs.append(rec)
    hubs.sort(key=lambda h: (not h["rank_certified"], -h["rank"], h["B_ref"] or float("inf")))
    meta = {"type": "hub_list_meta", "created_utc": utc_now(), "source": "src/p02/order4.py hubs",
            "description": "order-4 triples (R of order 4, torsion Z/2 x Z/8) with rank >= %d" % rank_min,
            "count": len(hubs)}
    lines = [json.dumps(meta)] + [json.dumps(h, separators=(",", ":"), default=str) for h in hubs]
    C.atomic_write(out, ("\n".join(lines) + "\n").encode())
    return hubs


def verify_triples(root: Path = DEFAULT_ROOT) -> dict:
    """Both repository verifiers on every triple of triples.jsonl as a 3-element certificate: verifier A
    in process with --strict, verifier B in one --stream batch (default convention; a zero square
    would be flagged ACCEPT_ZERO_SQUARE).  Expected: ACCEPT from both.  Written to
    <root>/triples_verification.json."""
    st = Store(root)
    trs = st.triple_records()
    certs = [[fq(z) for z in tr["triple"]] for tr in trs]
    b = C.verify_c_batch(certs) if certs else []
    rows, bad = [], []
    for tr, cert, sb in zip(trs, certs, b):
        sa = C.verify_py(cert, size=3, strict=True)
        ok = sa.get("verdict") == "ACCEPT" and sb.get("verdict") == "ACCEPT"
        rows.append({"id": tr["id"], "triple": tr["triple"], "A_strict": sa.get("verdict"), "B": sb.get("verdict"),
                     "ok": ok})
        if not ok:
            bad.append(rows[-1])
    out = {"utc": utc_now(), "triples": len(trs), "accepted_by_both": sum(r["ok"] for r in rows),
           "failures": bad, "rows": rows,
           "verifier_sha256": {f: CODE_SHA256_AT_IMPORT.get(f) for f in ("verifiers/p02_verify.py",
                                                                          "verifiers/p02_verify.c")}}
    _atomic_json(st.root / "triples_verification.json", out)
    return out


def _read_json(path: Path) -> dict:
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _inc(d: dict, key, by: int = 1) -> None:
    key = str(key)
    d[key] = d.get(key, 0) + by


def summarize(root: Path = DEFAULT_ROOT) -> dict:
    """Aggregate statistics of both stages (written to <root>/summary.json)."""
    st = Store(root)
    curves = read_jsonl(st.curves)
    kinds: Dict[str, int] = {}
    rank_hist: Dict[str, int] = {}
    rank2_hist: Dict[str, int] = {}
    gens_found: Dict[str, int] = {}
    complete = 0
    done_idx = set()
    curve_secs = []
    d_bounds = []
    imported = {"curves": 0, "triples_complete": 0, "with_triples": 0, "by_kind": {}}
    for rec in curves:
        if rec.get("type") == "curve" and "index" not in rec:
            # stage 1b (mu-box or file import): outside the m-box, counted separately
            imported["curves"] += 1
            imported["triples_complete"] += bool(rec.get("triples_complete"))
            imported["with_triples"] += bool(rec.get("n_triples"))
            _inc(imported["by_kind"], (rec.get("origin") or {}).get("kind"))
            continue
        _inc(kinds, rec.get("type"))
        if "index" in rec:
            done_idx.add(rec["index"])
        if rec.get("type") == "curve":
            rk = rec.get("rank") or {}
            _inc(rank_hist, ("%s-%s" % (rk.get("lower"), rk.get("upper"))) if rk.get("status") == "ok"
                 else rk.get("status"))
            if rk.get("status") == "ok" and rk.get("upper", 0) > 0:
                _inc(gens_found, "%s/%s" % (rk.get("found"), rk.get("upper")))
            r2 = rec.get("rank_E2") or {}
            _inc(rank2_hist, ("%s-%s" % (r2.get("lower"), r2.get("upper"))) if r2.get("status") == "ok"
                 else r2.get("status"))
            complete += bool(rec.get("triples_complete"))
            curve_secs.append(rec.get("seconds") or 0.0)
            d_bounds.append((rec.get("d_search") or {}).get("height") or 0)
    # the m values processed form a prefix of m_values(): the largest height with every m done
    h_complete = 0
    if done_idx:
        ms = m_values(200)
        first_missing = next((i for i in range(len(ms)) if i not in done_idx), len(ms))
        if first_missing < len(ms):
            hm = max(abs(ms[first_missing].numerator), ms[first_missing].denominator)
            h_complete = hm - 1
        else:
            h_complete = 200
    triples = st.triple_records()
    by_rank: Dict[str, int] = {}
    by_digits: Dict[str, int] = {}
    by_source: Dict[str, int] = {}
    by_origin: Dict[str, int] = {}
    searched = cycles = tested = diag = near = 0
    hits, near_list, errors = [], [], []
    quot_ranks: Dict[str, int] = {}
    s_img: Dict[str, int] = {}
    a_img: Dict[str, int] = {}
    depth: Dict[str, int] = {}
    rigorous = 0
    s_sext = 0
    secs: Dict[str, List[float]] = {}
    per_rank_cycles: Dict[str, int] = {}
    regular = torsion_S = 0
    no_claim = 0
    for tr in triples:
        sp = st.search_path(tr["id"])
        s = None
        if sp.exists():
            with open(sp) as fh:
                s = json.load(fh)
        if s and s.get("mw"):
            rk = "%s%s" % (s["mw"]["rank_upper"], "" if s["mw"]["rank_certified"] else " (uncertified)")
        else:
            rk = "stage-1 bounds %s" % (tr.get("rank_bounds"),)
        _inc(by_rank, rk)
        _inc(by_digits, max(len(z.split("/")[0].lstrip("-")) for z in tr["triple"]))
        _inc(by_source, "+".join(tr.get("sources") or []))
        _inc(by_origin, (tr.get("origin") or {}).get("kind") or "m-box")
        regular += bool(tr.get("regular"))
        torsion_S += bool(tr.get("S_torsion"))
        if s and s.get("status") == "done":
            searched += 1
            st_ = s["stats"]
            cycles += st_["cycles"]
            tested += st_["tested"]
            diag += st_["diagonals_tested"]
            _inc(per_rank_cycles, rk, st_["tested"])
            near += st_.get("near_misses", 0)
            near_list += [dict(x, triple=tr["triple"]) for x in (s.get("near_misses") or [])][:5]
            for k_, v_ in (st_.get("depth_hist") or {}).items():
                _inc(depth, k_, v_)
            hits += [dict(h, triple=tr["triple"]) for h in s.get("hits") or []]
            q = s.get("quotients") or {}
            _inc(quot_ranks, "C %s D %s" % ((q.get("C") or {}).get("upper"), (q.get("D") or {}).get("upper")))
            _inc(s_img, "C %s D %s" % ((q.get("C") or {}).get("S_image_order"), (q.get("D") or {}).get("S_image_order")))
            _inc(a_img, (q.get("D") or {}).get("A_point_order"))
            rigorous += s.get("rigorous") is not None
            s_sext += bool((s.get("s_cycle") or {}).get("sextuple"))
            secs.setdefault(rk, []).append(s.get("seconds") or 0.0)
            no_claim += s.get("coverage_radius") is None
        elif s:
            errors.append({"id": tr["id"], "status": s.get("status"), "error": s.get("error")})
    out = {"utc": utc_now(), "m_height_complete": h_complete, "m_processed": len(done_idx),
           "curve_records": kinds, "curves": kinds.get("curve", 0),
           "curve_rank_bounds_E_n": rank_hist, "curve_generators_found_over_upper": gens_found,
           "curve_rank_bounds_E2": rank2_hist, "curves_triple_list_complete": complete,
           "curve_seconds_mean": round(sum(curve_secs) / max(len(curve_secs), 1), 3),
           "d_search_bound_max": max(d_bounds) if d_bounds else None,
           "curves_imported_stage1b": imported, "mubox_boxes": _read_json(st.root / "mubox_state.json").get("boxes"),
           "triples": len(triples), "triples_by_origin": by_origin, "triples_by_rank": by_rank,
           "triples_by_numerator_digits": by_digits,
           "triples_by_source": by_source, "triples_regular": regular, "triples_from_torsion_S": torsion_S,
           "searched": searched, "search_errors": errors, "searches_without_coverage_claim": no_claim,
           "cycles": cycles, "cycles_tested": tested, "cycles_tested_by_rank": per_rank_cycles,
           "diagonals_tested": diag, "hits": hits, "near_misses": near, "near_miss_examples": near_list[:10],
           "local_square_depth_hist": dict(sorted(depth.items(), key=lambda kv: int(kv[0]))),
           "quotient_rank_upper_bounds": quot_ranks, "S_image_orders": s_img, "A_point_order_on_D": a_img,
           "rigorous_determinations": rigorous, "s_cycle_sextuples": s_sext,
           "search_seconds_by_rank": {k: {"n": len(v), "mean": round(sum(v) / len(v), 2), "max": round(max(v), 2)}
                                      for k, v in secs.items()}}
    _atomic_json(st.root / "summary.json", out)
    return out


# ============================================================================ CLI
def main(argv: Optional[Sequence[str]] = None) -> int:
    import re as _re
    argv = list(sys.argv[1:] if argv is None else argv)
    # negative rationals such as -64/255 are values, not options: a leading space keeps argparse from
    # reading them as flags (corpus.to_fraction strips it), as in hub.py
    argv = [" " + a if _re.fullmatch(r"-[0-9]+(/[0-9]+)?", a) else a for a in argv]
    ap = argparse.ArgumentParser(prog="python3 -m src.p02.order4",
                                 description="P02 order-4 R-cycles (src/p02/ORDER4_README.md)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("curve", help="one m: curve, ranks, triples")
    a.add_argument("m")
    a.add_argument("--d-height", type=int, default=DEFAULT_CURVE_PARAMS["d_height"])
    a.add_argument("--s-height", type=float, default=DEFAULT_CURVE_PARAMS["s_height"])
    a = sub.add_parser("triple", help="the cycle search on one triple")
    a.add_argument("elements", nargs=3)
    a.add_argument("--height", type=float, default=DEFAULT_SEARCH_PARAMS["height1"], help="rank-1 radius")
    a.add_argument("--points", type=int, default=DEFAULT_SEARCH_PARAMS["points"])
    a.add_argument("--height-cap", type=float, default=DEFAULT_SEARCH_PARAMS["height_cap"])
    a.add_argument("--no-corpus", action="store_true")
    a.add_argument("--root", default=str(DEFAULT_ROOT))
    a.add_argument("--json")
    a = sub.add_parser("mubox", help="stage 1b: the n-sextics of the Pythagorean parameters (p, q) (L6)")
    a.add_argument("--root", default=str(DEFAULT_ROOT))
    a.add_argument("--pmin", type=int, default=2)
    a.add_argument("--pmax", type=int, required=True)
    a.add_argument("--hbound", type=int, required=True, help="height bound for n (hyperellratpoints)")
    a.add_argument("--budget-seconds", type=float)
    a.add_argument("--timeout", type=float, default=120.0, help="seconds per (p, q)")
    a = sub.add_parser("import", help="stage 1b: add order-4 triples from JSONL files (idempotent)")
    a.add_argument("files", nargs="+", help="JSONL; each line has 'triple', 'elements', 'labelled' or 'key'")
    a.add_argument("--root", default=str(DEFAULT_ROOT))
    a.add_argument("--kind", default="file", help="provenance tag (source 'import:<kind>')")
    for name in ("curves", "search", "hubs", "summary", "verify"):
        a = sub.add_parser(name)
        a.add_argument("--root", default=str(DEFAULT_ROOT))
        if name == "curves":
            a.add_argument("--hmax", type=int, default=40)
            a.add_argument("--budget-seconds", type=float)
            a.add_argument("--max-m", type=int)
            a.add_argument("--d-height", type=int, default=DEFAULT_CURVE_PARAMS["d_height"])
            a.add_argument("--s-height", type=float, default=DEFAULT_CURVE_PARAMS["s_height"])
            a.add_argument("--d-factor", type=float, default=DEFAULT_CURVE_PARAMS["d_factor"])
            a.add_argument("--d-cap", type=int, default=DEFAULT_CURVE_PARAMS["d_cap"])
            a.add_argument("--effort", type=int, default=DEFAULT_CURVE_PARAMS["effort"])
            a.add_argument("--max-effort", type=int, default=DEFAULT_CURVE_PARAMS["max_effort"])
        if name == "search":
            a.add_argument("--budget-seconds", type=float)
            a.add_argument("--follow", action="store_true")
            a.add_argument("--max-triples", type=int)
            a.add_argument("--height", type=float, default=DEFAULT_SEARCH_PARAMS["height1"])
            a.add_argument("--points", type=int, default=DEFAULT_SEARCH_PARAMS["points"])
            a.add_argument("--height-cap", type=float, default=DEFAULT_SEARCH_PARAMS["height_cap"])
            a.add_argument("--no-corpus", action="store_true")
        if name == "hubs":
            a.add_argument("--out")
            a.add_argument("--rank-min", type=int, default=2)
    args = ap.parse_args(argv)
    if args.cmd == "curve":
        res = process_curve(fq(args.m), {"d_height": args.d_height, "s_height": args.s_height})
        print(json.dumps(res, indent=1, default=str))
        return 0
    if args.cmd == "triple":
        root = Path(args.root)
        sink = HitSink(root=root, corpus_root=None if args.no_corpus else CORPUS_ROOT)
        res = cycle_search([fq(x) for x in args.elements],
                           {"height1": args.height, "points": args.points, "height_cap": args.height_cap},
                           sink=sink, log=print)
        txt = json.dumps(res, indent=1, default=str, allow_nan=False)
        if args.json:
            C.atomic_write(Path(args.json), (txt + "\n").encode())
        s = res.get("stats") or {}
        print(json.dumps({k: res.get(k) for k in ("status", "coverage_statement", "hits", "s_cycle", "rigorous")},
                         indent=1, default=str))
        print("cycles %s tested %s diagonals %s  mw rank %s  quotients C %s D %s" % (
            s.get("cycles"), s.get("tested"), s.get("diagonals_tested"), (res.get("mw") or {}).get("rank_upper"),
            [(res.get("quotients") or {}).get("C", {}).get(k) for k in ("lower", "upper")],
            [(res.get("quotients") or {}).get("D", {}).get(k) for k in ("lower", "upper")]))
        return 0
    root = Path(args.root)
    if args.cmd == "mubox":
        res = run_mubox(args.pmin, args.pmax, args.hbound, root, budget_seconds=args.budget_seconds,
                        timeout=args.timeout)
        print(json.dumps(res))
        return 0
    if args.cmd == "import":
        items = []
        for f in args.files:
            for i, (_, rec) in enumerate(C.read_jsonl(Path(f))):
                T = next((rec[k] for k in ("triple", "elements", "labelled", "key") if k in rec), None)
                if T is None or len(T) != 3:
                    continue
                items.append(([C.to_fraction(v) for v in T], {"kind": args.kind, "file": str(f), "line": i}))
        res = import_triples(items, root)
        print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in res.items()}))
        return 0
    if args.cmd == "curves":
        run_curves(args.hmax, root, {"d_height": args.d_height, "s_height": args.s_height,
                                     "d_factor": args.d_factor, "d_cap": args.d_cap,
                                     "effort": args.effort, "max_effort": max(args.effort, args.max_effort)},
                   budget_seconds=args.budget_seconds, max_m=args.max_m)
        return 0
    if args.cmd == "search":
        run_search(root, {"height1": args.height, "points": args.points, "height_cap": args.height_cap},
                   budget_seconds=args.budget_seconds, follow=args.follow,
                   corpus_root=None if args.no_corpus else CORPUS_ROOT, max_triples=args.max_triples)
        return 0
    if args.cmd == "hubs":
        hubs = write_hub_list(root, args.out, args.rank_min)
        print("%d hubs written" % len(hubs))
        return 0
    if args.cmd == "summary":
        print(json.dumps(summarize(root), indent=1, default=str))
        return 0
    if args.cmd == "verify":
        rep = verify_triples(root)
        print(json.dumps({k: rep[k] for k in ("triples", "accepted_by_both", "failures")}, indent=1))
        return 0 if not rep["failures"] else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
