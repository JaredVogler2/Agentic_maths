#!/usr/bin/env python3
"""Fast numerical screener (NOT a certificate): all 20 complex solutions of the K4 Kuramoto / 4-bus PV system
by a vectorised parameter homotopy from a stored generic start point.

Parameters p = (b12, b13, b14, b23, b24, b34, P1, P2, P3); node 4 is the reference (x4 = 1, y4 = 0).
Variables z = (x1, y1, x2, y2, x3, y3).
Equations: x_i^2 + y_i^2 - 1 ; sum_k b_ik (y_i x_k - x_i y_k) - P_i.
Real counts found here are only screening values; acceptance uses verification/exact_count.py.
"""
import numpy as np
import json, os

PAIRS = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
HERE = os.path.dirname(os.path.abspath(__file__))


def bmat(p):
    B = np.zeros((5, 5), dtype=complex)
    for t, (i, k) in enumerate(PAIRS):
        B[i, k] = B[k, i] = p[t]
    return B


def F_and_J(Z, p):
    """Z: (m,6) complex; p: (9,) complex. Returns F (m,6), J (m,6,6), Fp (m,6,9)."""
    m = Z.shape[0]
    x = np.ones((m, 5), dtype=complex); y = np.zeros((m, 5), dtype=complex)
    x[:, 1], y[:, 1], x[:, 2], y[:, 2], x[:, 3], y[:, 3] = Z.T
    B = bmat(p)
    F = np.zeros((m, 6), dtype=complex)
    J = np.zeros((m, 6, 6), dtype=complex)
    Fp = np.zeros((m, 6, 9), dtype=complex)
    col = {1: (0, 1), 2: (2, 3), 3: (4, 5)}
    for i in (1, 2, 3):
        r1, r2 = 2 * (i - 1), 2 * (i - 1) + 1
        F[:, r1] = x[:, i] ** 2 + y[:, i] ** 2 - 1
        J[:, r1, col[i][0]] = 2 * x[:, i]; J[:, r1, col[i][1]] = 2 * y[:, i]
        s = -p[5 + i]
        for k in (1, 2, 3, 4):
            if k == i:
                continue
            bik = B[i, k]
            term = y[:, i] * x[:, k] - x[:, i] * y[:, k]
            s = s + bik * term
            # d/dx_i, d/dy_i
            J[:, r2, col[i][0]] += -bik * y[:, k]
            J[:, r2, col[i][1]] += bik * x[:, k]
            if k != 4:
                J[:, r2, col[k][0]] += bik * y[:, i]
                J[:, r2, col[k][1]] += -bik * x[:, i]
            t = PAIRS.index((min(i, k), max(i, k)))
            Fp[:, r2, t] = term
        F[:, r2] = s
        Fp[:, r2, 5 + i] = -1
    return F, J, Fp


def newton(Z, p, iters=5):
    for _ in range(iters):
        F, J, _ = F_and_J(Z, p)
        try:
            dZ = np.linalg.solve(J, F[..., None])[..., 0]
        except np.linalg.LinAlgError:
            break
        Z = Z - dZ
    return Z


def track(Z0, p0, p1, rng, nsteps_min=60):
    """Track all start solutions Z0 at p0 to p1 along a complex detour path."""
    d = rng.normal(size=9) + 1j * rng.normal(size=9)
    d *= np.linalg.norm(p1 - p0) / np.linalg.norm(d)
    def par(s):
        return (1 - s) * p0 + s * p1 + s * (1 - s) * d
    def dpar(s):
        return -p0 + p1 + (1 - 2 * s) * d
    Z = Z0.copy()
    s = 0.0; h = 1.0 / nsteps_min
    while s < 1.0:
        h = min(h, 1.0 - s)
        # RK2 predictor
        F, J, Fp = F_and_J(Z, par(s))
        v1 = -np.linalg.solve(J, (Fp @ dpar(s))[..., None])[..., 0]
        Zm = Z + 0.5 * h * v1
        F, J, Fp = F_and_J(Zm, par(s + 0.5 * h))
        v2 = -np.linalg.solve(J, (Fp @ dpar(s + 0.5 * h))[..., None])[..., 0]
        Zp = Z + h * v2
        # corrector
        Zc = Zp
        ok = True
        for it in range(3):
            F, J, _ = F_and_J(Zc, par(s + h))
            dZ = np.linalg.solve(J, F[..., None])[..., 0]
            Zc = Zc - dZ
            if it == 0:
                n0 = np.max(np.abs(dZ))
        if not np.all(np.isfinite(Zc)) or n0 > 1e-2 * (1 + 0) or np.max(np.abs(dZ)) > 1e-8:
            h *= 0.5
            if h < 1e-7:
                return None
            continue
        Z = Zc; s += h
        if n0 < 1e-4:
            h = min(h * 1.6, 0.1)
    return newton(Z, p1, 3)


def load_start():
    d = json.load(open(os.path.join(HERE, 'start_solutions.json')))
    p0 = np.array([complex(*v) for v in d['p0']])
    Z0 = np.array([[complex(*c) for c in row] for row in d['Z0']])
    return p0, Z0


def solve_all(p1, rng=None, tries=3, start=None):
    rng = rng or np.random.default_rng()
    p0, Z0 = start or load_start()
    for _ in range(tries):
        Z = track(Z0, p0, np.asarray(p1, dtype=complex), rng)
        if Z is None:
            continue
        F, J, _ = F_and_J(Z, np.asarray(p1, dtype=complex))
        if np.max(np.abs(F)) > 1e-9:
            continue
        # distinctness
        D = np.abs(Z[:, None, :] - Z[None, :, :]).max(axis=2) + np.eye(len(Z))
        if D.min() < 1e-6:
            continue
        return Z
    return None


def count_real(Z, tol=1e-7):
    im = np.abs(Z.imag).max(axis=1)
    return int(np.sum(im < tol)), np.sort(im)
