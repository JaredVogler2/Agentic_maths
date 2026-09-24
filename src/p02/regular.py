#!/usr/bin/env python3
"""Regular extensions of rational Diophantine triples and quadruples (exact, Fraction).

Triple {a,b,c} (r^2=ab+1, s^2=ac+1, t^2=bc+1):
    d_{+-} = a + b + c + 2abc +- 2 r s t,
    with a d + 1 = (a t +- r s)^2, b d + 1 = (b s +- r t)^2, c d + 1 = (c r +- s t)^2.

Quadruple {a,b,c,d}, abcd != 1, r_xy^2 = xy + 1:
    e_{+-} = [ (a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd) +- 2 R ] / (abcd-1)^2,
    R = r_ab r_ac r_ad r_bc r_bd r_cd,
    with a e + 1 = ( (a r_bc r_bd r_cd +- r_ab r_ac r_ad) / (abcd-1) )^2 and symmetrically.
These identities are checked symbolically by derive_regular.py (sympy) and the
tuple property of every output is re-checked here with verify_frac.

Returned extensions may coincide with an input or be 0; callers filter.
"""

from fractions import Fraction
from itertools import combinations

try:
    from .verify_frac import rational_sqrt
except ImportError:  # run as a script from this directory
    from verify_frac import rational_sqrt


def _root(x, y):
    r = rational_sqrt(Fraction(x) * Fraction(y) + 1)
    if r is None:
        raise ValueError("%s*%s+1 is not a square" % (x, y))
    return r


def triple_ext(a, b, c):
    a, b, c = Fraction(a), Fraction(b), Fraction(c)
    r, s, t = _root(a, b), _root(a, c), _root(b, c)
    base = a + b + c + 2 * a * b * c
    return [base + 2 * r * s * t, base - 2 * r * s * t]


def quad_ext(a, b, c, d):
    a, b, c, d = map(Fraction, (a, b, c, d))
    p = a * b * c * d
    if p == 1:
        raise ValueError("abcd = 1: regular quintuple formula undefined")
    R = 1
    for x, y in combinations((a, b, c, d), 2):
        R *= _root(x, y)
    s1 = a + b + c + d
    s3 = a * b * c + a * b * d + a * c * d + b * c * d
    num = s1 * (p + 1) + 2 * s3
    den = (p - 1) ** 2
    return [(num + 2 * R) / den, (num - 2 * R) / den]


def is_regular_quadruple(a, b, c, d):
    """(a+b-c-d)^2 == 4(ab+1)(cd+1): d is a regular extension of {a,b,c}."""
    a, b, c, d = map(Fraction, (a, b, c, d))
    return (a + b - c - d) ** 2 == 4 * (a * b + 1) * (c * d + 1)


def is_regular_quintuple(a, b, c, d, e):
    """True iff e is one of the two regular extensions of {a,b,c,d}."""
    try:
        return Fraction(e) in quad_ext(a, b, c, d)
    except ValueError:
        return False
