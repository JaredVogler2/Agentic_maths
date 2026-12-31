"""All horizons for two explicit second-moment comparisons. Exact offline arithmetic."""

from fractions import Fraction as F
from math import comb, lcm, factorial


def upperexp(x):
    # bound exp(x) from above, |x| <= 1, absolute remainder dominated geometrically
    assert abs(x) <= 1
    return sum(x**i / factorial(i) for i in range(12)) + 2 * abs(x) ** 12 / factorial(
        12
    )


def exact(t, eta, N):
    h = (1 - t) / (1 - 2 * t)
    p = (h - F(1, 2)) / (h - t)
    assert p * t + (1 - p) * h == F(1, 2) and p * t * t + (1 - p) * h * h == F(1, 2)
    assert t >= 0 or t + 1 >= 0 and eta > 0
    tilt = sum(
        q * r * upperexp((y - a - eta) / 2)
        for y, q in [(0, F(3, 4)), (1, F(1, 4))]
        for a, r in [(t, p), (h, 1 - p)]
    )
    assert tilt < F(19, 20)
    scale = lcm(t.denominator, h.denominator, eta.denominator)
    a, b, c = [int(x * scale) for x in (t, h, eta)]
    # Conditional first and second positive powers of Bin(n,1/4) minus a threshold.
    C1 = [F(0)]
    C2 = [F(0)]
    means = [F(0)]
    m2 = [F(0)]
    for n in range(1, N + 1):
        tail = [(0, 0, 0)] * (n + 2)
        for i in range(n, -1, -1):
            w = comb(n, i) * 3 ** (n - i)
            v = scale * i
            z0, z1, z2 = tail[i + 1]
            tail[i] = (z0 + w, z1 + w * v, z2 + w * v * v)
        assert tail[0][0] == 4**n
        mean = second = masses = 0
        for j in range(n + 1):
            cut = n * c + j * a + (n - j) * b
            index = max(0, min(n + 1, cut // scale + 1))
            z0, z1, z2 = tail[index]
            w = comb(n, j) * p.numerator**j * (p.denominator - p.numerator) ** (n - j)
            masses += w
            mean += w * (z1 - z0 * cut)
            second += w * (z2 - 2 * z1 * cut + z0 * cut * cut)
        assert masses == p.denominator**n
        C1.append(F(mean, masses * n * 4**n * scale))
        C2.append(F(second, masses * n * 4**n * scale**2))
        means.append(means[-1] + C1[-1])
        m2.append(m2[-1] + C2[-1] + sum(C1[i] * C1[n - i] for i in range(1, n)))
    # Extra terms of the stationary cumulants. x_+^j <= j! 2^j exp(x/2).
    B = F(19, 20) ** (N + 1) * 20 / (N + 1)
    # Separate reflected-workload enumeration checks the first six horizons.
    from queues import both

    direct = both(
        {t + eta: p, h + eta: 1 - p} if t >= 0 else {1 + t: p, 1 + h: 1 - p},
        {0: F(3, 4), 1: F(1, 4)} if t >= 0 else {1 - eta: F(3, 4), 2 - eta: F(1, 4)},
        6,
        2,
    )
    assert all(m2[i + 1] == row[1] for i, row in enumerate(direct))
    return m2, sum(C2) + 8 * B + (sum(C1) + 2 * B) ** 2


if __name__ == "__main__":
    for t, eta in [(F(1, 100), F(0)), (F(-1, 10000), F(1, 1000))]:
        N = 260
        base = exact(F(0), eta, N)
        alt = exact(t, eta, N)
        if t > 0:
            assert base[0][-1] < 1 < base[1]
        small, big = (base, alt) if t > 0 else (alt, base)
        gaps = [x - y for x, y in zip(big[0], small[0])]
        assert gaps[1] <= 0
        print(
            "t, eta",
            t,
            eta,
            "n <=",
            N,
            "min gap n>=2",
            float(min(gaps[2:])),
            "at",
            2 + gaps[2:].index(min(gaps[2:])),
        )
        print(
            "small stationary upper",
            float(small[1]),
            "large finite lower",
            float(big[0][-1]),
        )
        assert min(gaps[2:]) > 0 and big[0][-1] > small[1]
