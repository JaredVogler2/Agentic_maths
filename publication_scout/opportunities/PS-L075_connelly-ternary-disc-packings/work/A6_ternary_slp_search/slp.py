"""A6: periodic disc-packing optimiser by sequential linear programming (adaptive shrinking cell,
in the spirit of Torquato-Jiao 2009/2010), floating point, EXPLORATORY ONLY.

State: lattice basis B (2x2, columns u, v), fractional centres f_i (f_0 = 0 fixed).
Step: linearise |B(f_j - f_i + k)|^2 >= (R_i + R_j)^2 for all near pairs and the cell area det B in (dB, df),
solve an LP inside a trust box, then restore feasibility EXACTLY (in floating point) by scaling B by
lambda = max(1, max_pairs sigma/|d|) (scaling B scales every distance), accept if area decreased,
else shrink the trust box. Lattice is Lagrange-Gauss reduced every iteration.
Any hit must be rebuilt as a rational certificate and checked by the exact verifiers.
"""
import numpy as np
from scipy.optimize import linprog


def gauss_reduce(B, F):
    """Lagrange-Gauss reduce columns of B; re-express fractional coords F (n x 2) accordingly."""
    U = np.eye(2, dtype=np.int64)
    b1, b2 = B[:, 0].copy(), B[:, 1].copy()
    u1, u2 = U[:, 0].copy(), U[:, 1].copy()
    for _ in range(100):
        if b1 @ b1 > b2 @ b2:
            b1, b2 = b2, b1; u1, u2 = u2, u1
        m = int(np.round((b1 @ b2) / (b1 @ b1)))
        if m == 0:
            break
        b2 = b2 - m * b1; u2 = u2 - m * u1
    Bn = np.column_stack([b1, b2]); Un = np.column_stack([u1, u2])
    if np.linalg.det(Bn) < 0:
        Bn[:, 1] *= -1; Un[:, 1] *= -1
    # x = B f = Bn fn with Bn = B Un  =>  fn = Un^{-1} f
    Fn = (np.linalg.inv(Un) @ F.T).T
    Fn = Fn - np.floor(Fn)
    Fn = Fn - Fn[0]  # keep disc 0 at origin
    return Bn, Fn


def pair_list(B, F, R, cut):
    """all (i,j,k,l) with i<=j (no self-zero) and |d| < R_i+R_j+cut."""
    n = len(R)
    area = abs(np.linalg.det(B))
    h1 = area / np.linalg.norm(B[:, 1]); h2 = area / np.linalg.norm(B[:, 0])
    rmax = 2 * R.max() + cut
    K1 = int(np.ceil(rmax / h1)) + 1; K2 = int(np.ceil(rmax / h2)) + 1
    ks = np.array([(k, l) for k in range(-K1, K1 + 1) for l in range(-K2, K2 + 1)], dtype=float)
    I, J, KK = [], [], []
    for i in range(n):
        for j in range(i, n):
            g = F[j] - F[i] + ks
            d = g @ B.T
            dist = np.sqrt((d * d).sum(1))
            sig = R[i] + R[j]
            m = dist < sig + cut
            if i == j:
                m &= (np.abs(ks).sum(1) > 0)
                # keep only one of +-k
                m &= (ks[:, 0] > 0) | ((ks[:, 0] == 0) & (ks[:, 1] > 0))
            for idx in np.nonzero(m)[0]:
                I.append(i); J.append(j); KK.append(ks[idx])
    return np.array(I, int), np.array(J, int), np.array(KK).reshape(-1, 2)


def min_ratio(B, F, R, I, J, KK):
    g = F[J] - F[I] + KK
    d = g @ B.T
    dist = np.sqrt((d * d).sum(1))
    if len(dist) == 0:
        return np.inf
    return (dist / (R[I] + R[J])).min()


