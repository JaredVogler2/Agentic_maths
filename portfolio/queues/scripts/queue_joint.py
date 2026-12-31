"""A common, equal-cap data set testing the three upper comparisons in (10)-(12).
The all-horizon proof uses only the inequalities checked in constants(). A separate
integer workload computation verifies signs at selected horizons, including the
subtle comparison at step two.
"""

from fractions import Fraction as F
from math import factorial, lcm
from collections import Counter
from itertools import product


def moment(p, k):
    return sum(x**k * w for x, w in p.items())


half = F(1, 2)
top = F(3, 2)
A = {0: F(1, 4), 1: F(3, 4)}
S = {half: F(7, 8), top: F(1, 8)}


def split(law, x, t, restore):
    h = next(k for k in law if k != x)
    p = law[x]
    y = {
        x + s * t: p * (h - x) / (2 * (h - x - s * t)) if restore else p / 2
        for s in [-1, 1]
    }
    y[h] = 1 - sum(y.values())
    assert min(y.values()) > 0 and 0 <= min(y) < max(y) <= top
    if restore:
        assert [moment(y, k) for k in range(3)] == [moment(law, k) for k in range(3)]
    return y


def transport(p, q):
    points = sorted(set(p) | set(q))
    return sum(
        (b - a)
        * abs(
            sum(t for x, t in p.items() if x <= a)
            - sum(t for x, t in q.items() if x <= a)
        )
        for a, b in zip(points, points[1:])
    )


def plus2(a, s):
    return (
        sum(
            p * q * u * v * max(0, x + y - z - w)
            for (x, p), (y, q), (z, u), (w, v) in product(
                s.items(), s.items(), a.items(), a.items()
            )
        )
        / 2
    )


def constants():
    assert moment(A, 1) == moment(A, 2) == F(3, 4)
    assert moment(S, 1) == F(5, 8) and moment(S, 2) == F(1, 2)
    assert moment(A, 1) * top > moment(A, 2) and moment(S, 1) * top > moment(S, 2)
    assert moment(S, 1) - moment(A, 1) == F(-1, 8)
    assert 2 * F(7, 8) ** 2 * F(1, 4) * F(3, 4) / 4 == F(147, 2048)
    theta = F(1, 16)
    e = 1 / (1 - theta * top)
    assert e < 2 and 1 - theta / 8 + (top * theta) ** 2 * e / 2 < F(511, 512)
    for j in [3, 4, 10, 32, 64, 160]:
        t = F(1, 2**j)
        for g, x in ((S, half), (A, 1)):
            exact = split(g, x, t, True)
            fair = split(g, x, t, False)
            assert transport(exact, fair) < 3 * t * t
            assert plus2(A if g == S else fair, S if g == A else fair) - plus2(
                A, S
            ) >= t * F(147, 2048)
    ratios = []
    for k in range(1, 21):
        gain = k * F(147, 2048) * t * top ** (k - 1) / 32
        cost = 6 * t * t * factorial(k) * 16 ** (k - 1) * 512**2
        assert gain > cost
        ratios.append(gain / cost)
    print(
        "common cap",
        top,
        "load",
        moment(S, 1) / moment(A, 1),
        "t=2^-160, k=1..20, least gain-to-cost factor exceeds",
        int(min(ratios)),
    )


def exact(a, s, N, K):
    d = lcm(*(x.denominator if isinstance(x, F) else 1 for x in set(a) | set(s)))
    div = lcm(*((p * q).denominator for p in a.values() for q in s.values()))
    w = {0: 1}
    rows = []
    for i in range(1, N + 1):
        nxt = Counter()
        for z, ct in w.items():
            for u, p in a.items():
                for v, q in s.items():
                    amount = div * p * q
                    assert amount.denominator == 1
                    nxt[max(0, z + int((v - u) * d))] += ct * amount.numerator
        w = nxt
        assert sum(w.values()) == div**i
        rows.append(
            [
                F(sum(x**k * p for x, p in w.items()), div**i * d**k)
                for k in range(1, K + 1)
            ]
        )
    return rows


def check():
    n, k = 9, 20
    base = exact(A, S, n, k)
    for m in [6, 24, 160]:
        t = F(1, 2**m)
        for a, s in [(split(A, 1, t, True), S), (A, split(S, half, t, True))]:
            alt = exact(a, s, n, k)
            delta = [[x - y for x, y in zip(v, u)] for v, u in zip(alt, base)]
            assert all(y <= 0 for y in delta[0][1:])
            positives = [sum(y > 0 for y in row[1:]) for row in delta]
            if m == 160:
                assert all(y > 0 for row in delta[2:] for y in row)
                assert all(y <= 0 for y in delta[1][1:])
            print(
                "t=2^-" + str(m),
                "arrival" if s == S else "service",
                "reversed orders 2..20 by step",
                positives,
            )


if __name__ == "__main__":
    constants()
    check()
