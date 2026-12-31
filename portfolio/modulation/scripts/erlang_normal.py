"""Exact tests for the normal-generator threshold with unit-mean Erlang service.

The four columns give first and last shape, minimum states, and a trial
speed in units of 1e-5. Last shape zero means the interval never ends.
All computations in this file use integers and rational numbers.
"""

from fractions import Fraction as F
from functools import lru_cache
from math import factorial

ROWS = [
    (19, 19, 3499, 733109),
    (20, 20, 474, 734681),
    (21, 21, 265, 736133),
    (22, 22, 188, 737474),
    (23, 23, 149, 738717),
    (24, 24, 124, 739869),
    (25, 25, 108, 740940),
    (26, 26, 96, 741938),
    (27, 27, 87, 742869),
    (28, 28, 81, 743739),
    (29, 29, 75, 744554),
    (30, 30, 70, 745318),
    (31, 31, 67, 746037),
    (32, 32, 63, 746713),
    (33, 33, 61, 747351),
    (34, 34, 58, 747953),
    (35, 35, 56, 748522),
    (36, 36, 54, 749061),
    (37, 37, 53, 749572),
    (38, 38, 51, 750057),
    (39, 39, 50, 750518),
    (40, 40, 48, 750957),
    (41, 41, 47, 751375),
    (42, 42, 46, 751773),
    (43, 44, 45, 752154),
    (45, 45, 44, 752865),
    (46, 46, 43, 753198),
    (47, 48, 42, 753517),
    (49, 50, 41, 754117),
    (51, 52, 40, 754671),
    (53, 54, 39, 755183),
    (55, 57, 38, 755659),
    (58, 60, 37, 756311),
    (61, 64, 36, 756899),
    (65, 68, 35, 757600),
    (69, 73, 34, 758220),
    (74, 80, 33, 758901),
    (81, 88, 32, 759713),
    (89, 99, 31, 760484),
    (100, 115, 30, 761343),
    (116, 137, 29, 762301),
    (138, 173, 28, 763254),
    (174, 239, 27, 764292),
    (240, 405, 26, 765383),
    (406, 1594, 25, 766556),
    (1595, 0, 24, 767816),
]


def atan(k, n):
    return sum((-1) ** i * F(1, (2 * i + 1) * k ** (2 * i + 1)) for i in range(n + 1))


pi = 16 * atan(5, 19) - 4 * atan(239, 20)
PI = 16 * atan(5, 20) - 4 * atan(239, 19)


def trig(x, p, n):
    return sum(
        (-1) ** j * x ** (2 * j + p) / factorial(2 * j + p) for j in range(n + 1)
    )


