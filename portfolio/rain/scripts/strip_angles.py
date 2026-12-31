"""Exact rational verification for the direction-dependent factor in Note 9D."""

from fractions import Fraction as F
from itertools import product, combinations
from random import Random
from strip_transport import path, turn


def gain(a, b):
    return 2 * a * b / (a * a + b * b)


def projection_checks():
    # Include equality at both ends of the forbidden cone, and test comparisons
    # between pieces of the splitting rule in both coordinate orientations.
    checks = blocks = groups = cuts = 0
    tight = 0
    for c in (F(1, 100), F(1, 6), F(1, 2), F(3, 4), F(99, 100), F(1)):
        k = gain(F(1), c)
        for w in (F(1, 95), F(1), F(101)):
            pts = sorted(set(w * t for t in (c / 18, c / 2, c, 1 / c, 2 / c, 10 / c)))
            for smaller, larger in combinations(pts, 2):
                for i in (0, 1):
                    a, b = (
                        ((w, smaller), (w, larger))
                        if i
                        else ((smaller, w), (larger, w))
                    )
                    aa = turn((a[0], F(0)), (F(0), -a[1]), k)
                    bb = turn((b[0], F(0)), (F(0), -b[1]), k)
                    assert aa[0] <= bb[0] and aa[1] >= bb[1]
                    checks += 1
        for n in range(2, 7):
            for ratios in product(sorted({c / 2, c, 1 / c, 2 / c}), repeat=n - 1):
                values = [F(1)]
                for r in ratios:
                    values.append(values[-1] * r)
                count, price = path(values, k)
                assert price <= 1 + k
                tight += int(price == 1 + k)
                blocks += 1
                groups += count
                cuts += n
    assert tight > 0
    print(
        "turn comparisons",
        checks,
        "paths",
        blocks,
        "groups",
        groups,
        "cuts",
        cuts,
        "tight paths",
        tight,
    )


def test_sparse(m, c, a, b, t, keep, K):
    # X,Y in the coordinates of the proof before translation/scaling.
    T = m * (1 + c) + 1
    last = 2 * m + 1
    h = 1 / (10 * T)
    assert len(keep) <= K and K >= 4
    assert a >= 0 and b >= 0 and b != a * c

    def time(j):
        return (j // 2) * (1 + c) + j % 2

    def demand(j):
        return (1 - c) * time(j) + 2 * c * int(j % 2 == 1 and j != last)

    ix = sorted(set(keep) | {0, last})
    D = 1 + 2 * (K + 1) / T
    assert D <= 2
    d = [time(j) - time(i) for i, j in zip(ix, ix[1:])]
    dq = [demand(j) - demand(i) for i, j in zip(ix, ix[1:])]
    bounds = [
        (max(-D * r, s - c * D * r), min(D * r, s + c * D * r)) for r, s in zip(d, dq)
    ]
    assert all(
        lo <= hi and lo <= r and hi >= (1 + c * (D - 1)) * r - 2 * c
        for (lo, hi), r in zip(bounds, d)
    )
    low = sum(v for v, w in bounds)
    high = sum(w for v, w in bounds)
    assert low <= T <= high
    # One common interpolation factor realizes the desired total displacement.
    z = (T - low) / (high - low) if high > low else F(0)
    X = Y = F(0)
    for i, j in enumerate(ix):
        if i:
            lo, hi = bounds[i - 1]
            dx = lo + z * (hi - lo)
            dy = (dq[i - 1] - dx) / c
            assert max(abs(dx), abs(dy)) <= D * d[i - 1]
            X += dx
            Y += dy
        assert X + c * Y == demand(j)
        x = 1 + h * X
        y = 1 + h * Y
        assert F(2, 3) <= min(x, y) <= max(x, y) <= F(4, 3)
        if j in (0, last):
            p, q = a, b
            target = (a - b) * time(j)
            lower = (b > a * c) == (j == 0)
        else:
            p, q = F(1), c
            target = demand(j)
            lower = bool(j % 2)
        scale = (1 - t if lower else 1 + t) / (p + q + h * target)
        assert scale > 0 and abs(scale * (p * x + q * y) - 1) == t
    assert (X, Y) == (T, -T)
    B = b / abs(b - a * c)
    full = (m * (1 + c) ** 2 + 1 - 4 * B) / (m * (1 + c * c) + 1 + 8 * B)
    return full / D


def sparse_checks():
    count = 0
    for c in (F(1, 8), F(1, 2), F(3, 4), F(1)):
        for a, b in ((1, c / 2), (1, 2 * c), (0, F(1)), (1, F(0))):
            m = 8
            # Four genuine retained sites plus the two endpoints.
            for keep in combinations(range(1, 2 * m + 1), 4):
                test_sparse(m, c, F(a), b, F(157, 1000), keep, 4)
                count += 1
    print("small sparse paths", count)
    rng = Random(61201)
    m = 10**10 + 1
    count = 0
    for c in (F(1, 100), F(1, 5), F(1, 2), F(4, 5), F(1)):
        target = 1 + gain(F(1), c)
        least = target
        for a, b in (
            (F(1), c * (1 - F(1, 1000))),
            (F(1), c * (1 + F(1, 1000))),
            (F(0), F(1)),
            (F(1), F(0)),
        ):
            for t in (F(0), F(1, 5), F(99, 100)):
                for K in (4, 20, 100):
                    bnd = test_sparse(m, c, a, b, t, rng.sample(range(2 * m + 2), K), K)
                    assert target - F(1, 200000) < bnd < target
                    least = min(least, bnd)
                    count += 1
        print(
            "slope", c, "target", target, "lower at m=10000000001 %.9f" % float(least)
        )
    print("large sparse paths", count)


if __name__ == "__main__":
    projection_checks()
    sparse_checks()
