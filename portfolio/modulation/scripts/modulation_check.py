"""Numerical adversarial checks, separate from the rational grid proof."""

import numpy as np
from scipy.linalg import expm
from scipy.integrate import quad


def H(z):
    return ((2 + z) * np.exp(-z) + z - 2) / (z * z)


def G(z):
    def f(u):
        return H(np.exp(u) * z) / np.cosh(6 * u)

    return 6 / np.pi * quad(f, -5, 5, epsabs=2.0e-12, complex_func=True, limit=200)[0]


def J(y):
    def integrand(u):
        return u**3 * (2 - 2 * np.cos(y * u) - y * u * np.sin(y * u)) / (1 + u**12)

    return quad(integrand, 0, 40, epsabs=1.0e-10, limit=500)[0]


def matrix_check(q, p, c):
    # Integral of (1-2t) exp(c*t Q) via a block exponential.
    n = len(q)
    z = np.zeros((n, n))
    I = np.eye(n)
    aug = np.block([[q * c, I, z], [z, z, I], [z, z, z]])
    e = expm(aug)
    result = 2 * e[:n, 2 * n :] - e[:n, n : 2 * n]
    assert np.max(np.abs(p @ q)) < 1.0e-10
    s = np.sqrt(p)
    t = (s[:, None] * result) / s[None, :]
    v = np.linalg.eigvalsh((t + t.T) / 2 + np.outer(s, s))[0]
    assert v > 0
    return v


if __name__ == "__main__":
    a = np.pi / 12
    for z in (0.05, 0.5, 1.5, 3, 6, 8, 10, 20, 1 + 3j, 5 + 9j, 0.22 + 0.7j):
        assert abs(H(z) - (G(z * np.exp(1j * a)) + G(z * np.exp(-1j * a))) / 2) < 1.0e-8
    for y in (1, 2.8, 3, 5, 7.8, 7.94, 8, 8.1, 10, 13, 16, 22, 40):
        assert abs(G(y * 1j).real - 12 * J(y) / (np.pi * y * y)) < 1.0e-8 and J(y) > 0
    rng = np.random.default_rng(74015)
    count = 0
    minimum = 1
    for n in range(2, 13):
        cycle = np.roll(np.eye(n), 1, axis=1)
        for k in range(24):
            # Weighted cycle flows preserve stationarity even with random holding rates.
            flux = cycle.copy()
            for _ in range(k % 8):
                ix = rng.choice(n, size=rng.integers(2, n + 1), replace=False)
                flux[ix, np.roll(ix, 1)] += rng.uniform(0.1, 1)
            p = np.exp(rng.uniform(-1.5, 1.5, n) if k else np.zeros(n))
            p /= p.sum()
            q = flux / p[:, None]
            q -= np.diag(q.sum(axis=1))
            q /= np.max(-np.diag(q))
            for c in (0.08, 0.5, 2, 7, 15.0, 40.0, 128.0):
                minimum = min(minimum, matrix_check(q, p, c))
                count += 1
    print("positive matrix checks", count, "minimum above 1e-6", minimum > 1.0e-6)
    # Control: direct covariance integrals for a unit-service directed cycle.
    for n in (12, 23, 24):
        d = np.tan(np.pi / n)

        def v(c):
            return quad(
                lambda t: (1 - t) * np.exp(-d * c * t) * np.cos(c * t) / 2, 0, 1
            )[0]

        inc = v(7.9) - v(7.5)
        assert (inc > 0) == (n == 24)
        print("cycle", n, "second order difference %.10f" % inc)
