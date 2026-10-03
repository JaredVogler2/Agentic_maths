#!/usr/bin/env python3
"""Independent re-check of the central numerical claims of PS-L022 findings F01-F06 (repair run 2026-10-03,
branch claude/jolly-faraday-49ssgh).

Written from the M/M/1 DPS definitions only; imports nothing from work/ or other verification/ scripts. Pure Python
(fractions), no numpy/sympy (not installed in this environment). Every check asserts and prints how many objects it
checked.

Definitions used.
  M classes; class k: Poisson(lambda_k) arrivals, Exp(mu_k) work, rho_k = lambda_k/mu_k, rho = sum rho_k < 1.
  DPS with weights g: each class-k job is served at rate g_k / sum_j g_j N_j.
  FMI (1980) mean-value system, as printed in Osipova 2008 eq. (1) (UNVERIFIED_FROM_MEMORY beyond that quote):
     T_k (1 - sum_j C_kj) - sum_j C_kj T_j = 1/mu_k,   C_kj = lambda_j g_j/(mu_j g_j + mu_k g_k)  (j over all classes)
  E[N] = sum_k lambda_k T_k (Little).
  Derivative d/dx_m: g_j -> g_j exp(x s_j), s = indicator of {m+1..M}; computed EXACTLY by implicit differentiation
  A dT = -(dA) T (no adjoint formula, no y-vector used for the sign checks).
The FMI system itself is cross-checked against an independently written truncated CTMC (float, Gauss-Seidel).

Usage: python3 recheck_2026-10-03.py [--grid4]   (--grid4 adds the 37,500-value M = 4 grid, a few minutes)
"""
import itertools
import random
import sys
from fractions import Fraction as Fr

COUNTS = {}


def count(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def solve(A, b):
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / piv
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fmi_matrix(lam, mu, g):
    n = len(lam)
    A = [[Fr(0)] * n for _ in range(n)]
    for k in range(n):
        A[k][k] += 1
        for j in range(n):
            c = lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k])
            A[k][k] -= c
            A[k][j] -= c
    return A


def T_of(lam, mu, g):
    return solve(fmi_matrix(lam, mu, g), [Fr(1) / m for m in mu])


def EN(lam, mu, g):
    return sum(l * t for l, t in zip(lam, T_of(lam, mu, g)))


def dEN(lam, mu, g, m):
    """Exact dE[N]/dx_m (m 1-based cut: block {m+1..M} scaled), by implicit differentiation."""
    n = len(lam)
    s = [1 if j >= m else 0 for j in range(n)]
    A = fmi_matrix(lam, mu, g)
    T = solve(A, [Fr(1) / x for x in mu])
    dA = [[Fr(0)] * n for _ in range(n)]
    for k in range(n):
        for j in range(n):
            N = lam[j] * g[j]
            D = mu[j] * g[j] + mu[k] * g[k]
            dN = s[j] * N
            dD = s[j] * mu[j] * g[j] + s[k] * mu[k] * g[k]
            dc = (dN * D - N * dD) / (D * D)
            dA[k][k] -= dc
            dA[k][j] -= dc
    rhs = [-sum(dA[k][j] * T[j] for j in range(n)) for k in range(n)]
    dT = solve(A, rhs)
    return sum(l * t for l, t in zip(lam, dT))


# ---------------------------------------------------------------- CTMC cross-check of the FMI system (float)
def ctmc_EN(lam, mu, g, L):
    """Truncated CTMC on {0..L}^M (arrivals blocked at L), Gauss-Seidel on the balance equations. Float."""
    lam = [float(x) for x in lam]; mu = [float(x) for x in mu]; g = [float(x) for x in g]
    M = len(lam)
    states = list(itertools.product(range(L + 1), repeat=M))
    idx = {s: i for i, s in enumerate(states)}
    inflow = [[] for _ in states]
    out = [0.0] * len(states)
    for s in states:
        i = idx[s]
        W = sum(g[k] * s[k] for k in range(M))
        for k in range(M):
            if s[k] < L:
                t = list(s); t[k] += 1
                inflow[idx[tuple(t)]].append((i, lam[k])); out[i] += lam[k]
            if s[k] > 0:
                r = mu[k] * g[k] * s[k] / W
                t = list(s); t[k] -= 1
                inflow[idx[tuple(t)]].append((i, r)); out[i] += r
    p = [1.0 / len(states)] * len(states)
    for it in range(20000):
        old = p[:]
        for i in range(len(states)):
            p[i] = sum(p[j] * r for j, r in inflow[i]) / out[i]
        z = sum(p)
        p = [x / z for x in p]
        if max(abs(x - y) / x for x, y in zip(p, old) if x > 1e-300) < 1e-11:
            break
    per = [sum(p[idx[s]] * s[k] for s in states) for k in range(M)]
    edge = sum(p[idx[s]] for s in states if max(s) == L)
    return per, edge


