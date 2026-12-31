"""Retest both plateau edges by formal differentiation of the queue-length chain."""

from fractions import Fraction as F
from math import factorial as fact


# Treat H as an independent, fixed rational coefficient. Work modulo p**(d+1).
class Series(tuple):
    def __add__(x, y):
        return Series(a + b for a, b in zip(x, y))

    def __neg__(x):
        return Series(-a for a in x)

    def __sub__(x, y):
        return x + -y

    def scale(x, a):
        return Series(v * a for v in x)

    def __mul__(x, y):
        z = [0] * len(x)
        for i, v in enumerate(x):
            if v:
                for j in range(len(x) - i):
                    if y[j]:
                        z[i + j] += v * y[j]
        return Series(z)

    def shift(x):
        return Series((0,) + x[:-1])

    def exp(x):
        assert x[0] == 0
        ans = [1]
        for j in range(1, len(x)):
            ans.append(sum(i * x[i] * ans[j - i] for i in range(1, j + 1)) * F(1, j))
        return Series(ans)


def iterate(y, H):
    n = len(y)
    one = Series([1] + [0] * (len(y[0]) - 1))
    zero = one.scale(0)
    target = Series([1] * len(one))
    masses = []
    dist = [[one]]
    for i, yi in enumerate(y):
        x = one.scale(H) + yi
        a = [(-yi).exp()]
        for k in range(1, i + 1):
            a.append(a[-1] * x.scale(F(1, k)))
        masses.append(a)
        new = [zero] * (i + 2)
        for k, b in enumerate(dist[i]):
            for s in range(k + 1):
                new[k + 1 - s] = new[k + 1 - s] + (b * a[s]).shift()
        new[0] = one - sum(new[1:], zero)
        dist.append(new)
    # Marginal costs for one more outstanding exponential job
    # before the last appointment, then work backwards.
    delta = [target] * n
    result = y[:]
    for i in reversed(range(n)):
        w = [
            sum((masses[i][s] * delta[k - s] for s in range(k + 1)), zero)
            for k in range(i + 1)
        ]
        marginal = sum((b * v for b, v in zip(dist[i], w)), zero)
        result[i] = y[i] + marginal - target
        delta = [one + v.shift() for v in w[1:]]
    return result


def P(k, H):
    return sum(F((k - j) * k**j, k * fact(j)) * H**j for j in range(k))


def expect(N, k, H):
    d = min(k, N - k)
    a = F((d - 1) ** (d - 1), fact(d)) * H**d
    center = -P(d, H) + (P(d - 1, H) if d > 1 else 1)
    if k == N - k:
        return center
    if k < N - k:
        return a
    return -a + center


def main():
    total = 0
    for H in (2, 7, 23):
        for N in range(2, 13):
            d = max(2, N // 2)
            y = [Series([0] * (d + 1))] * N
            for _ in range(d):
                y = iterate(y, H)
            assert y == iterate(y, H)
            for k in range(1, N):
                order = min(k, N - k)
                delta = y[k] - y[k - 1]
                assert not any(delta[:order])
                assert delta[order] == expect(N, k, H), (
                    N,
                    k,
                    H,
                    delta,
                    expect(N, k, H),
                )
                if N == 2:
                    assert delta[2] == H
                total += 1
        print("exact formal solutions for gaps 2 through 12 at H =", H)
    print("verified coefficients of", total, "successive differences")
    for H in range(45):
        L = [F(1)]
        for d in range(1, 41):
            L.append(-sum(P(i + 1, H) * L[d - i] for i in range(1, d + 1)))
            assert -L[d] == F((d - 1) ** (d - 1), fact(d)) * H**d + (d == 1)
    print("inverse coefficient identity through order 40 at 45 integer arguments")


if __name__ == "__main__":
    main()
