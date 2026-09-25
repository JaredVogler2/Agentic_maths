#!/usr/bin/env python3
"""Exact regular extensions of rational Diophantine tuples, and the induced elliptic curve.

Everything is exact (``fractions.Fraction`` and ``math.isqrt``); there are no floats.
The module has no dependencies outside the standard library.  ``sympy`` is imported only
by :func:`symbolic_checks`.

Notation: r_xy denotes a rational with r_xy^2 = x*y + 1.

Pair -> triple (Euler).  If ab + 1 = r^2 then {a, b, a + b +- 2r} is a triple:
    a(a+b+2r) + 1 = (a+r)^2,   b(a+b+2r) + 1 = (b+r)^2.

Triple -> quadruple (Arkin-Hoggatt-Straus; Dujella's "regular" quadruple).  If {a,b,c} is
a triple with r^2 = ab+1, s^2 = ac+1, t^2 = bc+1, then

    d_{+-} = a + b + c + 2abc +- 2rst

satisfies a d + 1 = (a t +- r s)^2,  b d + 1 = (b s +- r t)^2,  c d + 1 = (c r +- s t)^2.
Derivation: expand (a t + r s)^2 - 1 using r^2 s^2 = (ab+1)(ac+1).  The result is
a (a + b + c + 2abc + 2rst), and that expression is symmetric in a, b, c.  A quadruple
{a,b,c,d} is regular iff (a + b - c - d)^2 = 4 (ab + 1)(cd + 1); see is_regular_quadruple.

Euler's quadruple.  For the triple {a, b, a+b+2r} one has s = a + r and t = b + r, and
d_+ = 4 r (a + r)(b + r).  This gives Fermat's {1, 3, 8, 120} from {1, 3}.

Quadruple -> quintuple (Euler for {1,3,8,120}; Dujella, Acta Arith. 81 (1997) for any
quadruple with abcd != 1).  Put p = abcd and R = r_ab r_ac r_ad r_bc r_bd r_cd.  Then

    e_{+-} = [ (a+b+c+d)(p+1) + 2(abc+abd+acd+bcd) +- 2R ] / (p-1)^2

satisfies (p - 1)^2 (a e + 1) = (a r_bc r_bd r_cd +- r_ab r_ac r_ad)^2, and likewise for
b, c, d.  Derivation (this repository; do not trust memory): make that ansatz for a.
Expand with r_xy^2 = xy + 1 and subtract (p-1)^2.  What remains is a times the bracket
above, which is symmetric in a, b, c, d, so the same e works for all four elements.
symbolic_checks() redoes the expansion in sympy.  Consequences checked by the tests:

    e_+ + e_- = 2[(a+b+c+d)(p+1) + 2(abc+abd+acd+bcd)] / (p-1)^2
    e_+ e_-   = (sum a^2 - 2 sum_{i<j} a_i a_j - 4p - 4) / (p-1)^2
    e_+ e_- + 1 = G / (p-1)^2,   G = p^2 + sum a^2 - 2 sum_{i<j} a_i a_j - 6p - 3.

So {a,b,c,d,e_+,e_-} is a sextuple iff G is a rational square (plus distinctness and
nonzero elements).  For a regular quadruple G = (p-1)^2, and e_+ e_- = 0: one regular
extension is 0.  Example: {1,3,8,120} gives e_- = 0.
Dujella's regularity relation for a quintuple is
(abcde + 2abc + a + b + c - d - e)^2 = 4(ab+1)(ac+1)(bc+1)(de+1).  For abcd != 1 it is
quadratic in e, with roots e_{+-}.

Induced curve.  For a triple {a,b,c} put E_abc: y^2 = (ax+1)(bx+1)(cx+1) and
S = (0, 1).  For every affine point T: ax+1, bx+1 and cx+1 are all rational squares,
with 0 = 0^2 counted as a square, iff T lies in S + 2E(Q).  Proof: X = abc x gives the
monic model Y^2 = (X+bc)(X+ac)(X+ab), and X + bc = bc(ax+1).  The 2-descent map
T -> (X+bc, X+ac, X+ab) mod squares is an injective homomorphism on E(Q)/2E(Q).  It sends
S to (bc, ac, ab) and T to (bc(ax+1), ac(bx+1), ab(cx+1)), so the two images agree iff
ax+1, bx+1 and cx+1 are all squares.  At the 2-torsion point x = -1/a (X = -bc) the
first factor is 0, and the map's first component is defined as (X+ac)(X+ab) =
a^2 bc (bx+1)(cx+1) instead; the images then agree iff bx+1 and cx+1 are squares, i.e.
iff all three are squares with ax+1 = 0 = 0^2.  Likewise at -1/b and -1/c.  Such x give a
zero square (a*x = -1), which the strict convention rejects.  Example: on the family
curves of known.py, 3S is 2-torsion, lies in S + 2E, and x(3S) = -1/a.  (Tested with an
independent descent-map implementation in tests/p02/test_known.py.)
Scaling X by D^2 does not change square classes.
With D the lcm of the denominators of ab, ac, bc, the model
Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab) is integral, X = D^2 abc x, Y = D^3 abc y, and
S = (0, D^3 abc).  This is the triage claim, re-derived here; see monic_model().

Order of S on a regular triple's curve (symbolic_checks, "family_order6_equivalence").
If c = a + b + 2r then C^2 - 4B = 4, x(2S) = 1/A, x(3S) = 4A + 2C and
y(3S) = (C + 3A)^2 - (A^2 + 1).  So S has exact order 6 (3S is 2-torsion) iff
(C + 3A)^2 = A^2 + 1, which is also the condition for G(d) to be a perfect square in d
(see known.py).  All such regular triples are T(t) of known.py as sets, apart from
finitely many degenerate points ("family_classification").

Usage:
    python3 -m src.p02.regular             # print the reproduction table
    python3 -m src.p02.regular --symbolic  # also run the 8 sympy derivations (~2 s)
"""
from __future__ import annotations

