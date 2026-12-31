"""Convex objective bounds for all six schedules of three equal-mean clients."""

from math import factorial, comb, exp
from fractions import Fraction as F
from itertools import permutations
from scipy.optimize import root
from numpy import log

g = 10**6
spec = {
    "A": [(F(1), 1, F(1))],
    "B": [(F(4, 5), 2, F(4)), (F(1, 5), 2, F(2, 3))],
    "C": [(F(1), 2, F(2))],
}


def density(person, degree):
    coeff = [F(0)] * (degree + 2)
    for w, m, r in spec[person]:
        for k in range(degree + 1):
            coeff[k + m - 1] += w * r**m * (-r) ** k / (factorial(k) * factorial(m - 1))
    return coeff


def cdf(pdf):
    return [F(0)] + [v / (i + 1) for i, v in enumerate(pdf)]


def value(poly, x):
    s = 0
    for a in reversed(poly):
        s = s * x + a
    return s


def terms(i, j, x, y, d, precise):
    f = density(i, d)
    G = cdf(density(j, d))
    if not precise:
        f = list(map(float, f))
        G = list(map(float, G))
    Fx = value(cdf(f), x)
    Mx = value(cdf(cdf(f)), x)
    # The standing integral is F_i(x) F_j(y) plus an ordinary convolution
    # of f_i(x+v) and F_j, with both factors expanded in powers of v.
    coeff = [Fx * v for v in G] + [F(0)] * len(f)
    for k in range(len(f)):
        a = value([comb(l, k) * f[l] for l in range(k, len(f))], x)
        for h, b in enumerate(G):
            coeff[k + h + 1] += a * b / ((k + h + 1) * comb(k + h, k))
    return Fx, value(G, y), value(coeff, y), Mx, value(cdf(coeff), y)


def bounds(i, j, x, y):
    assert 0 < x and 0 < y and x + y < F(1, 5)
    lo = terms(i, j, x, y, 13, True)
    hi = terms(i, j, x, y, 12, True)
    assert all(0 <= a <= b for a, b in zip(lo, hi))
    assert all(isinstance(v, F) for v in lo + hi)
    fl, fu = [
        3 - 2 * x - y + (g + 2) * mx + (g + 1) * my for _, _, _, mx, my in (lo, hi)
    ]
    gx = [a[0] * (1 + (g + 1) * (1 - b[1])) - 1 for a, b in ((lo, hi), (hi, lo))]
    gy = [(g + 1) * a[2] - 1 for a in (lo, hi)]
    # Differentiate in absolute appointments, both confined to [0,3].
    err = 3 * (max(map(abs, gx)) + max(map(abs, gy)))
    return fl - err, fu


points = {
    "ABC": ["12504777/12500000000000", "779433939569/100000000000000"],
    "ACB": ["10002591/10000000000000", "1150109608931/100000000000000"],
    "BAC": ["9889662651/25000000000000", "92501222777/12500000000000"],
    "BCA": ["39438531323/100000000000000", "326788251293/12500000000000"],
    "CAB": ["71126900441/100000000000000", "539587030999/50000000000000"],
    "CBA": ["35443256093/50000000000000", "64572438433/2500000000000"],
}


def main():
    for key, parts in spec.items():
        assert sum(w for w, m, r in parts) == 1
        assert sum(w * m / r for w, m, r in parts) == 1
        variance = sum(w * m * (m + 1) / r**2 for w, m, r in parts) - 1
        print(key, "variance", variance)
    sols = {}
    for i, j, k in permutations("ABC"):

        def residual(logs):
            x, y = map(exp, logs)
            q, s, z, _, _ = terms(i, j, x, y, 9, False)
            return [q * (1 + (g + 1) * (1 - s)) - 1, (g + 1) * z - 1]

        a = {"A": 1, "B": 2, "C": 2}
        guess = [g ** (-1 / a[i]), g ** (-1 / (a[i] + a[j]))]
        result = root(residual, log(guess), tol=1e-12)
        assert max(abs(v) for v in result.fun) < 1e-10
        x, y = map(F, points[i + j + k])
        assert max(abs(exp(t) - float(a)) for t, a in zip(result.x, (x, y))) < 1e-11
        l, u = bounds(i, j, x, y)
        scale = 10**8
        lower = l * scale // 1
        upper = -((-u * scale) // 1)
        assert upper - lower <= 2
        sols[i + j + k] = lower, upper
        print(i + j + k, "gaps", x, y, "cost x 10^8 in", lower, upper)
    assert all(sols["CBA"][1] < sols[key][0] for key in sols if key != "CBA")
    print("optimal CBA, variance order CAB")


if __name__ == "__main__":
    main()
