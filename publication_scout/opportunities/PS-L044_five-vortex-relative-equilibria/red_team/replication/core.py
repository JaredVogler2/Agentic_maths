"""Independent re-implementation (red team, PS-L044, 2026-10-03).

Written from the definitions only; the discovery agent's code was not read.

Model: N identical point vortices (circulation 1) at p_i in R^2.
  H(p)  = - sum_{i<j} log r_ij                      (Hamiltonian, up to a constant factor)
  I(p)  = sum |p_i|^2
Relative equilibria (RE) = critical points of H on {centre = 0, I = const}.

Search function (scale-, translation- and rotation-invariant, UNCONSTRAINED):
  F(p) = H(p) + c * log Ic(p),   c = N(N-1)/4,   Ic = sum |p_i - pbar|^2.
Critical points of F on R^{2N} (minus collisions) are exactly the RE (any size/centre).
Normalised RE: sum_{j!=i} (p_i - p_j)/r_ij^2 = 2 p_i  (equivalently sum 1/(z_i-z_j) = 2 conj z_i),
which forces sum p = 0 and I = N(N-1)/4.

All functions here are written with plain arithmetic so they work with floats (numpy)
and with mpmath.iv interval numbers.
"""
import numpy as np

def c_of(N):
    return N * (N - 1) / 4.0

# ---------------- numpy (float) versions for the search -----------------

def F_np(x, N):
    P = x.reshape(N, 2)
    s = 0.0
    for i in range(N):
        for j in range(i + 1, N):
            d = P[i] - P[j]
            s -= 0.5 * np.log(d @ d)
    Q = P - P.mean(axis=0)
    Ic = (Q * Q).sum()
    return s + c_of(N) * np.log(Ic)

def gradF_np(x, N):
    P = x.reshape(N, 2)
    g = np.zeros((N, 2))
    for i in range(N):
        for j in range(i + 1, N):
            d = P[i] - P[j]
            r2 = d @ d
            g[i] -= d / r2
            g[j] += d / r2
    Q = P - P.mean(axis=0)
    Ic = (Q * Q).sum()
    g += c_of(N) * 2 * Q / Ic
    return g.ravel()

def hessF_np(x, N):
    P = x.reshape(N, 2)
    n = 2 * N
    Hm = np.zeros((n, n))
    I2 = np.eye(2)
    for i in range(N):
        for j in range(i + 1, N):
            d = P[i] - P[j]
            r2 = d @ d
            # Hessian of -(1/2) log |d|^2 w.r.t. d is  -(I/r2 - 2 d d^T / r2^2)
            B = -(I2 / r2 - 2 * np.outer(d, d) / r2 ** 2)
            Hm[2*i:2*i+2, 2*i:2*i+2] += B
            Hm[2*j:2*j+2, 2*j:2*j+2] += B
            Hm[2*i:2*i+2, 2*j:2*j+2] -= B
            Hm[2*j:2*j+2, 2*i:2*i+2] -= B
    Q = (P - P.mean(axis=0)).ravel()
    Ic = Q @ Q
    gI = 2 * Q
    HI = 2 * np.kron(np.eye(N) - np.ones((N, N)) / N, I2)
    c = c_of(N)
    Hm += c * (HI / Ic - np.outer(gI, gI) / Ic ** 2)
    return Hm

def sym_generators(x, N):
    """Tangent vectors of translation(x,y), scaling and rotation at x."""
    P = x.reshape(N, 2)
    tx = np.tile([1.0, 0.0], N)
    ty = np.tile([0.0, 1.0], N)
    Q = P - P.mean(axis=0)
    sc = Q.ravel()
    rot = np.column_stack([-Q[:, 1], Q[:, 0]]).ravel()
    return np.column_stack([tx, ty, sc, rot])

def normalise(x, N):
    """Translate to centre 0 and scale so that I = N(N-1)/4 (the normalised RE size)."""
    P = x.reshape(N, 2)
    Q = P - P.mean(axis=0)
    Ic = (Q * Q).sum()
    return (Q * np.sqrt(c_of(N) / Ic)).ravel()

def residual_np(x, N):
    """Normalised RE residual  sum_j (p_i-p_j)/r_ij^2 - 2 p_i."""
    P = x.reshape(N, 2)
    R = -2 * P.copy()
    for i in range(N):
        for j in range(N):
            if i != j:
                d = P[i] - P[j]
                R[i] += d / (d @ d)
    return R.ravel()

def delta_np(x, N):
    P = x.reshape(N, 2)
    v = 1.0
    for i in range(N):
        for j in range(i + 1, N):
            d = P[i] - P[j]
            v *= d @ d
    return v

def hessL_np(x, N):
    """Hessian of L = H + I (critical at a normalised RE)."""
    P = x.reshape(N, 2)
    n = 2 * N
    Hm = 2 * np.eye(n)
    I2 = np.eye(2)
    for i in range(N):
        for j in range(i + 1, N):
            d = P[i] - P[j]
            r2 = d @ d
            B = -(I2 / r2 - 2 * np.outer(d, d) / r2 ** 2)
            Hm[2*i:2*i+2, 2*i:2*i+2] += B
            Hm[2*j:2*j+2, 2*j:2*j+2] += B
            Hm[2*i:2*i+2, 2*j:2*j+2] -= B
            Hm[2*j:2*j+2, 2*i:2*i+2] -= B
    return Hm

def Jmat(N):
    J2 = np.array([[0.0, 1.0], [-1.0, 0.0]])  # Kirchhoff: xdot = dW/dy, ydot = -dW/dx
    return np.kron(np.eye(N), J2)

def morse_index_float(x, N, tol=1e-7):
    """Index of F at a critical point, after removing the 4 symmetry null directions."""
    Hm = hessF_np(x, N)
    G = sym_generators(x, N)
    Qo, _ = np.linalg.qr(G)
    # orthonormal complement
    U, s, Vt = np.linalg.svd(np.eye(2 * N) - Qo @ Qo.T)
    Bc = U[:, :2 * N - 4]
    ev = np.linalg.eigvalsh(Bc.T @ Hm @ Bc)
    return int((ev < -tol).sum()), ev

# ---------------- shape comparison -----------------

import itertools

def procrustes_match(A, B, allow_reflection):
    """min over relabellings and rotations (optionally reflections) of ||A - g B_perm||.
    A, B centred N x 2 arrays of the same scale."""
    N = A.shape[0]
    a = A[:, 0] + 1j * A[:, 1]
    b0 = B[:, 0] + 1j * B[:, 1]
    best = np.inf
    bs = [b0, np.conj(b0)] if allow_reflection else [b0]
    for b in bs:
        for perm in itertools.permutations(range(N)):
            bp = b[list(perm)]
            # optimal rotation: u = (bp^H a)/|.|
            t = np.vdot(bp, a)
            u = t / abs(t) if abs(t) > 0 else 1.0
            r = np.linalg.norm(a - u * bp)
            if r < best:
                best = r
    return best

def symmetry_order(A, tol=1e-8):
    """Order of the symmetry group of the shape inside O(2) (rotations + reflections about centre)."""
    N = A.shape[0]
    a = A[:, 0] + 1j * A[:, 1]
    cnt = 0
    for b in (a, np.conj(a)):
        for perm in itertools.permutations(range(N)):
            bp = b[list(perm)]
            t = np.vdot(bp, a)
            if abs(t) == 0:
                continue
            u = t / abs(t)
            if np.linalg.norm(a - u * bp) < tol:
                cnt += 1
    return cnt
