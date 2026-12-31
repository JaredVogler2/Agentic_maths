"""Independent numerical challenge to the factor and lower examples in Note 9D.

The path LP uses drift variables in original rectangular coordinates, both
sides of each scaled strip, and only consecutive differences. A second family
uses every distance on random tree metrics, including changes of dominant axis.
"""

from itertools import combinations
from random import Random
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


def minimum(rows, date, idx, tree=False):
    n = len(idx)
    rr = []
    cc = []
    vv = []
    rhs = []

    def add(points, r):
        for k, val in points:
            rr.append(len(rhs))
            cc.append(k)
            vv.append(val)
        rhs.append(float(r))

    for i, node in enumerate(idx):
        for p, q, lo, hi in rows[node]:
            add([(2 * i, p), (2 * i + 1, q)], hi)
            add([(2 * i, -p), (2 * i + 1, -q)], -lo)
    for i, j in combinations(range(n), 2):
        if not tree and j > i + 1:
            continue
        dist = date[idx[i], idx[j]] if tree else date[idx[j]] - date[idx[i]]
        for h in range(2):
            for sign in (-1, 1):
                add([(2 * i + h, sign), (2 * j + h, -sign), (2 * n, -dist)], 0)
    mat = coo_matrix((vv, (rr, cc)), shape=(len(rhs), 2 * n + 1)).tocsr()
    sol = linprog(
        [0.0] * (2 * n) + [1.0],
        mat,
        rhs,
        bounds=[(2 / 3, 4 / 3)] * (2 * n) + [(0, None)],
        method="highs",
        options={
            "primal_feasibility_tolerance": 1.0e-9,
            "dual_feasibility_tolerance": 1.0e-9,
        },
    )
    assert sol.success and max(mat @ sol.x - rhs) < 1.0e-8
    return sol.fun


def design(c, a, b, m, tol):
    date = [0.0]
    for i in range(m):
        date.extend([date[-1] + 1, date[-1] + 1 + c])
    date.append(date[-1] + 1)
    T = date[-1]
    n = len(date)
    rows = []
    for j in range(n):
        if j == 0 or j == n - 1:
            p, q = a, b
            level = (p - q) * date[j]
            upper = (b > c * a) == (j == n - 1)
        else:
            p, q = 1, c
            level = (1 - c) * date[j] + (2 * c if j % 2 else 0)
            upper = j % 2 == 0
        k = (1 + tol * (1 if upper else -1)) / (p + q + level / (10 * T))
        rows.append([(p * k, q * k, 1 - tol, 1 + tol)])
    full = minimum(rows, date, range(n)) * 10 * T
    B = b / abs(b - c * a)
    lo = (m * (1 + c) ** 2 + 1 - 4 * B) / (m * (1 + c * c) + 1 + 8 * B)
    hi = (1 + c) ** 2 / (1 + c * c)
    assert full + 1.0e-6 >= lo
    assert full <= hi * (1 + 10 / T) + 1.0e-6
    if m == 3:
        local = max(minimum(rows, date, h) * 10 * T for h in combinations(range(n), 4))
        assert local <= full + 1.0e-6 and full <= hi * local + 1.0e-6
    return full


def tree_case(rng, n, c):
    metric = np.zeros((n, n))
    for i in range(1, n):
        j = rng.randrange(i)
        metric[i, :i] = metric[:i, i] = metric[j, :i] + rng.randrange(1, 15)
    obs = []
    for j in range(n):
        a, b = rng.uniform(0.7, 1.3), rng.uniform(0.7, 1.3)
        direction = rng.choice([c, c / 2, c / 8, 0])
        p, q = (1, direction) if j % 2 else (direction, 1)
        h = p * a + q * b
        w = rng.choice([0, 0.005, 0.015])
        obs.append([(p, q, h - w, h + w)])
    full = minimum(obs, metric, range(n), True)
    tests = [minimum(obs, metric, h, True) for h in combinations(range(n), 4)]
    assert max(tests) <= full + 1.0e-7
    assert full <= (1 + c) ** 2 / (1 + c * c) * max(tests) + 1.0e-7
    return len(tests) + 1


if __name__ == "__main__":
    rng = Random(1022)
    full = small = trees = 0
    for c in (1 / 8, 1 / 4, 1 / 2, 3 / 4, 1):
        stats = []
        for m in (3, 10, 200):
            for a, b in ((1, c / 2), (1, c * 2), (1, 0), (0, 1)):
                for tol in (0, 0.157, 0.75):
                    v = design(c, a, b, m, tol)
                    if m == 3:
                        small += 70
                    if m == 200:
                        stats.append(v)
                    full += 1
        assert min(stats) >= (1 + c) ** 2 / (1 + c * c) - 0.10
        print(
            "slope",
            c,
            "scaled full at m=200 range %.5f to %.5f" % (min(stats), max(stats)),
        )
        for _ in range(6):
            trees += tree_case(rng, 7, c)
    print(
        "designed full",
        full,
        "designed four-site",
        small,
        "tree full and four-site",
        trees,
    )
