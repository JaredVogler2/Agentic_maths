#!/usr/bin/env python3
"""Analytic validations of the exact FMI solver (fmi.py).  Prints how many objects each check covered.

V1  PS special case (all weights equal): T_k = 1/(mu_k (1 - rho)) exactly (M/G/1-PS formula).
V2  Equal service rates: E[N] = rho/(1 - rho) for every weight vector (total work is weight-independent).
V3  Strict-priority limit: g = (1, e, e^2, ...), e -> 0, converges to the preemptive-resume priority formula
    T_k = (1/mu_k)/(1 - s_{k-1}) + R_k / ((1 - s_{k-1})(1 - s_k)), R_k = sum_{i<=k} lam_i/mu_i^2, s_k = sum_{i<=k} rho_i.
V4  Reproduce published numbers: Osipova 2008 Fig. 2 (lam = 1, mu = (3.5, 3.2, 3.1)): T^PS ~ 3.877 and T^DPS(g(x))
    non-increasing in x on [1, 10]; Fig. 1 (mu = (160, 14, 1.2)); VAB 2010 Ex. 6.3 (mu = (2, 1, 0.5), rho = 0.9):
    E[N] = 9 at r = 1 and non-increasing in r.
V5  Analytic derivative dE[N]/dx_m (float, adjoint) against exact central finite differences.
V6  Scale invariance: (lam, mu) -> (c lam, c mu) and g -> c' g leave E[N] unchanged (exact).
"""
import os
import random
import sys
from fractions import Fraction as Fr

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fmi import EN_exact, T_exact, EN_and_grad_float, EN_float  # noqa: E402

random.seed(20261003)


def rand_frac(lo, hi, den=97):
    return Fr(random.randint(int(lo * den) + 1, int(hi * den) - 1), den)


def rand_instance(M):
    while True:
        mu = sorted([rand_frac(0.05, 2.0) for _ in range(M)], reverse=True)
        lam = [rand_frac(0.01, 1.0) for _ in range(M)]
        rho = sum(l / m for l, m in zip(lam, mu))
        if rho < 1:
            return lam, mu


def v1():
    n = 0
    for M in (2, 3, 4, 5):
        for _ in range(25):
            lam, mu = rand_instance(M)
            rho = sum(l / m for l, m in zip(lam, mu))
            T = T_exact(lam, mu, [1] * M)
            assert all(T[k] == 1 / (mu[k] * (1 - rho)) for k in range(M))
            n += 1
    print(f"V1 PS formula exact: {n} instances OK")
    return n


def v2():
    n = 0
    for M in (2, 3, 4, 5):
        for _ in range(25):
            lam, _ = rand_instance(M)
            m = rand_frac(0.5, 3.0)
            mu = [m] * M
            rho = sum(l / m for l in lam)
            if rho >= 1:
                continue
            g = [rand_frac(0.01, 5.0) for _ in range(M)]
            assert EN_exact(lam, mu, g) == rho / (1 - rho)
            n += 1
    print(f"V2 equal rates => E[N] = rho/(1-rho) for any weights: {n} instances OK")
    return n


def prio_T(lam, mu):
    M = len(lam)
    out = []
    s_prev = Fr(0)
    R = Fr(0)
    for k in range(M):
        R += lam[k] / mu[k] ** 2
        s_k = s_prev + lam[k] / mu[k]
        out.append((1 / mu[k]) / (1 - s_prev) + R / ((1 - s_prev) * (1 - s_k)))
        s_prev = s_k
    return out


def v3():
    n = 0
    worst = []
    for M in (2, 3, 4):
        for _ in range(10):
            lam, mu = rand_instance(M)
            P = prio_T(lam, mu)
            errs = []
            for e in (Fr(1, 10 ** 3), Fr(1, 10 ** 6), Fr(1, 10 ** 9)):
                g = [e ** i for i in range(M)]
                T = T_exact(lam, mu, g)
                errs.append(max(abs(T[k] - P[k]) / P[k] for k in range(M)))
            # error must shrink roughly linearly in e
            assert errs[2] < errs[1] < errs[0] and errs[2] < Fr(1, 10 ** 6), errs
            worst.append(float(errs[2]))
            n += 1
    print(f"V3 strict-priority limit: {n} instances OK, max rel err at e=1e-9: {max(worst):.2e}")
    return n


