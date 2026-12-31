"""A direct quadrature check on the six orders, with exact convexity bounds at ratio 9."""

from itertools import permutations
from math import exp, factorial
from fractions import Fraction as F
from scipy.integrate import quad
from scipy.special import gammainc
from scipy.optimize import least_squares
from appointment_order import terms

mixtures = {
    "A": [(1, 1.0, 1.0)],
    "B": [(2, 4.0, 0.8), (2, 2 / 3, 0.2)],
    "C": [(2, 2.0, 1.0)],
}


def pdf(i, x):
    return sum(
        p * u**k * x ** (k - 1) * exp(-u * x) / factorial(k - 1)
        for k, u, p in mixtures[i]
    )


def cdf(i, x):
    return sum(p * gammainc(k, u * x) for k, u, p in mixtures[i])


def loss(i, x):
    return sum(
        p * (x * gammainc(k, u * x) - k / u * gammainc(k + 1, u * x))
        for k, u, p in mixtures[i]
    )


def integrate(i, j, x, y, fun):
    return (
        cdf(i, x) * fun(j, y)
        + quad(
            lambda v: pdf(i, x + v) * fun(j, y - v), 0, y, epsabs=1e-13, epsrel=1e-13
        )[0]
    )


def solution(i, j, g):
    def gradient(z):
        x, y = z
        return [
            cdf(i, x) * (1 + (g + 1) * (1 - cdf(j, y))) - 1,
            (g + 1) * integrate(i, j, x, y, cdf) - 1,
        ]

    guess = [
        float(g) ** (-1 / mixtures[i][0][0]),
        float(g) ** (-1 / (mixtures[i][0][0] + mixtures[j][0][0])),
    ]
    if g < 0.1:
        guess = [3.0, 4.0]
    s = least_squares(
        gradient, guess, bounds=(0, 10), xtol=1e-13, gtol=1e-13, ftol=1e-14
    )
    assert max(map(abs, s.fun)) < 1e-9
    x, y = s.x
    cost = 3 - 2 * x - y + (g + 2) * loss(i, x) + (g + 1) * integrate(i, j, x, y, loss)
    return cost, x, y


def certificate(i, j, g, x, y):
    # Reuse the polynomial integration in appointment_order with larger degrees.
    # Every completion lies before x+y. Densities through odd degree 33
    # stay nonnegative here, since exp(-4)>1/100 and 4^34/34!<1/100.
    assert g == 9 and x + y < 1 and 4**34 * 100 < factorial(34)
    low = terms(i, j, x, y, 33, True)
    high = terms(i, j, x, y, 32, True)
    assert all(0 <= a <= b for a, b in zip(low, high))

    def cost(q):
        return 3 - 2 * x - y + (g + 2) * q[3] + (g + 1) * q[4]

    # Absolute appointment times of an optimum are in [0,3] by idle cost.
    grad_x = max(
        abs(u[0] * (1 + (1 + g) * (1 - v[1])) - 1)
        for u, v in [(low, high), (high, low)]
    )
    grad_last = max(abs((1 + g) * u[2] - 1) for u in (low, high))
    return cost(low) - 3 * (grad_x + grad_last), cost(high)


if __name__ == "__main__":
    wins = 0
    sols = {}
    for g in [
        0.1,
        0.3,
        0.5,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        12,
        15,
        20,
        25,
        30,
        50,
        100,
        300,
        1000,
        10**4,
    ]:
        rows = []
        for i, j, k in permutations("ABC"):
            obj, x, y = solution(i, j, g)
            rows.append((obj, i + j + k))
            if g == 9:
                a, b = [F(round(float(v) * 10**11), 10**11) for v in (x, y)]
                lo, hi = certificate(i, j, g, a, b)
                assert 0 <= hi - lo < F(1, 10**7)
                assert float(lo) - 1e-12 <= obj <= float(hi) + 1e-12
                scale = 10**7
                sols[i + j + k] = (lo * scale // 1, -((-hi * scale) // 1))
                print(i + j + k, "gaps", a, b, "enclosure x 1e7", *sols[i + j + k])
        rows.sort()
        assert rows[1][0] > rows[0][0] + 1e-7
        if g >= 9:
            assert rows[0][1] == "CBA"
            wins += 1
        print("cost ratio", g, "best", rows[0][1], "runner-up", rows[1][1])
    assert all(sols["CBA"][1] < sols[q][0] for q in sols if q != "CBA")
    print("strict CBA wins at ratios >=9", wins)
