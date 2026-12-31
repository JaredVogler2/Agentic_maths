"""Least bounded integer DPS weights for rational inputs. No floating decisions."""

from fractions import Fraction as F
from itertools import product
from math import ceil
from random import Random
from argparse import ArgumentParser
from sharing import system


def forward(b, rho, g):
    mu = [1 / F(x) for x in b]
    return system(mu, [v * m for v, m in zip(g, mu)], rho)[1]


def least(b, rho, tau, maximum, lower=None):
    # Strict cross-monotonicity makes each increase necessary. The optional
    # lower certificate is checked, even if the search cannot fit the cap.
    n = len(b)
    assert len(rho) == len(tau) == n and n > 0
    assert min([*b, *rho, *tau]) > 0 and sum(rho) < 1
    assert type(maximum) is int and maximum >= 1
    g = [1] * n
    if lower is not None:
        assert len(lower) == n and min(lower) == 1
        t = forward(b, rho, lower)
        assert all(x == 1 or y >= u for x, y, u in zip(lower, t, tau))
        g = list(map(ceil, lower))
    # All finite feasible integer vectors in the box dominate g.
    count = 0
    while max(g) <= maximum:
        t = forward(b, rho, g)
        i = next((j for j in range(n) if t[j] > tau[j]), None)
        if i is None:
            return tuple(g), count
        lo, hi = g[i], maximum + 1
        while hi > lo + 1:
            mid = (lo + hi) // 2
            g[i] = mid
            if forward(b, rho, g)[i] <= tau[i]:
                hi = mid
            else:
                lo = mid
        g[i] = hi
        count += 1
    return None, count


def brute():
    rng = Random(92837)
    trials = passed = attempts = checks = normalized = increases = largest = 0
    # Generate both feasible-by-construction targets and potentially infeasible ones.
    for n, cap in [(2, 9), (3, 6), (4, 4), (5, 3)]:
        for z in range(5):
            weights = [F(rng.randint(1, 5)) for _ in range(n)]
            rho = [x * F(1 + z, 6) / sum(weights) for x in weights]
            b = [F(rng.randint(1, 7), rng.randint(1, 6)) for _ in range(n)]
            records = [
                (g, forward(b, rho, g)) for g in product(range(1, cap + 1), repeat=n)
            ]
            attempts += len(records)
            for j in range(14):
                g0, t = rng.choice(records)
                if j == 0:
                    tau = t
                elif j % 2:
                    tau = [x * F(rng.randint(18, 23), 20) for x in t]
                else:
                    tau = [x * F(rng.randint(40, 43), 40) for x in t]
                feasible = [
                    g for g, tt in records if all(x <= y for x, y in zip(tt, tau))
                ]
                checks += len(records)
                g, count = least(b, rho, tau, cap)
                trials += 1
                increases += count
                largest = max(largest, count)
                assert count <= n * (cap - 1) + 1
                if feasible:
                    passed += 1
                    assert g == tuple(map(min, zip(*feasible))) and g in feasible
                    normalized += min(g) > 1
                else:
                    assert g is None
    print("boxes", trials, "feasible", passed, "min above one", normalized)
    print(
        "vectors",
        attempts,
        "grid comparisons",
        checks,
        "increases incl. exits",
        increases,
        "largest",
        largest,
    )


def examples():
    from mpmath import mp
    from weight_range import discover

    mp.dps = 85
    for n in [3, 4]:
        b = [F(1)] * n
        rho = [F(1, 2 * n)] * n
        t0 = (
            [F(3, 2), F(3, 2), F(3)]
            if n == 3
            else [F(8, 7), F(32, 21), F(32, 15), F(16, 5)]
        )
        d = [F(21, 20), F(6, 5), F(1)] if n == 3 else [F(1)] * n
        for k in [100, 1000, 10000] if n == 3 else [100, 1000, 10000, 1000000]:
            e = F(1, k)
            tau = [u + v * e for u, v in zip(t0, d)]
            target = tau[:-1] + [t0[-1] - e * sum(d[:-1])]
            # Numerical proposal only. The two certificates below are exact.
            initial = (
                [F(k), F(k), F(1)]
                if n == 3
                else [F(2 * k**3, 49), F(3 * k**2, 25), F(7 * k, 20), F(1)]
            )
            g = discover(b, rho, target, initial)  # unit service means
            g = [x / g[-1] for x in g]
            delta = F(1, 10**16)
            lower = [x * (1 - delta) for x in g[:-1]] + [F(1)]
            upper = [x * (1 + delta) for x in g[:-1]] + [F(1)]
            assert all(x >= y for x, y in zip(forward(b, rho, lower)[:-1], tau[:-1]))
            assert all(x <= y for x, y in zip(forward(b, rho, upper), tau))
            assert min(lower) == min(upper) == 1
            a, bnd = max(lower), max(upper)
            assert bnd / a - 1 < F(3, 10**16)
            # Use the same lower certificate in the failed ceiling check.
            z, cnt = least(b, rho, tau, 2 * ceil(bnd), lower)
            assert z is not None
            h = max(z)
            assert least(b, rho, tau, h - 1, lower)[0] is None
            assert all(x <= y for x, y in zip(forward(b, rho, z), tau))
            if n == 3:
                assert z == ((h, h, 1) if k == 100 else (h, h - 1, 1))
                # Two independent obstructions when the cap drops by one.
                assert forward(b, rho, [h - 1, h - 1, 1])[0] > tau[0]
                assert forward(b, rho, [h - 1, h - 2, 1])[1] > tau[1]
                assert abs(F(h, k) - F(17, 16)) < 3 * e
            else:
                assert abs(F(h, k**3) - F(4096, 99225)) < 4 * e
            print(
                "classes",
                n,
                "epsilon",
                e,
                "real x 1e6 bounds",
                int(a * 10**6),
                ceil(bnd * 10**6),
            )
            print("least integers", z, "increases", cnt, "bits", h.bit_length())
            print("lower", *map(str, lower))
            print("upper", *map(str, upper))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument(
        "--means", help="Comma-separated positive service means, integers or fractions."
    )
    p.add_argument("--loads", help="Comma-separated positive loads with sum below one.")
    p.add_argument("--deadlines", help="Comma-separated mean response ceilings.")
    p.add_argument("--cap", type=int, help="Largest permitted positive integer weight.")
    a = p.parse_args()
    if a.means is None and a.loads is None and a.deadlines is None and a.cap is None:
        brute()
        examples()
    else:
        if not (a.means and a.loads and a.deadlines and a.cap):
            p.error("Provide all four arguments together.")
        b, r, t = [list(map(F, v.split(","))) for v in (a.means, a.loads, a.deadlines)]
        result, increases = least(b, r, t, a.cap)
        print("Increases including any failed step", increases)
        if result is None:
            print(
                "No positive integer vector in the requested box meets all deadlines."
            )
        else:
            print("Componentwise least weights", result)
            print("Mean times", *map(str, forward(b, r, result)))
