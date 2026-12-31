"""Integer workload recursions and exact bounds valid for every later horizon.
Time units are thirds.  t=1/3 selects the comparator in Note 5B.
"""

from math import comb, factorial
from fractions import Fraction as F

# For the U transition the unscaled numerator is divided by eight.
U = {-3: 3, 0: 4, 3: 1}
G = {-4: 18, -2: 36, -1: 6, 0: 42, 1: 12, 3: 14}
N = 600
K = 32
assert sum(G.values()) == 128


def tail_check(law):
    # A common Taylor upper bound, valid for |x|<=1.
    out = F(0)
    for d, count in law.items():
        x = F(d, 6)
        assert abs(x) <= 1
        out += count * (
            sum(x**i / factorial(i) for i in range(12))
            + 2 * abs(x) ** 12 / factorial(12)
        )
    out /= sum(law.values())
    assert out < F(15, 16)
    print("tilt below 15/16:", float(out))


def walk(law):
    # Track low states to correct the unreflected update by the negative part.
    div = sum(law.values())
    increments = [sum(p * x**j for x, p in law.items()) for j in range(K + 1)]
    shift = [
        [comb(k, j) * increments[k - j] for j in range(k + 1)] for k in range(K + 1)
    ]
    old = [1]
    power = [1] + [0] * K
    for n in range(1, N + 1):
        new = [0] * (len(old) + 3)
        negative = {}
        for x, count in enumerate(old):
            if not count:
                continue
            for j, w in law.items():
                if x + j < 0:
                    negative[x + j] = negative.get(x + j, 0) + w * count
                new[max(x + j, 0)] += w * count
        moments = [sum(x * y for x, y in zip(power, row)) for row in shift]
        for k in range(1, K + 1):
            moments[k] -= sum(p * x**k for x, p in negative.items())
        power, old = moments, new
        assert sum(old) == power[0] == div**n
        if n <= 10 or n % 100 == 0:
            # Retest every order at selected times by summing the distribution.
            for j in range(1, K + 1):
                assert power[j] == sum(p * x**j for x, p in enumerate(old))
        yield power


def audit_spitzer(law):
    # Fresh unreflected sums, supporting a second route to order two.
    tot = sum(law.values())
    dist = {0: 1}
    first = [F(0)]
    m1 = m2 = F(0)
    for n in range(1, 90):
        out = {}
        for x, p in dist.items():
            for v, q in law.items():
                out[x + v] = out.get(x + v, 0) + p * q
        dist = out
        assert sum(dist.values()) == tot**n
        first.append(F(sum(p * x for x, p in dist.items() if x > 0), n * tot**n))
        m1 += first[-1]
        m2 += F(sum(p * x * x for x, p in dist.items() if x > 0), n * tot**n)
        m2 += sum(first[i] * first[n - i] for i in range(1, n))
        yield m1, m2


def main():
    tail_check(U)
    tail_check(G)
    checkU = audit_spitzer(U)
    checkG = audit_spitzer(G)
    bad = [[] for _ in range(K + 1)]
    best = [F(0)] * (K + 1)
    where = [0] * (K + 1)
    for n, (u, g) in enumerate(zip(walk(U), walk(G)), 1):
        if n < 90:
            for row, it in [(u, checkU), (g, checkG)]:
                assert tuple(F(z, row[0]) for z in row[1:3]) == next(it)
        for j in range(1, K + 1):
            top = g[j] * u[0]
            bot = u[j] * g[0]
            assert top != bot
            if top > bot:
                bad[j].append(n)
            if top * best[j].denominator > bot * best[j].numerator:
                best[j] = F(top, bot)
                where[j] = n
    print(
        "verified integer orders",
        K,
        "through step",
        N,
        "with separate Spitzer checks through step",
        89,
    )
    assert bad[1] == list(range(1, N + 1))
    assert bad[2] == list(range(6, 26))
    assert not any(bad[j] for j in range(3, K + 1))
    for j in range(1, K + 1):
        tail = 16 * F(15, 16) ** (N + 1) * factorial(j) * 6**j
        u0, g0 = F(u[j], u[0]), F(g[j], g[0])
        if j == 1:
            assert g0 > u0 + tail
        else:
            assert g0 + tail < u0
        # Certifies the maximum ratio at the recorded finite horizon.
        assert (g0 + tail) / u0 < best[j]
        if j <= 9 or j in (16, 24, 32):
            print(
                j,
                "best finite n",
                where[j],
                "ratio",
                format(float(best[j]), ".10f"),
                "stationary",
                format(float(g0 / (u0 + tail)), ".10f"),
                format(float((g0 + tail) / u0), ".10f"),
            )
    assert where[1:7] == [2, 11, 13, 14, 15, 16] and where[7:] == [1] * (K - 6)
    print("orders 1, 2, 3..32, bad horizons: all, 6..25, none")
    print(
        "all horizons including stationarity certified independently of the asymptotic proof"
    )


if __name__ == "__main__":
    main()
