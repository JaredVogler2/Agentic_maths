#!/usr/bin/env python3
"""Exact arithmetic on the elliptic curve induced by a rational Diophantine triple.

For a triple {a,b,c}:  E_{abc}: y^2 = (ax+1)(bx+1)(cx+1).  With k = abc,
X = k x, Y = k y this becomes the Weierstrass model
    Y^2 = (X + bc)(X + ac)(X + ab) = X^3 + A2 X^2 + A4 X + A6,
    A2 = ab+ac+bc,  A4 = abc(a+b+c),  A6 = (abc)^2.
Special points: S = (0, k) (x = 0), 2-torsion (-bc,0), (-ac,0), (-ab,0).
Any t with {a,b,c,t} a Diophantine quadruple gives the point P_t = (k t, k sqrt(...)).
Known fact (2-descent): x(P) satisfies "ax+1, bx+1, cx+1 all squares" iff
P - S lies in 2E(Q).  We never rely on it for correctness: every candidate is
re-checked directly with exact square tests.

Points are tuples (X, Y) of Fractions, or None for the point at infinity.
"""

from fractions import Fraction

try:
    from .verify_frac import rational_sqrt
except ImportError:
    from verify_frac import rational_sqrt


class TripleCurve:
    def __init__(self, a, b, c):
        a, b, c = Fraction(a), Fraction(b), Fraction(c)
        self.abc = (a, b, c)
        self.k = a * b * c
        if self.k == 0:
            raise ValueError("zero element")
        self.A2 = a * b + a * c + b * c
        self.A4 = a * b * c * (a + b + c)
        self.A6 = (a * b * c) ** 2
        self.S = (Fraction(0), self.k)
        self.T2 = [(-b * c, Fraction(0)), (-a * c, Fraction(0)), (-a * b, Fraction(0))]
        assert self.on_curve(self.S)

    def f(self, X):
        return ((X + self.A2) * X + self.A4) * X + self.A6

    def on_curve(self, P):
        if P is None:
            return True
        X, Y = P
        return Y * Y == self.f(X)

    def point_from_elem(self, t, sign=1):
        """P_t for an element t compatible with a,b,c (or None if not compatible)."""
        t = Fraction(t)
        a, b, c = self.abc
        r = rational_sqrt((a * t + 1) * (b * t + 1) * (c * t + 1))
        if r is None:
            return None
        return (self.k * t, sign * self.k * r)

    def elem(self, P):
        """x-coordinate in the original variable: t = X / abc."""
        return P[0] / self.k

    @staticmethod
    def neg(P):
        return None if P is None else (P[0], -P[1])

    def add(self, P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        X1, Y1 = P
        X2, Y2 = Q
        if X1 == X2:
            if Y1 + Y2 == 0:
                return None
            lam = (3 * X1 * X1 + 2 * self.A2 * X1 + self.A4) / (2 * Y1)
        else:
            lam = (Y2 - Y1) / (X2 - X1)
        X3 = lam * lam - self.A2 - X1 - X2
        Y3 = -(Y1 + lam * (X3 - X1))
        return (X3, Y3)

    def sub(self, P, Q):
        return self.add(P, self.neg(Q))

    def mul(self, n, P):
        if n < 0:
            return self.mul(-n, self.neg(P))
        R, A = None, P
        while n:
            if n & 1:
                R = self.add(R, A)
            A = self.add(A, A)
            n >>= 1
        return R

    def torsion_points(self, candidates=()):
        """Rational torsion found among 2-torsion and the given candidate points
        (order <= 12 by Mazur), closed under addition.  Not a full torsion
        computation; enough for coset bookkeeping."""
        pts = {None}
        gens = list(self.T2) + list(candidates)
        for P in gens:
            Q, n = P, 1
            while Q is not None and n <= 12:
                Q = self.add(Q, P)
                n += 1
            if Q is None:
                pts.add(P)
        changed = True
        while changed:
            changed = False
            cur = list(pts)
            for P in cur:
                for Q in cur:
                    R = self.add(P, Q)
                    if R not in pts:
                        pts.add(R)
                        changed = True
        return pts