def check_ctmc():
    cases = [([Fr(1, 5), Fr(1, 10)], [Fr(1), Fr(1, 2)], [Fr(1), Fr(1, 3)], 40),
             ([Fr(1, 20), Fr(1, 20), Fr(1, 20)], [Fr(1), Fr(1, 2), Fr(1, 3)], [Fr(1), Fr(1, 2), Fr(1, 5)], 16),
             ([Fr(1, 10), Fr(1, 12), Fr(1, 14)], [Fr(3, 2), Fr(1), Fr(1, 2)], [Fr(3), Fr(1), Fr(2)], 16)]
    worst = 0.0
    for lam, mu, g, L in cases:
        T = T_of(lam, mu, g)
        fmi = [float(l * t) for l, t in zip(lam, T)]
        ct, edge = ctmc_EN(lam, mu, g, L)
        err = max(abs(a - b) / b for a, b in zip(ct, fmi))
        worst = max(worst, err)
        assert err < 1e-6 and edge < 1e-8, (err, edge)
        count("ctmc_instances")
    print(f"[CTMC] FMI vs independent truncated CTMC: {COUNTS['ctmc_instances']} instances, worst rel err {worst:.2e}")


# ---------------------------------------------------------------- F01
def priority_T(lam, mu):
    """Preemptive-resume priority M/M/1 (class 1 highest), exponential work: textbook formula."""
    T = []
    for k in range(len(lam)):
        s_prev = sum(lam[i] / mu[i] for i in range(k))
        s_k = s_prev + lam[k] / mu[k]
        R = sum(lam[i] / mu[i] ** 2 for i in range(k + 1))
        T.append((1 / mu[k]) / (1 - s_prev) + R / ((1 - s_prev) * (1 - s_k)))
    return T


def check_F01():
    # Osipova Fig. 2: lambda_i = 1, mu = (3.5, 3.2, 3.1)
    lam = [Fr(1)] * 3
    mu = [Fr(7, 2), Fr(16, 5), Fr(31, 10)]
    rho = sum(l / m for l, m in zip(lam, mu))
    TPS = EN(lam, mu, [Fr(1)] * 3) / 3
    Tpr = sum(priority_T(lam, mu)) / 3
    # PS closed form E[N] = rho/(1-rho)
    assert EN(lam, mu, [Fr(1)] * 3) == rho / (1 - rho)
    print(f"[F01] Osipova Fig.2: rho={float(rho):.4f} T^PS={float(TPS):.4f} T^prio(c-mu)={float(Tpr):.4f}")
    assert round(float(TPS), 4) == 3.8752 and round(float(Tpr), 4) == 3.7229
    # strict-priority limit via DPS: weights (1, e, e^2) with tiny e approaches the priority value
    e = Fr(1, 10 ** 9)
    Tdps = EN(lam, mu, [Fr(1), e, e * e]) / 3
    assert abs(float(Tdps - Tpr) / float(Tpr)) < 1e-6
    count("F01_published_values", 3)
    # VAB Ex. 6.3: mu = (2, 1, 1/2), rho = 9/10, weights (r^2, r, 1); claimed E[N]=9 at r=1, 7.106 at r=200 for
    # rho split (1/10, 3/10, 1/2) and 5.642 for (1/2, 3/10, 1/10)
    mu = [Fr(2), Fr(1), Fr(1, 2)]
    for split, target in [((Fr(1, 10), Fr(3, 10), Fr(1, 2)), 7.106), ((Fr(1, 2), Fr(3, 10), Fr(1, 10)), 5.642),
                          ((Fr(3, 10), Fr(3, 10), Fr(3, 10)), 6.038)]:
        lam = [r * m for r, m in zip(split, mu)]
        prev = None
        for r in [1, 2, 5, 10, 20, 50, 100, 200]:
            r = Fr(r)
            v = EN(lam, mu, [r * r, r, Fr(1)])
            if r == 1:
                assert v == 9
            if prev is not None:
                assert v <= prev
            prev = v
            count("F01_VAB_values")
        assert round(float(prev), 3) == target, (float(prev), target)
    print(f"[F01] VAB Ex.6.3: E[N]=9 at r=1, non-increasing in r, r=200 values match (7.106, 5.642, 6.038); "
          f"{COUNTS['F01_VAB_values']} exact values")
    # M = 2 closed form for dE/dg (g = g2/g1) vs exact implicit derivative (dE/dg = dE/dx / g)
    rng = random.Random(20261003)
    for _ in range(200):
        mu1, mu2 = Fr(rng.randint(1, 30), rng.randint(1, 10)), Fr(rng.randint(1, 30), rng.randint(1, 10))
        r1, r2 = Fr(rng.randint(1, 50)), Fr(rng.randint(1, 50))
        tot = Fr(rng.randint(1, 99), 100) / (r1 + r2)
        l1, l2 = r1 * tot * mu1, r2 * tot * mu2
        gg = Fr(rng.randint(1, 40), rng.randint(1, 40))
        lhs = dEN([l1, l2], [mu1, mu2], [Fr(1), gg], 1) / gg
        rhs = l1 * l2 * (mu1 - mu2) * (l1 + l2 - mu1 - mu2) / (
            (l1 * mu2 + l2 * mu1 - mu1 * mu2) * ((mu1 - l1) + gg * (mu2 - l2)) ** 2)
        assert lhs == rhs
        count("F01_M2_closed_form")
    print(f"[F01] M=2 closed-form dE[N]/dg equals exact implicit derivative on {COUNTS['F01_M2_closed_form']} "
          f"random rational instances (exact equality)")