import sys
from fractions import Fraction
from itertools import combinations
from math import isqrt
from typing import Iterable, List, Optional, Sequence, Tuple

Point = Optional[Tuple[Fraction, Fraction]]  # None is the point at infinity O


# ----------------------------------------------------------------------------
# exact square roots
# ----------------------------------------------------------------------------
def rational_sqrt(q) -> Optional[Fraction]:
    """Nonnegative rational square root of q, or None if q is not a rational square.

    A reduced p/q with q > 0 is a square in Q iff p >= 0 and p, q are both integer
    squares.  Fraction keeps p/q reduced with q > 0.  0 = 0^2 counts as a square.
    """
    q = Fraction(q)
    if q < 0:
        return None
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None


def _root(x, y) -> Fraction:
    r = rational_sqrt(Fraction(x) * Fraction(y) + 1)
    if r is None:
        raise ValueError("%s*%s+1 is not a rational square" % (x, y))
    return r


def is_diophantine_tuple(elems: Iterable) -> bool:
    """Literal definition: nonzero, pairwise distinct by value, every x*y+1 a square."""
    xs = [Fraction(x) for x in elems]
    if any(x == 0 for x in xs) or len(set(xs)) != len(xs):
        return False
    return all(rational_sqrt(x * y + 1) is not None for x, y in combinations(xs, 2))


# ----------------------------------------------------------------------------
# regular extensions
# ----------------------------------------------------------------------------
def pair_ext(a, b) -> List[Fraction]:
    """[a+b+2r, a+b-2r] with r = sqrt(ab+1) >= 0: the regular triples over {a, b}."""
    a, b = Fraction(a), Fraction(b)
    r = _root(a, b)
    return [a + b + 2 * r, a + b - 2 * r]


def triple_ext(a, b, c) -> List[Fraction]:
    """[d_+, d_-] = a+b+c+2abc +- 2rst (r, s, t >= 0).  The results may be 0 or repeat an input."""
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    r, s, t = _root(a, b), _root(a, c), _root(b, c)
    base = a + b + c + 2 * a * b * c
    return [base + 2 * r * s * t, base - 2 * r * s * t]


def quad_ext(a, b, c, d) -> List[Fraction]:
    """[e_+, e_-] for a rational Diophantine quadruple (Dujella 1997).  ValueError if abcd = 1."""
    a, b, c, d = map(Fraction, (a, b, c, d))
    p = a * b * c * d
    if p == 1:
        raise ValueError("abcd = 1: the regular quintuple formula is undefined")
    R = Fraction(1)
    for x, y in combinations((a, b, c, d), 2):
        R *= _root(x, y)
    s1 = a + b + c + d
    s3 = a * b * c + a * b * d + a * c * d + b * c * d
    num = s1 * (p + 1) + 2 * s3
    den = (p - 1) ** 2
    return [(num + 2 * R) / den, (num - 2 * R) / den]


