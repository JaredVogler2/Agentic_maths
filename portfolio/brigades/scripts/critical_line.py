"""Reset counts, periods, and throughput for a 1:2:1 bucket brigade.

State uses actual middle and last positions on a grid of denominator q.
The comparison rule uses only the scalar return, separately.
"""

from collections import Counter
from fractions import Fraction as F
from math import isqrt


def physical(v, q):
    x, y = v
    assert 0 <= x <= y <= q
    h = q - y
    r = min(q, x + 2 * h)
    return min(h, r), r


def closest(p, q):
    # Even integer nearest q/p. At an odd tie choose the lower even.
    return 2 * ((q + p - 1) // (2 * p))


def crossings(bound):
    count = states = low = high = 0
    for q in range(2, bound + 1):
        for p in range(1, q):
            j = closest(p, q)
            v = (0, q + p)
            mark = 2 * q
            d = abs(q - j * p)
            length = j + 1 if j * p > q else j + 3
            elapsed = 0
            for i in range(1, length + 1):
                duration = mark - v[1]
                if i <= j:
                    target = q - i * p if i % 2 else i * p
                    assert duration == target
                elif i == j + 1 or i == j + 3:
                    assert duration == 0
                else:
                    assert duration == 2 * q - j * p
                elapsed += duration
                v = physical(v, mark)
                assert 4 * elapsed >= i * mark or i % 2 or i > j
                states += 1
            assert v == (0, q + d)
            assert 4 * elapsed == length * mark + 2 * d
            assert d <= p
            assert (d == p) == (q % p == 0 and q // p % 2 == 1)
            low += int(j * p < q)
            high += int(j * p > q)
            count += 1
    print(
        "return comparisons",
        count,
        "physical steps",
        states,
        "long bridges",
        low,
        "short bridges",
        high,
    )


def orbit_table(q):
    # Exact functional graph. No scalar return used in this routine.
    cache = {}
    for x in range(q + 1):
        for y in range(x, q + 1):
            path = []
            idx = {}
            v = (x, y)
            while v not in idx and v not in cache:
                idx[v] = len(path)
                path.append(v)
                v = physical(v, q)
            if v in cache:
                dest = cache[v]
            else:
                cyc = path[idx[v] :]
                p = len(cyc)
                total = sum(q - w for _, w in cyc)
                dest = (p, F(q * p, total))
            for u in path:
                cache[u] = dest
    return cache


def normal_form(v, q):
    # Before the first zero, the free two-step motion translates by a
    # constant. We locate the first zero independently in gap units.
    x, y = v
    z = q - y
    if 2 * (x + z) == q:
        return 1 if x == z else 2
    while z > 0:
        x, z = z, max(0, q - x - 2 * z)
    p = abs(q - 2 * x)
    while p not in (0, q):
        d = abs(q - p * closest(p, q))
        if d == p:
            break
        assert 0 <= d < p
        p = d
    if not p:
        return 2
    assert q % p == 0 and (q // p) % 2 == 1
    return q // p + 2


def grids(bound):
    n = primes = dyadic = 0
    counts = Counter()
    for q in range(2, bound + 1):
        grid = orbit_table(q)
        prime = q > 2 and all(q % d for d in range(2, isqrt(q) + 1))
        for (x, y), (p, rate) in grid.items():
            assert p == normal_form((x, y), q)
            assert (p <= 2 and rate == 4) or (
                p % 2 and p >= 3 and rate == 4 - F(4, (p - 1) ** 2)
            )
            counts[p] += 1
            n += 1
            if x in (0, q) and y in (0, q):
                assert p == 3
                continue
            if q & (q - 1) == 0:
                assert p in (1, 2)
                dyadic += 1
            if prime:
                assert p == q + 2
                primes += 1
    print("grid starts", n, "max denominator", bound, "distinct periods", len(counts))
    print("noncorner odd prime starts", primes, "noncorner dyadic starts", dyadic)


if __name__ == "__main__":
    crossings(400)
    grids(128)