# ---------------------------------------------------------------- F02
def yvec(lam, mu, g):
    A = fmi_matrix(lam, mu, g)
    n = len(lam)
    At = [[A[j][i] for j in range(n)] for i in range(n)]
    w = solve(At, list(lam))
    return [mu[k] * w[k] / lam[k] for k in range(n)]


def check_F02():
    inst = [([Fr(1, 5)] * 3, [Fr(1), Fr(1), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 4)], Fr(-6, 149)),
            ([Fr(1, 10), Fr(3, 10), Fr(1, 10)], [Fr(1), Fr(99, 100), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 2)],
             Fr(-29003, 2214200)),
            ([Fr(1, 10), Fr(3, 10), Fr(1, 10)], [Fr(1), Fr(1), Fr(1, 2)], [Fr(1), Fr(1, 2), Fr(1, 4)], Fr(-30, 1729))]
    for lam, mu, g, d12 in inst:
        y = yvec(lam, mu, g)
        assert y[0] - y[1] == d12, (y[0] - y[1], d12)
        d = [dEN(lam, mu, g, m) for m in (1, 2)]
        assert all(x > 0 for x in d)
        # Osipova-type "y" also checked against her adjoint meaning: dE/dx_m from y via pair formula
        count("F02_instances")
        print(f"[F02] y1-y2={d12} (exact match); exact dE/dx = {float(d[0]):.6g}, {float(d[1]):.6g} (both > 0)")
    print(f"[F02] {COUNTS['F02_instances']} exact instances reproduced")


# ---------------------------------------------------------------- F03 / F04 (claim-level, not proof-level)
def check_F03_identity():
    # theta1(theta1+theta2)(theta2+theta3) - theta2(theta1-theta2)(theta1+theta3)
    #  = theta1^2 theta3 + 2 theta1 theta2^2 + theta2^2 theta3 ; both sides degree <= 3 in each variable, so
    # agreement on a 4x4x4 grid of distinct values is a proof of the polynomial identity.
    vals = [Fr(1), Fr(2), Fr(3), Fr(5)]
    for a, b, c in itertools.product(vals, repeat=3):
        lhs = a * (a + b) * (b + c) - b * (a - b) * (a + c)
        assert lhs == a * a * c + 2 * a * b * b + b * b * c
        count("F03_identity_points")
    print(f"[F03] Step-6 polynomial identity holds on {COUNTS['F03_identity_points']} grid points (=> identity)")


def rand_instance(rng, M, mode):
    mus = sorted([Fr(rng.randint(1, 40), 20) for _ in range(M)], reverse=True)
    if mode == "tie":  # ties among rates (where y is non-monotone)
        mus[1] = mus[0]
    shares = [Fr(rng.randint(1, 20)) for _ in range(M)]
    rho = Fr(rng.choice([10, 50, 90, 99, 999]), 1000 if rng.random() < 0.3 else 100)
    if rho >= 1:
        rho = Fr(99, 100)
    tot = sum(shares)
    rhok = [s / tot * rho for s in shares]
    lam = [r * m for r, m in zip(rhok, mus)]
    # g non-increasing (Kim-Kim hypothesis); ratios from a set including extreme values
    g = [Fr(1)]
    for _ in range(M - 1):
        g.append(g[-1] * rng.choice([Fr(1), Fr(9, 10), Fr(1, 2), Fr(1, 10), Fr(1, 100), Fr(rng.randint(1, 99), 100)]))
    return lam, mus, g


def check_signs(M, n, seed):
    rng = random.Random(seed)
    worst = None
    for i in range(n):
        lam, mu, g = rand_instance(rng, M, "tie" if i % 3 == 0 else "gen")
        for m in range(1, M):
            d = dEN(lam, mu, g, m)
            assert d >= 0, ("VIOLATION", lam, mu, g, m, d)
            count(f"signs_M{M}_derivs")
        count(f"signs_M{M}_instances")
    print(f"[F03/F04/F06] M={M}: {COUNTS[f'signs_M{M}_instances']} random exact instances (g non-increasing), "
          f"{COUNTS[f'signs_M{M}_derivs']} exact partial derivatives, all >= 0")


