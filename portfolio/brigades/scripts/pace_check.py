"""Note 2D. Independent enumeration via (p,s) and pairwise differences.

At time j all durations so far are represented with denominator 80*d**(j-1).
A zero duration is counted. Equal states from two different sign choices
still have different probability mass. No reference to the physical census.
"""

from fractions import Fraction as F
from random import Random


def recompute(d, direction):
    scale = d**16
    bins = [0] * 8
    square = d * d

    def visit(n, unit, p, s, H, Q, R, small, ref, has_zero):
        # n earlier samples are stored on the previous scale.
        # R = sum (x_i-x_j)^2 over all unordered pairs.
        h, q = d * H, square * Q
        R = square * R + q - 2 * s * h + n * s * s
        H, Q = h + s, q + s * s
        has_zero |= s == 0
        if n == 3:
            small, ref = scale * H, scale**2 * R
        if n == 19:
            ok = 1005 * small > 200 * H and 201 * H > 1000 * small
            high = 25 * ref > 2 * R
            bins[(ok << 2) | (high << 1) | int(has_zero)] += 1
            return
        normal = (unit - p) * d
        width = unit * d
        for u in (-1, 1):
            mid = min(width, (d + u) * s)
            new = min(width, max(mid, normal + (1 - direction) * u * s))
            visit(n + 1, width, new, new - mid, H, Q, R, small, ref, has_zero)

    visit(0, 80, 39, 39, 0, 0, 0, 0, 0, False)
    assert sum(bins) == 1 << 19
    return bins


def direct(m, noises, certify):
    x, s = F(0), F(m - 1, 2 * m)
    z, u = F(-1), F(2, m)
    seq = []
    for j, (a, e) in enumerate(noises, 1):
        old = z
        z = 4 * (-1) ** j * (s - F(1, 4))
        seq.append(s)
        assert u == 4 * (-1) ** j * (x + s - F(1, 2))
        if certify:
            assert F(9, 5) <= m * (z - old) <= F(11, 5)
        jump = z + (-1) ** j
        u += e * jump
        first_end = x + (2 + a + e) * s
        x, s = min(F(1), first_end, (1 + a) * s), 1 - min(F(1), first_end)
        assert 0 < s < F(1, 2)
        assert 4 * (-1) ** (j + 1) * (s - F(1, 4)) == z + u + a * jump
        yield z, seq


def stat(seq, n):
    h = sum(seq[:n]) / n
    return h, sum((v - h) ** 2 for v in seq[:n]) / n


def finite_paths():
    rng = Random(32525)
    count = steps = 0
    for m in (40, 80, 120):
        for w in range(11):
            # Use the entire deterministic error budget in each case.
            amount, diff = F(w, 100 * m), F(10 - w, 75 * m * m)
            assert 2 * m * amount + F(3, 2) * m * m * diff == F(1, 5)
            for trial in range(15):

                def jitter(j, k):
                    if trial < 8:
                        return (-1) ** ((trial >> k) + (j if trial >= 4 else 0))
                    return F(rng.randint(-16, 16), 16)

                # One final dummy update lets direct() compare at j=K.
                noises = [
                    (amount * jitter(j, 0), diff * jitter(j, 1))
                    for j in range(1, 3 * m // 4)
                ] + [(0, 0)]
                z, seq = list(direct(m, noises, True))[-1]
                mean, var = stat(seq, m // 10)
                for k in [m // 2, 3 * m // 4]:
                    avg, v = stat(seq, k)
                    assert 200 * abs(mean - avg) < min(mean, avg) and var > 2 * v
                count += 1
                steps += len(seq)
        sig = F(2, m)
        common = [(sig * (-1) ** (j + 1), 0) for j in range(1, 3 * m // 4 + 1)]
        for j, (z, seq) in enumerate(direct(m, common, False), 1):
            assert z == -((1 - sig) ** (j % 2)) * (1 - sig**2) ** (j // 2)
        mean, var = stat(seq, m // 10)
        for k in [m // 2, 3 * m // 4]:
            avg, v = stat(seq, k)
            assert var < 2 * v
    print(
        count,
        "speed paths and",
        steps,
        "resets verified, plus three sequences beyond the guarantee",
    )


if __name__ == "__main__":
    finite_paths()
    for d in (400, 200, 100):
        for direction in (1, -1):
            bins = recompute(d, direction)
            expected_both = {
                (400, 1): 524288,
                (400, -1): 261945,
                (200, 1): 494260,
                (200, -1): 114894,
                (100, 1): 293263,
                (100, -1): 48448,
            }
            assert sum(bins[6:]) == expected_both[d, direction]
            print(d, direction, "cells", *bins)
