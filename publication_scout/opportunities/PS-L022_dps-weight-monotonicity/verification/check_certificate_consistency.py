#!/usr/bin/env python3
"""Consistency check of the coefficient-positivity certificate (work/A4_symbolic/positivity_ring.py) for M = 3, 4.

The certificate's polynomials N^w_{m,l}(a, rho, u) are claimed to equal Z^M det(B_d) C^w_{m,l}, where
  C^w_{m,l} = sum_{i<=m<j} q_ij q_ji (w_i + w_j) (h^l_i - h^l_j),   h^l = (aI + L)^{-1} 1_[1..l].
This script (1) rebuilds the polynomials with the certificate code, (2) evaluates them at random positive rational
points, and (3) compares with an independent exact computation of Z^M, det(B_d) (= det(aI+L)/a) and C^w_{m,l}
from the killed-chain definition (exact Gaussian elimination on aI + L).  It then (4) ties the decomposition to the
queue: at random rational DPS instances, sum_l Delta_l C_{m,l} (with T from the FMI system) equals the exact
dE[N]/dx_m from the adjoint formula and agrees with an exact difference quotient of E[N].
Prints the number of points checked.  Usage: python3 check_certificate_consistency.py M
"""
import os
import random
import sys
from fractions import Fraction as Fr

M = int(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(4242 + M)

# ---- (1) build certificate polynomials by running the certificate module's construction (import as a module) ----
sys.argv = ["positivity_ring.py", str(M)]
cert_ns = {}
src = open(os.path.join(HERE, "..", "work", "A4_symbolic", "positivity_ring.py")).read()
# run only the construction part (up to the reporting loop), then rebuild N polynomials here
cut = src.index("ok = True")
exec(compile(src[:cut], "positivity_ring_construction", "exec"), cert_ns)
R = cert_ns["R"]; B = cert_ns["B"]; th = cert_ns["th"]; Z = cert_ns["Z"]; Zc = cert_ns["Zc"]
rho_g = cert_ns["rho"]; adjugate = cert_ns["adjugate"]; det = cert_ns["det"]
adjB = adjugate(B)
detBZ = det(B)
KZ = {(i, j): rho_g[i] * rho_g[j] * th[i] * th[j] * Zc[(i, j)] ** 2 for i in range(M) for j in range(i + 1, M)}


def N_poly(m, l, w):
    P = R(0)
    for i in range(m):
        for j in range(m, M):
            acc = R(0)
            for r in range(i, j):
                acc += adjB[r][l - 1]
            if w[i] + w[j]:
                P += KZ[(i, j)] * acc * (w[i] + w[j])
    return P


# ---- independent exact computation from definitions ----
def solve(A, b):
    n = len(A)
    X = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if X[r][c] != 0)
        X[c], X[p] = X[p], X[c]
        for r in range(n):
            if r != c and X[r][c] != 0:
                f = X[r][c] / X[c][c]
                for k in range(c, n + 1):
                    X[r][k] -= f * X[c][k]
    return [X[i][n] / X[i][i] for i in range(n)]


def detq(A):
    n = len(A)
    X = [list(r) for r in A]
    d = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if X[r][c] != 0), None)
        if p is None:
            return Fr(0)
        if p != c:
            X[c], X[p] = X[p], X[c]; d = -d
        d *= X[c][c]
        for r in range(c + 1, n):
            f = X[r][c] / X[c][c]
            for k in range(c, n):
                X[r][k] -= f * X[c][k]
    return d


def chain(a, rho, theta):
    q = [[rho[k] * theta[i] / (theta[i] + theta[k]) if i != k else Fr(0) for k in range(M)] for i in range(M)]
    A = [[(a + sum(q[i]) if i == k else -q[i][k]) for k in range(M)] for i in range(M)]
    return q, A


