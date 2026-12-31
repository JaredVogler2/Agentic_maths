"""All generators up to 2,990 states for Erlang shape 19. Pure rationals."""

from fractions import Fraction as F
from erlang_normal import PI, pi, trig, slopes, value, bounds

k = 19
peak = F(20, 133)
x0 = F(7332, 1000)


def real(y):
    v = (1 + y / k) ** k
    return ((2 + y / (1 + y / k)) / v + y - 2) / (y * y)


def average(N=2048):
    # Integral over [0,1] of w(t)[F(x0 t)+F(x0/t)], w(t)=2t/(1+t^2)^2.
    # First cell estimated separately. Trapezoids on the rest.
    approx = F(0)
    err = 2 * peak / N**2
    for i in range(1, N + 1):
        t = F(i, N)
        v = 2 * t / (1 + t * t) ** 2 * (real(x0 * t) + real(x0 / t))
        w = F(v * 10**16 // 1 + 1, 10**16)
        approx += w / (2 * N) if i == 1 or i == N else w / N
        if i < N:
            err += F(40, 12 * N * N * i)
    assert approx + err < F(9427, 100000)
    print("correction integral, upper billionths", (approx + err) * 10**9 // 1 + 1)
    return approx + err


def main():
    n = 2990
    d = slopes(n)[0]
    bounds(k, d)
    assert F(1, 1000) < d < F(11, 10000)
    # s=sin(alpha), d=tan(alpha). Edge tails outside 1 <= x <= 24.
    assert (F(1) - d * d) * (1 + F(3, k)) / 12 > (1 + d * d) ** 2 * (1 + F(3, k)) * (
        1 + F(4, k)
    ) / 40
    # theta <= 2*pi*2/(n+2). kappa <= 2 tan(theta/2)/pi.
    arg = 2 * PI / (n + 2)
    cap = 2 * trig(arg, 1, 4) / ((1 - arg**2 / 2) * pi)
    I = average()
    assert I < peak
    count = 0
    limit = F(1)
    vals = {}

    def f(x):
        if x not in vals:
            vals[x] = 2 * value(k, d, x)
        return vals[x]

    def test(a, b):
        nonlocal count, limit
        # y=x sqrt(1+d*d), bound I at all y from the single grid.
        h = max(abs(a - x0), abs(b - x0)) / min(a, x0) + d * d / 2
        loss = cap * (peak - F(n, n + 2) * max(0, peak - I - peak * h))
        v = min(f(a), f(b))
        margin = v - (b - a) ** 2 / 12 - loss
        if margin > 0:
            count += 1
            limit = min(limit, margin)
            return
        assert b - a > F(1, 10**9), (a, b, margin)
        mid = (a + b) / 2
        test(a, mid)
        test(mid, b)

    test(F(1), F(24))
    assert count + 1 == len(vals)
    print("states", n, "subintervals", count, "margin x1e12", limit * 10**12 // 1)


if __name__ == "__main__":
    main()
