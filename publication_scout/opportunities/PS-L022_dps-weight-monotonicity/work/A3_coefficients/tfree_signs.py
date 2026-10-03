#!/usr/bin/env python3
"""A3b: T-free sufficient inequalities.  With T non-decreasing (ordering lemma), T = sum_s t_s 1_[s..M], t_s >= 0, so
C_{m,l} >= 0 for every admissible T iff, for every s,
   C^(s)_{m,l} = sum_{i<=m<j} rho_i rho_j p_ij p_ji (1[i>=s] + 1[j>=s]) (h^l_i - h^l_j) >= 0.
These depend only on (rho_k, theta).  Usage: python3 tfree_signs.py seconds seed"""
import os, sys, time, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np


def tfree(rho_k, theta):
    M = len(rho_k)
    rho = rho_k.sum()
    P = theta[:, None] / (theta[:, None] + theta[None, :])
    Q = rho_k[None, :] * P
    np.fill_diagonal(Q, 0.0)
    L = np.diag(Q.sum(axis=1)) - Q
    Dm = np.eye(M - 1, M) - np.eye(M - 1, M, k=1)
    V = np.triu(np.ones((M, M - 1)))
    Bd = (1 - rho) * np.eye(M - 1) + Dm @ L @ V
    W = np.outer(rho_k, rho_k) * P * P.T
    idx = np.arange(M)
    out = np.zeros((M, M - 1, M - 1))     # [s, m, l]
    for l in range(1, M):
        e = (idx < l).astype(float)
        hc = V @ np.linalg.solve(Bd, Dm @ e)
        for s in range(M):
            ind = (idx >= s).astype(float)
            Wt = W * (ind[:, None] + ind[None, :])
            for m in range(1, M):
                out[s, m - 1, l - 1] = float((Wt[:m, m:] * (hc[:m, None] - hc[None, m:])).sum())
    return out


def main():
    seconds = float(sys.argv[1]); seed = int(sys.argv[2])
    rng = np.random.default_rng(seed)
    res = {}
    t0 = time.time()
    while time.time() - t0 < seconds:
        M = int(rng.integers(3, 7))
        rho = 1 - 10 ** rng.uniform(-6, 0) if rng.random() < 0.6 else rng.uniform(0.01, 0.99)
        rho_k = np.maximum(rng.dirichlet(np.full(M, rng.choice([0.2, 1.0, 5.0]))) * rho, 1e-15)
        theta = np.sort(10 ** rng.uniform(-8, 0, M))[::-1]
        if rng.random() < 0.3:
            k = int(rng.integers(0, M - 1)); theta[k + 1] = theta[k] * (1 - 10 ** rng.uniform(-9, -1))
        C = tfree(rho_k, theta)
        scale = np.abs(C).max()
        rel = C / scale
        r = res.setdefault(M, dict(n=0, neg=0, worst=1.0, where=None, pt=None))
        r["n"] += 1
        if rel.min() < -1e-9:
            r["neg"] += 1
        if rel.min() < r["worst"]:
            w = np.unravel_index(rel.argmin(), rel.shape)
            r["worst"] = float(rel.min()); r["where"] = [int(w[0]) + 1, int(w[1]) + 1, int(w[2]) + 1]
            r["pt"] = dict(rho_k=rho_k.tolist(), theta=theta.tolist())
    json.dump(res, open(f"tfree_signs_{seed}.json", "w"), indent=1)
    for M in sorted(res):
        r = res[M]
        print(f"M={M}: {r['n']} instances; with some C^(s)_(m,l) < 0: {r['neg']}; most negative rel = {r['worst']:.3e} "
              f"at (s,m,l)={r['where']}")


if __name__ == "__main__":
    main()
