"""Independent Erlang verification by integration of the finite survival sum."""

from pathlib import Path
import mpmath as mp
import numpy as np
from scipy.optimize import minimize_scalar

mp.mp.dps = 55


def product(a, b):
    out = [[0, 0] for i in range(len(a) + len(b) - 1)]
    for i, (c, d) in enumerate(a):
        for j, (e, f) in enumerate(b):
            out[i + j][0] += c * e - d * f
            out[i + j][1] += c * f + d * e
    return out


def independent_poly(k, n):
    # x=10^10 t, d=floor(10^10 tan(pi/(n-1))) / 10^10, z=(d+i)x.
    a = int(mp.tan(mp.pi / (n - 1)) * 10**10)
    b = 10**10
    c = [(k, 0), (a, b)]
    bar = [(k, 0), (a, -b)]
    w = [(1, 0)]
    powers = [w]
    for q in range(k + 1):
        w = product(w, bar)
        powers.append(product(powers[-1], c))
    # Clear |k+z|^(2k+2), accumulating real part after dividing by t.
    left = [[0, 0] for _ in range(k)]
    for j in range(1, k + 1):
        mult = j * (k + 1 - j) * k**j
        for i, (u, v) in enumerate(powers[k - j]):
            left[i][0] += u * mult
            left[i][1] += v * mult
    poly = product(product(left, w), [(a, b)])
    # t=s/(1-s) gives the Bernstein coefficients after homogenization.
    # Avoid rounding by instead supplying a common denominator.
    from math import factorial

    coeff = [u * (factorial(i) * factorial(2 * k - i)) for i, (u, v) in enumerate(poly)]
    assert len(coeff) == 2 * k + 1

    def positive(c, depth=0):
        if min(c) > 0:
            return 1
        assert depth < 96 and c[0] > 0 and c[-1] > 0
        l, r = [], []
        while c:
            l.append(c[0] << (len(c) - 1))
            r.append(c[-1] << (len(c) - 1))
            c = [u + v for u, v in zip(c, c[1:])]
        return positive(l, depth + 1) + positive(r[::-1], depth + 1)

    return positive(coeff)


def survival(k, z):
    # K = Laplace transform of the stop-loss evaluated by integrating the
    # Erlang survival sum. The derivative of each term gives H.
    v = k / (k + z)
    term = 1
    K = H = 0
    for j in range(1, k + 1):
        term *= v
        K += (k - j + 1) * term
        H += j * (k - j + 1) * (1 - v) * term
    return K / k**2, H / k**2


def checkshape():
    # Differentiate (1-Re Laplace) / s^2 numerically at the tangency.
    def fn(k, t):
        def w(u):
            return (1 - mp.re((1 + 1j * u) ** (-k))) / (u * u)

        return (mp.diff(w, t), mp.diff(w, t, 2))

    k, t = mp.findroot(fn, (mp.mpf("18.85"), mp.mpf(".389")))
    assert mp.mpf("18.85116938") < k < mp.mpf("18.85116939")
    print("numeric shape and contact", mp.nstr(k, 14), mp.nstr(t, 14))


def run():
    checkshape()
    records = Path("evidence/erlang_normal.txt").read_text().splitlines()
    cnt = pieces = witness = 0
    for line in records:
        if line.startswith("thresholds"):
            break
        a, b, n = map(int, line.split()[:3])
        if 0 < b <= 42:
            pieces += independent_poly(b, n)
            cnt += 1
        # Find another witness without reading the stored frequency or slope.
        dead = mp.tan(mp.pi / n) + mp.mpf("1e-12")

        def opt(x):
            return survival(a, x * complex(float(dead), 1))[1].real

        result = minimize_scalar(opt, bounds=(6.8, 8.1), method="bounded")
        t = mp.mpf(result.x)
        assert survival(a, t * (dead + 1j))[1].real < 0
        x, y = [
            survival(a, (t + sgn * mp.mpf("0.0001")) * (dead + 1j))[0].real
            for sgn in [-1, 1]
        ]
        assert (y - x) / 2 > mp.mpf("1e-13")
        witness += 1
    print("polynomial rechecks", cnt, "positive subintervals", pieces)
    print("separate Erlang speed witnesses", witness)
    # Re-optimize every integer shape to the last threshold with floating
    # evaluations at the two adjacent sector boundaries.
    total = 0
    for line in records:
        if line.startswith("thresholds"):
            break
        a, b, n = map(int, line.split()[:3])
        for k in range(a, (b or a) + 1):
            v = np.arange(1, k + 1)
            w = v * (k + 1 - v) / (k * k)
            for states in [n - 1, n]:
                d = np.tan(np.pi / states)

                def f(x):
                    p = k / (k + x * (d + 1j))
                    return float(((1 - p) * (w @ np.cumprod(np.full(k, p)))).real)

                h = minimize_scalar(f, bounds=(6.8, 8.1), method="bounded").fun
                assert (h < 0) == (states == n)
                total += 1
    print("local minimizations", total)


if __name__ == "__main__":
    run()