@lru_cache(None)
def slopes(n):
    a = pi / n
    b = PI / n
    assert 0 < a < b < F(14, 100)
    lo = trig(a, 1, 7) / trig(a, 0, 8)
    hi = trig(b, 1, 8) / trig(b, 0, 7)
    d = F(lo * 10**10 // 1, 10**10)
    assert d < lo < hi < d + F(1, 10**10)
    return d, d + F(1, 10**10)


def mul(p, q):
    a, b = p
    c, d = q
    return (a * c - b * d, a * d + b * c)


def power(base, k):
    out = (1, 0)
    while k:
        if k % 2:
            out = mul(out, base)
        base = mul(base, base)
        k //= 2
    return out


def unit(d, x):
    # Deterministic service. H(z) = sum (-1)^(j-1) j z^j / (j+2)!.
    # x <= 24 and hence |z| < 25.
    a, b = x * d, x
    assert a * a + b * b <= 625
    z = (a, b)
    p = z
    v = F(0)
    for j in range(1, 121):
        v += (-1) ** (j - 1) * j * p[0] / factorial(j + 2)
        p = mul(p, z)
    err = F(242 * 25**121, factorial(123))
    assert err < F(1, 10**30)
    return v - err


def value(k, d, x, derivative=True):
    # Let Z/D=x(d+i), V=kD+Z. Return floor of the real part to 20 places.
    if k == 0:
        assert derivative
        return unit(d, x)
    D = x.denominator * d.denominator
    a = x.numerator * d.numerator
    b = x.numerator * d.denominator
    zbar2 = (a * a - b * b, -2 * a * b)
    base = k * D + a, -b
    m = k + int(derivative)
    v = power(base, m)
    vv = v[0] ** 2 + v[1] ** 2
    basepart = (a - (1 + int(derivative)) * D, b)
    numer = mul(basepart, zbar2)[0] * D * vv
    poly = (2 * k * D + (k + 2) * a, (k + 2) * b) if derivative else (1, 0)
    numer += mul(mul(poly, zbar2), v)[0] * D**2 * (k * D) ** k
    denom = (a * a + b * b) ** 2 * vv
    return F(numer * 10**20 // denom, 10**20)


def bounds(k, d, edge=24):
    assert (k == 0 or k >= 19) and 0 < d < F(14, 100)
    M = F(101, 100)
    assert 1 + d * d < M * M
    r = k if k else 19
    m4 = (1 + F(1, r)) * (1 + F(2, r)) * (1 + F(3, r))
    m5 = m4 * (1 + F(4, r))
    assert (1 - d * d) * m4 / 12 > M**3 * m5 / 40
    assert M**2 * 3 * m4 / 16 < F(1, 3)
    # exponential remainder in the right tail
    if k:
        h = 2 * d * edge / k
        j = (1 + d * d) * edge**2 / (k * k)
        assert (k - 2) * h + 2 * (k - 1) * j > 2
        assert (2 + M * edge) ** 2 * (1 + d * d) ** 2 < 4 * (1 - d * d) ** 2 * (
            1 + h + j
        ) ** k
    else:
        assert d * edge > 1
        assert (2 + M * edge) * (1 + d * d) < 2 * (1 - d * d) * sum(
            (d * edge) ** i / factorial(i) for i in range(10)
        )


def test_ray(k, d):
    bounds(k, d)

    @lru_cache(None)
    def f(x):
        return value(k, d, x)

    final = []

    def visit(a, b):
        v = min(f(a), f(b))
        assert v > 0, (k, d, a, b, v)
        margin = v - (b - a) ** 2 / 24
        if margin > 0:
            final.append(margin)
            return
        assert b - a > F(1, 10**9)
        mid = (a + b) / 2
        visit(a, mid)
        visit(mid, b)

    visit(F(1), F(24))
    assert len(final) + 1 == f.cache_info().currsize
    return len(final), min(final)


def certificate():
    total = 0
    first = 19
    prev = 10**6
    gapmin = rightmin = F(1)
    for a, b, n, x in ROWS:
        assert a == first and (b >= a or not b) and n < prev
        first = b + 1
        prev = n
        lo = slopes(n - 1)[0]
        hi = slopes(n)[1]
        assert 0 < hi < lo
        nleaves, m = test_ray(b, lo)
        y = F(x, 10**5)
        delta = F(1, 10**4)
        # slope and a direct comparison of two speeds
        q = value(a, hi, y)
        left = value(a, hi, y - delta, False) + F(1, 10**20)
        right = value(a, hi, y + delta, False)
        gap = (right - left) / 2
        eps = F(1, 10**15)
        loss = eps * 27 * (1 + F(1, a)) / (2 * (1 - 3 * eps))
        assert q < -F(1, 10**20) and gap > loss, (a, b, n, q, gap)
        print(
            a,
            b,
            n,
            nleaves,
            "ray margin x1e12",
            m * 10**12 // 1,
            "gap x1e15",
            gap * 10**15 // 1,
            flush=True,
        )
        total += nleaves
        rightmin = min(rightmin, m)
        gapmin = min(gapmin, gap)
    assert ROWS[-1][1:3] == (0, 24) and first == 1
    print("thresholds", len(ROWS), "intervals", total)
    print("minimum ray margin x1e12", rightmin * 10**12 // 1)
    print("minimum second order gap x1e15", gapmin * 10**15 // 1)


if __name__ == "__main__":
    certificate()
