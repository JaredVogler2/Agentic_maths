"""Exact checks of the decomposition and the change of weights in Notes 9C and 9D."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from random import Random

zero = (F(0), F(0))


def minus(x, y):
    return (x[0] - y[0], x[1] - y[1])


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def scale(x, q):
    return (q * x[0], q * x[1])


def norm(x):
    return sum(map(abs, x))


def turn(a, b, k=F(1)):
    h = add(a, b)
    u, v = h[0], -h[1]
    if min(u, v) == 0:
        return zero
    assert 2 * u * v <= k * (u * u + v * v) and 0 < k <= 1
    if u < v:
        g = (u - k * u * u / (2 * v), -k * u / 2)
    else:
        g = (k * v / 2, -v + k * v * v / (2 * u))
    assert (
        g[0] / u - g[1] / v == 1 and 0 <= g[0] <= k * v / 2 and 0 <= -g[1] <= k * u / 2
    )
    return g


def split(a, b):
    # Direct two by two solve on the two edge pieces, in the original order.
    w = add(a, b)
    if not w[0] or not w[1]:
        return [(F(1), F(1), w)]
    assert w[0] * w[1] < 0
    d = a[0] * b[1] - a[1] * b[0]
    ta, tb = w[0] * b[1] / d, -w[0] * a[1] / d
    assert 0 <= ta <= 1 and 0 <= tb <= 1
    return [(ta, tb, (w[0], F(0))), (1 - ta, 1 - tb, (F(0), w[1]))]


def path(masses, gain=F(1)):
    s = (
        [zero]
        + [(F(a), F(0)) if i % 2 == 0 else (F(0), -F(a)) for i, a in enumerate(masses)]
        + [zero]
    )
    z = [minus(v, u) for u, v in zip(s, s[1:])]
    g = [turn(u, v, gain) for u, v in zip(s, s[1:])]
    n = len(masses)
    groups = []
    openparts = [[], []]

    def cover(part):
        h = zero
        for j, q in part:
            assert q >= 0
            h = add(h, scale(z[j], q))
        return h

    for i in range(n):
        a, b = minus(s[i + 1], g[i]), minus(g[i + 1], s[i + 1])
        for u, v, w in split(a, b):
            pair = [
                (i, u * norm(a) / norm(z[i])),
                (i + 1, v * norm(b) / norm(z[i + 1])),
            ]
            assert cover(pair) == w
            if w == zero:
                groups.append(pair)
                continue
            idx = int(w[0] == 0)
            demand = w[idx] * (-1) ** idx
            if demand > 0:
                openparts[idx].append((demand, pair))
            else:
                rem = -demand
                while rem:
                    amt, src = openparts[idx].pop()
                    q = min(rem, amt)
                    group = [(j, t * q / amt) for j, t in src] + [
                        (j, t * q / -demand) for j, t in pair
                    ]
                    groups.append(group)
                    if q < amt:
                        openparts[idx].append(
                            (amt - q, [(j, t * (amt - q) / amt) for j, t in src])
                        )
                    rem -= q
    assert not any(openparts)
    usage = Counter()
    cut = [F(0)] * n
    for block in groups:
        assert cover(block) == zero and len(block) <= 4
        coeff = Counter()
        for i, w in block:
            usage[i] += w
            coeff[i] += w
        h = zero
        for i in range(n):
            if coeff[i]:
                h = add(h, scale(z[i], coeff[i]))
            cut[i] += norm(h)
    assert all(usage[i] == 1 for i in range(n + 1))
    assert all(m <= v <= (1 + gain) * m for m, v in zip(masses, cut))
    return len(groups), max(t / m for m, t in zip(masses, cut))


def traverse(rng, base):
    # Rows have unit multipliers. Their normal components are incident plan totals.
    n = 3
    A = [
        [F(rng.randrange(1, 9), rng.randrange(1, 5)) for _ in range(n)]
        for _ in range(n)
    ]
    B = [
        [F(rng.randrange(1, 9), rng.randrange(1, 5)) for _ in range(n)]
        for _ in range(n)
    ]
    # Rows i on the positive side, n+j on the negative side. Plan B is reversed.
    plans = [
        {(i, n + j): A[i][j] for i, j in product(range(n), repeat=2)},
        {(n + j, i): B[j][i] for i, j in product(range(n), repeat=2)},
    ]
    v = []
    for i in range(2 * n):
        v.append(
            tuple(
                sum(z for (k, l), z in p.items() if i in (k, l)) * (-1 if i >= n else 1)
                for p in plans
            )
        )
    px = max(norm(w) for w in v)
    assert px > 0
    M = sum(plans[0].values())
    weights = {(k, l): z / M for (k, l), z in plans[0].items()}
    agg = Counter()
    total = Counter()
    count = 0

    def extend(seq, aa, prob):
        nonlocal count
        i = len(aa)
        h = seq[-1]
        j = (i - 1) % 2
        total[i, seq[-2], h] += prob * aa[-1]
        if i == 5:
            count += 1
            if base or count % 79 == 0:
                path(aa)
            return
        k = 1 - j
        height = aa[-1] / abs(v[h][j])
        agg[h] += prob * height
        mass = height * abs(v[h][k])
        prev = (aa[-1], 0) if j == 0 else (0, -aa[-1])
        nxt = (mass, 0) if k == 0 else (0, -mass)
        assert minus(nxt, prev) == scale(v[h], height)
        for (a, b), w in plans[k].items():
            if a == h:
                extend(seq + [b], aa + [mass], prob * w / abs(v[h][k]))

    for (a, b), prob in weights.items():
        extend([a, b], [M], prob)
    for i in range(1, 6):
        assert {(k, l): total[i, k, l] for k, l in plans[(i - 1) % 2]} == plans[
            (i - 1) % 2
        ]
    assert all(agg[i] == 2 for i in range(2 * n))
    return count


if __name__ == "__main__":
    rng = Random(839517)
    patterns = groups = cuts = 0
    worst = 0

    def check(a):
        global patterns, groups, cuts, worst
        k, r = path(a)
        patterns += 1
        cuts += len(a)
        groups += k
        worst = max(worst, r)

    for n in range(1, 8):
        for nums in product([F(1, 37), F(1), F(37)], repeat=n):
            check(nums)
    for n in range(8, 33):
        for _ in range(6):
            check([F(rng.randrange(1, 1000), rng.randrange(1, 1000)) for _ in range(n)])
    print("paths, balanced groups, cuts, max ratio", patterns, groups, cuts, worst)
    assert worst == 2
    count = sum(traverse(rng, i == 0) for i in range(6))
    print("all five-edge traversals over six pairs of transport plans", count)
