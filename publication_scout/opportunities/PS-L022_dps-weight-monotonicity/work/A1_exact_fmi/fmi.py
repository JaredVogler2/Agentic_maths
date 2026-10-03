#!/usr/bin/env python3
"""Exact (rational) and floating-point solvers for the Fayolle-Mitrani-Iasnogorodski (FMI 1980) linear system of the
M/M/1 discriminatory processor sharing (DPS) queue.

Model: M classes, Poisson arrivals lambda_k, exponential work with rate mu_k, DPS weights g_k > 0.  The class mean
sojourn times T_k solve (Osipova 2008, eq. (1), quoting FMI 1980)

    T_k (1 - sum_j lam_j g_j / (mu_j g_j + mu_k g_k)) - sum_j lam_j g_j T_j / (mu_j g_j + mu_k g_k) = 1 / mu_k.

Mean number in system E[N] = sum_k lam_k T_k (Little).  Everything here is a pure function of (lam, mu, g).

Exact routines use fractions.Fraction and plain Gaussian elimination (no pivoting issues: exact arithmetic, we pivot
on any non-zero entry).  Float routines use numpy and also return d E[N] / d x_m, where x_m = log(g_{m+1}/g_m)
(m = 1..M-1), i.e. the derivative when the weights of the block {m+1, ..., M} are multiplied by a common factor e^x.
"""
from fractions import Fraction
import numpy as np


# ----------------------------------------------------------------------------------------------------------------
# exact
# ----------------------------------------------------------------------------------------------------------------
def F(x):
    """Coerce int / str / Fraction to Fraction (refuses floats, to keep exactness honest)."""
    if isinstance(x, float):
        raise TypeError("float passed to exact routine: %r" % (x,))
    return Fraction(x)


def fmi_system_exact(lam, mu, g):
    lam = [F(v) for v in lam]
    mu = [F(v) for v in mu]
    g = [F(v) for v in g]
    M = len(lam)
    assert len(mu) == M and len(g) == M
    assert all(v > 0 for v in lam + mu + g), "parameters must be positive"
    rho = sum(l / m for l, m in zip(lam, mu))
    assert rho < 1, "unstable: rho = %s" % rho
    A = [[Fraction(0)] * M for _ in range(M)]
    b = [1 / mu[k] for k in range(M)]
    for k in range(M):
        s = Fraction(0)
        for j in range(M):
            c = lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k])
            s += c
            A[k][j] -= c
        A[k][k] += 1 - s
    return A, b


def solve_exact(A, b):
    """Gaussian elimination over Q.  Returns x with A x = b; raises if singular."""
    M = len(A)
    Ab = [list(A[i]) + [b[i]] for i in range(M)]
    for col in range(M):
        piv = next((r for r in range(col, M) if Ab[r][col] != 0), None)
        if piv is None:
            raise ZeroDivisionError("singular system")
        Ab[col], Ab[piv] = Ab[piv], Ab[col]
        p = Ab[col][col]
        for r in range(M):
            if r != col and Ab[r][col] != 0:
                f = Ab[r][col] / p
                for c in range(col, M + 1):
                    Ab[r][c] -= f * Ab[col][c]
    return [Ab[i][M] / Ab[i][i] for i in range(M)]


def T_exact(lam, mu, g):
    A, b = fmi_system_exact(lam, mu, g)
    T = solve_exact(A, b)
    # residual check (exact): must be identically zero
    for k in range(len(A)):
        assert sum(A[k][j] * T[j] for j in range(len(A))) == b[k]
    return T


def EN_exact(lam, mu, g):
    T = T_exact(lam, mu, g)
    return sum(F(l) * t for l, t in zip(lam, T))


# ----------------------------------------------------------------------------------------------------------------
# float
# ----------------------------------------------------------------------------------------------------------------
def fmi_system_float(lam, mu, g):
    lam = np.asarray(lam, float)
    mu = np.asarray(mu, float)
    g = np.asarray(g, float)
    den = mu[None, :] * g[None, :] + mu[:, None] * g[:, None]        # den[k, j] = mu_j g_j + mu_k g_k
    C = lam[None, :] * g[None, :] / den                               # C[k, j]
    A = -C + np.diag(1.0 - C.sum(axis=1))
    b = 1.0 / mu
    return A, b, den


def EN_float(lam, mu, g):
    A, b, _ = fmi_system_float(lam, mu, g)
    T = np.linalg.solve(A, b)
    return float(np.dot(lam, T)), T


def EN_and_grad_float(lam, mu, g):
    """Return E[N], T and the vector (dE[N]/dx_m)_{m=1..M-1}, x_m = log(g_{m+1}/g_m), other x fixed.

    dA/dx: for C[k,j] = lam_j g_j / (mu_j g_j + mu_k g_k) and g_j' = g_j s_j (s_j = 1 if j > m else 0):
        dC[k,j]/dx = lam_j mu_k g_j g_k (s_j - s_k) / den[k,j]^2.
    A = -C + diag(1 - rowsum C) so dA = -dC - diag(rowsum dC).  dT = -A^{-1} dA T.
    """
    lam = np.asarray(lam, float)
    mu = np.asarray(mu, float)
    g = np.asarray(g, float)
    M = len(lam)
    A, b, den = fmi_system_float(lam, mu, g)
    T = np.linalg.solve(A, b)
    EN = float(lam @ T)
    # adjoint: dEN = lam . dT = -lam . A^{-1} dA T = -w . dA T with w = A^{-T} lam
    w = np.linalg.solve(A.T, lam)
    grads = []
    base = lam[None, :] * mu[:, None] * g[None, :] * g[:, None] / den ** 2
    idx = np.arange(M)
    for m in range(1, M):
        s = (idx >= m).astype(float)                 # 0-based: classes m..M-1 are the block {m+1..M}
        dC = base * (s[None, :] - s[:, None])
        dA = -dC - np.diag(dC.sum(axis=1))
        grads.append(float(-w @ (dA @ T)))
    return EN, T, np.array(grads)


if __name__ == "__main__":
    # smoke test: PS with mu all equal -> E[N] = rho/(1-rho)
    lam = [Fraction(1, 5), Fraction(3, 10), Fraction(1, 10)]
    mu = [1, 1, 1]
    for g in ([1, 1, 1], [1, Fraction(1, 2), Fraction(1, 7)], [5, 3, 1]):
        print(g, EN_exact(lam, mu, g))