def v4():
    n = 0
    # Osipova Fig. 2
    lam = [1, 1, 1]
    mu = [Fr(7, 2), Fr(16, 5), Fr(31, 10)]
    rho = sum(Fr(1) / m for m in mu)
    TPS = EN_exact(lam, mu, [1, 1, 1]) / 3
    prev = None
    xs = [1 + Fr(i, 4) for i in range(37)]
    for x in xs:
        g = [x ** -1, x ** -2, x ** -3]
        T = EN_exact(lam, mu, g) / 3
        if prev is not None:
            assert T <= prev
        prev = T
        n += 1
    Topt = sum(prio_T([Fr(1)] * 3, mu)) / 3
    print(f"V4a Osipova Fig.2: rho={float(rho):.4f} T^PS={float(TPS):.4f} T(x=10)={float(prev):.4f} "
          f"T^opt(c-mu priority)={float(Topt):.4f}; non-increasing on {n} grid points of [1,10]")
    # Osipova Fig. 1
    mu1 = [Fr(160), Fr(14), Fr(6, 5)]
    TPS1 = EN_exact(lam, mu1, [1, 1, 1]) / 3
    Topt1 = sum(prio_T([Fr(1)] * 3, mu1)) / 3
    T10 = EN_exact(lam, mu1, [Fr(1, 10), Fr(1, 100), Fr(1, 1000)]) / 3
    print(f"V4b Osipova Fig.1: rho={float(sum(1 / m for m in mu1)):.4f} T^PS={float(TPS1):.4f} "
          f"T(x=10)={float(T10):.4f} T^opt={float(Topt1):.4f}")
    # VAB Example 6.3 (DPS panel): mu = (2,1,1/2), loads, weights r^{K-i}
    mu3 = [Fr(2), Fr(1), Fr(1, 2)]
    splits = [(Fr(1, 10), Fr(3, 10), Fr(1, 2)), (Fr(1, 5), Fr(3, 10), Fr(2, 5)), (Fr(3, 10), Fr(3, 10), Fr(3, 10)),
              (Fr(2, 5), Fr(3, 10), Fr(1, 5)), (Fr(1, 2), Fr(3, 10), Fr(1, 10))]
    for rs in splits:
        lam3 = [r * m for r, m in zip(rs, mu3)]
        vals = []
        for r in [1, 2, 5, 10, 20, 50, 100, 150, 200]:
            vals.append(EN_exact(lam3, mu3, [r * r, r, 1]))
            n += 1
        assert vals[0] == 9
        assert all(a >= b for a, b in zip(vals, vals[1:]))
        print(f"V4c VAB Ex.6.3 rho=({', '.join(str(r) for r in rs)}): E[N] r=1: {float(vals[0]):.3f}, "
              f"r=200: {float(vals[-1]):.3f} (non-increasing over 9 r values)")
    return n


def v5():
    n = 0
    worst = 0.0
    for M in (2, 3, 4):
        for _ in range(20):
            lam, mu = rand_instance(M)
            g = sorted([rand_frac(0.02, 1.0) for _ in range(M)], reverse=True)
            EN, T, grad = EN_and_grad_float([float(v) for v in lam], [float(v) for v in mu], [float(v) for v in g])
            # exact central difference in x_m with multiplicative step (1+h): g_j -> g_j (1+h)^{+-1} for j > m
            h = Fr(1, 10 ** 6)
            for m in range(1, M):
                gp = [g[j] * (1 + h) if j >= m else g[j] for j in range(M)]
                gm = [g[j] / (1 + h) if j >= m else g[j] for j in range(M)]
                # x step: log(1+h) each way
                fd = (EN_exact(lam, mu, gp) - EN_exact(lam, mu, gm)) / 2
                import math
                fd = float(fd) / math.log1p(1e-6)
                err = abs(fd - grad[m - 1]) / max(1e-12, abs(fd) + abs(grad[m - 1]) + 1e-9 * EN)
                worst = max(worst, err)
                assert err < 1e-5, (lam, mu, g, m, fd, grad)
                n += 1
    print(f"V5 analytic derivative vs exact finite differences: {n} partial derivatives OK (worst rel err {worst:.1e})")
    return n


def v6():
    n = 0
    for M in (2, 3, 4):
        for _ in range(10):
            lam, mu = rand_instance(M)
            g = [rand_frac(0.02, 3.0) for _ in range(M)]
            c, c2 = rand_frac(0.1, 9.0), rand_frac(0.1, 9.0)
            a = EN_exact(lam, mu, g)
            b = EN_exact([c * l for l in lam], [c * m for m in mu], [c2 * x for x in g])
            assert a == b
            n += 1
    print(f"V6 scale invariance exact: {n} instances OK")
    return n


def v7():
    """A0 Lemma 4: dE[N]/dx_m = sum_{i<=m<j} K_ij (y_i - y_j), y_k = mu_k w_k / lam_k, A^T w = lam, and the theta-form
    of the y-system: (1-rho) y_j + sum_k rho_k theta_j/(theta_j+theta_k) (y_j - y_k) = mu_j, theta = mu g (exact)."""
    from fmi import fmi_system_exact, solve_exact
    n = 0
    for M in (2, 3, 4):
        for _ in range(15):
            lam, mu = rand_instance(M)
            g = [rand_frac(0.02, 3.0) for _ in range(M)]
            A, b = fmi_system_exact(lam, mu, g)
            T = solve_exact(A, b)
            AT = [[A[j][i] for j in range(M)] for i in range(M)]
            w = solve_exact(AT, lam)
            y = [mu[k] * w[k] / lam[k] for k in range(M)]
            rho = sum(l / m for l, m in zip(lam, mu))
            th = [mu[k] * g[k] for k in range(M)]
            for j in range(M):
                lhs = (1 - rho) * y[j] + sum((lam[k] / mu[k]) * th[j] / (th[j] + th[k]) * (y[j] - y[k]) for k in range(M))
                assert lhs == mu[j]
            _, _, grad = EN_and_grad_float([float(v) for v in lam], [float(v) for v in mu], [float(v) for v in g])
            for m in range(1, M):
                s = Fr(0)
                for i in range(m):
                    for j in range(m, M):
                        K = lam[i] * lam[j] * g[i] * g[j] * (T[i] + T[j]) / (mu[i] * g[i] + mu[j] * g[j]) ** 2
                        s += K * (y[i] - y[j])
                assert abs(float(s) - grad[m - 1]) <= 1e-9 * (abs(float(s)) + 1e-12), (float(s), grad[m - 1])
                n += 1
    print(f"V7 Lemma 4 (K-form of the derivative, exact) and theta-form of the y-system: {n} cuts OK")
    return n


if __name__ == "__main__":
    total = v1() + v2() + v3() + v4() + v5() + v6() + v7()
    assert total > 0
    print(f"ALL FMI VALIDATIONS PASSED ({total} checks)")
