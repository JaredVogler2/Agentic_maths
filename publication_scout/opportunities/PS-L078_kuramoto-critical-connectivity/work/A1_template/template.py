"""Weighted-template (step-graphon) model of the Kuramoto minimum-degree problem.

Template: m classes, masses p_u > 0 (sum 1), symmetric densities W_uv in [0,1] with W_uu = 1
(each class is a clique; its self-loop is the "+1" of mu(G) = (delta+1)/n), class phases phi_u.
Blow-up with class sizes n_u = p_u N, quasi-random (or Fourier-flat) cross blocks of density W_uv.
Quantities (all per N, N -> infinity):
  degree ratio     mu      = min_u sum_v p_v W_uv
  torque           T_u     = sum_v p_v W_uv sin(phi_v - phi_u)            (equilibrium: T = 0)
  class-constant Hessian  Q(x) = 1/2 sum_{u,v} p_u p_v W_uv c_uv (x_u-x_v)^2, c_uv = cos(phi_u-phi_v)
                    must be > 0 on {x : sum p_u x_u = 0}  (mass-weighted; equivalently H_T = diag(p) L_c diag(p)...)
  transverse       lam_u   = sum_v p_v W_uv c_uv  > 0  (diagonal of the full Hessian / N; exact limit for
                    quasi-random blocks; NOT sufficient for structured blocks, see S7 / Canale)
"""
import numpy as np

def degree(p, W):
    return W @ p

def torque(p, W, phi):
    S = np.sin(phi[None, :] - phi[:, None])
    return (W * S) @ p

def class_hessian(p, W, phi):
    """Hessian of E/N^2 w.r.t. class phases, in coordinates where moving class u moves all its vertices:
       E/N^2 = 1/2 sum p_u p_v W_uv (1-cos(phi_u-phi_v)); d2E = sum_{u,v} p_u p_v W c (..)."""
    C = np.cos(phi[:, None] - phi[None, :])
    A = np.outer(p, p) * W * C
    np.fill_diagonal(A, 0.0)
    return np.diag(A.sum(1)) - A

def class_gap(p, W, phi):
    """min generalized eigenvalue of H x = lam diag(p) x on the complement of constants (mass-normalised)."""
    H = class_hessian(p, W, phi)
    s = 1/np.sqrt(p)
    Hn = H * s[:, None] * s[None, :]
    ev, V = np.linalg.eigh(Hn)
    # constant direction in normalised coords is sqrt(p); drop the eigenvalue closest to 0 with that vector
    v0 = np.sqrt(p) / np.linalg.norm(np.sqrt(p))
    P = np.eye(len(p)) - np.outer(v0, v0)
    ev2 = np.linalg.eigvalsh(P @ Hn @ P + 10.0 * np.outer(v0, v0))
    return ev2.min()

def transverse(p, W, phi):
    C = np.cos(phi[:, None] - phi[None, :])
    return (W * C) @ p

def report(p, W, phi):
    return dict(mu=degree(p, W).min(), torque=np.abs(torque(p, W, phi)).max(),
                class_gap=class_gap(p, W, phi), trans_min=transverse(p, W, phi).min())

def canale_template(d=0.5, a=1.0, b=1.0, c=1.0):
    """Canale's weighted graph G_p (S2 Sec. V, read off its Hessian matrix p.14), weights relative to the
    spinning parameter k (clique size k per class).  Classes j in Z8 ordered by angle,
    phi_j = (pi/2) floor(j/2) + alpha (j mod 2), tan(alpha) = c/(a-d), beta = pi/2 - alpha.
      a-edges (2i, 2i+1)  [gap alpha], c-edges (2i+1, 2i+2) [gap beta], b-edges (j, j+2) [gap pi/2],
      d-edges (2i, 2i+5)  [gap pi+alpha].  Degree/k = 1 + a + c + d + 2b."""
    m = 8
    W = np.eye(m)
    def add(u, v, w):
        u %= m; v %= m
        W[u, v] += w; W[v, u] += w
    for i in range(4):
        add(2*i, 2*i+1, a); add(2*i+1, 2*i+2, c); add(2*i, 2*i+5, d)
    for j in range(8):
        if j < (j+2) % 8 or True:
            pass
    for j in range(8):
        W[j, (j+2) % 8] = b; W[(j+2) % 8, j] = b
    alpha = np.arctan(c/(a-d))
    phi = np.array([np.pi/2*(j//2) + alpha*(j % 2) for j in range(m)])
    p = np.ones(m)/m
    return p, W, phi
