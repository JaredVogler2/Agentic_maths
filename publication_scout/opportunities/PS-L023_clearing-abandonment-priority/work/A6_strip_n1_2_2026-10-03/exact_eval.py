"""Exact evaluation of sympy rational functions at Fraction arguments (no float contamination)."""
import sympy as sp
from fractions import Fraction as Fr


def _poly_fn(expr, args):
    P = sp.Poly(sp.expand(expr), *args)
    terms = [(mon, Fr(int(sp.Rational(c).p), int(sp.Rational(c).q))) for mon, c in P.terms()]

    def f(*vals):
        s = Fr(0)
        for mon, c in terms:
            v = c
            for x, e in zip(vals, mon):
                if e:
                    v *= x ** e
            s += v
        return s
    return f


def exact_fn(args, expr):
    num, den = sp.fraction(sp.together(expr))
    fn, fd = _poly_fn(num, args), _poly_fn(den, args)
    return lambda *vals: fn(*vals) / fd(*vals)
