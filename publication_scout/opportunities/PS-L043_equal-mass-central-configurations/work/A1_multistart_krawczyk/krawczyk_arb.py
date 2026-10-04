"""Krawczyk existence/uniqueness test in arb ball arithmetic (python-flint).

Written from the definition; it shares no code with cc_core.py (it only receives a
floating-point approximate configuration q0).  System: augmented CC system
    G(q, mu) = ( F(q) + mu * J q0 ,  <J q0, q - q0> ),
F_i(q) = q_i - sum_{j!=i} (q_i - q_j)/|q_i - q_j|^3 (masses 1, lambda = 1).
Krawczyk (MZ 2019, Thm 15): if K(x0,[x]) = x0 - C G(x0) + (I - C DG([x]))([x]-x0)
lies in the interior of [x], then G has exactly one zero in [x].
Every arithmetic step on the box and on G(x0) is done in arb; C is an arbitrary
(float) approximate inverse, converted exactly.
"""
import numpy as np
from flint import arb, arb_mat, ctx

ctx.prec = 128


def _F_and_dF_arb(qx, qy, n):
    """Return F (list of 2n arb) and dF (2n x 2n list of arb) on arb inputs."""
    Fv = [None] * (2 * n)
    D = [[arb(0) for _ in range(2 * n)] for _ in range(2 * n)]
    for i in range(n):
        sx = arb(0)
        sy = arb(0)
        for j in range(n):
            if i == j:
                continue
            dx = qx[i] - qx[j]
            dy = qy[i] - qy[j]
            r2 = dx * dx + dy * dy
            r = r2.sqrt()
            r3 = r2 * r
            r5 = r3 * r2
            sx += dx / r3
            sy += dy / r3
            bxx = 1 / r3 - 3 * dx * dx / r5
            byy = 1 / r3 - 3 * dy * dy / r5
            bxy = -3 * dx * dy / r5
            # F_i = q_i - sum g(q_i - q_j): d/dq_i -= B, d/dq_j += B
            D[2*i][2*i] -= bxx; D[2*i][2*i+1] -= bxy
            D[2*i+1][2*i] -= bxy; D[2*i+1][2*i+1] -= byy
            D[2*i][2*j] += bxx; D[2*i][2*j+1] += bxy
            D[2*i+1][2*j] += bxy; D[2*i+1][2*j+1] += byy
        Fv[2*i] = qx[i] - sx
        Fv[2*i+1] = qy[i] - sy
        D[2*i][2*i] += 1
        D[2*i+1][2*i+1] += 1
    return Fv, D


def krawczyk_certify(q0, rad=1e-8):
    """q0: (n,2) float array. Returns (ok, max |K - x0| / rad)."""
    q0 = np.asarray(q0, dtype=float)
    n = len(q0)
    N = 2 * n + 1
    x0 = list(q0.ravel()) + [0.0]
    a = [(-q0[i, 1], q0[i, 0])[k] for i in range(n) for k in range(2)]  # J q0
    # --- G at the point x0 (arb, rounding enclosed)
    qx = [arb(x0[2*i]) for i in range(n)]
    qy = [arb(x0[2*i+1]) for i in range(n)]
    Fp, _ = _F_and_dF_arb(qx, qy, n)
    G0 = [Fp[k] + arb(0) * a[k] for k in range(2 * n)] + [arb(0)]
    # --- DG on the box
    qxb = [arb(x0[2*i], rad) for i in range(n)]
    qyb = [arb(x0[2*i+1], rad) for i in range(n)]
    _, Db = _F_and_dF_arb(qxb, qyb, n)
    DG = arb_mat(N, N)
    for r in range(2 * n):
        for c in range(2 * n):
            DG[r, c] = Db[r][c]
        DG[r, 2 * n] = arb(a[r])
        DG[2 * n, r] = arb(a[r])
    # --- C: float approximate inverse of DG(x0)
    Mf = np.array([[float(DG[r, c].mid()) for c in range(N)] for r in range(N)])
    Cf = np.linalg.inv(Mf)
    C = arb_mat(N, N)
    for r in range(N):
        for c in range(N):
            C[r, c] = arb(float(Cf[r, c]))
    G0m = arb_mat(N, 1)
    for r in range(N):
        G0m[r, 0] = G0[r]
    dx = arb_mat(N, 1)
    for r in range(N):
        dx[r, 0] = arb(0, rad)
    I = arb_mat(N, N)
    for r in range(N):
        I[r, r] = arb(1)
    Kmx0 = -(C * G0m) + (I - C * DG) * dx     # K - x0
    worst = 0.0
    ok = True
    for r in range(N):
        e = Kmx0[r, 0]
        ub = abs(e).upper()
        if not (ub < arb(rad)):
            ok = False
        worst = max(worst, float(ub.mid()) / rad)
    return ok, worst


if __name__ == "__main__":
    # self-test: equilateral triangle with side 3^{1/3} is a CC
    s = 3 ** (1 / 3)
    R = s / np.sqrt(3)
    q = np.array([[R * np.cos(2 * np.pi * k / 3), R * np.sin(2 * np.pi * k / 3)] for k in range(3)])
    print("equilateral:", krawczyk_certify(q))
    # negative control: a perturbed (non-CC) configuration must fail
    q2 = q.copy(); q2[0, 0] += 1e-3
    print("perturbed (must be False):", krawczyk_certify(q2))