def quad_ext_sum_product(a, b, c, d) -> Tuple[Fraction, Fraction]:
    """(e_+ + e_-, e_+ e_-) from the closed forms, with no square roots.

    e_+ e_- = (sum a^2 - 2 sum_{i<j} a_i a_j - 4abcd - 4) / (abcd - 1)^2.
    """
    xs = list(map(Fraction, (a, b, c, d)))
    a, b, c, d = xs
    p = a * b * c * d
    if p == 1:
        raise ValueError("abcd = 1")
    s1 = a + b + c + d
    s2 = sum(x * y for x, y in combinations(xs, 2))
    s3 = a * b * c + a * b * d + a * c * d + b * c * d
    den = (p - 1) ** 2
    ssq = sum(x * x for x in xs)
    return 2 * (s1 * (p + 1) + 2 * s3) / den, (ssq - 2 * s2 - 4 * p - 4) / den


def sextuple_discriminant(a, b, c, d) -> Fraction:
    """G = p^2 + sum a^2 - 2 sum a_i a_j - 6p - 3, so that e_+ e_- + 1 = G / (p-1)^2."""
    xs = list(map(Fraction, (a, b, c, d)))
    a, b, c, d = xs
    p = a * b * c * d
    s2 = sum(x * y for x, y in combinations(xs, 2))
    return p * p + sum(x * x for x in xs) - 2 * s2 - 6 * p - 3


def regular_extensions_compatible(a, b, c, d) -> bool:
    """True iff e_+ e_- + 1 is a rational square, e_+ and e_- being the regular extensions of the quadruple."""
    return rational_sqrt(sextuple_discriminant(a, b, c, d)) is not None


def is_regular_quadruple(a, b, c, d) -> bool:
    """(a + b - c - d)^2 == 4(ab+1)(cd+1), i.e. d is d_+ or d_- of {a,b,c}.

    The relation is quadratic in d with roots d_+-.  Assuming {a,b,c,d} is a quadruple,
    the three pairings {ab|cd}, {ac|bd}, {ad|bc} give equivalent tests (tested).
    """
    a, b, c, d = map(Fraction, (a, b, c, d))
    return (a + b - c - d) ** 2 == 4 * (a * b + 1) * (c * d + 1)


def regular_quintuple_relation(a, b, c, d, e) -> bool:
    """(abcde + 2abc + a + b + c - d - e)^2 == 4(ab+1)(ac+1)(bc+1)(de+1)."""
    a, b, c, d, e = map(Fraction, (a, b, c, d, e))
    lhs = (a * b * c * d * e + 2 * a * b * c + a + b + c - d - e) ** 2
    return lhs == 4 * (a * b + 1) * (a * c + 1) * (b * c + 1) * (d * e + 1)


def is_regular_quintuple(a, b, c, d, e) -> bool:
    """True iff e is e_+ or e_- of the quadruple {a,b,c,d} (False if abcd = 1)."""
    try:
        return Fraction(e) in quad_ext(a, b, c, d)
    except ValueError:
        return False


def regular_substructure(elems: Sequence) -> dict:
    """Index tuples of the regular sub-quadruples and sub-quintuples of a Diophantine tuple.

    A 4-subset is regular iff (x1 + x2 - x3 - x4)^2 = 4(x1 x2 + 1)(x3 x4 + 1).  A 5-subset
    is regular iff some element is e_+- of the other four.
    """
    xs = [Fraction(x) for x in elems]
    quads = [idx for idx in combinations(range(len(xs)), 4)
             if is_regular_quadruple(*(xs[i] for i in idx))]
    quints = []
    for idx in combinations(range(len(xs)), 5):
        sub = [xs[i] for i in idx]
        if any(is_regular_quintuple(*(sub[:k] + sub[k + 1:]), sub[k]) for k in range(5)):
            quints.append(idx)
    return {"regular_quadruples": quads, "regular_quintuples": quints}


# ----------------------------------------------------------------------------
# Euler
# ----------------------------------------------------------------------------
def euler_quadruple(a, b) -> List[Fraction]:
    """[a, b, a+b+2r, 4r(a+r)(b+r)] for ab+1 = r^2 (r >= 0); the last element is d_+ of the first three."""
    a, b = Fraction(a), Fraction(b)
    r = _root(a, b)
    return [a, b, a + b + 2 * r, 4 * r * (a + r) * (b + r)]


