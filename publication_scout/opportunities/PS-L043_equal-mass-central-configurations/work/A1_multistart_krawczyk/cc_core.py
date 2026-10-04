"""Core routines for planar equal-mass central configurations (CCs).

Normalisation (Moczurad-Zgliczynski 2019, eq. (3)): masses m_i = 1, lambda = 1,
    F_i(q) = q_i - sum_{j != i} (q_i - q_j) / r_ij^3 = 0,  i = 1..n,  q_i in R^2.
Any solution has centre of mass 0.  The remaining continuous symmetry is rotation,
so the zero set is a union of circles.  To obtain a square system with isolated
(non-degenerate) zeros we use the augmented system in z = (q, mu) in R^{2n+1}:
    G_k(z)   = F(q)_k + mu * (Jq0)_k          (2n equations),
    G_{2n}(z)= <Jq0, q - q0>                   (1 equation: rotational phase),
with J = rotation by +90 degrees applied to each body and q0 a fixed reference
configuration (the approximate CC).  Since sum_i q_i x F_i(q) = 0 identically
(angular momentum identity), <Jq, F(q)> = 0 for all q; hence for any zero,
mu * <Jq, Jq0> = 0, and near q0 <Jq,Jq0> > 0, so mu = 0 and q is a genuine CC.
Uniqueness of the zero in a box therefore gives local uniqueness of the CC up to
rotation (within the box).

Moeckel's scale-invariant potential P = U * I^{1/2}, U = sum_{i<j} 1/r_ij,
I = sum_i |q_i|^2 (centre of mass 0), is used as the invariant to compare with the
published listing (MZ 2019, Appendix A.2; masses 1).
"""
import numpy as np


def F(q):
    """q: (n,2) array -> (n,2) array of F_i."""
    d = q[:, None, :] - q[None, :, :]          # d[i,j] = q_i - q_j
    r2 = (d ** 2).sum(-1)
    n = len(q)
    np.fill_diagonal(r2, 1.0)
    inv3 = r2 ** -1.5
    np.fill_diagonal(inv3, 0.0)
    return q - (d * inv3[:, :, None]).sum(1)


def dF(q):
    """Jacobian of F as (2n,2n) matrix, ordering (x1,y1,x2,y2,...)."""
    n = len(q)
    J = np.zeros((2 * n, 2 * n))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            d = q[i] - q[j]
            r2 = d @ d
            r = np.sqrt(r2)
            # derivative of g(d) = d / r^3 w.r.t. d: (I/r^3 - 3 d d^T / r^5)
            B = np.eye(2) / r ** 3 - 3.0 * np.outer(d, d) / r ** 5
            # F_i = q_i - sum_j g(q_i - q_j)
            J[2*i:2*i+2, 2*i:2*i+2] -= B
            J[2*i:2*i+2, 2*j:2*j+2] += B
    J += np.eye(2 * n)
    return J


def rotJ(q):
    return np.stack([-q[:, 1], q[:, 0]], axis=1)


def P_invariant(q):
    n = len(q)
    c = q.mean(0)
    qc = q - c
    I = (qc ** 2).sum()
    U = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            U += 1.0 / np.linalg.norm(q[i] - q[j])
    return U * np.sqrt(I)


def newton_aug(q0, iters=60, tol=1e-14):
    """Newton on the augmented system starting at q0 (phase anchored at q0)."""
    n = len(q0)
    q = q0.copy()
    mu = 0.0
    a = rotJ(q0).ravel()
    for _ in range(iters):
        G = np.concatenate([F(q).ravel() + mu * a, [a @ (q.ravel() - q0.ravel())]])
        if not np.all(np.isfinite(G)):
            return None
        if np.abs(G).max() < tol:
            return q
        M = np.zeros((2 * n + 1, 2 * n + 1))
        M[:2*n, :2*n] = dF(q)
        M[:2*n, 2*n] = a
        M[2*n, :2*n] = a
        try:
            step = np.linalg.solve(M, -G)
        except np.linalg.LinAlgError:
            return None
        q = q + step[:2*n].reshape(n, 2)
        mu = mu + step[2*n]
        if np.abs(q).max() > 50:
            return None
    G = np.concatenate([F(q).ravel() + mu * a, [0.0]])
    return q if np.abs(G).max() < 1e-10 else None


def reflection_axes(q, tol=1e-7):
    """Count lines through the centre of mass that are reflection symmetries
    (numerical check, not certified)."""
    n = len(q)
    c = q.mean(0)
    qc = q - c
    cands = set()
    angs = []
    for i in range(n):
        th = np.arctan2(qc[i, 1], qc[i, 0])
        angs.append(th % np.pi)
        for j in range(i + 1, n):
            # perpendicular bisector direction of q_i q_j through c, if |qi|=|qj|
            if abs(np.linalg.norm(qc[i]) - np.linalg.norm(qc[j])) < 1e-6:
                m = qc[i] + qc[j]
                if np.linalg.norm(m) > 1e-9:
                    angs.append(np.arctan2(m[1], m[0]) % np.pi)
                else:
                    dd = qc[i] - qc[j]
                    angs.append((np.arctan2(dd[1], dd[0]) + np.pi / 2) % np.pi)
    found = []
    for th in angs:
        u = np.array([np.cos(th), np.sin(th)])
        R = 2 * np.outer(u, u) - np.eye(2)
        img = qc @ R.T
        D = np.linalg.norm(img[:, None, :] - qc[None, :, :], axis=-1)
        if np.all(D.min(1) < tol * 10 + 1e-6):
            if all(min(abs(th - t), np.pi - abs(th - t)) > 1e-5 for t in found):
                found.append(th)
    return len(found)