npts = 0
for _ in range(8 if M == 3 else 3):
    # positive integer points (the certificate ring is ZZ[a, rho, u]; a polynomial identity is checked pointwise)
    a = Fr(random.randint(1, 50))
    rho = [Fr(random.randint(1, 40)) for _ in range(M)]
    uu = [Fr(random.randint(0, 30)) for _ in range(M - 1)]
    theta = [1 + sum(uu[k:], Fr(0)) for k in range(M - 1)] + [Fr(1)]
    q, A = chain(a, rho, theta)
    Zv = Fr(1)
    for i in range(M):
        for k in range(i + 1, M):
            Zv *= theta[i] + theta[k]
    detBd = detq(A) / a
    point = [int(v) for v in [a] + rho + uu]
    assert Fr(int(detBZ(*point))) == Zv ** (M - 1) * detBd
    for l in range(1, M):
        h = solve(A, [Fr(1) if i < l else Fr(0) for i in range(M)])
        for m in range(1, M):
            for wname, w in [("1", [1] * M)] + [(f"1[{k + 1}..]", [1 if x >= k else 0 for x in range(M)])
                                                for k in range(1, M)]:
                C = sum(q[i][j] * q[j][i] * (w[i] + w[j]) * (h[i] - h[j]) for i in range(m) for j in range(m, M))
                Nv = Fr(int(N_poly(m, l, w)(*point)))   # mpz -> int -> Fraction (mpz == Fraction is False)
                assert Nv == Zv ** M * detBd * C, (m, l, wname)
                npts += 1
print(f"(1-3) certificate polynomials match the killed-chain definition exactly at {npts} (point, m, l, w) cases")

# ---- (4) tie to the queue: sum_l Delta_l C_{m,l} = dE[N]/dx_m ----
def fmi(lam, mu, g):
    n = len(lam)
    A = [[Fr(0)] * n for _ in range(n)]
    for k in range(n):
        for j in range(n):
            c = lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k])
            A[k][k] -= c
            A[k][j] -= c
        A[k][k] += 1
    return A


nq = 0
for _ in range(10):
    while True:
        mu = sorted([Fr(random.randint(5, 100), 100) for _ in range(M)], reverse=True)
        lam = [Fr(random.randint(1, 60), 300) for _ in range(M)]
        if sum(l / m for l, m in zip(lam, mu)) < 1:
            break
    g = sorted([Fr(random.randint(1, 100), 100) for _ in range(M)], reverse=True)
    A = fmi(lam, mu, g)
    T = solve(A, [1 / m for m in mu])
    EN = sum(l * t for l, t in zip(lam, T))
    rho = [l / m for l, m in zip(lam, mu)]
    a = 1 - sum(rho)
    theta = [m * x for m, x in zip(mu, g)]
    q, Ach = chain(a, rho, theta)
    hs = {l: solve(Ach, [Fr(1) if i < l else Fr(0) for i in range(M)]) for l in range(1, M)}
    w = solve([[A[j][i] for j in range(M)] for i in range(M)], lam)
    y = [mu[k] * w[k] / lam[k] for k in range(M)]
    for m in range(1, M):
        dEx = sum(q[i][j] * q[j][i] * (T[i] + T[j]) * (y[i] - y[j]) for i in range(m) for j in range(m, M))
        dec = sum((mu[l - 1] - mu[l]) * sum(q[i][j] * q[j][i] * (T[i] + T[j]) * (hs[l][i] - hs[l][j])
                                            for i in range(m) for j in range(m, M)) for l in range(1, M))
        assert dEx == dec
        hstep = Fr(1, 10 ** 8)
        gp = [g[j] * (1 + hstep) if j >= m else g[j] for j in range(M)]
        Ap = fmi(lam, mu, gp)
        Tp = solve(Ap, [1 / x for x in mu])
        dq = (sum(l * t for l, t in zip(lam, Tp)) - EN) / hstep
        assert abs(dq - dEx) <= Fr(1, 10 ** 4) * abs(dEx) + Fr(1, 10 ** 12)
        nq += 1
print(f"(4) decomposition dE/dx_m = sum_l Delta_l C_(m,l) exact, and matches difference quotients: {nq} cuts")
assert npts > 0 and nq > 0
print(f"CERTIFICATE CONSISTENCY CHECK PASSED (M={M})")
