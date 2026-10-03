"""Red-team (2026-10-03, hostile referee of manuscript/F01_proof.md) common helpers.
Written from scratch; imports NO project code. Only reads the authors' cases.csv (data).

Radii: exact rational isolating intervals (sympy) of the csv minimal polynomials; the root is
selected NOT by the csv decimal value but by the corona-closure equations (see rt3_radii_coronas.py).
Angles: theta_a(b,c) = 2*asin( sqrt( bc/((a+b)(a+c)) ) )   (a third formula, different from the
arccos and atan forms used by the agents under review).
"""
import csv, hashlib, os
from fractions import Fraction
import sympy as sp
from flint import arb, fmpq, ctx

CSV = "/tmp/l075/ternary_triangulated_disc_packings/c/input/cases.csv"
CSV_SHA = "90c7514de319a3f6c37d750e43b7d0eee32c1ef5ede6aa8b7d916c7b3e71820b"
ctx.prec = 400
X = sp.Symbol('x')


def csv_rows():
    data = open(CSV, 'rb').read()
    assert hashlib.sha256(data).hexdigest() == CSV_SHA, "cases.csv hash mismatch"
    return {row['case']: row for row in csv.DictReader(open(CSV))}


def poly_from_csv(s, var):
    v = sp.Symbol(var)
    return sp.Poly(sp.sympify(s.replace('^', '**'), locals={var: v}).subs(v, X), X)


def real_roots_in(poly, lo, hi, eps=Fraction(1, 10**90)):
    """exact isolating intervals (Fractions) of the real roots of poly in (lo,hi), refined to width < eps"""
    out = []
    for (a, b), m in poly.intervals(eps=sp.Rational(eps.numerator, eps.denominator)):
        a, b = Fraction(int(sp.Rational(a).p), int(sp.Rational(a).q)), Fraction(int(sp.Rational(b).p), int(sp.Rational(b).q))
        if b > lo and a < hi:
            out.append((a, b))
    return out


def ball(a, b):
    """arb ball containing the rational interval [a,b]"""
    mid = (a + b) / 2
    rad = (b - a) / 2 + Fraction(1, 10**110)
    return arb(fmpq(mid.numerator, mid.denominator), fmpq(rad.numerator, rad.denominator))


def theta(a, b, c):
    """angle at the a-centre of the triangle of mutually tangent discs a,b,c (arb)"""
    return 2 * (b * c / ((a + b) * (a + c))).sqrt().asin()


def heron(a, b, c):
    return (a * b * c * (a + b + c)).sqrt()


def Dcov(a, b, c):
    return (a * a * theta(a, b, c) + b * b * theta(b, c, a) + c * c * theta(c, a, b)) / 2


PAIRS = ['11', '1r', '1s', 'rr', 'rs', 'ss']
TYPES = ['111', '11r', '11s', '1rr', '1rs', '1ss', 'rrr', 'rrs', 'rss', 'sss']


def tsort(t):
    order = {'1': 0, 'r': 1, 's': 2}
    return ''.join(sorted(t, key=lambda ch: order[ch]))
