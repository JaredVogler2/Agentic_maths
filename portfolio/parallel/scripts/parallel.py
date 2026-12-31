"""Exact rational falsification of Wang and Cheng (2022), conjecture (2).

Two routes: logarithmic derivative via reversed hazards and a finite
comparison by differentiating the product CDF one factor at a time.
"""

from fractions import Fraction as F


def slope(rates, q):
    # Here q = exp(t). All exponents and all multiplicities are integers.
    z = [a / (q**a - 1) for a in rates]
    return sum(z) - sum(v * (a + v) for a, v in zip(rates, z)) / sum(z)


def density_pair(rates, q):
    # Common denominator d**sum(rates). No hazard rates and no logarithms.
    # CDF and its first derivative start with the empty product.
    d, u = q.numerator, q.denominator
    cdf, pdf = 1, 0
    for a in rates:
        du, dd = u**a, d**a
        pdf, cdf = pdf * (dd - du) + cdf * a * du, cdf * (dd - du)
    assert cdf > 0 and pdf > 0
    return pdf, d ** sum(rates)


def ratio_pair(x, y, q):
    a, b = density_pair(x, q)
    c, d = density_pair(y, q)
    return a * d, b * c


def check_cone(x, y):
    assert x == sorted(x) and y == sorted(y) and min(x + y) > 0 and len(x) == len(y)
    v = [b - a for a, b in zip(x, y)]
    assert v[0] == 1 and set(v) <= {0, 1, -1}
    split = next((i for i, j in enumerate(v) if j < 0), len(v))
    assert max(v[split:], default=0) <= 0 and sum(v) >= 0


def test(x, y, p, q):
    check_cone(x, y)
    l, r = slope(x, p), slope(y, p)
    assert l < r and p < q
    a, b = ratio_pair(x, y, p)
    c, d = ratio_pair(x, y, q)
    assert a * d > b * c
    print(
        len(x),
        "slope difference %.11f, ratio at two times %.13f > %.13f"
        % (l - r, a / b, c / d),
    )
    return l, r


if __name__ == "__main__":
    x = [1000] + [1001] * 7 + [1280] * 13
    y = [1001] * 8 + [1281] * 13
    p, q = F(101, 100), F(100, 99)
    l, r = test(x, y, p, q)
    assert F(-1032438310, 10**6) < l < F(-1032438309, 10**6)
    assert F(-1032437540, 10**6) < r < F(-1032437539, 10**6)
    assert F(-770, 10**6) < l - r < F(-769, 10**6)
    # The conjecture predicts an increasing ratio. It increases again later.
    assert slope(x, F(11, 10)) > slope(y, F(11, 10))
    # Equal total hazards. Twelve positive and twelve negative unit changes.
    xb = [660] + [661] * 10 + [818] * 11 + [2100] * 12
    yb = [661] * 11 + [819] * 11 + [2099] * 12
    assert sum(xb) == sum(yb)
    e, f = test(xb, yb, F(61, 60), (F(61, 60) + F(60, 59)) / 2)
    assert F(-45, 10**6) < e - f < F(-44, 10**6)
    # Smaller integer rates give a certificate readable by hand at log(2).
    a, b = test([12] + [13] * 10 + [17] * 25, [13] * 11 + [18] * 25, F(2), F(201, 100))
    assert a == F(-465957160718120678043, 34682476363376619709)
    assert b == F(-4885937170740197, 363810383789909)
    # The larger 10,002-component model was an intermediate discovery.
    a = slope([1, 2] + [18] * 10000, F(2))
    b = slope([2, 2] + [19] * 10000, F(2))
    assert a < b
    print("larger earlier witness slope difference %.9f" % (a - b))
