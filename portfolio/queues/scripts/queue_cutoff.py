"""Audit the proof of Note 5B with exact finite walks and formal moments.
This exercises coefficientwise inequalities. No finite test establishes
a cutoff for every competitor in a moment class.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb


def mix(g, h, x):
    return {i: (1 - x) * g.get(i, F(0)) + x * h.get(i, F(0)) for i in set(g) | set(h)}


def moment(g, j):
    return sum(v**j * p for v, p in g.items())


def conv(g, h, positive=False):
    row = Counter()
    for a, p in g.items():
        for b, q in h.items():
            z = a + b
            row[max(0, z) if positive else z] += p * q
    assert sum(row.values()) == 1
    return dict(row)


def vertices():
    laws = set()
    for trip in combinations(range(7), 3):
        weights = []
        for i in trip:
            j, k = set(trip) - {i}
            w = F(12 - 3 * (j + k) + j * k, (i - j) * (i - k))
            if w:
                weights.append((i, w))
        if all(t > 0 for _, t in weights):
            g = dict(weights)
            assert [moment(g, s) for s in range(3)] == [1, 3, 12]
            laws.add(tuple(weights))
    return [dict(z) for z in sorted(laws)]


def partial(g, N, K):
    walk = ref = {0: F(1)}
    power = [[F(0)] * (K + 1)]
    exact = [[F(1)] + [F(0)] * K]
    sums = [walk]
    for m in range(1, N + 1):
        walk = conv(walk, g)
        ref = conv(ref, g, True)
        sums.append(walk)
        power.append(
            [F(0)]
            + [
                sum(p * max(0, x) ** j for x, p in walk.items()) / m
                for j in range(1, K + 1)
            ]
        )
        exact.append([moment(ref, j) for j in range(K + 1)])
    assert exact == formal(power, N, K)
    return power, exact, sums


def formal(C, N, K):
    # Differentiate the exponential with respect to the moment variable.
    M = [[F(1)] + [F(0)] * K for _ in range(N + 1)]
    for k in range(1, K + 1):
        for n in range(1, N + 1):
            M[n][k] = sum(
                comb(k - 1, j - 1) * C[m][j] * M[n - m][k - j]
                for m in range(1, n + 1)
                for j in range(1, k + 1)
            )
            assert M[n][k] >= M[n - 1][k]
    return M


def check(P, Q, R, upper, h, B, a, N, K):
    assert all(moment(P, i) == moment(Q, i) for i in range(3))
    d = moment(Q, 3) - moment(P, 3)
    assert d > 0
    X = conv(P, R)
    Y = conv(Q, R)
    assert moment(X, 1) < 0
    lo, mp, T = partial(X, N, K)
    hi, mq, _ = partial(Y, N, K)
    L = [[min(x, y) for x, y in zip(cp, cq)] for cp, cq in zip(lo, hi)]
    ml = formal(L, N, K)
    D = sum(max(0, lo[m][1] - hi[m][1]) for m in range(1, N + 1))
    H = B if upper else h
    p = sum(q for v, q in R.items() if v + H >= 4 * a)
    assert a > 0 and 4 * a < H and p > 0 and D <= a, (a, D, upper, P, Q)
    t = min(a / h, F(1, 2))
    c = a**3 / (2 * B**3) if upper else t * t / 2 - t**3 / 3
    counts = Counter()
    for m in range(1, N + 1):
        if lo[m][1] > hi[m][1]:
            counts["adverse first coefficients"] += 1
        for j in range(2, K + 1):
            diff = hi[m][j] - lo[m][j]
            assert diff >= 0
            if j >= 3:
                rhs = (
                    p
                    * c
                    * d
                    * j
                    * (j - 1)
                    * (j - 2)
                    * sum(
                        z * (v + 2 * a) ** (j - 3)
                        for v, z in T[m - 1].items()
                        if v >= 0
                    )
                    / m
                )
                assert diff >= rhs
                counts["Q3 coefficient tests"] += 1
        for k in range(1, K + 1):
            assert F(0) <= mp[m][k] - ml[m][k] <= k * D * mp[m - 1][k - 1]
            assert mp[m][k] <= sum(
                comb(k, i) * D ** (k - i) * ml[m][i] for i in range(k + 1)
            )
            gain = sum(
                comb(k, j) * (hi[z][j] - lo[z][j]) * ml[m - z][k - j]
                for z in range(1, m + 1)
                for j in range(2, k + 1)
            )
            assert gain <= mq[m][k] - ml[m][k]
            counts["formal comparisons"] += 1
            if k >= 4:
                s = k - 3
                total = 0
                for z in range(1, m + 1):
                    for v, q in T[z - 1].items():
                        if v >= 0:
                            total += (
                                q
                                * sum(
                                    comb(s, i) * (v + a) ** (s - i) * mp[m - z][i]
                                    for i in range(s + 1)
                                )
                                / z
                            )
                assert gain >= p * c * d * k * (k - 1) * (k - 2) * total
                assert (
                    mq[m][k] - mp[m][k]
                    >= p * c * d * k * (k - 1) * (k - 2) * total
                    - k * D * mp[m - 1][k - 1]
                )
                counts["Q4 comparisons"] += 1
            if k >= 2 and mq[m][k] < mp[m][k]:
                counts["adverse raw moments"] += 1
    return counts


if __name__ == "__main__":
    laws = vertices()
    print("lattice vertices", len(laws))
    for upper in [False, True]:
        H = 2 if upper else 4
        ref = {2: F(3, 4), 6: F(1, 4)} if upper else {0: F(1, 4), 4: F(3, 4)}
        counts = Counter()
        for R in [{-2: F(1, 4), -4: F(3, 4)}, {-3: F(2, 3), -5: F(1, 3)}]:
            for g in laws:
                if g == ref:
                    continue
                low, high = (g, ref) if upper else (ref, g)
                mid = mix(low, high, F(1, 2))
                for P, Q in [(low, mid), (mid, high)]:
                    counts.update(check(P, Q, R, upper, H, 6, F(1, 5), 6, 9))
        # Add one close perturbation, including a known reversal on each side.
        # Lower case: Y=1-Z, R=S-2 for the lower example in Note 4.
        S = {0: F(3, 4), 1: F(1, 4)}
        if not upper:
            t = -F(1, 10000)
            eta = F(1, 1000)
            h = (1 - t) / (1 - 2 * t)
            p = (h - F(1, 2)) / (h - t)
            law = {1 - t: p, 1 - h: 1 - p}
            P, Q = {0: F(1, 2), 1: F(1, 2)}, law
            r = {y - 1 - eta: w for y, w in S.items()}
            a = F(1, 8)
            H = 1
        else:
            t = F(1, 100)
            p = 1 / (4 * (1 - t))
            q = 1 / (4 * (1 + t))
            P, Q = {1 + t: p, 1 - t: q, 2: 1 - p - q}, {1: F(1, 2), 2: F(1, 2)}
            r = {y - 2: w for y, w in S.items()}
            a = F(1, 8)
            H = 1
        other = check(P, Q, r, upper, H, 2, a, 5, 8)
        assert (
            other["adverse first coefficients"] > 0 and other["adverse raw moments"] > 0
        )
        counts.update(other)
        print("upper" if upper else "lower", dict(sorted(counts.items())))
