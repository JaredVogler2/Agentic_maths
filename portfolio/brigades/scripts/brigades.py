"""Enumerate all speed-tie patterns and support necklaces. Check by forward resets."""

from fractions import Fraction as F
from itertools import accumulate, combinations
from math import prod
from collections import Counter


def forward(d, r):
    x = list(accumulate([0] + d))
    z = [min(x[j] + r[j] * d[-1] for j in range(i, len(r))) for i in range(len(r))]
    return [a - b for a, b in zip(z, [0] + z)]


def inverse(d, r):
    u = d[1:] + d[:1]
    S = [i for i, x in enumerate(u) if x]
    if u[-1]:
        u[-1] /= r[S[0]]
        for i, j in zip(S, S[1:]):
            u[i] += (r[i] - r[j]) * u[-1]
    assert sum(u) == 1 and min(u) >= 0 and forward(u, r) == d
    return u


def solve(A):
    A = [row[:] for row in A]
    N = len(A)
    det = 1
    for i in range(N):
        j = next(j for j in range(i, N) if A[j][i])
        if j != i:
            A[j], A[i] = A[i], A[j]
            det = -det
        p = A[i][i]
        det *= p
        A[i] = [x / p for x in A[i]]
        for j in range(N):
            if i != j and A[j][i]:
                A[j] = [x - A[j][i] * y for x, y in zip(A[j], A[i])]
    return det, [row[-1] for row in A]


def test(r, S):
    n = len(r)
    k = len(S)

    def turn(masses):
        d = [F(0)] * n
        for i, a in zip(S, masses):
            d[i] = a
        for _ in r:
            d = inverse(d, r)
        return [d[i] for i in S]

    # Interior probes suffice to recover the linear inverse without using boundary supports.
    cols = [turn([F(1 + (i == j), k + 1) for i in range(k)]) for j in range(k)]
    P = [[(k + 1) * x - sum(row) for x in row] for row in zip(*cols)]
    assert min(map(min, P)) >= 0 and all(sum(col) == 1 for col in zip(*P))
    gaps = [b - a for a, b in zip(S, S[1:] + [n + S[0]])]
    assert solve(P)[0] * prod(r[g - 1] for g in gaps) == 1
    reach = [{i for i in range(k) if P[i][j]} for j in range(k)]
    for a in range(k):
        for b in range(k):
            if a in reach[b]:
                reach[b] |= reach[a]
    if any(j not in reach[i] for j in range(k) for i in reach[j]):
        return "transient"
    classes = set(map(frozenset, reach))
    v = [0] * k
    for C in classes:
        A = [[P[i][j] - (i == j) for j in sorted(C)] + [0] for i in sorted(C)]
        A[-1] = [F(1)] * len(C) + [F(1, len(classes))]
        for j, u in zip(sorted(C), solve(A)[1]):
            v[j] = u
    assert min(v) > 0 and turn(v) == v
    if len(set(r)) == n:
        assert len(classes) == 1
    return "unique" if len(classes) == 1 else "family"


def canonical(S, n):
    return min(tuple(sorted((i + j) % n for i in S)) for j in range(n))


if __name__ == "__main__":
    for n in range(2, 10):
        c = Counter()
        ss = set(
            canonical(S, n) for k in range(1, n + 1) for S in combinations(range(n), k)
        )
        patterns = range(1 << (n - 1)) if n <= 7 else [0, 1, 2, (1 << (n - 1)) - 1]
        for mask in patterns:
            r = list(
                accumulate(
                    [F(1)] + [F(i + 1) if mask >> i & 1 else 0 for i in range(n - 1)]
                )
            )[::-1]
            for S in ss:
                c[test(r, list(S))] += 1
        print(n, len(ss), len(patterns), dict(c))
    # Full-dimensional random starts. Exact integer resets, no rounding.
    from random import Random

    rng = Random(497)
    r = [4, 3, 2, 1]
    counts = Counter()
    N = 50000
    for _ in range(N):
        u = [0] + sorted(rng.sample(range(1, 10**15), 3)) + [10**15]
        d = [x - y for x, y in zip(u[1:], u)]
        for i in range(25):
            if d.count(0) == 3:
                break
            counts[i] += 1
            d = forward(d, r)
    print(
        "Monte Carlo only, survival counts at 4m",
        [counts[i] for i in range(0, 25, 4)],
        "D=",
        min(r[i - 1] * r[-i - 1] for i in range(1, len(r))),
    )
