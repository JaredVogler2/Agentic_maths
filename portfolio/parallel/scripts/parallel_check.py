"""Independently check the finite cover for all dimensions through 20.

This verifier takes only CSV data from the generator. Exponentials are
bounded independently with alternating Taylor sums and repeated squaring.
The inequalities use Python's unbounded integers, with no float conversions.
"""

from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from math import factorial
import csv

U = 10**10
M = 20000
Q = 10**75


def ceiling(x):
    return -(-x.numerator // x.denominator)


@lru_cache(None)
def z(x):
    # Negative exponential at x/4096, decimal outward rounding, then doubling.
    if x == 0:
        return F(1), F(1)
    assert isinstance(x, F) and 0 < x <= 96
    t = -x / 4096
    upper = sum(t**k / factorial(k) for k in range(25))
    lower = upper + t**25 / factorial(25)
    lo = int(lower * Q)
    hi = ceiling(upper * Q)
    for _ in range(12):
        lo = lo * lo // Q
        hi = -(-hi * hi // Q)
    assert 0 < lo <= hi < Q
    return x * lo / (Q - lo), x * hi / (Q - hi)


def g(x):
    if not x:
        return F(1, 2), F(1, 2)
    a, b = z(x)
    return 1 + (a - 1) / x, 1 + (b - 1) / x


def w(x):
    return z(x)[1] * g(x)[1]


def scaled(y):
    return ceiling(U * y)


@lru_cache(None)
def grid(a, b):
    # Explicit Cartesian covering, reconstructed in physical units.
    cells = []
    for first, last, den in (
        (0, 1, 16),
        (1, 2, 128),
        (2, 4, 512),
        (4, 5, 128),
        (5, 8, 32),
        (8, 16, 4),
    ):
        for k in range(first * den, last * den):
            u, v = F(k, den), F(k + 1, den)
            G = g(b + v)[1] if b is not None else F(1)
            cells.append(
                (scaled(v), scaled(z(a + u)[1] / z(a)[0]), scaled(G), scaled(w(a + u)))
            )
    return cells


def verify(a, b, L, m, left, right, ell):
    assert 0 <= ell <= M and 0 <= left < right <= 6 * M
    assert m + L >= 20 and 2 * m + L >= 32
    lam = F(ell, M)
    small = z(b)[0] if b is not None else 0
    s = U * ell // M
    assert s * M == U * ell
    cells = grid(a, b)
    worst = U**3
    for delt in (left, right):
        d = F(delt, M)
        # Directly optimize over the non-tail mass in [0,L].
        t = min(L, d / (2 * small)) if small else L
        c = t * (d - t * small)
        remaining = 1 - w(a) + g(a)[0] * d - lam * c
        assert remaining > F(m, M)
        budget = int(remaining * U**3)
        y = U * delt // M
        assert y * M == U * delt
        worst = min(
            worst,
            budget
            - m
            * max(
                r * (max(G - s, 0) * max(V - y, 0) - (U - W) * U)
                for V, r, G, W in cells
            ),
        )
    assert worst > 0
    return worst


if __name__ == "__main__":
    assert 36 * 19 < F(7, 2) * 400
    assert sum(F(6**k, factorial(k)) for k in range(18)) > 401
    assert sum(F(16**k, factorial(k)) for k in range(32)) > 1 + 256 * M
    records = iter(
        csv.reader(Path("evidence/parallel_cover.txt").read_text().splitlines())
    )
    next(records)
    n = 0
    slack = U**3
    boundaries = [
        *range(6),
        *(F(t, 4) for t in range(24, 65)),
        17,
        18,
        19,
        20,
        24,
        28,
        36,
        48,
        64,
        80,
        None,
    ]
    for a, b in zip(boundaries, boundaries[1:]):
        for m in range(1, 20):
            L = max(32 - 2 * m, 20 - m)
            x = 0
            while x < 6 * M:
                row = next(records)
                assert row[:4] == [
                    str(a),
                    str(b) if b is not None else "inf",
                    str(L),
                    str(m),
                ]
                start, end, ell = map(int, row[4:])
                assert start == x
                slack = min(
                    slack,
                    verify(
                        F(a), F(b) if b is not None else None, L, m, start, end, ell
                    ),
                )
                n += 1
                x = end
            assert x == 6 * M
    assert next(records, None) is None
    print(
        "covered boxes",
        n,
        "endpoints checked",
        2 * n,
        "finite cells per endpoint",
        len(grid(F(0), F(1))),
    )
    print("finite-cell slack in billionths rounded down", slack * 10**9 // U**3)
