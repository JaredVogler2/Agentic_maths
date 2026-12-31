"""Rational bounds for the dynamic range required to approximate strict priority."""

from fractions import Fraction as F
from itertools import combinations
from mpmath import mp
from sharing import system, solve


def limiting(mu, rho, h, blocks):
    n = len(rho)
    I = range(n)
    level = [next(k for k, b in enumerate(blocks) if i in b) for i in I]
    A = [[F(i == j) for j in I] for i in I]
    t = [m * x for m, x in zip(mu, h)]
    for i in I:
        for j in I:
            prob = (
                t[j] / (t[i] + t[j]) if level[i] == level[j] else F(level[j] < level[i])
            )
            A[i][i] -= rho[j] * prob
            A[i][j] -= rho[j] * prob
    return [r[0] for r in solve(A, [[1 / x] for x in mu])]


def cut(T, rho, mu, S):
    return (1 - sum(rho[i] for i in S)) * sum(rho[i] * T[i] for i in S) - sum(
        rho[i] / mu[i] for i in S
    )


def num(x):
    return mp.mpf(x.numerator) / x.denominator


def discover(mu, rho, T, initial):
    # Log-score Newton solve with one coordinate fixed. This step proposes
    # finite rational weights; the forward and lower-bound tests are exact.
    n = len(T)
    d = [num(rho[i] * ((1 - rho[i]) * T[i] - 1 / mu[i])) for i in range(n)]
    w = [[num(rho[i] * rho[j] * (T[i] + T[j])) for j in range(n)] for i in range(n)]
    x = [-mp.log(num(m * v)) for m, v in zip(mu, initial)]
    for _ in range(30):
        grad = mp.matrix([-d[i] for i in range(n - 1)])
        A = mp.zeros(n - 1)
        for i in range(n - 1):
            for j in range(n):
                if i == j:
                    continue
                p = 1 / (1 + mp.exp(x[j] - x[i]))
                grad[i] += w[i][j] * p
                val = w[i][j] * p * (1 - p)
                A[i, i] += val
                if j < n - 1:
                    A[i, j] -= val
        if max(map(abs, grad)) < mp.mpf("1e-49"):
            return [F(mp.nstr(mp.exp(-z) / num(m), 29)) for z, m in zip(x, mu)]
        move = mp.lu_solve(A, grad)
        assert max(map(abs, move)) < 3
        for i in range(n - 1):
            x[i] -= move[i]
    raise ArithmeticError("weight solve")


def trial(m, blocks, h, mu, rho):
    T = limiting(mu, rho, h, blocks)
    q = len(blocks)
    edges = []
    limits = []
    prefixes = []
    S = []
    for a, b in zip(blocks, blocks[1:]):
        S = S + a
        prefixes.append(tuple(sorted(S)))
        k = sum(
            rho[i] * rho[j] * (T[i] + T[j]) * mu[j] * h[j] / (mu[i] * h[i])
            for i in a
            for j in b
        )
        edges.append(k)
        p = sum(rho[i] for i in S)
        limits.append(p * (1 - p))
    cnt = 0
    for length in range(1, m + 1):
        for subset in combinations(range(m), length):
            slack = cut(T, rho, mu, subset)
            assert (slack == 0) == (length == m or subset in prefixes)
            assert slack >= 0
            cnt += 1
    print(
        "levels", q, "classes", m, "checked cuts", cnt, "target", ",".join(map(str, T))
    )
    lead = max(h[i] for i in blocks[0]) / min(h[i] for i in blocks[-1])
    for k, u in zip(edges, limits):
        lead *= k / u
    print("predicted constant", lead)
    for scale in [1000, 10000, 1000000, 100000000]:
        e = F(1, scale)
        e0 = e * (1 - e)
        shift = [e0 for i in range(m)]
        rest = sum(rho[i] for i in blocks[-1])
        for i in blocks[-1]:
            shift[i] = -e0 * (sum(rho) - rest) / rest
        target = [a + b for a, b in zip(T, shift)]
        assert cut(target, rho, mu, range(m)) == 0
        init = [0] * m
        a = F(1)
        for s, block in enumerate(blocks):
            for i in block:
                init[i] = a * h[i]
            if s < q - 1:
                a *= e0 * limits[s] / edges[s]
        g = discover(mu, rho, target, init)
        _, proposal = system(mu, [w * v for w, v in zip(g, mu)], rho)
        assert max(abs(t - u) for t, u in zip(proposal, target)) < F(1, 10**25)
        assert all(t <= u + e for t, u in zip(proposal, T))
        R = max(g) / min(g)
        const = R * e ** (q - 1)
        assert abs(const / lead - 1) < e * 500
        if m == q:
            lower = F(1)
            for i in range(m - 1):
                j = i + 1
                floor = (
                    (
                        T[i]
                        + T[j]
                        - e * ((sum(rho) / rho[i] - 1) + (sum(rho) / rho[j] - 1))
                    )
                    * rho[i]
                    * rho[j]
                )
                lower *= mu[j] / mu[i] * (floor / (e * limits[i]) - 1)
            assert 0 < lower < R
            assert lower / R > 1 - 500 * e
            print(
                "tolerance",
                e,
                "range at least",
                lower // 1,
                "at most",
                -((-R) // 1),
                "scaled feasible",
                f"{float(const):.10f}",
            )
        else:
            print("tolerance", e, "scaled feasible", f"{float(const):.10f}")
        # For each target, report a feasible rational design for reuse.
        if scale == 1000000:
            print("weights", ",".join(map(str, g)))


if __name__ == "__main__":
    mp.dps = 70
    trial(4, [[0], [1], [2], [3]], [F(1)] * 4, [F(1)] * 4, [F(1, 8)] * 4)
    trial(
        4,
        [[0], [1, 2], [3]],
        list(map(F, [1, 2, 1, 1])),
        list(map(F, [3, 2, 4, 1])),
        [F(1, 8)] * 4,
    )
    trial(
        6,
        [[0, 2], [4], [1], [3, 5]],
        list(map(F, [1, 1, 3, 2, 4, 1])),
        list(map(F, [1, 4, 3, 5, 2, 3])),
        [F(a, 25) for a in [2, 3, 1, 4, 2, 4]],
    )
