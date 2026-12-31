"""Different inversion by solving forward sojourn equations, plus small exhaustive grids."""

from itertools import product, combinations
import numpy as np
from scipy.optimize import root
from scipy.special import expit


def response(r, b, x):
    # x = log of the actual weights, b = mean requirements.
    u = x - np.log(b)
    B = expit(u[None, :] - u[:, None]) * r[None, :]
    return np.linalg.solve(np.diag(1 - B.sum(1)) - B, b)


def inverse(r, b, T):
    def fun(y):
        return (response(r, b, np.r_[y, 0])[:-1] - T[:-1]) / T[:-1]

    sol = root(fun, np.zeros(len(T) - 1), tol=2e-11)
    x = np.r_[sol.x, 0]
    assert np.abs(response(r, b, x) / T - 1).max() < 1e-9
    return x - x.min()


def water(r, b, t):
    seq = np.argsort(t)
    cap = b * r.sum() / (1 - r.sum())
    spent = 0
    mass = r.sum()
    for i in seq:
        height = (cap - spent) / mass
        if t[i] >= height - 1e-11:
            return np.minimum(t, height)
        spent += r[i] * t[i]
        mass -= r[i]
    raise ValueError("sum below minimum")


def sortedtest(r, b, t):
    seq = np.argsort(t)
    loads = np.cumsum(r[seq])
    target = np.cumsum((r * t)[seq])
    slack = (1 - loads) * target - loads * b
    return slack[-1] >= -1e-12 and all(slack[:-1] > 1e-10)


def alltest(r, b, t):
    m = len(t)
    for size in range(1, m + 1):
        for group in combinations(range(m), size):
            idx = list(group)
            load = sum(r[idx])
            slack = (1 - load) * sum(r[idx] * t[idx]) - load * b
            if slack <= 1e-10 and (size < m or slack < -1e-12):
                return False
    return True


def main():
    rng = np.random.default_rng(1437)
    recovered = 0
    schedules = 0
    good = 0
    proper = 0
    for m in range(2, 9):
        for _ in range(32):
            r = rng.uniform(0.5, 1, m)
            r *= rng.uniform(0.25, 0.8) / r.sum()
            b = rng.uniform(0.5, 2, m)
            x = rng.uniform(0, 2.5, m)
            T = response(r, b, x)
            assert max(abs(inverse(r, b, T) - (x - x.min()))) < 1e-8
            recovered += 1
            for _ in range(6):
                t = 1 + rng.uniform(0.01, 3, m) * r.sum() / (1 - r.sum())
                assert sortedtest(r, 1, t) == alltest(r, 1, t)
                schedules += 1
                if sortedtest(r, 1, t):
                    good += 1
                    goal = water(r, 1, t)
                    assert alltest(r, 1, goal)
                    proper += int(np.any(t > goal + 1e-8))
    print(
        "heterogeneous recoveries",
        recovered,
        "deadline comparisons",
        schedules,
        "feasible",
        good,
        "water levels",
        proper,
    )
    total = 0
    tested = 0
    for m in (2, 3, 4):
        r = np.arange(1, m + 1) * 0.65 / (m * (m + 1) / 2)
        b = np.ones(m)
        cand = []
        for g in product(range(1, 9), repeat=m):
            if min(g) != 1:
                continue
            u = np.log(g)
            cand.append((u, response(r, b, u)))
        for k in range(35):
            u0, T0 = cand[rng.integers(len(cand))]
            t = T0 + rng.uniform(0, 0.28, m)
            goal = water(r, 1, t)
            x = inverse(r, b, goal)
            assert np.all(x <= u0 + 1.0e-7)
            assert np.max(x[t > goal + 1e-8], initial=0) < 1e-7
            for u, T in cand:
                if all(T <= t):
                    assert np.all(x <= u + 1.0e-7)
                    tested += 1
            total += 1
    print(
        "water-level solutions",
        total,
        "feasible normalized integer alternatives",
        tested,
    )
    # Exact pair of equal-load clients: lower deadline at first priority mean is infeasible.
    assert not sortedtest(np.array([0.25, 0.25]), 1, np.array([4 / 3, 4]))
    assert not sortedtest(np.array([0.25, 0.25]), 1, np.array([1.8, 1.8]))
    assert sortedtest(np.array([0.25, 0.25]), 1, np.array([2.0, 2.0]))
    print(
        "binding priority, insufficient total and exact equal service controls passed"
    )


if __name__ == "__main__":
    main()
