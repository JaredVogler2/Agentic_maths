"""Rational certificate for the contour bound and the 24-state control.

Requires only Python. No external interval package or floating signs.
"""

from fractions import Fraction as F
from math import isqrt, factorial

B = 10**20


def atan_reciprocal(k):
    s = sum((-1) ** i * F(1, (2 * i + 1) * k ** (2 * i + 1)) for i in range(24))
    return s, s + F(1, 49 * k**49)


a, b = atan_reciprocal(5)
c, d = atan_reciprocal(239)
pi0, pi1 = 16 * a - 4 * d, 16 * b - 4 * c
assert F(314159265358979323846, B) < pi0 < pi1 < F(314159265358979323847, B)


def root(i):
    return F(isqrt(i * B * B), B)


r2, r3, r6 = root(2), root(3), root(6)
# multiples of 15 degrees
sintab = [F(0), (r6 - r2) / 4, F(1, 2), r2 / 2, r3 / 2, (r6 + r2) / 4, F(1)]


def si(k):
    k %= 24
    if k > 12:
        return -si(k - 12)
    if k > 6:
        return si(12 - k)
    return sintab[k]


def residue_coefficients():
    # Re[i * z^(-8) * (-2+i*y*z) * exp(i*y*z)].
    # Taylor coefficient (k-2) at (i*y*z)^k / k!.
    for k in range(81):
        coefficient = -sum(si((k - 8) * j + 6 * k) for j in (1, 3, 5))
        yield coefficient * (k - 2) / factorial(k)


coefs = list(residue_coefficients())
# Bound the aggregate error of the 81-degree tail and the radical approximations.
err = F(3, B) * sum(F(abs(k - 2) * 16**k, factorial(k)) for k in range(81))
err += 3 * 2 * F(81 * 16**81, factorial(81))
assert err < F(1, 10**10)


def lower(y):
    v = F(0)
    for a in reversed(coefs):
        v = v * y + a
    v -= err
    return pi0 / (3 * (r3 + F(1, B))) - 36 / y**4 + v * (pi0 if v > 0 else pi1) / 6


def series_endpoint(u, order=60):
    # (e^(-z)+z-1)/z^2 at z=u*(tan(pi/24)-i).
    # Use unscaled input u as a rational and evaluate the complex Taylor sum.
    s = si(1)
    c = 1 + si(7)
    assert c > F(9, 10)
    a = -u * s / c
    b = u
    re, im = F(1), F(0)
    v = F(1, 2)
    for k in range(1, order + 1):
        re, im = re * a - im * b, im * a + re * b
        v += re / factorial(k + 2)
    assert 0 < u <= 9 and a * a + b * b < 100
    # The true tangent differs by < 4/B. The derivative of the integral
    # in the right half-plane is bounded by integral t(1-t) dt = 1/6.
    return v, F(2 * 10 ** (order + 1), factorial(order + 3)) + u * F(4, 6 * B)


if __name__ == "__main__":
    # Only rational upper/lower bounds enter these tests.
    assert (F(14, 5)) ** 2 * (r3 + F(1, B)) < 15
    assert 720 / (F(14, 5) ** 6) < 2 and pi1 / 2 * F(4, 1) / F(8, 3) < 3
    assert si(1) - F(1, B) > F(1, 4)
    # y>=16. All pole magnitudes bounded with exp(-y/4).
    assert sum(F(4**i, factorial(i)) for i in range(15)) > 54
    assert pi0 / (3 * (r3 + F(1, B))) > 36 * F(1, 16**4) + pi1 * 18 / (2 * 54)
    data = [(lower(F(k, 10)), k) for k in range(28, 161)]
    l, k = min(data)
    assert l > F(86, 10000)
    assert l - 5 * F(1, 10) ** 2 / 8 > F(2, 1000)
    print(
        "rational grid",
        len(data),
        "minimum at",
        k,
        "tenths",
        "lower floor (millionths)",
        l * 10**6 // 1,
    )
    print("after interpolation, floor (millionths)", (l - F(5, 800)) * 10**6 // 1)
    # Positive control, using two rational speeds on a directed 24-cycle.
    u = F(75, 10)
    v = F(79, 10)
    for order in (60, 85):
        a, r = series_endpoint(u, order)
        b, s = series_endpoint(v, order)
        assert b - s > a + r
        print(
            "24-state half-difference lower floor (billionths)",
            ((b - s - a - r) / 2) * 10**9 // 1,
        )
