"""Integer determinants and synchronous updates, independent of the DPS search code."""

from ast import literal_eval
from fractions import Fraction as F
from itertools import product
from math import prod, ceil, lcm
from pathlib import Path
import sympy as sp


def det(a):
    if len(a) == 1:
        return a[0][0]
    return sum(
        (-1) ** j * x * det([row[:j] + row[j + 1 :] for row in a[1:]])
        for j, x in enumerate(a[0])
    )


def matrix(g):
    # Unit means, equal loads 1/(2*n). Multiply each row by 2*n times
    # the product of its distinct-index denominators.
    n = len(g)
    a, b = [], []
    for i, gi in enumerate(g):
        p = prod(gi + y for j, y in enumerate(g) if i != j)
        row = [-y * (p // (gi + y)) if j != i else 0 for j, y in enumerate(g)]
        row[i] = (2 * n - 1) * p + sum(row)
        b.append(2 * n * p)
        a.append(row)
    return a, b


def times(g, indices=None):
    if not all(type(x) is int for x in g):
        k = lcm(*[x.denominator for x in g])
        g = [int(k * x) for x in g]
    a, b = matrix(g)
    weights = det(a)
    assert weights > 0
    return [
        F(det([row[:i] + [z] + row[i + 1 :] for row, z in zip(a, b)]), weights)
        for i in (range(len(g)) if indices is None else indices)
    ]


def audit_rows():
    lines = Path("evidence/weight_integer.txt").read_text().splitlines()
    found = 0
    for j, row in enumerate(lines):
        if not row.startswith("classes"):
            continue
        n, eps = int(row.split()[1]), F(row.split()[3])
        y = literal_eval(lines[j + 1].split(" increases")[0].split("integers ")[1])
        assert len(y) == n
        lo, hi = [[F(x) for x in l.split()[1:]] for l in lines[j + 2 : j + 4]]
        if n == 3:
            target = [F(3, 2) + eps * F(21, 20), F(3, 2) + eps * F(6, 5), 3 + eps]
        else:
            target = [
                F((2 * n) ** 2, (2 * n - i) * (2 * n - i - 1)) + eps for i in range(n)
            ]
        assert min(lo) == min(hi) == 1 and max(hi) / max(lo) - 1 < F(3, 10**16)
        assert all(t >= u or x == 1 for t, u, x in zip(times(lo), target, lo))
        for g in [hi, y]:
            assert all(t <= u for t, u in zip(times(g), target))
        lower = list(map(ceil, lo))
        assert all(i <= j for i, j in zip(lower, y))
        iterations = 0
        while lower != list(y):
            new = lower[:]
            for i, bound in enumerate(y):
                # Raise to the smallest weight that can work with the
                # preceding iteration's lower bounds on every other class.
                left, right = lower[i], bound
                while left < right:
                    mid = (left + right) // 2
                    test = lower[:]
                    test[i] = mid
                    if times(test, [i])[0] <= target[i]:
                        right = mid
                    else:
                        left = mid + 1
                new[i] = left
            iterations += 1
            assert new != lower and iterations < 10000
            lower = new
        print(n, eps, "matrix check and synchronous rounds", iterations)
        found += 1
    assert found == 7


def thresholds():
    H = sp.symbols("H", positive=True)
    A = 30 / (7 * (4 * H + 5))
    B = 5 * (17 * H**2 + 7 * H - 4) / (4 * H * (20 * H**2 + 11 * H - 11))
    for g, thresholds in [([H, H, 1], (A,)), ([H, H - 1, 1], (B,))]:
        R = sp.Matrix(
            3,
            3,
            lambda i, j: g[j] / (6 * (g[i] + g[j])) if i != j else sp.Rational(1, 12),
        )
        T = (
            sp.eye(3) - sp.diag(*[sum(R.row(i)) for i in range(3)]) - R
        ).inv() * sp.ones(3, 1)
        diff = [
            sp.factor((t - sp.Rational(3, 2)) / d)
            for t, d in zip(T, [sp.Rational(21, 20), sp.Rational(6, 5)])
        ]
        assert sp.cancel(sum(T) - 6) == 0
        assert sp.cancel(diff[0 if g[1] == H else 1] - thresholds[0]) == 0
        if g[1] != H:
            a, b = sp.fraction(sp.cancel(diff[1] - diff[0]))
            for p in (a, b):
                assert all(c >= 0 for c in sp.Poly(p.subs(H, H + 2), H).all_coeffs())
    num = 4 * H**3 - 527 * H**2 - 397 * H + 140
    assert all(num.subs(H, i) < 0 for i in range(2, 133))
    assert all(c > 0 for c in sp.Poly(num.subs(H, H + 133), H).all_coeffs())
    assert sp.limit(H * B, H, sp.oo) == sp.Rational(17, 16)
    # Exhaust every integer triple to a small cap, independently of the reduction.
    hmax = 35
    best = [F(10)] * (hmax + 1)
    for g in product(range(1, hmax + 1), repeat=3):
        t = times(g)
        e = max(
            (t[0] - F(3, 2)) * F(20, 21), (t[1] - F(3, 2)) * F(5, 6), t[2] - 3, F(0)
        )
        best[max(g)] = min(best[max(g)], e)
    for h in range(1, hmax + 1):
        best[h] = min(best[h], best[h - 1])
        assert best[h] == F(30, 7 * (4 * h + 5))
    for h in [2, 35, 106, 132, 133, 144, 1063, 10**6, 10**12]:
        for z in [0, 1]:
            v = times([h, h - z, 1])
            value = max(
                (v[0] - F(3, 2)) * F(20, 21), (v[1] - F(3, 2)) * F(5, 6), v[2] - 3
            )
            assert value == F((B if z else A).subs(H, h))
    print("exact formulas and transition verified, triples", hmax**3)


if __name__ == "__main__":
    audit_rows()
    thresholds()
