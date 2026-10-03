#!/usr/bin/env python3
"""A2b: search on the adjoint vector y (A0 Lemma 4).

dE[N]/dx_m = sum_{i<=m<j} K_ij (y_i - y_j) with K_ij > 0.  For each sample we compute
  * whether y is non-increasing (Osipova's sufficient condition), with a relative tolerance;
  * r_m = D_m / P_m, D_m = sum K_ij (y_i - y_j), P_m = sum K_ij |y_i - y_j|  (r_m in [-1, 1]; r_m = 1 iff y is
    monotone across cut m; r_m < 0 iff dE[N]/dx_m < 0, i.e. a KK violation).
Then Nelder-Mead minimises min_m r_m from the worst samples (unconstrained parametrisation: logs and logits).

Usage: python3 search_y.py M seconds seed [--unordered]   -> searchy_M<M>_<seed>[_u].json
"""
import json
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "A1_exact_fmi"))
from fmi import fmi_system_float  # noqa: E402


def y_and_ratios(lam, mu, g):
    """Return (d, r, D, T): d_j = y_j - y_{j+1} from the differenced y-system (well conditioned as rho -> 1, since the
    generator L kills constants), r_m = D_m/P_m and D_m = sum_{i<=m<j} K_ij (y_i - y_j)."""
    M = len(lam)
    A, b, den = fmi_system_float(lam, mu, g)
    T = np.linalg.solve(A, b)
    rho_k = lam / mu
    rho = rho_k.sum()
    th = mu * g
    P = th[:, None] / (th[:, None] + th[None, :])          # p_jk = theta_j/(theta_j+theta_k)
    Q = rho_k[None, :] * P                                  # q_jk = rho_k p_jk
    np.fill_diagonal(Q, 0.0)
    L = np.diag(Q.sum(axis=1)) - Q
    Dm = np.eye(M - 1, M) - np.eye(M - 1, M, k=1)           # (Dm v)_j = v_j - v_{j+1}
    V = np.triu(np.ones((M, M - 1)))                        # y = y_M 1 + V d  (y_j = y_M + sum_{k>=j} d_k)
    d = np.linalg.solve((1 - rho) * np.eye(M - 1) + Dm @ L @ V, Dm @ mu)
    ycen = V @ d                                            # y - y_M 1 (differences only)
    K = np.outer(rho_k, rho_k) * P * P.T * (T[:, None] + T[None, :])
    r = []
    D = []
    for m in range(1, M):
        sub = K[:m, m:]
        diff = ycen[:m, None] - ycen[None, m:]
        Dv = float((sub * diff).sum()); Pv = float((sub * np.abs(diff)).sum())
        D.append(Dv)
        r.append(Dv / Pv if Pv > 0 else 1.0)
    return d, np.array(r), np.array(D), T


def decode(z, M, unordered):
    # z = [log mu ratios (M-1), logit rho (1), log shares (M), log g ratios (M-1)]
    k = 0
    a = z[k:k + M - 1]; k += M - 1
    mu = np.exp(np.r_[0.0, np.cumsum(-np.abs(a))])          # non-increasing, mu_1 = 1
    rho = (1 - 1e-9) / (1 + np.exp(-z[k])); k += 1
    s = np.exp(z[k:k + M] - np.max(z[k:k + M])); k += M
    s = s / s.sum()
    lam = s * rho * mu
    c = z[k:k + M - 1]
    if unordered:
        g = np.exp(np.r_[0.0, np.cumsum(c)])
    else:
        g = np.exp(np.r_[0.0, np.cumsum(-np.abs(c))])        # non-increasing
    return lam, mu, g


def objective(z, M, unordered):
    lam, mu, g = decode(z, M, unordered)
    if np.any(lam <= 0) or not np.all(np.isfinite(lam)) or lam.min() < 1e-300:
        return 2.0
    try:
        _, r, _, _ = y_and_ratios(lam, mu, g)
    except np.linalg.LinAlgError:
        return 2.0
    return float(r.min())


def main():
    M = int(sys.argv[1]); seconds = float(sys.argv[2]); seed = int(sys.argv[3])
    unordered = "--unordered" in sys.argv
    rng = np.random.default_rng(seed)
    out = os.path.join(HERE, f"searchy_M{M}_{seed}{'_u' if unordered else ''}.json")
    dim = (M - 1) + 1 + M + (M - 1)
    t0 = time.time()
    n = 0; n_nonmono = 0; n_neg = 0
    worst = []
    # phase 1: random sampling (60% of the time)
    while time.time() - t0 < 0.6 * seconds:
        z = np.r_[rng.normal(0, 2.0, M - 1) * rng.choice([1e-3, 1e-1, 1.0]),
                  rng.normal(1.0, 3.0),
                  rng.normal(0, 2.0, M),
                  rng.normal(0, 3.0, M - 1)]
        lam, mu, g = decode(z, M, unordered)
        if lam.min() <= 1e-300:
            continue
        try:
            d, r, D, T = y_and_ratios(lam, mu, g)
        except np.linalg.LinAlgError:
            continue
        n += 1
        y = d
        if np.any(d < -1e-12 * np.abs(d).max()):
            n_nonmono += 1
        if r.min() < 0:
            n_neg += 1
        worst.append((float(r.min()), z.tolist()))
        if len(worst) > 400:
            worst.sort(key=lambda t: t[0]); worst = worst[:100]
    worst.sort(key=lambda t: t[0]); worst = worst[:100]
    # phase 2: local minimisation of min_m r_m from the 20 worst samples (and random restarts)
    opt = []
    starts = [np.array(w[1]) for w in worst[:20]]
    i = 0
    while time.time() - t0 < seconds and i < 200:
        z0 = starts[i] if i < len(starts) else rng.normal(0, 2.0, dim)
        res = minimize(objective, z0, args=(M, unordered), method="Nelder-Mead",
                       options=dict(maxiter=4000, xatol=1e-10, fatol=1e-14))
        lam, mu, g = decode(res.x, M, unordered)
        opt.append(dict(rmin=float(res.fun), lam=lam.tolist(), mu=mu.tolist(), g=g.tolist()))
        i += 1
    opt.sort(key=lambda d: d["rmin"])
    json.dump(dict(M=M, seed=seed, unordered=unordered, n_samples=n, n_y_nonmonotone=n_nonmono,
                   n_negative_derivative=n_neg, worst_sample_rmin=worst[0][0] if worst else None,
                   n_local_opt=len(opt), best_local=opt[:20]), open(out, "w"), indent=1)
    print(f"M={M} seed={seed} unordered={unordered}: {n} random samples; y non-monotone in {n_nonmono}; "
          f"negative dE/dx in {n_neg}; worst sampled min r = {worst[0][0]:.6f}; "
          f"{len(opt)} local minimisations, best min r = {opt[0]['rmin'] if opt else None}")
    assert n > 0


if __name__ == "__main__":
    main()
