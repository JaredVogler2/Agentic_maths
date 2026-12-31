"""Check three-worker mixed speeds by the physical map, using only integers.

The scaled coordinates X,S share a denominator D that grows by H per reset.
The energy calculation uses a second scaling by H+A+B to avoid rounding.
"""

from collections import Counter
from fractions import Fraction as F


def run(A, B, H, x, s, D, steps, stats):
    assert 0 < A < H and B > 0 and min(x, s, D - x - s) >= 0
    q = max(0, H - B)
    g = A + B + H
    stats["initial"] += 1
    stats[
        ("subcritical" if B < H + A else "critical" if B == H + A else "supercritical")
    ] += 1
    old = None
    for i in range(steps):
        # x denotes the middle position, s the downstream gap.
        # First move the middle worker, then block the upstream worker.
        y1 = min(H * D, H * x + B * s)
        x1 = min(y1, A * s)
        s1 = H * D - y1
        assert 0 <= x1 <= y1 <= H * D
        if i:
            assert s1 == max(q * s, H * D - A * old - B * s)
            r = s1 - (H * D - A * old - B * s)
            if r > 0:
                if i < 3:
                    stats["early increases"] += s1 > old * H
                else:
                    stats[
                        "active positive lower barrier" if q else "active zero barrier"
                    ] += 1
            # In this calculation old and s have the same denominator D.
            u, v, w = (g * j - H * D * H for j in (H * old, H * s, s1))
            change = (H + A) * (w * w - u * u) + 2 * B * v * (w - u)
            assert change + (H - A) * (w - u) ** 2 == 2 * H * g * r * (w - u)
            if i >= 3:
                assert r == 0 or s1 <= H * old
                assert change <= -(H - A) * (w - u) ** 2
                stats["energy"] += 1
        old, x, s, D = H * s, x1, s1, H * D
    return F(x, D), F(s, D)


def physical(a, b, x, s):
    y1 = min(F(1), x + b * s)
    return min(y1, a * s), 1 - y1


if __name__ == "__main__":
    counts = Counter()
    for A in range(1, 10):
        for B in range(1, 31):
            for x in range(11):
                for s in range(11 - x):
                    run(A, B, 10, x, s, 10, 36, counts)
    print(dict(sorted(counts.items())))
    assert counts["early increases"] and counts["active positive lower barrier"]
    extra = Counter()
    for H in (101, 10007):
        for A in (1, H - 1):
            for B in (1, 2, H - 1, H, H + A - 1, H + A, H + A + 1, H * 10):
                for x, s in ((0, 0), (1, 0), (0, 1), (1, 2), (2, 1), (0, 3), (3, 0)):
                    run(A, B, H, x, s, 3, 80, extra)
    print("near edges", dict(sorted(extra.items())))
    # Exact neutral continuum and a stable branch above the transition.
    neutral = stable = cycle = 0
    for A in range(1, 10):
        a = F(A, 10)
        height = 1 / (1 + a)
        for j in range(13):
            p = height * F(j, 12)
            t = height - p
            z = (a * p, t)
            assert physical(a, 1 + a, *z) == (a * t, p)
            assert physical(a, 1 + a, a * t, p) == z
            neutral += 1
        lam = F(2)
        rho = a / lam
        b = lam + rho
        c = 1 / (1 + b + a)
        for sign in (-1, 1):
            p = c + sign * c / 4
            for j in range(32):
                t = c - rho * (p - c)
                assert physical(a, b, a * p, t) == (a * t, c - rho * (t - c))
                p = t
                stable += 1
        for sign in (-1, 1):
            t = height + sign * min(1 - height, height - 1 / b) / 2
            for j in range(32):
                assert t != height and physical(a, b, 0, t) == (a * t, 0)
                assert physical(a, b, a * t, 0) == (0, 1 - a * t)
                t = 1 - a * t
                cycle += 1
    print(
        "neutral two-step tests",
        neutral,
        "stable updates",
        stable,
        "converging nonexact pairs",
        cycle,
    )
