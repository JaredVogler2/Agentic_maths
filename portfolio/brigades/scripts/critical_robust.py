"""Exact uniform estimates for finite windows, 2C. No external libraries.

Check the algebra in the proof, stress the reset on speed paths with integer
positions, then test a family outside the proposed tolerance. The stress
sample alone makes no claim about untested paths.
"""

from fractions import Fraction as F
from itertools import product
from random import Random


def square_integral(coef, left, right):
    return sum(
        a * b * (right ** (i + j + 1) - left ** (i + j + 1)) / (i + j + 1)
        for i, a in enumerate(coef)
        for j, b in enumerate(coef)
    )


def exponential(x):
    # Rational bounds by the positive series with a geometric remainder.
    y = t = F(1)
    for j in range(1, 33):
        t *= x / j
        y += t
    return y, y + t * x / (33 - x)


def proof():
    inv = F(1, 40)
    k = F(3, 4)
    n = F(1, 10)
    lip = F(102, 100)
    assert F(204, 100) + lip * k < 3
    assert F(192, 100) - lip * k > 0
    assert F(1) + 3 * inv / 4 < lip
    assert -F(999, 1000) + F(204, 100) * k + lip * k * k / 2 < 1
    assert lip * (k - n) * inv / 4 < F(1, 200)
    assert F(204, 100) + lip * n / 2 <= F(21, 10)
    assert (F(204, 100) + lip * k) * inv / 2 < F(351, 10000)
    lo = (F(999, 1000) - F(21, 10) * (n + inv) / 2) ** 2 - F(351, 10000) ** 2
    left = (F(1001, 1000), -F(192, 100), lip / 2)
    right = (-F(999, 1000), F(208, 100), lip / 2)

    def g(t):
        return sum(a * t**i for i, a in enumerate(right))

    mid = F(1, 2)
    hi = (
        square_integral(left, F(0), mid)
        + square_integral(right, mid, k)
        + inv * (g(k) ** 2 - g(mid) ** 2)
    ) / k
    assert lo > F(751, 1000) > 2 * F(371, 1000) > 2 * hi
    print("16 * variance. Short lower bound", lo, "Long upper bound", hi)
    l, u = exponential(F(15, 8))
    assert u / 10 + F(9, 10) / l < 1
    for T, A, B in [(n, 830, 831), (k, 501, 502)]:

        def integral(e):
            return F(18, 100) + (e - 1 + 81 * (1 - 1 / e)) / (500 * T)

        lo, hi = map(integral, exponential(5 * T))
        assert F(A, 1000) < lo < hi < F(B, 1000)
        print(
            "Outside family limit of 16 * variance", T, "between", A, B, "thousandths"
        )


def physical(m, x0, offset, q, steps, trace=False):
    # Start at x=x0/(200m), gap=(100m-100+offset)/(200m).
    # The integers store actual middle and last worker positions, with
    # denominator D. The suffix minimum implements blocking.
    D = 200 * m
    x, y = x0, D - (100 * m - 100 + offset)
    total = ss = 0
    obs = []
    for i, (a, b) in enumerate(steps, 1):
        v = D - y
        assert 0 < v < D // 2
        total = total * q + v * q
        ss = ss * q * q + (v * q) ** 2
        last = min(q * D, q * x + b * v)
        x, y, D = min(a * v, last), last, q * D
        if i in (m // 10, 3 * m // 4):
            obs.append((F(total, D * i), F(i * ss - total * total, (i * D) ** 2)))
    assert len(obs) == 2
    (s, v), (t, u) = obs
    if trace:
        print("Outside speeds", m, "ratio %.8f" % float(v / u))
        assert v < 2 * u
    else:
        assert min(s, t) >= F(1, 4)
        assert abs(s - t) * 200 < min(s, t)
        assert 16 * v > F(751, 1000) and 16 * u < F(371, 1000)
        assert v > 2 * u
    return v / u


def cases():
    rng = Random(307)
    count = total = 0
    low = 4
    for m in (40, 80, 120, 160, 200, 320):
        q = 4 * m * m
        K = 3 * m // 4
        paths = [[(i, j)] * K for i, j in product((-1, 0, 1), repeat=2)]
        for i, j in product((-1, 1), repeat=2):
            for period in (1, 3, 10):
                paths.append(
                    [
                        (i * (-1) ** (r // period), j * (-1) ** (r // period))
                        for r in range(K)
                    ]
                )
        for _ in range(16):
            paths.append([(rng.choice((-1, 1)), rng.choice((-1, 1))) for _ in range(K)])
        for x, d in product(range(3), (-2, 0, 2)):
            for path in paths:
                speeds = ((q + i, 2 * (q + j)) for i, j in path)
                ratio = physical(m, x, d, q, speeds)
                if ratio < low:
                    low = ratio
                count += 1
                total += K
        # b=lambda+1/lambda for lambda=(2m+5)/(2m).
        r, s = 2 * m + 5, 2 * m
        physical(m, 0, 0, r * s, [(r * s, r * r + s * s)] * K, True)
    print(
        "Inside tests",
        count,
        "resets",
        total,
        "smallest tested variance ratio %.8f" % float(low),
    )


if __name__ == "__main__":
    proof()
    cases()
