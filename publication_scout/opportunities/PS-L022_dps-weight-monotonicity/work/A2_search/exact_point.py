#!/usr/bin/env python3
"""Exact evaluation at a float hint: convert parameters to exact rationals (Fraction(float) is exact), then compute
T, y (adjoint), and dE[N]/dx_m = sum K_ij (y_i - y_j) exactly (A0 Lemma 4)."""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "A1_exact_fmi"))
from fmi import fmi_system_exact, solve_exact


def exact_derivs(lam, mu, g):
    M = len(lam)
    A, b = fmi_system_exact(lam, mu, g)
    T = solve_exact(A, b)
    AT = [[A[j][i] for j in range(M)] for i in range(M)]
    w = solve_exact(AT, lam)
    y = [mu[k] * w[k] / lam[k] for k in range(M)]
    D = []
    for m in range(1, M):
        s = Fr(0)
        for i in range(m):
            for j in range(m, M):
                K = lam[i] * lam[j] * g[i] * g[j] * (T[i] + T[j]) / (mu[i] * g[i] + mu[j] * g[j]) ** 2
                s += K * (y[i] - y[j])
        D.append(s)
    EN = sum(l * t for l, t in zip(lam, T))
    return EN, T, y, D


if __name__ == "__main__":
    f = sys.argv[1]; idx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    d = json.load(open(f))
    b = d["best_local"][idx]
    lam = [Fr(x) for x in b["lam"]]; mu = [Fr(x) for x in b["mu"]]; g = [Fr(x) for x in b["g"]]
    print("mu ordered:", all(mu[i] >= mu[i + 1] for i in range(len(mu) - 1)),
          " g ordered:", all(g[i] >= g[i + 1] for i in range(len(g) - 1)))
    rho = sum(l / m for l, m in zip(lam, mu))
    print("1 - rho =", float(1 - rho))
    print("mu =", [float(x) for x in mu], " mu1-mu2 =", float(mu[0] - mu[1]))
    EN, T, y, D = exact_derivs(lam, mu, g)
    print("E[N] =", float(EN))
    print("y =", [float(v) for v in y])
    print("exact dE/dx_m =", [float(v) for v in D], " signs:", [(v > 0) - (v < 0) for v in D])
