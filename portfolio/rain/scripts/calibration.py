"""Exact paths and independent LP tests for long, essential drift records."""

from fractions import Fraction as F
from itertools import product
from scipy.optimize import linprog
import numpy as np


def instance(m, eta, tol):
    L = F(1, 10 * m)
    p = [[F(1), F(1)]]
    rows = []
    for j in range(m):
        new = p[-1][:]
        new[j % 2] += (-1) ** j * L
        p.append(new)
    for j in range(m + 1):
        v = [1, 1]
        if j == 0:
            v[1] = eta
        if j == m:
            v[m % 2] = eta
        factor = (1 + (-1) ** j * tol) / sum(a * b for a, b in zip(v, p[j]))
        rows.append([a * factor for a in v])
    return p, rows, L


def witness(p, L, eta, k):
    m = len(p) - 1
    b = eta / (1 - eta)
    d = L * (2 * b + int(k is not None)) / (m + 4 * b)
    a = b * (L - 2 * d)
    path = []
    for j, row in enumerate(p):
        s = a - j * d if k is None or j <= k else -a + (m - j) * d
        u = a - j * d if k is None or j < k else -a + (m - j) * d
        if j == 0:
            s = a / eta if k != 0 else u - d
        if j == m:
            u = -a / eta if k != m else s + d
        x, y = (u, -s) if j % 2 == 0 else (s, -u)
        path.append((row[0] + x, row[1] + y))
    return L - d, path


def certify(path, rows, tol, k, D):
    for j, (xy, row) in enumerate(zip(path, rows)):
        assert all(F(2, 3) <= x <= F(4, 3) for x in xy)
        assert all(z > 0 for z in row)
        if j != k:
            v = sum(x * z for x, z in zip(xy, row))
            assert v == 1 + (-1) ** j * tol
            assert abs(v - 1) <= tol
        if j:
            assert all(abs(x - y) <= D for x, y in zip(xy, path[j - 1]))


def lp(rows, tol, k):
    # Omit the deleted date completely. Use the actual elapsed times.
    times = [j for j in range(len(rows)) if j != k]
    n = len(times) * 2
    A = []
    B = []
    for i, r in enumerate(times):
        v = np.zeros(n + 1)
        v[2 * i : 2 * i + 2] = list(map(float, rows[r]))
        A.extend((v, -v))
        B.extend((1 + float(tol), -1 + float(tol)))
        if i:
            for h, sign in product([0, 1], [-1, 1]):
                v = np.zeros(n + 1)
                v[2 * i + h] = sign
                v[2 * (i - 1) + h] = -sign
                v[-1] = times[i - 1] - r
                A.append(v)
                B.append(0)
    ans = linprog(
        [0] * n + [1],
        A_ub=A,
        b_ub=B,
        bounds=[(2 / 3, 4 / 3)] * n + [(0, None)],
        method="highs-ds",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    assert ans.success
    return ans.fun


def main():
    paths = fits = tight = instances = 0
    for m, eta, tol in product(
        [4, 5, 6, 7, 8, 9, 11, 15, 20, 31, 50],
        [F(1, 100), F(1, 4), F(1, 2), F(9, 10), F(999, 1000)],
        [F(0), F(157, 1000), F(9, 10)],
    ):
        p, rows, L = instance(m, eta, tol)
        instances += 1
        D0 = None
        for k in [None, *range(m + 1)]:
            D, path = witness(p, L, eta, k)
            certify(path, rows, tol, k, D)
            if k is None:
                D0 = D
            else:
                assert D < D0
                assert D0 - D == L * (1 - eta) / (m * (1 - eta) + 4 * eta)
            paths += 1
            if m <= 11 or k in [None, 0, 1, m // 2, m - 1, m]:
                opt = lp(rows, tol, k)
                fits += 1
                assert opt <= float(D) + 1e-8
                if k is None or 2 <= k <= m - 2:
                    assert abs(opt - float(D)) < 1e-8
                    tight += 1
        if m in [5, 9, 31] and eta == F(1, 4) and tol == F(157, 1000):
            print("dates", m + 1, "full", D0, "worst proper subset", D)
    print(
        "instances",
        instances,
        "exact paths",
        paths,
        "numerical LPs",
        fits,
        "tight values checked",
        tight,
    )
    # At eta=1 all rows are parallel. Scalar feasibility is determined by pairs.
    for m in (5, 7, 9):
        p, rows, L = instance(m, F(1), F(0))
        full = lp(rows, 0, None)
        assert abs(full - float(L) / 2) < 1e-10
        assert abs(max(lp(rows, 0, k) for k in range(m + 1)) - full) < 1e-10
    print("parallel-direction controls passed at 6, 8 and 10 dates")


if __name__ == "__main__":
    main()