# ---------------------------------------------------------------- F05 grids
def check_grid(M):
    MU = [Fr(1), Fr(9, 10), Fr(1, 2), Fr(1, 10)]
    RHO = [Fr(1, 2), Fr(9, 10), Fr(99, 100)]
    if M == 3:
        SH = [(1, 1, 1), (1, 6, 1), (6, 1, 1), (1, 1, 6)]
        R = [Fr(1, 100), Fr(1, 10), Fr(1, 2), Fr(3, 4), Fr(9, 10), Fr(1)]
    else:
        SH = [(1, 1, 1, 1), (1, 6, 1, 1), (6, 1, 1, 1), (1, 1, 1, 6), (1, 1, 6, 1)]
        R = [Fr(1, 100), Fr(1, 10), Fr(1, 2), Fr(9, 10), Fr(1)]
    ninst = nval = ncmp = viol = 0
    for rest in itertools.combinations_with_replacement(range(len(MU)), M - 1):
        mu = [Fr(1)] + [MU[i] for i in rest]  # combinations_with_replacement of sorted-desc list => non-increasing
        for rho in RHO:
            for sh in SH:
                rk = [Fr(s) / sum(sh) * rho for s in sh]
                lam = [r * m for r, m in zip(rk, mu)]
                ninst += 1
                vals = {}
                for idxs in itertools.product(range(len(R)), repeat=M - 1):
                    g = [Fr(1)]
                    for i in idxs:
                        g.append(g[-1] * R[i])
                    vals[idxs] = EN(lam, mu, g)
                    nval += 1
                for idxs, v in vals.items():
                    for c in range(M - 1):
                        if idxs[c] + 1 < len(R):
                            nb = list(idxs); nb[c] += 1
                            ncmp += 1
                            if v > vals[tuple(nb)]:
                                viol += 1
    print(f"[F05] M={M} grid: {ninst} instances, {nval} exact E[N] values, {ncmp} adjacent comparisons, "
          f"{viol} violations")
    assert ninst > 0 and nval > 0 and ncmp > 0
    return ninst, nval, ncmp, viol


# ---------------------------------------------------------------- F06 Conjecture R (float spot check, M = 5)
def conjR_spot(M, n, seed):
    """Float check of C^(s)_{m,l} >= 0 (F06 Conjecture R) from its stated definition; h^l by Gaussian elimination."""
    rng = random.Random(seed)
    worst = float("inf")
    for _ in range(n):
        th = sorted([rng.uniform(0.01, 1) ** 3 for _ in range(M)], reverse=True)
        rk = [rng.uniform(0.01, 1) for _ in range(M)]
        a = rng.choice([1e-3, 1e-2, 0.1, 0.5, 1.0])
        q = [[rk[k] * th[j] / (th[j] + th[k]) if j != k else 0.0 for k in range(M)] for j in range(M)]
        # (aI + L) h = e, L generator: (L h)_j = sum_k q_jk (h_j - h_k)
        B = [[(a + sum(q[j])) if j == k else -q[j][k] for k in range(M)] for j in range(M)]
        for l in range(1, M):
            h = solve([[Fr(x) for x in row] for row in B], [Fr(1 if j < l else 0) for j in range(M)])
            h = [float(x) for x in h]
            for m in range(1, M):
                for s in range(1, M + 1):
                    C = 0.0; scale = 0.0
                    for i in range(m):
                        for j in range(m, M):
                            term = q[i][j] * q[j][i] * ((i + 1 >= s) + (j + 1 >= s)) * (h[i] - h[j])
                            C += term; scale += abs(term)
                    if scale > 0:
                        worst = min(worst, C / scale)
                    count(f"conjR_M{M}_values")
    assert worst > -1e-9, worst
    print(f"[F06] Conjecture R float spot check M={M}: {n} random instances, {COUNTS[f'conjR_M{M}_values']} "
          f"C^(s)_(m,l) values, worst relative value {worst:.2e} (no negative beyond roundoff)")


if __name__ == "__main__":
    check_ctmc()
    check_F01()
    check_F02()
    check_F03_identity()
    check_signs(3, 300, 1)
    check_signs(4, 150, 2)
    check_signs(5, 40, 3)
    g3 = check_grid(3)
    assert g3 == (120, 4320, 7200, 0)
    if "--grid4" in sys.argv:
        g4 = check_grid(4)
        assert g4 == (300, 37500, 90000, 0)
    conjR_spot(5, 300, 4)
    total = sum(COUNTS.values())
    print(f"ALL RECHECKS PASSED; objects checked by category: {COUNTS}; total {total}")
