"""Audit a derivative bound, resolvent representation, and heterogeneous deadlines."""

from fractions import Fraction as F
from random import Random
from itertools import combinations
from math import pi
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
from sharing import system, solve


def audit_jacobian():
    rng = Random(155111)
    inequalities = tests = equal = 0
    precision = 0
    for n in range(2, 9):
        for j in range(20):
            r = [F(rng.randint(1, 17)) for _ in range(n)]
            r = [
                v / sum(r) * [F(1, 5), F(3, 4), F(9, 10), F(99, 100)][j % 4] for v in r
            ]
            b = [F(rng.randint(1, 12), rng.randint(1, 6)) for _ in r]
            x = [
                F(rng.randint(1, 70), rng.randint(1, 70)) if j % 4 else F(2) for _ in r
            ]
            equal += len(set(x)) < n
            A, T = system([1 / u for u in b], x, r)
            L = [
                [
                    r[k] * (T[i] + T[k]) * x[i] * x[k] / (x[i] + x[k]) ** 2
                    for k in range(n)
                ]
                for i in range(n)
            ]
            for i in range(n):
                L[i][i] -= sum(L[i])
            J = solve(A, L)
            B = sum(t * p for t, p in zip(T, r))
            for i in range(n):
                assert sum(J[i]) == 0
                assert 0 < -J[i][i] <= sum(r) * B / (4 * r[i] * (1 - sum(r)))
                R = 1 - sum(p * z / (z + x[i]) for p, z in zip(r, x))
                for k in range(n):
                    if i != k:
                        bound = b[i] * r[k] * x[i] * x[k] / (x[i] + x[k]) ** 2
                        assert J[i][k] > bound / R**2
                        inequalities += 1
            if j in (0, 1, 2, 3):

                def resolvent(s):
                    return 1 - sum(p * z / (z + s) for p, z in zip(rr, xx))

                rr, xx, bb = [np.array(a, dtype=float) for a in (r, x, b)]
                i = (j + 1) % n

                def integrand(t):
                    return (
                        xx[i]
                        / (xx[i] ** 2 + t * t)
                        * sum(rr * bb * xx**2 / (xx**2 + t * t))
                        / abs(resolvent(1j * t)) ** 2
                    )

                value = (
                    bb[i] / resolvent(xx[i])
                    + 2
                    / pi
                    * quad(integrand, 0, np.inf, epsabs=1e-10, epsrel=1e-11, limit=300)[
                        0
                    ]
                )
                assert abs(value / float(T[i]) - 1) < 2e-9
                precision += 1
            tests += 1
    print(
        "Jacobian systems",
        tests,
        "with repeated rates",
        equal,
        "lower bounds",
        inequalities,
        "integral fits",
        precision,
    )


def lp_check():
    # The LP chooses a load-weighted mean vector with an interior margin.
    # Compare exact signs at deadlines with independently optimized margins.
    rng = Random(5009087)
    trials = positive = on_face = 0
    for n in range(2, 8):
        for j in range(32):
            r = [F(rng.randint(1, 10)) for _ in range(n)]
            r = [x * F((j % 6) + 2, 9) / sum(r) for x in r]
            b = [F(rng.randint(1, 8), rng.randint(1, 4)) for _ in r]
            mu = [1 / v for v in b]
            x = [F(rng.randint(1, 15), rng.randint(1, 8)) for _ in r]
            _, T = system(mu, x, r)

            def demand(S):
                return sum(r[i] * b[i] for i in S) / (1 - sum(r[i] for i in S))

            all_set = range(n)
            ids = [S for k in range(1, n) for S in combinations(all_set, k)]
            target = demand(all_set)
            if j % 4 == 0:
                cap = [p * t for p, t in zip(r, T)]
            elif j % 4 == 1:
                cap = [p * t * F(rng.randint(75, 120), 100) for p, t in zip(r, T)]
            elif j % 4 == 2:
                cap = [p * t * F(rng.randint(100, 150), 100) for p, t in zip(r, T)]
            else:
                cap = [demand([0])] + [target] * (n - 1)
                on_face += 1
            answer = sum(cap) >= target and all(
                sum(cap[i] for i in S) > demand(S) for S in ids
            )
            res = linprog(
                [0] * n + [-1],
                A_ub=[[-float(i in S) for i in all_set] + [1] for S in ids],
                b_ub=[-float(demand(S)) for S in ids],
                A_eq=[[1] * n + [0]],
                b_eq=[float(target)],
                bounds=[(0, float(c)) for c in cap] + [(None, None)],
                method="highs",
            )
            assert res.status in (0, 2)
            assert answer == bool(res.success and res.fun < -1e-9)
            trials += 1
            positive += int(answer)
    print(
        "heterogeneous deadline LP",
        trials,
        "feasible",
        positive,
        "deliberate face ties",
        on_face,
    )


if __name__ == "__main__":
    audit_jacobian()
    lp_check()
