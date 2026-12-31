"""Moment recovery after an arrival split, via integer workloads and exact formulas."""

from collections import defaultdict
from fractions import Fraction as F


def walk(q, n=2):
    # Arrival locations in units of 1/q, counts out of 4(q^2-1).
    zero, lo, hi = 2 * (q * q - 2), q * (q + 1), q * (q - 1)
    denom = 4 * (q * q - 1)
    assert zero + lo + hi == denom
    for j in [1, 2]:
        assert 2 * (lo * (q - 1) ** j + hi * (q + 1) ** j) == denom * q**j
    # All service and interarrival combinations, no analytic transition probabilities
    states = {0: 1}
    for i in range(1, n + 1):
        nxt = defaultdict(int)
        for w, P in states.items():
            for x, u in [(0, 3), (q, 1)]:
                for y, v in [(0, zero), (q - 1, lo), (q + 1, hi)]:
                    nxt[max(0, w + x - y)] += P * u * v
        assert sum(nxt.values()) == (4 * denom) ** i
        states = nxt
    return states, (4 * denom) ** n


def formula(q, k):
    t = F(1, q)
    a = (1 - 2 * t**2) / (8 * (1 - t * t))
    b = 1 / (16 * (1 - t))
    c = 1 / (16 * (1 + t))
    z = (
        2 * a * b * (1 + t) ** k
        + a * c * (1 - t) ** k
        + a * (1 + 2 * a - b)
        - F(11, 64)
    )
    core = (a * a - F(1, 64)) * 2**k + z
    if k == 2 and q >= 20:
        assert (
            core
            == t
            * (2 - 31 * t - 3 * t**2 + 32 * t**3 - 2 * t**4)
            / (128 * (1 - t * t) ** 2)
            > 0
        )
    return core + b * (1 + 5 * a - b) * t**k + b * b * (2 * t) ** k


def gap(states, D, q, k):
    x = sum(w**k * count for w, count in states.items())
    return F(x, D * q**k) - F(2**k + 11, 64)


def first(q, maxk):
    states, D = walk(q)
    signs = []
    for k in range(2, maxk + 1):
        v = gap(states, D, q, k)
        assert v == formula(q, k)
        signs.append(v > 0)
    m = signs.index(False) + 2
    assert all(signs[: m - 2]) and not any(signs[m - 2 :])
    assert gap(states, D, q, m) < 0
    return m


def first_many():
    # Power-of-two denominators test the asymptotic at up to 512 bits.
    tests = 0
    for j in (5, 8, 12, 16, 24, 32, 64, 128, 256, 512):
        q = 1 << j
        s, D = walk(q)
        # test all small orders, then the bracket of the predicted crossover
        pivot = j + j.bit_length() - 3
        a = max(2, pivot - 2)
        b = pivot + 5
        checks = []
        for k in sorted(set(range(2, min(32, j) + 1)) | set(range(a, b + 1))):
            v = gap(s, D, q, k)
            assert v == formula(q, k) and v
            tests += 1
            checks.append((k, v > 0))
        low = max(k for k, positive in checks if positive)
        high = min(k for k, positive in checks if not positive)
        assert high == low + 1
        print("t=2^-" + str(j), "positive at", low, "negative at", high)
    print("extra comparisons", tests)


def derivative_check():
    # Directly enumerate unperturbed increments, marking a split at each nonzero arrival.
    # The derivative of a maximum picks the greatest velocity among active sums.
    # Keep the sign labels even on an exactly collapsed step.
    totals = 0
    K = 10
    paths = {(0, 0): 1}
    for n in range(1, 15):
        nxt = defaultdict(int)
        for (w, z), count in paths.items():
            for x, p in [(0, 3), (1, 1)]:
                for arrival, da, v in [(0, 0, 2), (1, 1, 1), (1, -1, 1)]:
                    value = w + x - arrival
                    speed = z - da
                    nxt[
                        max(0, value),
                        speed if value > 0 else max(0, speed) if value == 0 else 0,
                    ] += count * p * v
        assert sum(nxt.values()) == 16**n
        paths = nxt
        for k in range(1, K + 1):
            derivative = F(
                sum(k * w ** (k - 1) * z * cnt for (w, z), cnt in paths.items()), 16**n
            )
            if n == 1:
                assert derivative == (F(1, 16) if k == 1 else 0)
            else:
                assert derivative >= F(k, 128)
            totals += 1
    print("direct one-sided derivatives", totals)


if __name__ == "__main__":
    for q in [20, 25, 50, 100, 250, 500, 1000, 10**4, 10**6, 10**8, 10**12]:
        print("t=1/" + str(q), "first nonpositive order, step two", first(q, 54))
    first_many()
    derivative_check()
