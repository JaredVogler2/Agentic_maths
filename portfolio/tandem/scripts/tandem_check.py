"""Prove stationary choices with an infinite-state residual bound, using integers only."""

from fractions import Fraction as F
from math import factorial, ceil
from pathlib import Path
import json

M = 10**12
levels = [None, (1, 1, 2), (1, 2, 1), (2, 1, 1), (1, 3, 2), (3, 1, 2), 1, 2]


def certificate(k, record, force):
    g = F(record[0], M)
    assert 1 < g < 2
    H = record[1:]
    assert H[0] == 0 and len(H) == (k + 1) * (k + 2) // 2
    assert all(type(z) == int for z in H)
    bound = F(max(map(abs, H)), M)

    def v(i, j):
        return H[(i + j) * (i + j + 1) // 2 + i] if i + j <= k else 0

    err = []
    for n in range(k + 2):
        row = []
        for x in range(n + 1):
            y = n - x
            a = v(x, y)
            # Common denominator M * 100000. Include both arrivals even at cutoff.
            P = (115294 * x + 100000 * y) * M - record[0] * 100000
            P += 50000 * (v(x + 1, y) + v(x, y + 1) - 2 * a)
            actions = {}
            if x:
                P += 32000 * x * (v(x - 1, y) - a)
                actions[1] = 25000 * (v(x - 1, y + 1) - a) + 75000 * (v(x - 1, y) - a)
            if y:
                P += 35200 * y * (v(x, y - 1) - a)
                actions[2] = 100000 * (v(x, y - 1) - a)
            if type(force) == int and force in actions:
                choice = actions[force]
            elif type(force) == tuple and force[:2] == (x, y):
                choice = actions[force[-1]]
            else:
                choice = min(actions.values(), default=0)
            row.append(abs(P + choice))
        err.append(F(max(row), 100000 * M))
    # N is stochastically dominated by a Poisson variable of mean 25/8
    # from empty. For n>=k, use (25/8)^n / n! as a factorial moment bound.
    small = max(err[:k])
    a = F(25, 8)
    high = err[k] * a**k / factorial(k) + err[k + 1] * a ** (k + 1) / factorial(k + 1)
    j = k + 2
    # For n>=j the residual is <= 2*(n+1). Bound the series by first term times 2.
    assert a * (j + 2) / (j + 1) ** 2 < F(1, 2)
    high += 4 * (j + 1) * a**j / factorial(j)
    return g, small + high, bound, small, high


def run(source):
    assert set(source) == {"25", "29"}
    for k in (25, 29):
        batch = source[str(k)]
        assert len(batch) == len(levels)
        results = [certificate(k, v, f) for v, f in zip(batch, levels)]
        maxlow = max(t[3] for t in results)
        high = max(t[4] for t in results)
        radius = max(t[1] for t in results)
        bias = max(t[2] for t in results)
        print(
            "cutoff",
            k,
            "error times 1e12 interior",
            ceil(maxlow * M),
            "tail",
            ceil(high * M),
            "bias ceiling",
            ceil(bias),
        )
        assert radius < F(1, 10**8)
        assert bias < 100
        for disc in (F(0), F(1, 10**9)):
            bands = [(g - a - disc * b, g + a + disc * b) for g, a, b, _, _ in results]
            lower = min(x[0] - bands[0][1] for x in bands[1:6])
            always = [(x[0] - bands[0][1], x[1] - bands[0][0]) for x in bands[6:]]
            print(
                "discount",
                disc,
                "certified penalty times 1e9 at least",
                lower * 10**9 // 1,
            )
            print(
                "priority costs above free times 1e9",
                [(a * 10**9 // 1, ceil(b * 10**9)) for a, b in always],
            )
            assert lower > F(9, 10**7)
            if disc == 0:
                assert F("1.37135423") < bands[0][0] < bands[0][1] < F("1.37135426")
                assert lower > F(11, 10**7)
    print("six action sets and both priority rules verified at two cutoffs")


def rational_tests():
    # Distinct implementation of the clearing family using first-event DP.
    total = 0
    for p in [F(i, 1000) for i in range(1, 1001)] + [F(1, 10**20), 1 - F(1, 10**20)]:
        r1 = 2 / (2 - p)
        beta = F(2, 5) * (1 - p * (179 - 78 * p) / 1000)
        b = F(2, 5)

        def values(h):
            f = {(0, 0): F(0)}
            gap = {}
            for n in range(1, 5):
                for x in range(n + 1):
                    y = n - x
                    w = beta * x + b * y
                    z = (
                        h * x
                        + y
                        + beta * x * f.get((x - 1, y), 0)
                        + b * y * f.get((x, y - 1), 0)
                    )
                    candidates = []
                    if x:
                        U = p * f[x - 1, y + 1] + (1 - p) * f[x - 1, y]
                        candidates.append((z + r1 * U) / (w + r1))
                    if y:
                        candidates.append((z + f[x, y - 1]) / (w + 1))
                    f[x, y] = min(candidates)
                    if x * y:
                        gap[x, y] = candidates[0] - candidates[1]
            return gap

        at0 = values(F(0))[1, 1]
        at1 = values(F(1))[1, 1]
        root = at0 / (at0 - at1)
        g = values(root + p / 10000)
        for (x, y), v in g.items():
            s = 1 if x + y == 3 else -1
            assert v * s > p / 50000
            total += 1
    print("unrestricted rational clearing comparisons", total)


if __name__ == "__main__":
    run(json.loads(Path("evidence/tandem_bias.json").read_text()))
    rational_tests()
