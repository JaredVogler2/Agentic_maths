"""Check finite cylinders, delays and empirical measures on the critical line."""

from fractions import Fraction as F
from collections import defaultdict
from random import Random
from math import pi, isqrt


def transition(l, j):
    if l == j:
        return F(1, j + 1)
    return F(2 * l, j * j - 1) if j > l else F(0)


def cylinders(bound=15, levels=5):
    # Track the inverse map from the current remainder to the initial d.
    # At every node verify both image endpoints and conditional probabilities.
    count = 0

    def visit(l, a, b, depth):
        nonlocal count
        assert 0 <= min(a, a + b / l) < max(a, a + b / l) <= 1
        if depth == levels:
            return
        parts = defaultdict(F)
        for j in range(l, bound + 1, 2):
            for ell, sgn in [(j + 1, 1), (j - 1, -1)]:
                if sgn < 0 and j == l:
                    continue
                start = a + b / ell
                scale = sgn * b / ell
                x, y = (start - a) / b, (start + scale / j - a) / b
                assert x == F(1, ell) and y == F(1, j)
                assert min(x, y) > 0 and max(x, y) <= F(1, l)
                mass = abs(scale) / j
                parts[j] += mass / (abs(b) / l)
                d = x + (y - x) * F(5, 17)
                assert abs(ell * d - 1) == F(5, 17 * j)
                assert j + 2 == ell + (1 if ell * d > 1 else 3)
                count += 1
                visit(j, start, scale, depth + 1)
        assert all(value == transition(l, j) for j, value in parts.items())
        assert sum(parts.values()) + F(l, bound + 1) == 1

    visit(1, F(0), F(1), 0)
    print("signed cylinder checks", count)


def visits():
    total = F(0)
    acc = F(0)
    for j in range(1, 2002, 2):
        v = (1 if j == 1 else 2 * total / (j * j - 1)) / (1 - transition(j, j))
        assert v == F(2, j)
        total += j * v
        acc += v / (2 * j)
        assert total == j + 1
    assert 0 < pi * pi / 8 - float(acc) < 0.00025
    print("visit identities", 1001, "predicted mean delay %.9f" % ((pi * pi - 4) / 32))


def sample(n=40000, steps=32):
    # A fixed integer grid to illustrate the finite sums. This is not
    # an assertion of an exact continuous initial distribution.
    rng = Random(318601)
    q = 1 << 4096
    loss = 0
    long = 0
    for _ in range(n):
        p = rng.getrandbits(4096)
        c = 0
        last = 1
        for i in range(steps):
            el = 2 * ((q + p) // (2 * p))
            s = el * p - q
            l = el - 1 if s > 0 else el + 1
            assert l >= last
            p = abs(s)
            assert 0 < p * l < q
            c += p
            last = l
        loss += c
        long += int(c > 5 * q)
    print(
        "sample paths",
        n,
        "mean delay %.7f" % (loss / (4 * n * q)),
        "delays above 1.25",
        long,
    )
    assert abs(loss / (4 * n * q) - (pi * pi - 4) / 32) < 0.01


def make_example(depth):
    # L_i = 1+2^(2^i). Terminal zero gives an exact rational truncation.
    a = [F(0)]
    for j in range(depth, 0, -1):
        a.append((1 - a[-1]) / (2 ** (2**j)))
    return list(reversed(a))


def moments(d, m):
    # First m pairs, each containing two durations.
    A = m * (m + 1) // 2
    B = m * (m + 1) * (2 * m + 1) // 6
    return m * (1 + d) / 2, m * (1 + d) ** 2 / 4 - (1 + d) * A * d + 2 * B * d * d


def records(depth):
    seq = make_example(depth)
    count = 0
    tot = second = F(0)
    for i, d in enumerate(seq[:-1], 1):
        ell = 2 ** (2**i)
        assert 1 - ell * d == seq[i]
        if i >= 3:
            for m in sorted(
                set([min(ell // 2, isqrt(ell * count) // 2), 3 * ell // 8, ell // 2])
            ):
                a, b = moments(d, m)
                n = count + 2 * m
                mu = (tot + a) / n
                var = (second + b) / n - mu * mu
                yield n, mu, var
        a, b = moments(d, ell // 2)
        last = 1 - ell * d / 2
        tot += a + last
        second += b + last * last
        count += ell + 3
        assert 4 * tot - count == sum(seq[1 : i + 1])


def direct(depth, N):
    # Physical three-worker suffix-minimum map, no section or digit search.
    d = make_example(depth)[0]
    scale = 2 * d.denominator
    x, y = 0, d.denominator + d.numerator
    s = sq = 0
    tests = {n: (mu, var) for n, mu, var in records(depth) if n <= N}
    assert len(tests) > 0
    for k in range(1, N + 1):
        wait = scale - y
        s += wait
        sq += wait * wait
        y = min(scale, x + 2 * wait)
        x = min(y, wait)
        if k in tests:
            mu = F(s, k * scale)
            assert (mu, F(sq, k * scale * scale) - mu * mu) == tests[k]
    print("exact prefix comparisons", len(tests), "over", N, "resets")


if __name__ == "__main__":
    cylinders()
    visits()
    sample()
    direct(7, 66000)
    v = list(records(7))
    for n, mu, var in v[-6:]:
        print("resets", n, "mean %.11f var %.10f" % (mu, var))
    assert abs(v[-3][-1] - F(1, 16)) < F(1, 1000000)
    assert abs(v[-2][-1] - F(1, 64)) < F(1, 1000000)
