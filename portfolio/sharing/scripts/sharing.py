"""Exact audit of cut monotonicity for exponential discriminatory sharing."""

from fractions import Fraction as F
from random import Random
from collections import Counter


def solve(matrix, rhs):
    # Eliminate on an augmented matrix, possibly with several right sides.
    A = [row + col for row, col in zip(matrix, rhs)]
    n = len(A)
    for k in range(n):
        assert A[k][k]
        A[k] = [z / A[k][k] for z in A[k]]
        for i in range(n):
            if i != k and A[i][k]:
                A[i] = [x - A[i][k] * y for x, y in zip(A[i], A[k])]
    return [r[n:] for r in A]


def system(mu, theta, rho):
    # Generator balance for the population in the original weight variables.
    g = [t / m for t, m in zip(theta, mu)]
    lam = [m * p for p, m in zip(rho, mu)]
    I = range(len(mu))
    A = [[F(i == j) for j in I] for i in I]
    for i in I:
        for j in I:
            a = lam[j] * g[j] / (g[i] * mu[i] + g[j] * mu[j])
            A[i][i] -= a
            A[i][j] -= a
    T = [r[0] for r in solve(A, [[1 / m] for m in mu])]
    return A, T


def check(mu, theta, rho, indices, stats):
    n = len(mu)
    I = range(n)
    assert sum(rho) < 1 and min(mu + rho + theta + indices) > 0
    assert all(x == sorted(x, reverse=True) for x in [mu, theta, indices])
    A, T = system(mu, theta, rho)
    assert min(T) > 0 and T == sorted(T)
    if any(theta[i] * mu[i + 1] < theta[i + 1] * mu[i] for i in range(n - 1)):
        stats["weights not ordered"] += 1
    cost = [r * s for r, s in zip(rho, indices)]
    p = [[theta[i] / (theta[i] + theta[j]) for j in I] for i in I]
    a = 1 - sum(rho)
    D = [a + sum(rho[j] * p[i][j] for j in I) for i in I]
    B = [[F(i == j) * D[i] - rho[j] * p[i][j] for j in I] for i in I]
    y = [z[0] for z in solve(B, [[u] for u in indices])]
    stats["adjoint inversions"] += int(y != sorted(y, reverse=True))
    for k in I:
        assert sum(rho[i] * y[i] * A[i][k] for i in I) == cost[k]
    deriv = []
    L = [[F(0) for _ in range(n - 1)] for i in I]
    for m in range(1, n):
        h = min(range(m), key=lambda i: y[i])
        N = [j for j in range(m, n) if y[j] > y[h]]
        P = [j for j in range(m, n) if y[j] < y[h]]
        b = sum(rho[j] * (1 - theta[j] / theta[h]) for j in N)
        debt = sum(rho[j] * theta[j] * (y[j] - y[h]) for j in N)
        gains = sum(rho[j] * theta[j] * (y[h] - y[j]) for j in P)
        assert (a + b) * debt <= b * gains
        stats["negative groups"] += bool(N)
        for i in range(m):
            assert sum(rho[j] * theta[j] * (y[i] - y[j]) for j in range(m, n)) >= 0
        d = F(0)
        for i in range(m):
            for j in range(m, n):
                c = p[i][j] * p[j][i] * (T[i] + T[j])
                d += c * rho[i] * rho[j] * (y[i] - y[j])
        assert d >= 0 and (d == 0) == (indices[0] == indices[-1])
        deriv.append(d)
        # Differentiate the original system by quotient rule, holding the RHS fixed.
        for i in I:
            for j in I:
                dn = theta[j] * (j >= m)
                dd = theta[i] * (i >= m) + dn
                z = theta[i] + theta[j]
                L[i][m - 1] += (
                    rho[j] * (T[i] + T[j]) * (dn * z - theta[j] * dd) / (z * z)
                )
        stats["cuts"] += 1
    direct = solve(A, L)
    for m, d in enumerate(deriv):
        assert sum(cost[i] * direct[i][m] for i in I) == d
    # Multiply all priority ratios at once by a nontrivial rational factor.
    alt = [t * F(3, 2) ** (n - 1 - i) for i, t in enumerate(theta)]
    _, U = system(mu, alt, rho)
    change = sum(c * (t - u) for c, t, u in zip(cost, T, U))
    assert change >= 0 and (change == 0) == (indices[0] == indices[-1])
    stats["systems"] += 1
    return y, deriv


if __name__ == "__main__":
    rng = Random(670318)
    counts = Counter()
    mu = list(map(F, [2, 2, 1]))
    y, d = check(mu, list(map(F, [4, 2, 1])), [F(1, 4)] * 3, mu, counts)
    assert y[0] < y[1]
    print("inversion", *y, "cut derivatives", *d)
    for n, cases in [
        (2, 100),
        (3, 130),
        (4, 110),
        (5, 70),
        (6, 60),
        (7, 40),
        (8, 40),
        (10, 20),
        (12, 10),
        (16, 4),
        (24, 2),
    ]:
        for k in range(cases):

            def ordered(R):
                return sorted((F(rng.choice(R)) for _ in range(n)), reverse=True)

            mu = ordered([1, 2, 3, 8, 25, 75])
            theta = ordered([1, 2, 4, 10, 30, 55, 500, 1000])
            if k % 3 == 1:
                theta = [x * y for x, y in zip(theta, mu)]
            if k % 9 == 0:
                theta = [F(3)] * n
            if k % 15 == 1:
                mu = [F(7)] * n
            indices = mu if k % 2 == 0 else ordered([1, 2, 4, 8, 50])
            weights = [rng.randint(1, 60) for _ in range(n)]
            load = rng.choice([F(1, 25), F(2, 3), F(99, 100), F(999999, 1000000)])
            rho = [load * w / sum(weights) for w in weights]
            check(mu, theta, rho, indices, counts)
    print(dict(sorted(counts.items())))
