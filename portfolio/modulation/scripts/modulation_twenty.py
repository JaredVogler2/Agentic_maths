"""Rational certificate for a one-sided sector representation up to 20 states."""

from fractions import Fraction as F
from math import comb, factorial


def exp_lower(t, m):
    return sum(t**i / factorial(i) for i in range(m + 1))


def trig(t, m):
    return sum(
        (-1) ** i * t ** (2 * i + 1) / factorial(2 * i + 1) for i in range(m + 1)
    )


def mach(k, m):
    return sum((-1) ** i * F(1, (2 * i + 1) * k ** (2 * i + 1)) for i in range(m + 1))


def constants():
    p = 16 * mach(5, 23) - 4 * mach(239, 24)
    q = 16 * mach(5, 24) - 4 * mach(239, 23)
    assert 3 < p < q < F(22, 7)
    lo = trig(p / 20, 11)
    hi = trig(q / 20, 12)
    S = F(15643446504023, 10**14)
    assert S <= lo < hi < S + F(1, 10**14)
    assert F(39, 250) < S < hi < F(4, 25)
    # Bound log(2)*P(0), P is the correction density.
    assert exp_lower(F(694, 1000), 6) > 2
    angle = q / 11
    bound = trig(angle, 4) / (1 - angle**2 / 2)
    assert F(694, 1000) * bound / (2 * 11 * p / 20) < F(2, 33)
    assert 16 / exp_lower(14 * F(39, 250), 9) < 2 * (1 - 2 * F(4, 25) ** 2)
    assert F(5, 6) * (1 - F(4, 25) ** 2) > F(4, 25) / 2 + 2 * F(4, 25) ** 2
    return S


def bernstein():
    # [exp(z)*(z^2-7z+14)-7(z+2)]/z^2 through z^5, later terms positive.
    coeff = [F(j * j - 8 * j + 14, factorial(j)) for j in range(2, 8)]
    out = []
    for a in range(4):
        power = [
            sum(coeff[k] * comb(k, j) * a ** (k - j) for k in range(j, 6))
            for j in range(6)
        ]
        for i in range(6):
            out.append(sum(power[j] * F(comb(i, j), comb(5, j)) for j in range(i + 1)))
    assert min(out) > F(8, 100)
    return out


def evaluate(S, order=80, mesh=40):
    # Re H(x exp(i A)) on rational grid. T_j(S) by Chebyshev recurrence.
    # Horner using integers avoids rounding.
    e, d = S.numerator, S.denominator
    a = [1, e]
    for k in range(2, order + 1):
        a.append(2 * e * a[-1] - d * d * a[-2])
    fct = factorial(order + 2)
    coeff = [0] + [
        2
        * ((-1) ** (k - 1))
        * k
        * a[k]
        * (fct // factorial(k + 2))
        * (mesh * d) ** (order - k)
        for k in range(1, order + 1)
    ]
    den = fct * (mesh * d) ** order
    err = F(4 * (order + 1) * 14 ** (order + 1), factorial(order + 3)) + F(
        4 * 14, 4 * 10**14
    )
    assert err < F(1, 10**12)
    # Uniform error for linear interpolation, |(2 Re H)''| <= 2.
    gap = F(2, 8 * mesh * mesh)
    assert 2 * (F(1, 6) + F(14, 20)) < 2
    for l, r, bound in [
        (F(1), F(29, 4), F(2, 77)),
        (F(29, 4), F(14), F(1, 77) + F(8, 33 * 37) + F(2, 33 * 33)),
    ]:
        assert (l * mesh).denominator == (r * mesh).denominator == 1
        data = []
        for i in range(int(l * mesh), int(r * mesh) + 1):
            value = 0
            for c in reversed(coeff):
                value = value * i + c
            data.append((F(value, den) - err, F(i, mesh)))
        v, point = min(data)
        assert v - bound - gap > F(1, 10**4)
        print("interval", l, r, "nodes", len(data), "min node", point)
        print(
            "lower millionths",
            (v * 10**6) // 1,
            "net millionths",
            ((v - bound - gap) * 10**6) // 1,
        )


if __name__ == "__main__":
    S = constants()
    b = bernstein()
    print("Bernstein terms", len(b), "minimum", min(b))
    evaluate(S)