def euler_quintuple(a, b) -> List[Fraction]:
    """Euler's quadruple over {a, b} plus its nonzero regular extension.

    The quadruple is regular, so one of e_+- is 0 (see the module docstring) and the other is returned.
    """
    q = euler_quadruple(a, b)
    ext = [e for e in quad_ext(*q) if e != 0]
    if len(ext) != 1:
        raise ValueError("unexpected regular extensions %s" % ext)
    return q + ext


# ----------------------------------------------------------------------------
# the curve induced by a triple
# ----------------------------------------------------------------------------
class InducedCurve:
    """E_abc: y^2 = (ax+1)(bx+1)(cx+1) = A x^3 + B x^2 + C x + 1 with the exact chord-tangent law.

    Here A = abc, B = ab+ac+bc, C = a+b+c.  The point at infinity O is None, and S = (0, 1).
    """

    def __init__(self, a, b, c):
        self.a, self.b, self.c = Fraction(a), Fraction(b), Fraction(c)
        if 0 in (self.a, self.b, self.c):
            raise ValueError("zero element")
        self.A = self.a * self.b * self.c
        self.B = self.a * self.b + self.a * self.c + self.b * self.c
        self.C = self.a + self.b + self.c
        self.S: Point = (Fraction(0), Fraction(1))

    def f(self, x) -> Fraction:
        x = Fraction(x)
        return ((self.A * x + self.B) * x + self.C) * x + 1

    def contains(self, P: Point) -> bool:
        return P is None or P[1] * P[1] == self.f(P[0])

    def point(self, x, sign: int = 1) -> Point:
        """(x, sign*sqrt(f(x))) if f(x) is a rational square, otherwise None."""
        y = rational_sqrt(self.f(x))
        if y is None:
            return None
        return (Fraction(x), y if sign >= 0 else -y)

    @staticmethod
    def neg(P: Point) -> Point:
        return None if P is None else (P[0], -P[1])

    def add(self, P: Point, Q: Point) -> Point:
        if P is None:
            return Q
        if Q is None:
            return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if y1 + y2 == 0:
                return None
            lam = (3 * self.A * x1 * x1 + 2 * self.B * x1 + self.C) / (2 * y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = (lam * lam - self.B) / self.A - x1 - x2
        return (x3, -(y1 + lam * (x3 - x1)))

    def mul(self, n: int, P: Point) -> Point:
        if n < 0:
            n, P = -n, self.neg(P)
        R: Point = None
        while n:
            if n & 1:
                R = self.add(R, P)
            P = self.add(P, P)
            n >>= 1
        return R

    def extends_triple(self, x) -> bool:
        """ax+1, bx+1 and cx+1 are all rational squares (x = 0 included)."""
        x = Fraction(x)
        return all(rational_sqrt(v * x + 1) is not None for v in (self.a, self.b, self.c))


def monic_model(a, b, c, D: Optional[int] = None):
    """Integral monic model Y^2 = (X + D^2 bc)(X + D^2 ac)(X + D^2 ab) of E_abc.

    Returns (ainvs, D, to_monic, from_monic).  ainvs = [0, a2, 0, a4, a6] is the PARI
    ellinit vector.  X = D^2 abc x and Y = D^3 abc y.  The image of S is (0, D^3 abc).
    D defaults to the lcm of the denominators of ab, ac and bc.
    """
    from math import lcm

    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    if D is None:
        D = lcm((a * b).denominator, (a * c).denominator, (b * c).denominator)
    e = [D * D * b * c, D * D * a * c, D * D * a * b]
    a2 = e[0] + e[1] + e[2]
    a4 = e[0] * e[1] + e[0] * e[2] + e[1] * e[2]
    a6 = e[0] * e[1] * e[2]
    k = D * D * a * b * c

    def to_monic(P: Point) -> Point:
        return None if P is None else (k * P[0], D * k * P[1])

    def from_monic(P: Point) -> Point:
        return None if P is None else (Fraction(P[0]) / k, Fraction(P[1]) / (D * k))

    return [0, a2, 0, a4, a6], D, to_monic, from_monic


# ----------------------------------------------------------------------------
# symbolic derivations (sympy)
# ----------------------------------------------------------------------------
def _reduce_roots(expr, roots):
    import sympy as sp

    for sym, val in roots:
        expr = sp.rem(sp.expand(expr), sym ** 2 - val, sym)
    return sp.expand(expr)


def symbolic_checks() -> dict:
    """Redo the derivations in sympy.  Returns {name: bool}; every value should be True."""
    import sympy as sp

    a, b, c, d, x, t = sp.symbols("a b c d x t")
    out = {}

    # triple -> quadruple
    r, s, u = sp.symbols("r s u")  # u plays the role of t = sqrt(bc+1)
    dd = a + b + c + 2 * a * b * c + 2 * r * s * u
    roots3 = [(r, a * b + 1), (s, a * c + 1), (u, b * c + 1)]
    ok = True
    for lhs, rhs in [(a * dd + 1, (a * u + r * s) ** 2), (b * dd + 1, (b * s + r * u) ** 2),
                     (c * dd + 1, (c * r + s * u) ** 2)]:
        ok &= _reduce_roots(lhs - rhs, roots3) == 0
    out["triple_to_quadruple"] = bool(ok)

    # quadruple -> quintuple, ansatz for a (the bracket is symmetric, so this suffices)
    names = {"ab": a * b + 1, "ac": a * c + 1, "ad": a * d + 1,
             "bc": b * c + 1, "bd": b * d + 1, "cd": c * d + 1}
    R = {k: sp.Symbol("r_" + k) for k in names}
    p = a * b * c * d
    Rall = sp.Mul(*R.values())
    num = (a + b + c + d) * (p + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d)
    lhs = a * (num + 2 * Rall) + (p - 1) ** 2  # = (p-1)^2 (a e + 1)
    rhs = (a * R["bc"] * R["bd"] * R["cd"] + R["ab"] * R["ac"] * R["ad"]) ** 2
    out["quadruple_to_quintuple"] = _reduce_roots(lhs - rhs, [(R[k], v) for k, v in names.items()]) == 0

    # closed form for e_+ e_- (no radicals: (num^2 - 4 R^2) with R^2 = prod(xy+1))
    R2 = sp.Mul(*names.values())
    ssq = a * a + b * b + c * c + d * d
    s2 = a * b + a * c + a * d + b * c + b * d + c * d
    lhs = num ** 2 - 4 * R2
    rhs = (p - 1) ** 2 * (ssq - 2 * s2 - 4 * p - 4)
    out["product_e_plus_e_minus"] = sp.expand(lhs - rhs) == 0

    # G(-1/a) is a sum of two squares: G never vanishes at a 2-torsion x unless bc = -1
    A3, B3, C3 = a * b * c, a * b + a * c + b * c, a + b + c
    Gx = (A3 ** 2 + 1) * x ** 2 - 2 * (C3 + 3 * A3) * x + (C3 ** 2 - 4 * B3 - 3)
    out["G_at_two_torsion_sum_of_squares"] = sp.expand(
        Gx.subs(x, -1 / a) * a ** 2 - ((a ** 2 - a * (b + c) - 1) ** 2 + a ** 2 * (b * c + 1) ** 2)) == 0

    # regular quadruple => G = (p-1)^2 (so e_+ e_- = 0): take d = d_+ symbolically
    rr = sp.Symbol("rr")  # sqrt(ab+1)
    bb = (rr ** 2 - 1) / a
    cc = a + bb + 2 * rr  # regular triple {a, b, a+b+2r}
    d_plus = 4 * rr * (a + rr) * (bb + rr)  # Euler's d_+
    G = (a * bb * cc * d_plus) ** 2 + (a ** 2 + bb ** 2 + cc ** 2 + d_plus ** 2) \
        - 2 * (a * bb + a * cc + a * d_plus + bb * cc + bb * d_plus + cc * d_plus) \
        - 6 * a * bb * cc * d_plus - 3
    out["euler_quadruple_G_is_square"] = sp.simplify(G - (a * bb * cc * d_plus - 1) ** 2) == 0

    # the sextuple family (see known.py): regular triple with (C + 3A)^2 = A^2 + 1
    fa = (1 - 2 * t ** 2) / (2 * t)
    fb = 2 * t * (t ** 2 - 1) / (1 - 2 * t ** 2)
    fc = (1 - 4 * t ** 2) / (2 * t * (1 - 2 * t ** 2))
    A_ = fa * fb * fc
    B_ = fa * fb + fa * fc + fb * fc
    C_ = fa + fb + fc
    fam = [sp.simplify(fa * fb + 1 - t ** 2) == 0,
           sp.simplify(fa * fc + 1 - 1 / (4 * t ** 2)) == 0,
           sp.simplify(fb * fc + 1 - t ** 2 / (1 - 2 * t ** 2) ** 2) == 0,
           sp.simplify(fc - (fa + fb + 2 * t)) == 0,
           sp.simplify((C_ + 3 * A_) ** 2 - (A_ ** 2 + 1)) == 0,
           sp.simplify(C_ ** 2 - 4 * B_ - 4) == 0]
    # G(d) for this triple is ((C+3A) d - 1)^2 identically in d
    Gd = (A_ * x) ** 2 + (fa ** 2 + fb ** 2 + fc ** 2 + x ** 2) \
        - 2 * (B_ + C_ * x) - 6 * A_ * x - 3
    fam.append(sp.simplify(Gd - ((C_ + 3 * A_) * x - 1) ** 2) == 0)
    fam.append(all(sp.simplify(e.subs(t, -t) + e) == 0 for e in (fa, fb, fc)))  # T(-t) = -T(t)
    # d = -1/a (= x(3S), which extends T(t) with the zero square a d + 1 = 0): abcd != 1,
    # and both e_+ + e_- and e_+ e_- vanish identically, so e_+ = e_- = 0 for every t
    f4 = (fa, fb, fc, -1 / fa)
    fp = fa * fb * fc * f4[3]
    fs2 = sum(u * v for u, v in combinations(f4, 2))
    fs3 = sum(u * v * w for u, v, w in combinations(f4, 3))
    fam.append(sp.simplify(fp - 1) != 0)
    fam.append(sp.simplify(sum(f4) * (fp + 1) + 2 * fs3) == 0)                  # (e_+ + e_-)(p-1)^2/2
    fam.append(sp.simplify(sum(u * u for u in f4) - 2 * fs2 - 4 * fp - 4) == 0)  # e_+ e_- (p-1)^2
    out["family_identities"] = all(fam)

    # Classification: on the regular triples {a, (r^2-1)/a, a + b + 2r}, the numerator of
    # (C+3A)^2 - (A^2+1) is the product of three irreducible factors.  Each factor is a
    # rational curve parametrized by t with a rational inverse psi.  So every such triple
    # is T(t) as a set, up to finitely many degenerate points.
    b2 = (r ** 2 - 1) / a
    c2 = a + b2 + 2 * r
    A2, B2, C2 = a * b2 * c2, a * b2 + a * c2 + b2 * c2, a + b2 + c2
    num, den = sp.fraction(sp.together(sp.expand((C2 + 3 * A2) ** 2 - (A2 ** 2 + 1))))
    comps = [2 * a * r + 2 * r ** 2 - 1,
             (2 * r ** 2 - 1) * a + 2 * r ** 3 - 2 * r,
             2 * r * a ** 2 + (4 * r ** 2 - 1) * a + 2 * r ** 3 - 2 * r]
    cls = [sp.expand(den - a ** 2) == 0,
           sp.expand(num - comps[0] * comps[1] * comps[2]) == 0]
    for f in comps:
        fl = sp.factor_list(f)[1]
        cls.append(len(fl) == 1 and fl[0][1] == 1)  # irreducible over Q
    params = [(fa, t), (fb, t), (fb, t / (1 - 2 * t ** 2))]  # phi(t) = (a, r) on each factor
    inverses = [r, r, -(a + r)]                              # psi(a, r) = t
    for f, (pa, pr), psi in zip(comps, params, inverses):
        cls.append(sp.simplify(f.subs({a: pa, r: pr})) == 0)            # phi(t) lies on f
        cls.append(sp.simplify(psi.subs({a: pa, r: pr}) - t) == 0)     # psi(phi(t)) = t
        for e in (pa.subs(t, psi) - a, pr.subs(t, psi) - r):            # phi(psi) = id on f
            cls.append(sp.rem(sp.expand(sp.fraction(sp.together(e))[0]), f, a) == 0)
        trip = [pa, (pr ** 2 - 1) / pa, pa + (pr ** 2 - 1) / pa + 2 * pr]
        for sym_fn in (lambda u, v, w: u + v + w, lambda u, v, w: u * v + u * w + v * w,
                       lambda u, v, w: u * v * w):                      # same set as T(t)
            cls.append(sp.simplify(sym_fn(*trip) - sym_fn(fa, fb, fc)) == 0)
    out["family_classification"] = all(cls)

    # On a regular triple's curve, y(3S) = (C+3A)^2 - (A^2+1): so the double-root condition
    # holds iff 3S is 2-torsion, i.e. iff S = (0, 1) has exact order 6 (S is not 2-torsion
    # because y(S) = 1, and 2S, 3S are affine because x(S) = 0 != x(2S) = 1/A).
    def _add(P, Q_):
        (x1, y1), (x2, y2) = P, Q_
        if sp.simplify(x1 - x2) == 0:
            lam = (3 * A2 * x1 ** 2 + 2 * B2 * x1 + C2) / (2 * y1)
        else:
            lam = (y2 - y1) / (x2 - x1)
        x3 = (lam ** 2 - B2) / A2 - x1 - x2
        return (sp.simplify(x3), sp.simplify(-(y1 + lam * (x3 - x1))))

    S1 = (sp.Integer(0), sp.Integer(1))
    S2 = _add(S1, S1)
    S3 = _add(S2, S1)
    out["family_order6_equivalence"] = bool(
        sp.simplify(S2[0] - 1 / A2) == 0
        and sp.simplify(S3[0] - (4 * A2 + 2 * C2)) == 0
        and sp.simplify(S3[1] - ((C2 + 3 * A2) ** 2 - (A2 ** 2 + 1))) == 0)
    return out


# ----------------------------------------------------------------------------
# reproduction table
# ----------------------------------------------------------------------------
def _fmt(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def reproduction_table() -> List[Tuple[str, bool, str]]:
    """(label, ok, detail) rows reproducing the regular-extension facts in the brief."""
    F = Fraction
    rows = []
    d = triple_ext(1, 3, 8)
    rows.append(("{1,3,8} -> d_+ = 120, d_- = 0", d == [120, 0], str([_fmt(v) for v in d])))
    rows.append(("euler_quadruple(1,3) = {1,3,8,120}", euler_quadruple(1, 3) == [1, 3, 8, 120], ""))
    e = quad_ext(1, 3, 8, 120)
    rows.append(("{1,3,8,120} -> 777480/8288641 and 0", e == [F(777480, 8288641), 0],
                 str([_fmt(v) for v in e])))
    s1 = [F(243, 560), F(1147, 5040), F(1100, 63), F(7820, 567)]
    e = quad_ext(*s1)
    rows.append(("seed 1: 196/45 = regular ext of a1..a4", F(196, 45) in e, str([_fmt(v) for v in e])))
    s2 = [F(7657, 420), F(480, 91), F(441, 260), F(425, 1092), F(191840, 273)]
    rows.append(("seed 2: 43953/39605 regular over {a1,a2,a3,a4}",
                 is_regular_quintuple(s2[0], s2[1], s2[2], s2[3], F(43953, 39605)), ""))
    rows.append(("seed 2: 13/105 regular over {a1,a3,a4,a5}",
                 is_regular_quintuple(s2[0], s2[2], s2[3], s2[4], F(13, 105)), ""))
    g = [F(11, 192), F(35, 192), F(155, 27), F(512, 27), F(1235, 48), F(180873, 16)]
    rows.append(("Gibbs 1999: 180873/16 = regular ext of {a1,a2,a3,a4}",
                 is_regular_quintuple(g[0], g[1], g[2], g[3], g[5]), ""))
    rows.append(("Gibbs 1999: 1235/48 = d(a1,a2,a4) = d(a3,a4,a6)",
                 g[4] in triple_ext(g[0], g[1], g[3]) and g[4] in triple_ext(g[2], g[3], g[5]), ""))
    return rows


def main(argv: Sequence[str]) -> int:
    ok_all = True
    for label, ok, detail in reproduction_table():
        ok_all &= ok
        print("%-4s %s %s" % ("OK" if ok else "FAIL", label, detail))
    if "--symbolic" in argv:
        for name, ok in symbolic_checks().items():
            ok_all &= ok
            print("%-4s symbolic: %s" % ("OK" if ok else "FAIL", name))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
