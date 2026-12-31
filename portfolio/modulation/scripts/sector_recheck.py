"""Independent Fourier, direct integration and nonsymmetric matrix tests."""

import numpy as np
from scipy.linalg import expm
from scipy.special import loggamma
from scipy.integrate import quad
from numpy import pi


def H(z, k):
    if abs(z) < 1.0e-3:
        a = 0 if not k else 1 / k
        return (1 + a) * (1 + 2 * a) * z * (1 / 6 - (1 + 3 * a) * z / 12)
    L = np.exp(-z) if not k else (1 + z / k) ** (-k)
    den = 1 if not k else 1 + z / k
    return ((2 + z / den) * L + z - 2) / (z * z)


def correction(x, n, k):
    a = pi / n
    b = pi / 2 + a
    theta = 2 * pi * a / b

    def kernel(t):
        return np.sin(theta) / (2 * b * (np.cosh(pi * t / b) + np.cos(theta)))

    val = quad(lambda t: kernel(t) * H(x * np.exp(t), k), -24, 24, epsabs=1.0e-12)[0]
    return 2 * H(x * np.exp(1j * (pi / 2 - a)), k).real - val


def Fourier(n, k):
    # Mellin transform evaluated on the imaginary axis. Gamma(1-iw)
    # times the service moment E[B^(2+iw)].
    a = pi / n
    w = np.arange(0.025, 265, 0.05)

    def logsin(x):
        return x + np.log(-np.expm1(-2 * x))

    g = loggamma(1 - 1j * w) - np.log((1 + 1j * w) * (2 + 1j * w))
    if k:
        g += loggamma(k + 2 + 1j * w) - loggamma(k) - (2 + 1j * w) * np.log(k)
    inv = g + logsin(pi * w) - logsin((pi / 2 + a) * w)

    def f(x):
        return np.exp(inv + 1j * w * np.log(x)).real.sum() * 0.05 / pi

    return f


def matrix(q, p, c):
    # Independent real quadrature in time, with an exact block-exponential
    # evaluation for the deterministic kernel and a survival polynomial
    # for the Erlang kernel.
    size = len(p)
    L = np.eye(size)
    null = np.zeros_like(q)
    A = expm(np.block([[q * c, L, null], [null, null, L], [null, null, null]]))
    H0 = 2 * A[:size, 2 * size :] - A[:size, size : 2 * size]
    k = 19
    V = np.linalg.solve(L - q * c / k, L)
    v = L.copy()
    H1 = null.copy()
    for i in range(1, k + 1):
        v = v @ V
        H1 += i * (k + 1 - i) * v
    H1 = H1 @ (L - V) / k**2
    assert np.max(np.abs(p @ q)) < 1.0e-11
    s = p**0.5
    for h in (H0, H1):
        adj = (s[:, None] * h) / s
        v = np.linalg.eigvalsh((adj + adj.T) / 2 + np.outer(s, s))[0]
        assert v > 1.0e-11, (size, c, v)


if __name__ == "__main__":
    for n, k, y in [
        (20, 0, 7.8219),
        (21, 0, 7.7959),
        (2990, 19, 7.33186),
        (2991, 19, 7.33186),
    ]:
        f = Fourier(n, k)
        points = [0.02, 0.1, 0.5, 1, 2, 5, 7, y, 8, 9, 10, 14, 20, 40, 80, 160]
        for x in points:
            assert abs(f(x) - correction(x, n, k)) < 2.0e-9, (n, x)
        print(
            n,
            "shape",
            k or "unit",
            "tests",
            len(points),
            "diagnostic density %.10f" % f(y),
        )
        assert (f(y) > 0) == (n in (20, 2990))
    rng = np.random.default_rng(86123)
    count = 0
    for n in range(2, 21):
        for trial in range(21):
            flow = np.roll(np.eye(n), 1, axis=1)
            for j in range(trial % 7):
                v = rng.permutation(n)[: rng.integers(2, n + 1)]
                flow[v, np.roll(v, 1)] += rng.uniform(0.1, 2)
            p = np.exp(rng.uniform(-1.4, 1.4, n))
            p /= p.sum()
            q = flow / p[:, None]
            q -= np.diag(q.sum(axis=1))
            q /= np.max(-np.diag(q))
            for c in [0.05, 0.5, 3, 10, 25, 50, 140]:
                matrix(q, p, c)
                count += 2
    print("operator tests", count)