def optimise(R, seed, maxit=600, dens0=0.35, verbose=False, init=None):
    rng = np.random.default_rng(seed)
    R = np.asarray(R, float); n = len(R)
    A0 = np.pi * (R ** 2).sum() / dens0
    # random cell shape
    ang = rng.uniform(np.pi / 3, np.pi / 2); asp = rng.uniform(1.0, 2.0)
    a = np.sqrt(A0 / (asp * np.sin(ang)))
    B = np.array([[a, asp * a * np.cos(ang)], [0.0, asp * a * np.sin(ang)]])
    F = rng.uniform(0, 1, (n, 2)); F[0] = 0
    if init is not None:
        B = np.array(init[0], float).copy(); F = np.array(init[1], float).copy(); F = F - F[0]
    # make feasible
    I, J, KK = pair_list(B, F, R, 2.0)
    lam = max(1.0, 1.0 / min_ratio(B, F, R, I, J, KK))
    B = B * lam * (1 + 1e-12)
    t = 0.3  # trust radius (length units)
    nv = 4 + 2 * (n - 1)
    it = 0
    while it < maxit and t > 1e-11:
        it += 1
        B, F = gauss_reduce(B, F)
        I, J, KK = pair_list(B, F, R, 2.0 * t + 0.3)
        area = np.linalg.det(B)
        g = F[J] - F[I] + KK            # m x 2
        d = g @ B.T                     # m x 2
        sig2 = (R[I] + R[J]) ** 2
        m = len(I)
        # variables: dB00, dB01, dB10, dB11, then df for discs 1..n-1 (x,y)
        A = np.zeros((m, nv))
        # d . (dB g) = d0 g0 dB00 + d0 g1 dB01 + d1 g0 dB10 + d1 g1 dB11
        A[:, 0] = d[:, 0] * g[:, 0]; A[:, 1] = d[:, 0] * g[:, 1]
        A[:, 2] = d[:, 1] * g[:, 0]; A[:, 3] = d[:, 1] * g[:, 1]
        BtD = d @ B                     # (B^T d) rows
        for row in range(m):
            i, j = I[row], J[row]
            if i == j:
                continue
            if j > 0:
                A[row, 4 + 2 * (j - 1): 6 + 2 * (j - 1)] += BtD[row]
            if i > 0:
                A[row, 4 + 2 * (i - 1): 6 + 2 * (i - 1)] -= BtD[row]
        # |d|^2 + 2 A x >= sig2   ->   -2 A x <= |d|^2 - sig2
        Aub = -2 * A; bub = (d * d).sum(1) - sig2
        c = np.zeros(nv)
        c[0] = B[1, 1]; c[3] = B[0, 0]; c[1] = -B[1, 0]; c[2] = -B[0, 1]
        L = np.sqrt(area)
        sb = t * 0.5  # strain-ish bound on dB entries (absolute)
        bf = t / L    # fractional bound
        bounds = [(-sb, sb)] * 4 + [(-bf, bf)] * (2 * (n - 1))
        res = linprog(c, A_ub=Aub, b_ub=bub, bounds=bounds, method='highs')
        if res.status != 0:
            t *= 0.5; continue
        x = res.x
        Bn = B + np.array([[x[0], x[1]], [x[2], x[3]]])
        Fn = F.copy(); Fn[1:] += x[4:].reshape(n - 1, 2)
        I2, J2, KK2 = pair_list(Bn, Fn, R, 2.0 * t + 0.3)
        mr = min_ratio(Bn, Fn, R, I2, J2, KK2)
        if mr < 1:
            Bn = Bn / mr * (1 + 1e-15)
        newarea = np.linalg.det(Bn)
        if newarea < area * (1 - 1e-14) and newarea > 0:
            B, F = Bn, Fn
            if newarea > area * (1 - 1e-4):
                t *= 0.7
            else:
                t = min(t * 1.2, 0.5)
        else:
            t *= 0.5
    B, F = gauss_reduce(B, F)
    I, J, KK = pair_list(B, F, R, 0.5)
    mr = min_ratio(B, F, R, I, J, KK)
    if mr < 1:
        B = B / mr
    dens = np.pi * (R ** 2).sum() / np.linalg.det(B)
    return dens, B, F, it


if __name__ == '__main__':
    import sys, time
    # sanity: monodisperse -> hexagonal pi/sqrt(12)=0.906900
    t0 = time.time()
    for n in (1, 2, 3, 4):
        best = max(optimise([1.0] * n, s)[0] for s in range(4))
        print('mono n=%d best %.9f (hex 0.906899682)' % (n, best), round(time.time() - t0, 1))
