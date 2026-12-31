"""Bracket the critical Gamma shape by rational bounds on phase and amplitude."""

from fractions import Fraction as F


def atan(z):
    assert 0 < z < F(1, 2)
    v = sum((-1) ** k * z ** (2 * k + 1) / (2 * k + 1) for k in range(20))
    return v, v + z**41 / 41


def logsmall(t):
    assert 1 <= t <= 2
    z = (t - 1) / (t + 1)
    v = sum(2 * z ** (2 * k + 1) / (2 * k + 1) for k in range(18))
    return v, v + 2 * z**37 / (37 * (1 - z * z))


def log(t):
    assert t >= 1
    k = 0
    while t > 2:
        k += 1
        t /= 2
    a, b = logsmall(t)
    u, v = logsmall(F(2))
    return a + k * u, b + k * v


a, b = atan(F(1, 5))
c, d = atan(F(1, 239))
pi = 16 * a - 4 * d
PI = 16 * b - 4 * c


def phase(r, x):
    a, b = atan(x)
    c, d = atan(1 / (r * x))
    return r * a + c - 5 * PI / 2, r * b + d - 5 * pi / 2


def height(r, x):
    a, b = log(1 + r * (r + 1) * x * x / 2)
    c, d = log(1 + r * r * x * x)
    e, f = log(1 + x * x)
    return 2 * a - d - r * f, 2 * b - c - r * e


def certify(k, sign):
    r = k + 2
    assert 20 <= r <= 21
    l = F(3, 8)
    u = F(7, 16)
    assert phase(r, l)[1] < 0 < phase(r, u)[0]
    assert r * r * l * l > r - 2
    for i in range(41):
        x = (l + u) / 2
        a, b = phase(r, x)
        if a > 0:
            u = x
        else:
            assert b < 0
            l = x
    low = height(r, u)[0]
    high = height(r, l)[1]
    assert low <= high
    assert low > 0 if sign == 1 else high < 0
    print("shape", k, "root floor x1e10", l * 10**10 // 1, u * 10**10 // 1)
    print("log squared ratio floors x1e12", low * 10**12 // 1, high * 10**12 // 1)


if __name__ == "__main__":
    certify(F(18), -1)
    certify(F(1885116938, 10**8), -1)
    certify(F(1885116939, 10**8), 1)
    certify(F(19), 1)
