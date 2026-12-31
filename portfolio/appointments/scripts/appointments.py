"""Numerical first-order equations and separate queue-length gradients."""

from math import factorial
from appointment_series import expect
from mpmath import mp


def busy(x):
    n = len(x) + 1
    B = mp.eye(n)
    for i in range(n - 1):
        vec = [mp.mpf(1)]
        for j in range(i, n - 1):
            A = [mp.exp(-x[j])]
            for k in range(1, len(vec)):
                A.append(A[-1] * x[j] / k)
            v = [mp.fdot(vec[: k + 1], A[k::-1]) for k in range(len(vec))]
            B[i, j + 1] = sum(v)
            vec = v + [mp.mpf(0)]
    return B


def getgh(x, gamma):
    B = busy(x)
    n = len(x) + 1
    q = [mp.mpf(1)]
    for j in range(1, n):
        q.append(1 - mp.fdot(q, [B[i, j] for i in range(j)]))
    h = [sum(B[i, j] for j in range(i, n)) + gamma * B[i, n - 1] for i in range(n)]
    residual = [q[i] * h[i] - 1 for i in range(n)]
    return q, h, [sum(residual[i:]) for i in range(1, n)]


def low(N, H, maxiter=60):
    p = mp.exp(-H)
    g = p / (1 - p)
    x = [mp.mpf(H)] * N
    for j in range(maxiter):
        q, h, r = getgh(x, g)
        if max(map(abs, r)) < mp.mpf("1e-145") * g:
            break
        x = [t + mp.log1p(-e / g) for t, e in zip(x, r)]
    return x


def high(N, g):
    times = [mp.mpf(0)] + [mp.root(factorial(k) / g, k) for k in range(1, N + 1)]
    for steps in range(60):
        x = [b - a for a, b in zip(times, times[1:])]
        assert min(x) > 0
        q, h, res = getgh(x, g)
        if max(map(abs, res)) < mp.mpf("1e-45"):
            return x
        for i in range(1, N + 1):
            times[i] /= mp.root(q[i] * h[i], i)
    raise AssertionError("did not converge")


def markov(x, g):
    # Chain of old customers present just before each appointment.
    dist = [[mp.mpf(1)]]
    masses = []
    for i, t in enumerate(x):
        a = [mp.exp(-t)]
        for k in range(i):
            a.append(a[-1] * t / (k + 1))
        masses.append(a)
        new = [mp.mpf(0)] * (i + 2)
        for k, b in enumerate(dist[i]):
            for s in range(k + 1):
                new[k + 1 - s] += b * a[s]
        new[0] = 1 - sum(new[1:])
        dist.append(new)
    value = [(1 + g) * k for k in range(len(x) + 1)]
    gradient = []
    for i in reversed(range(len(x))):
        row = []
        derivative = 0
        for k in range(i + 1):
            weights = masses[i][: k + 1]
            row.append(
                k
                + mp.fdot(weights, [value[k + 1 - j] - value[0] for j in range(k + 1)])
                + value[0]
            )
            derivative += dist[i][k] * mp.fdot(
                weights, [value[k + 1 - j] - value[k - j] for j in range(k + 1)]
            )
        gradient.append(g - derivative)
        value = row
    return gradient


def main():
    mp.dps = 250
    counts = [0, 0]
    for H in [24, 48]:
        p = mp.exp(-H)
        g = p / (1 - p)
        for N in range(2, 13):
            x = low(N, H)
            assert max(map(abs, markov(x, g))) < g * mp.mpf("1e-140")
            assert min(x) > 0
            for k in range(1, N):
                d = min(k, N - k)
                c = expect(N, k, H)
                if N == 2:
                    d, c = 2, H
                pred = p**d * c
                ratio = (x[k] - x[k - 1]) / pred
                assert abs(ratio - 1) < mp.mpf("1e-6")
                counts[0] += 1
            assert x.index(max(x)) + 1 == (2 if N == 2 else (N + 1) // 2)
            if N == 12:
                print("H", H, "gaps", N, "central difference", mp.nstr(x[6] - x[5], 10))
    for power in [84, 168]:
        g = mp.mpf(10) ** power
        for N in range(1, 9):
            x = high(N, g)
            assert max(map(abs, markov(x, g))) < mp.mpf("1e-44")
            assert all(a < b for a, b in zip(x, x[1:]))
            for k, t in enumerate(x, 1):
                pred = mp.root(factorial(k) / g, k)
                assert abs(t / pred - 1) < mp.mpf("0.04" if power == 84 else "0.002")
                counts[1] += 1
            if N == 8:
                print(
                    "log10 idle cost",
                    power,
                    "last gap ratio",
                    mp.nstr(x[-1] / pred, 12),
                )
    print(
        "small-cost differences",
        counts[0],
        "large-cost ratios",
        counts[1],
        "schedules",
        38,
    )


if __name__ == "__main__":
    main()
