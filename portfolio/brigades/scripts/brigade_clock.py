"""Check physical time and throughput by direct product paths and integer resets."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import prod
from random import Random


def solve(a):
    n = len(a)
    q = [list(r) + [F(1)] for r in a]
    for i in range(n):
        j = next(j for j in range(i, n) if q[j][i])
        q[i], q[j] = q[j], q[i]
        q[i] = [v / q[i][i] for v in q[i]]
        for j in range(n):
            if i == j:
                continue
            t = q[j][i]
            q[j] = [x - t * y for x, y in zip(q[j], q[i])]
    return tuple(row[-1] for row in q)


@cache
def values(g, r):
    k = len(g)
    a = tuple(
        tuple(
            r[sum(g[i : j + 1] if i <= j else g[i:] + g[: j + 1]) - 1] for j in range(k)
        )
        for i in range(k)
    )
    u = solve(a)
    y = solve(tuple(zip(*a)))
    assert sum(y) == sum(u) and min(y) > 0 and min(u) > 0
    for row in a:
        assert sum(p * q for p, q in zip(row, u)) == 1
    if k == 2:
        h, l = [r[v - 1] for v in g]
        assert sum(u) == (h + l - 2) / (h * l - 1)
    return u


def test(g, r):
    n = len(r)
    times = values(g, r)
    duration = sum(times)
    assert duration == sum(values(g[::-1], r))
    assert (duration == 1) == (len(g) == 1)
    schedule = {sum(g[1 : i + 1]): v for i, v in enumerate(times)}

    def live(t):
        return sorted(n - ((j - t) % n) for j in schedule)

    def state(t):
        # Construct the position of the item started i-1 handoffs ago by adding
        # actual displacement at each positive event since then.
        x = [F(0)]
        for i in range(2, n + 1):
            total = F(0)
            for step in range(t - i + 1, t):
                if step % n not in schedule:
                    continue
                h = i + step - t
                j = next(j for j in live(step) if j >= h)
                total += r[j - 1] * schedule[step % n]
            x.append(total)
        return x

    x = state(0)
    for t in range(n):
        assert all(u <= v for u, v in zip(x, x[1:] + [1]))
        assert [i for i, (u, v) in enumerate(zip(x, x[1:] + [1]), 1) if u < v] == live(
            t
        )
        s = 1 - x[-1]
        assert s == schedule.get(t, 0)
        y = [x[i] + s * r[i] for i in range(n)]
        for i in range(n - 2, -1, -1):
            y[i] = min(y[i], y[i + 1])
        x = [F(0)] + y[:-1]
    assert x == state(0)
    for i in range(len(g)):
        if len(g) == 1:
            continue
        a = g[i:] + g[:i]
        merged = (a[0] + a[1],) + a[2:]
        assert sum(values(merged, r)) > duration
        assert prod(r[j - 1] for j in merged) < prod(r[j - 1] for j in g)
    return len(g) if len(g) > 1 else 0


def exhaustive():
    total = merges = 0
    for n in range(2, 10):
        for speeds in (
            tuple(range(n, 0, -1)),
            tuple(1 + (n - i) ** 2 for i in range(1, n + 1)),
        ):
            r = tuple(map(F, speeds))
            for j in range(n):
                for a in combinations(range(1, n), j):
                    g = tuple(y - x for x, y in zip((0,) + a, a + (n,)))
                    merges += test(g, r)
                    total += 1
    print("composition tests", total, "adjacent coarsenings", merges)
    r = (F(5), F(2), F(11, 10), F(1))
    assert sum(values((1, 3), r)) == F(41, 45) and sum(values((2, 2), r)) == F(2, 3)
    assert F(11, 2) ** 30 < 4**41 and F(11, 2) > 4
    r = (F(3), F(11, 10), F(1))
    assert sum(values((1, 2), r)) == F(21, 23)
    assert sum(values((1, 1, 1), r)) == F(10, 17)
    assert F(17, 7) < F(23, 6) and F(33, 10) > 3
    print(
        "distinct clock and reset bottlenecks, and a three-gap excess bottleneck, verified"
    )


def sample(r, expected):
    n = len(r)
    m = 100000
    unit = 10**15
    rng = Random(512001 + n)
    first = second = resets = 0
    for _ in range(m):
        x = [0] + sorted(rng.sample(range(1, unit), n - 1))
        elapsed = 0
        for t in range(120):
            if all(v == 0 or v == unit for v in x):
                break
            s = unit - x[-1]
            elapsed += s
            last = unit
            for i in range(n - 2, -1, -1):
                last = min(last, x[i] + s * r[i])
                x[i + 1] = last
        else:
            raise AssertionError("path took too long")
        first += elapsed
        second += elapsed**2
        resets += t
    mean = F(first, m * unit)
    variance = F(second, m * unit**2) - mean**2
    assert m * (mean - expected) ** 2 < 36 * variance
    print(
        "speeds",
        r,
        "clock mean",
        round(float(mean), 7),
        "target",
        round(float(expected), 7),
        "sample resets",
        resets / m,
    )


if __name__ == "__main__":
    exhaustive()
    sample((3, 2, 1), F(181, 210))
    sample((4, 3, 2, 1), F(15170766971023, 20188763115612))
