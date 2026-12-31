"""Integer upper and lower certificates with exact comparisons against sqrt(2)."""

from fractions import Fraction as F
from math import ceil, isqrt
from weight_audit import times


def priority_feasible(g, k):
    t1, t2, t3 = times(g)
    eps = F(1, k)
    # p = sqrt(2)/(1+sqrt(2)) = 2 - sqrt(2).
    # T2*=21/5 - 6 sqrt(2)/5 and T3*=3/5 + 6 sqrt(2)/5.
    x = (21 + 5 * eps - 5 * t2) / 6
    y = (5 * t3 - 3 - 5 * eps) / 6
    return t1 <= F(6, 5) + eps and x >= 0 and x * x >= 2 and (y <= 0 or y * y <= 2)


def find_exact(k, known):
    # Doubling then bisection with lower two weights fixed. Top deadline
    # requires large g1. The other two mean times increase with g1.
    if not priority_feasible(known, k):
        raise ValueError()
    high = known[0]
    answer = known
    candidates = 0
    for q in range(1, 2 * high // (k - 2) + 1):
        if q * (k - 2) > 2 * high:
            break
        # Necessary |p/q - sqrt2| <= 36/k. Round the open search outward.
        center = isqrt(2 * q * q)
        width = ceil(F(36 * q, k))
        for p in range(max(1, center - width), center + width + 2):
            if p * (k - 2) > 2 * high:
                continue
            candidates += 1
            left, right = 1, high
            while left < right:
                mid = (left + right) // 2
                if times([mid, q, p], [0])[0] <= F(6, 5) + F(1, k):
                    right = mid
                else:
                    left = mid + 1
            if priority_feasible([left, q, p], k) and left < high:
                high = left
                answer = [high, q, p]
    return answer, candidates


def direct_met(g, i, k):
    # The three-class Cramer solution in integer polynomials, in a second solver.
    x, y, z = g[i], g[(i + 1) % 3], g[(i + 2) % 3]
    D = 10 * (x * x * (y + z) + y * y * (z + x) + z * z * (x + y)) + 21 * x * y * z
    N = 6 * (
        2 * x * x * (y + z)
        + x * (3 * y * y + 7 * y * z + 3 * z * z)
        + 5 * y * z * (y + z)
    )
    if i == 0:
        return 5 * k * N <= (6 * k + 5) * D
    if i == 1:
        v = (21 * k + 5) * D - 5 * k * N
        return v >= 0 and v * v >= 72 * (k * D) ** 2
    v = 5 * k * N - (3 * k + 5) * D
    return v <= 0 or v * v <= 72 * (k * D) ** 2


def ordered_update(k, bound):
    # No pair enumeration and no information about rational approximations.
    g = [1] * 3
    iterations = 0
    while True:
        progress = False
        for i in (2, 1, 0):
            if direct_met(g, i, k):
                continue
            progress = True
            low = g[i]
            high = bound
            assert low < high
            while low + 1 < high:
                mid = (low + high) // 2
                g[i] = mid
                if direct_met(g, i, k):
                    high = mid
                else:
                    low = mid
            g[i] = high
            iterations += 1
        if not progress:
            break
    assert priority_feasible(g, k)
    return g, iterations


if __name__ == "__main__":
    for k in [100, 500, 1000, 2500, 10000, 50000, 10**5, 10**6, 10**8, 10**10, 10**12]:
        p = q = 1
        while q * q < 4 * k:
            p, q = p + 2 * q, p + q
        assert abs(p * p - 2 * q * q) == 1 and 1 <= F(p, q) <= 2
        assert q * q < 36 * k
        h = 8 * (p + q) * k
        assert priority_feasible([h, q, p], k)
        assert h * h <= (144**2) * k**3
        if k <= 10**8:
            x, it = ordered_update(k, h)
            assert (25 * x[0]) ** 2 >= k**3
            print("inverse tolerance", k, "least by updates", *x, "increases", it)
        if k <= 100000:
            candidate, attempts = find_exact(k, [h, q, p])
            assert priority_feasible(candidate, k)
            assert candidate[0] == x[0]
            print("minimum cap and lower weights", *candidate, "tested pairs", attempts)
        else:
            print("inverse tolerance", k, "certified cap and lower weights", h, q, p)
