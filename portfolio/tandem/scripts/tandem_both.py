"""Exact clearing proof of both turns in both axes, with continuously varying routing."""

from math import comb
import sympy as sy
from fractions import Fraction as F

p = sy.Symbol("p")
r = sy.Rational
b = r(2, 5) * (1 - r(179, 1000) * p + r(78, 1000) * p**2)
c = r(2, 5)
u = 2 / (2 - p)
z = 1 / (1 + c)
w = z + 2 * p / (1 + 2 * c)
e = (u - 1) / (1 + b + c)
base = (u * w - e * (1 + b * z) - u * p * z * (1 + e * (1 + c)) / (u + b)) / (
    e + (1 + e * (1 + c)) / (u + b)
)
h = sy.cancel(base + p / 10000)
signs = {(1, 1): -1, (1, 2): 1, (1, 3): -1, (2, 1): 1, (2, 2): -1, (3, 1): -1}


def positive(label, f):
    # Certify nonnegative (strict in the interior) numerator and positive denominator.
    # Pull [a,b] back by p=(a+b*t)/(1+t). The resulting polynomial
    # coefficients normalized by binomial factors are Bernstein coefficients.
    N, D = map(lambda q: sy.Poly(q, p, domain=sy.QQ), sy.cancel(f).as_numer_denom())
    if D.eval(0) < 0:
        N, D = -N, -D
    assert D.eval(0) > 0 and N.eval(0) >= 0

    def good(P, k):
        co = [F(t) for t in reversed(P.all_coeffs())]
        m = len(co) - 1
        for j in range(k):
            a = F(j, k)
            v = [
                sum(co[l] * comb(l, i) * a ** (l - i) for l in range(i, m + 1)) / k**i
                for i in range(m + 1)
            ]
            y = [
                sum(v[l] * F(comb(t, l), comb(m, l)) for l in range(t + 1))
                for t in range(m + 1)
            ]
            if min(y) <= 0:
                return False
        return True

    k = 1
    while k <= 128 and not (good(N, k) and good(D, k)):
        k *= 2
    assert k <= 128, label
    print(label, "degrees", N.degree(), D.degree(), "subintervals", k)


def proof():
    positive("b-1/3", b - r(1, 3))
    positive("h-3/4", h - r(3, 4))
    positive("h-p", h - p)
    positive("2-h", 2 - h)
    V = {(0, 0): sy.Integer(0)}
    for n in range(1, 5):
        for x in range(n + 1):
            y = n - x
            a = V.get((x - 1, y), 0)
            d = V.get((x, y - 1), 0)
            total = b * x + c * y
            v = h * x + y + b * x * a + c * y * d
            f = (v + u * ((1 - p) * a + p * V.get((x - 1, y + 1), 0))) / (total + u)
            g = (v + d) / (total + 1)
            if x * y:
                s = signs[x, y]
                positive((x, y), s * (f - g) / p - r(1, 50000))
                t = f if s < 0 else g
            else:
                t = f if x else g
            V[x, y] = sy.cancel(t)
    M = F(1, 10**8)
    error = 4 * 2 * 4 * (4 * M) / (F(1, 3) * (F(1, 3) - M))
    assert error < F(1, 50000)
    print("error divided by p at most", error)


if __name__ == "__main__":
    proof()
