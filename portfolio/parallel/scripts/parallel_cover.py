"""Generate a rational certificate of the continuum bound in Note 13.

All coordinates and multipliers are integers on explicitly specified scales.
There is no LP solver or floating-point operation. Infinite right endpoint
for the least scaled rate is denoted by None.
"""

from fractions import Fraction
from functools import lru_cache
from math import factorial

R, M, Q = 512, 20000, 10**30

# exp(1/R) by a Taylor sum with the remaining tail below one Q-unit.
total = sum(Fraction(1, R**k * factorial(k)) for k in range(14))
assert 2 * Q < R**14 * factorial(14)
floor_exp = int(Q * total)
lo, hi = [Q], [Q]
for _ in range(96 * R):
    lo.append(lo[-1] * floor_exp // Q)
    hi.append(-(-hi[-1] * (floor_exp + 2) // Q))


def low_z(i):
    if i is None:
        return 0
    return M if not i else i * Q * M // (R * (hi[i] - Q))


def low_g(i):
    if not i:
        return M // 2
    return M - 1 - ((R * (hi[i] - Q) - i * Q) * M) // (i * (hi[i] - Q))


def high_g(i):
    if i is None:
        return M
    if not i:
        return M // 2
    return M - ((R * (lo[i] - Q) - i * Q) * M) // (i * (lo[i] - Q))


def high_w(i):
    if not i:
        return M // 2
    return 1 + i * Q * high_g(i) // (R * (lo[i] - Q))


def high_ratio(i, d):
    if d == 0:
        return M
    if not i:
        return 1 + d * Q * M // (R * (lo[d] - Q))
    return 1 + (i + d) * (hi[i] - Q) * M // (i * (lo[i + d] - Q))


def cover():
    # a and d on the R grid. delta on the M grid.
    a = (
        [j * R for j in range(6)]
        + [j * R // 4 for j in range(24, 65)]
        + [j * R for j in (17, 18, 19, 20, 24, 28, 36, 48, 64, 80)]
        + [None]
    )
    d = [
        i * R // den
        for first, last, den in (
            (0, 1, 16),
            (1, 2, 128),
            (2, 4, 512),
            (4, 5, 128),
            (5, 8, 32),
            (8, 16, 4),
        )
        for i in range(first * den, last * den)
    ] + [16 * R]
    assert lo[16 * R] - Q > M * 256 * Q and lo[6 * R] - Q > 400 * Q
    for i, j in zip(a, a[1:]):
        w, g, z = high_w(i), low_g(i), low_z(j)
        cells = [
            (
                high_ratio(i, u),
                high_g(j + v if j is not None else None),
                high_w(i + u),
                -(-M * v // R),
            )
            for u, v in zip(d, d[1:])
        ]
        for m in range(1, 20):
            L = max(20 - m, 32 - 2 * m)

            @lru_cache(None)
            def admissible(delta):
                # Intersect strict linear constraints on ell=M*lambda.
                h = M - w + g * delta // M
                c = (
                    L * (delta - z * L)
                    if delta >= 2 * z * L
                    else -(-(delta**2) // (4 * z))
                )
                low, high = 0, M
                if c:
                    high = min(high, (M * (h - m) - 1) // c)
                else:
                    assert h > m
                for ratio, G, W, V in cells:
                    p = max(V - delta, 0)
                    coeff = c * M - m * ratio * p
                    target = h * M * M - m * ratio * (G * p - M * (M - W))
                    if coeff < 0:
                        low = max(low, target // coeff + 1)
                    elif coeff > 0:
                        high = min(high, (target - 1) // coeff)
                    else:
                        assert target > 0
                assert low <= high, (i, j, L, delta, low, high)
                return low, high

            todo = [(0, 6 * M)]
            while todo:
                start, end = todo.pop()
                c0, c1 = admissible(start)
                d0, d1 = admissible(end)
                low, high = max(c0, d0), min(c1, d1)
                if low <= high:
                    yield (
                        str(Fraction(i, R)),
                        str(Fraction(j, R)) if j is not None else "inf",
                        L,
                        m,
                        start,
                        end,
                        (low + high) // 2,
                    )
                else:
                    mid = (start + end) // 2
                    assert start < mid < end
                    todo.extend(((mid, end), (start, mid)))


if __name__ == "__main__":
    print("a_low,a_high,L,m,delta_low_scaled,delta_high_scaled,lambda_scaled")
    for row in cover():
        print(*row, sep=",")
