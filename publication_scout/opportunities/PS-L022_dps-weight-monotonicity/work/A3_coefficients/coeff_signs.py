#!/usr/bin/env python3
"""A3: sign pattern of the coefficients C_{m,l} in dE/dx_m = sum_l Delta_l C_{m,l} (Delta_l = mu_l - mu_{l+1}),
C_{m,l} = sum_{i<=m<j} K_ij (h^l_i - h^l_j), h^l = R 1_{[1..l]}, R = ((1-rho)I + L)^{-1} (killed-chain resolvent).
For M = 3 the proof draft shows every C_{m,l} >= 0.  Here: random (rho_k, theta ordered, mu ordered) for M = 3..6,
float64 with the differenced formulation (h^l differences solved from the differenced system).
Usage: python3 coeff_signs.py seconds seed"""
import os, sys, time, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np


def coeffs(rho_k, theta, mu):
    M = len(rho_k)
    rho = rho_k.sum()
    P = theta[:, None] / (theta[:, None] + theta[None, :])
    Q = rho_k[None, :] * P
    np.fill_diagonal(Q, 0.0)
    L = np.diag(Q.sum(axis=1)) - Q
    Dm = np.eye(M - 1, M) - np.eye(M - 1, M, k=1)
    V = np.triu(np.ones((M, M - 1)))
    Bd = (1 - rho) * np.eye(M - 1) + Dm @ L @ V
    # T from the theta-form FMI system: T_k - sum_j rho_j p_jk (T_k + T_j) = 1/mu_k
    C = rho_k[None, :] * P.T                                  # C[k, j] = rho_j p_jk
    A = np.diag(1 - C.sum(axis=1)) - C
    T = np.linalg.solve(A, 1 / mu)
    K = np.outer(rho_k, rho_k) * P * P.T * (T[:, None] + T[None, :])
    out = np.zeros((M - 1, M - 1))
    for l in range(1, M):
        e = (np.arange(M) < l).astype(float)
        d = np.linalg.solve(Bd, Dm @ e)                       # differences of h^l
        hc = V @ d
        for m in range(1, M):
            sub = K[:m, m:]
            out[m - 1, l - 1] = float((sub * (hc[:m, None] - hc[None, m:])).sum())
    return out, T


def main():
    seconds = float(sys.argv[1]); seed = int(sys.argv[2])
    rng = np.random.default_rng(seed)
    res = {}
    t0 = time.time()
    while time.time() - t0 < seconds:
        M = int(rng.integers(3, 7))
        rho = 1 - 10 ** rng.uniform(-6, 0) if rng.random() < 0.6 else rng.uniform(0.01, 0.99)
        rho_k = rng.dirichlet(np.full(M, rng.choice([0.2, 1.0, 5.0]))) * rho
        rho_k = np.maximum(rho_k, 1e-15)
        theta = np.sort(10 ** rng.uniform(-8, 0, M))[::-1]
        if rng.random() < 0.3:   # ties / near ties in theta
            k = int(rng.integers(0, M - 1)); theta[k + 1] = theta[k] * (1 - 10 ** rng.uniform(-9, -1))
        mu = np.sort(10 ** rng.uniform(-3, 0, M))[::-1]
        if rng.random() < 0.5:
            mu = np.sort(1 - 10 ** rng.uniform(-6, -0.3, M))[::-1]
        Cm, T = coeffs(rho_k, theta, mu)
        scale = np.abs(Cm).max()
        r = res.setdefault(M, dict(n=0, neg=0, worst=1.0, worst_entry=None, worst_pt=None))
        r["n"] += 1
        rel = Cm / scale
        if rel.min() < -1e-9:
            r["neg"] += 1
        if rel.min() < r["worst"]:
            idx = np.unravel_index(rel.argmin(), rel.shape)
            r["worst"] = float(rel.min()); r["worst_entry"] = [int(idx[0]) + 1, int(idx[1]) + 1]
            r["worst_pt"] = dict(rho_k=rho_k.tolist(), theta=theta.tolist(), mu=mu.tolist())
    json.dump(res, open(f"coeff_signs_{seed}.json", "w"), indent=1)
    for M in sorted(res):
        r = res[M]
        print(f"M={M}: {r['n']} instances; instances with some C_(m,l) < 0: {r['neg']}; "
              f"most negative C/max|C| = {r['worst']:.3e} at (m,l)={r['worst_entry']}")
    assert sum(r["n"] for r in res.values()) > 0


if __name__ == "__main__":
    main()
