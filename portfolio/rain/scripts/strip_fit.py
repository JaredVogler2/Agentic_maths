"""Independent full and local LP reruns of Note 9C and explicit checks on two directions."""

from itertools import combinations
from random import Random
from fractions import Fraction as F
from scipy.optimize import linprog
import numpy as np
from math import dist


def fit(sites, metric, inds):
    n = len(inds)
    A = []
    h = []
    for i, node in enumerate(inds):
        for p, q, r in sites[node]:
            line = np.zeros(2 * n + 1)
            line[2 * i : 2 * i + 2] = (float(p), float(q))
            A.append(line)
            h.append(float(r))
    for i, j in combinations(range(n), 2):
        for k in range(2):
            for t in [-1, 1]:
                line = np.zeros(2 * n + 1)
                line[2 * i + k] = t
                line[2 * j + k] = -t
                line[-1] = -float(metric[inds[i]][inds[j]])
                A.append(line)
                h.append(0)
    cost = np.zeros(2 * n + 1)
    cost[-1] = 1
    res = linprog(
        cost, A, h, bounds=[(F(2, 3), F(4, 3))] * (2 * n) + [(0, None)], method="highs"
    )
    assert res.success
    assert max(np.array(A) @ res.x - h) < 3.0e-7
    return res.fun


def distances(coords):
    return [[dist(p, q) for q in coords] for p in coords]


def trial(rng, n, variant):
    if variant % 3 == 0:
        d = distances([(v,) for v in rng.sample(range(90), n)])
    elif variant % 3 == 1:
        d = distances(rng.sample([(i, j) for i in range(8) for j in range(8)], n))
    else:
        d = rng.sample(range(1, 20), n)
        d = [[x + y if i != j else 0 for j, y in enumerate(d)] for i, x in enumerate(d)]
    sites = []
    for i in range(n):
        z = [rng.randrange(70, 131) / 100 for j in range(2)]
        rows = []
        for j in range(1 + (i + variant) % 2):
            p, q = rng.randrange(0, 11), rng.randrange(1, 9)
            b = z[0] * p + z[1] * q
            width = 0 if variant % 2 else rng.randrange(1, 6) * 0.015
            rows.extend([(p, q, b + width), (-p, -q, -b + width)])
        sites.append(rows)
    full = fit(sites, d, range(n))
    four = max(fit(sites, d, idx) for idx in combinations(range(n), 4))
    assert four <= full + 1.0e-7 and full <= 2 * four + 1.0e-7
    return 1 + len(list(combinations(range(n), 4)))


def sequence(m, eta, tol, K, chosen):
    # Build nominal coordinates directly in rotated variables.
    L = F(1, 10 * m)
    D = L * F(m + K + 1, 2 * m)
    v = 0
    last = 0
    prev = None
    for j in sorted(set(chosen) | {0, m}):
        u = 1 + (j % 2) * L / 2
        v += min((j - last) * D - ((j - last) % 2) * L / 2, m * L / 2 - v)
        x, y = u + v, u - v
        assert F(2, 3) <= min(x, y) <= max(x, y) <= F(4, 3)
        if prev:
            assert max(abs(x - prev[0]), abs(y - prev[1])) <= (j - last) * D
        p = F(1)
        q = eta if j == 0 or j == m else F(1)
        target = p * (u + j * L / 2) + q * (u - j * L / 2)
        assert (p * x + q * y) * (1 + (-1) ** j * tol) / target == 1 + (-1) ** j * tol
        prev = (x, y)
        last = j
    assert v == m * L / 2
    b = eta / (1 - eta)
    return L * (1 - 2 * b / (m + 4 * b)) / D


def triple(e, t):
    # Coordinates transformed by (x,y)=(1,1)+(u,v)/10 as in Note 9C.
    step = e * e
    dates = [0, step, 1, 1 + step]
    metric = [[abs(i - j) for i in dates] for j in dates]
    site = []
    for p, r, sign in [(1, 0, -1), (1 + e, 0, 1), (1, 0, 1), (1 + e, e, -1)]:
        factor = (1 + sign * t) / (p + 1 + F(r) / 10)
        site.append([(p * factor, factor, 1 + t), (-p * factor, -factor, -1 + t)])
    val = fit(site, metric, range(4))
    part = max(fit(site, metric, I) for I in combinations(range(4), 3))
    assert val >= float(1 / (10 * (1 + 2 * step * (2 + e) / e))) - 2.0e-7
    assert part <= float(e / (10 * (1 - step))) + 1.0e-7 and part > 0
    return val / part


if __name__ == "__main__":
    rng = Random(91254)
    tests = sum(trial(rng, n, k) for n in range(5, 10) for k in range(7))
    print("random local and global LPs", tests)
    print("35 systems with irregular times, star and Euclidean distances")
    paths = 0
    for m in (9, 11):
        for K in (4, 5):
            for s in combinations(range(m + 1), K):
                r = sequence(m, F(1, 4), F(0), K, s)
                assert r < 2
                paths += 1
    for K in (4, 10, 100):
        m = 1000001
        r = sequence(m, F(999, 1000), F(157, 1000), K, rng.sample(range(m + 1), K))
        assert F(199, 100) < r < 2
        print("K", K, "full / worst local lower bound", float(r))
    print("exhaustive local path constructions", paths)
    for k in (4, 16, 64, 256):
        ratios = [triple(F(1, k), t) for t in (F(0), F(157, 1000), F(2, 3))]
        print(
            "e=1/" + str(k),
            "full to worst three-site drift ratio exceeds",
            int(min(ratios)),
        )
