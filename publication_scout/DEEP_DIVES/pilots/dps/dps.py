"""Exponential M/M/1 DPS: exact mean sojourn times from the Fayolle-Mitrani-Iasnogorodski (1980) linear system
  T_k (1 - sum_j lam_j g_j/(mu_j g_j + mu_k g_k)) - sum_j lam_j g_j T_j/(mu_j g_j + mu_k g_k) = 1/mu_k,
as given in the DPS survey literature (to be cross-checked against a truncated CTMC in ctmc_check.py)."""
from fractions import Fraction as Fr
def solve(A, b):
    n = len(A); M = [row[:] + [bb] for row, bb in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]
def dps_T(lam, mu, g):
    K = len(lam); A = [[Fr(0)] * K for _ in range(K)]; b = [1 / mu[k] for k in range(K)]
    for k in range(K):
        A[k][k] += 1
        for j in range(K):
            c = lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k])
            A[k][k] -= c; A[k][j] -= c
    return solve(A, b)
def mean_number(lam, mu, g):
    T = dps_T(lam, mu, g); return sum(l * t for l, t in zip(lam, T))
