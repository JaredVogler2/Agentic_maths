#!/usr/bin/env python3
"""Definition-level check of the FMI linear system against a truncated CTMC of the M/M/1 DPS queue.

The CTMC is written from the definition of DPS only (Kleinrock 1967; Osipova 2008 §1): in state n = (n_1..n_M),
class k arrives at rate lam_k and, since every class-k job is served at rate g_k / sum_j g_j n_j and needs Exp(mu_k)
work, the class-k departure rate is mu_k g_k n_k / sum_j g_j n_j.  Arrivals of class k are blocked when n_k = L
(truncation).  The stationary distribution is found by a sparse direct solve; E[N_k] is compared with lam_k T_k from
the FMI system (work/A1_exact_fmi/fmi.py, exact rationals).  The truncation level L is chosen so that the stationary
mass on the truncation boundary is below 1e-13, and that mass is printed.

This shares no code with the FMI solver: the comparison is between two different algorithms (Markov-chain balance
equations vs the FMI mean-value system).

Usage: python3 ctmc_check.py            # runs the built-in list of instances and prints a summary
"""
import os
import sys
from fractions import Fraction

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")   # 1 core (shared machine)

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "work", "A1_exact_fmi"))
from fmi import T_exact  # noqa: E402  (only used for the final comparison)


def ctmc_means(lam, mu, g, L):
    lam = np.array([float(v) for v in lam])
    mu = np.array([float(v) for v in mu])
    g = np.array([float(v) for v in g])
    M = len(lam)
    nst = (L + 1) ** M
    grids = np.indices((L + 1,) * M).reshape(M, -1)           # grids[k, idx] = n_k in state idx (C order)
    strides = [(L + 1) ** (M - 1 - k) for k in range(M)]
    idx = np.arange(nst)
    tot = (g[:, None] * grids).sum(axis=0)
    rows, cols, vals = [], [], []
    out = np.zeros(nst)
    for k in range(M):
        up = grids[k] < L
        rows.append(idx[up]); cols.append(idx[up] + strides[k]); vals.append(np.full(up.sum(), lam[k]))
        out[up] += lam[k]
        dn = grids[k] > 0
        r = mu[k] * g[k] * grids[k][dn] / tot[dn]
        rows.append(idx[dn]); cols.append(idx[dn] - strides[k]); vals.append(r)
        out[dn] += r
    rows.append(idx); cols.append(idx); vals.append(-out)
    Q = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(nst, nst))
    if nst <= 20000:
        # direct: Q^T pi = 0 with the first equation replaced by the normalisation sum(pi) = 1
        QT = Q.T.tocsr()
        norm = sp.csr_matrix((np.ones(nst), (np.zeros(nst, int), idx)), shape=(nst, nst))
        keep = sp.diags(np.r_[0.0, np.ones(nst - 1)])
        Asys = (keep @ QT + norm).tocsc()
        rhs = np.zeros(nst); rhs[0] = 1.0
        pi = spla.spsolve(Asys, rhs)
    else:
        # power iteration on the uniformised chain P = I + Q/Lam (aperiodic: Lam > max exit rate)
        Lam = 1.05 * out.max()
        PT = (sp.identity(nst, format="csr") + Q / Lam).T.tocsr()
        pi = np.zeros(nst); pi[0] = 1.0
        for it in range(1, 2000001):
            new = PT @ pi
            if it % 200 == 0:
                if np.abs(new - pi).sum() < 1e-16 * Lam:
                    pi = new
                    break
            pi = new
        res = np.abs(Q.T @ pi).sum()
        assert res < 1e-12, "power iteration did not converge (residual %.2e)" % res
    pi = np.maximum(pi, 0.0); pi /= pi.sum()
    EN = grids @ pi
    boundary = pi[(grids == L).any(axis=0)].sum()
    return EN, boundary


def run(instances):
    worst = 0.0
    checked = 0
    for (lam, mu, g, L) in instances:
        T = T_exact(lam, mu, g)
        fmi = np.array([float(Fraction(l) * t) for l, t in zip(lam, T)])
        ct, bnd = ctmc_means(lam, mu, g, L)
        err = float(np.max(np.abs(fmi - ct) / np.maximum(fmi, 1e-300)))
        worst = max(worst, err)
        checked += 1
        print(f"M={len(lam)} L={L} lam={lam} mu={mu} g={g}")
        print(f"   FMI  E[N_k] = {np.array2string(fmi, precision=12)}")
        print(f"   CTMC E[N_k] = {np.array2string(ct, precision=12)}   boundary mass {bnd:.2e}   max rel err {err:.2e}")
        assert bnd < 1e-12, "truncation too coarse"
        assert err < 1e-8, "FMI and CTMC disagree"
    print(f"CTMC CHECK PASSED: {checked} instances, worst relative error {worst:.2e}")
    assert checked > 0
    return checked, worst


if __name__ == "__main__":
    F = Fraction
    inst = [
        # M = 2
        ([F(1, 5), F(1, 10)], [1, F(1, 2)], [1, F(1, 3)], 70),
        ([F(1, 10), F(3, 20)], [2, F(3, 4)], [1, 4], 70),           # unordered weights also covered by FMI
        ([F(3, 10), F(1, 20)], [F(5, 4), 1], [1, F(1, 50)], 80),
        # M = 3
        ([F(1, 12), F(1, 15), F(1, 30)], [1, F(3, 5), F(2, 5)], [1, F(1, 2), F(1, 5)], 34),
        ([F(1, 10), F(1, 12), F(1, 14)], [1, F(9, 10), F(4, 5)], [1, F(1, 10), F(1, 100)], 34),
        ([F(1, 20), F(1, 12), F(1, 15)], [F(3, 2), 1, F(1, 2)], [3, 1, 2], 34),
        # M = 4
        ([F(1, 40), F(1, 50), F(1, 60), F(1, 80)], [1, F(4, 5), F(3, 5), F(1, 2)], [1, F(1, 2), F(1, 4), F(1, 9)], 14),
    ]
    run(inst)
