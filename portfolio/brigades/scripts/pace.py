"""Note 2D. Enumerate every 20-item experiment in physical coordinates.

Scale all positions by a single denominator throughout. The only division
in the inner loop is exact because at most 19 moves affect 20 durations.
"""

from fractions import Fraction as F


def census(d, direction):
    unit = 80 * d**19
    counts = [0] * 8

    def descend(j, x, y, total, total_sq, early, spread, zero):
        gap = unit - y
        total += gap
        total_sq += gap * gap
        zero = zero or not gap
        if j == 4:
            early = 5 * total
            spread = 25 * (4 * total_sq - total * total)
        if j == 20:
            close = 200 * abs(early - total) < min(early, total)
            twice = spread > 2 * (20 * total_sq - total * total)
            counts[4 * close + 2 * twice + zero] += 1
            return
        increment, rem = divmod(gap, d)
        assert not rem
        for change in (increment, -increment):
            second_end = min(unit, x + 2 * gap + direction * change)
            first_end = min(second_end, gap + change)
            descend(j + 1, first_end, second_end, total, total_sq, early, spread, zero)

    descend(1, 0, 41 * (unit // 80), 0, 0, 0, 0, False)
    assert sum(counts) == 2**19
    return counts


def counts_for(a):
    return [
        sum(n for j, n in enumerate(a) if j & mask == mask) for mask in (4, 2, 6, 1)
    ]


def bounds():
    # Exact integral of the piecewise envelope, including the grid correction.
    a, b = F(9, 5), F(11, 5)
    short = (1 - b / 16) ** 2 - (b / 80) ** 2
    h = (1 - (1 - a / 2) ** 3) / (3 * a)
    hi, mid = 3 * b / 4 - 1, b / 2 - 1
    k = (hi**3 - mid**3) / (3 * b)
    correction = (hi**2 - mid**2) / 40
    assert 2 * h == F(37, 100)
    assert 4 * (h + k + correction) / 3 == F(2273, 7200) < 2 * h
    assert short == F(14863, 20000) > 4 * h
    print("16 V bounds", short, 2 * h, 4 * (h + k + correction) / 3)
    for t in (F(1, 10), F(1, 2), F(3, 4)):
        integral = 1 - 2 * t + 4 * t * t / 3
        slow = -1 + 2 * t / (1 + 8 * t)
        print("window", t, "success integral average", integral, "slow endpoint", slow)
        assert integral == {F(1, 10): F(61, 75), F(1, 2): F(1, 3), F(3, 4): F(1, 4)}[t]
        assert slow <= -F(11, 14) and 2 * slow**2 > 1


if __name__ == "__main__":
    bounds()
    for d in (400, 200, 100):
        for direction in (1, -1):
            values = census(d, direction)
            expected = {
                (400, 1): [524288, 524288, 524288, 0],
                (400, -1): [301701, 418747, 261945, 0],
                (200, 1): [494260, 524288, 494260, 0],
                (200, -1): [163843, 315450, 114894, 50867],
                (100, 1): [293263, 524288, 293263, 0],
                (100, -1): [152118, 175464, 48448, 230617],
            }
            assert counts_for(values) == expected[d, direction]
            print(d, direction, *counts_for(values), "cells", *values)
