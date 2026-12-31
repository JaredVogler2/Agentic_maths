"""Check rare changes by exact forward sensitivities and by a count of near-zero returns.
Only the proofs establish conclusions about arbitrary orders and infinite sums.
"""

from collections import Counter
from math import comb, lcm
from fractions import Fraction as F


def direct(a, t, N):
    # A positive arrival has probability 3/4. Vary the probability of
    # using a fair split for a single draw. Differentiate at zero mixture.
    scale = lcm(2, a.denominator, t.denominator)
    b = int(scale * t)
    services = [(int(scale * a), 7), (3 * scale // 2, 1)]
    prob = Counter({0: 1})
    deriv = Counter()
    for n in range(1, N + 1):
        dst = Counter()
        dd = Counter()
        for s, p in services:
            for u, w in [(0, 1), (scale, 3)]:
                for z, v in prob.items():
                    dst[max(z + s - u, 0)] += p * w * v
                for z, v in deriv.items():
                    dd[max(z + s - u, 0)] += p * w * v
            for u, w in [(scale - b, 3), (scale + b, 3), (scale, -6)]:
                for z, v in prob.items():
                    dd[max(z + s - u, 0)] += p * w * v
        prob, deriv = dst, dd
        assert sum(prob.values()) == 32**n and sum(deriv.values()) == 0
        yield F(sum(x * c for x, c in deriv.items()), 2 * scale * 32**n)


def count(a, t, N):
    totals = F(0)
    visits = F(0)
    first = None
    scale = lcm(2, a.denominator, t.denominator)
    x = int(scale * a)
    b = int(t * scale)
    for m in range(1, N + 1):
        tally = 0
        close = 0
        for high in range(m + 1):
            total = (m - high) * x + high * (3 * scale // 2)
            P = comb(m, high) * 7 ** (m - high)
            for pos in range(m + 1):
                gap = abs(total - pos * scale)
                if not gap and first is None:
                    first = m
                if gap <= b:
                    prob = P * comb(m, pos) * 3**pos
                    if 2 * gap <= b:
                        close += prob
                        assert F(pos, m) >= a / 2
                    tally += prob * pos * (b - gap)
        totals += F(tally, 2 * m * scale * 32**m)
        visits += F(close, 32**m)
        assert totals >= t * a * visits / 8
        yield totals, visits, first


def audit():
    checks = 0
    for a in [F(1, 2), F(1, 4), F(3, 7), F(12, 29), F(17, 41), F(13, 37)]:
        for t in [F(1, 8), F(1, 64), F(1, 1024), F(1, 1 << 30)]:
            for u, (v, visits, first) in zip(direct(a, t, 48), count(a, t, 48)):
                assert u == v
                checks += 1
        assert first <= a.denominator and visits > 0
        print("rational lower point", a, "first exact return", first)
    print("exact derivative identities", checks)
    # Check the rational norm gap proof for the irrational lower point sqrt(2)/4.
    nbr = 0
    for m in range(1, 151):
        for i in range(m + 1):
            for j in range(m + 1):
                c, d = m - i, 6 * i - 4 * j
                assert 2 * c * c - d * d != 0 and 2 * c + abs(d) <= 12 * m
                nbr += 1
    print("nonzero norm / conjugate comparisons", nbr)
    # Irrational rapidly approximated by rationals. Verify the first witness,
    # then use the proven inequalities with symbolic exponents.
    m = 4
    m2 = m * (1 << (12 * m))
    delta = F(1, m2)
    assert m * delta < F(2, 1 << (12 * m)) < F(1, 32**m)
    assert F(1, 4) + 2 * delta < F(1, 3)
    for n in [4, m2]:
        assert 12 * n - 1 - 5 * n == 7 * n - 1 > 0
    print("first two denominators", m, m2)


if __name__ == "__main__":
    audit()
