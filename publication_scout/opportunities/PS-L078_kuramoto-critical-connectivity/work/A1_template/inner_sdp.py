"""Inner convex problem: for FIXED class masses p and phases phi, maximise mu over densities W.
All constraints are linear in W except the class-Hessian LMI, which is linear in W too:
  max mu  s.t.  sum_v p_v W_uv >= mu,  sum_v p_v W_uv sin(phi_v-phi_u) = 0,  0<=W_uv<=1, W_uu=1,
                H(W) - gamma (diag(p) - p p^T) >= 0 (PSD),  sum_v p_v W_uv cos(phi_u-phi_v) >= tgap.
"""
import numpy as np, cvxpy as cp

def solve_inner(p, phi, gamma=1e-6, tgap=1e-3, solver="CLARABEL", return_W=False, kappa=None):
    """kappa=None: hard gap >= gamma. kappa>0: soft version, maximise mu + kappa*min(g, gamma) with g free
    (always feasible); returns (objective, mu, g) packed as objective (and W)."""
    m = len(p)
    iu = [(u, v) for u in range(m) for v in range(u+1, m)]
    w = cp.Variable(len(iu))
    mu = cp.Variable()
    C = np.cos(phi[:, None] - phi[None, :]); S = np.sin(phi[None, :] - phi[:, None])
    deg = [p[u] for u in range(m)]; tor = [0 for u in range(m)]; tr = [p[u] for u in range(m)]
    deg = [cp.Constant(p[u]) for u in range(m)]
    tor = [cp.Constant(0.0) for u in range(m)]
    tr = [cp.Constant(p[u]) for u in range(m)]
    Hterms = []
    for k, (u, v) in enumerate(iu):
        deg[u] = deg[u] + p[v]*w[k]; deg[v] = deg[v] + p[u]*w[k]
        tor[u] = tor[u] + p[v]*S[u, v]*w[k]; tor[v] = tor[v] + p[u]*S[v, u]*w[k]
        tr[u] = tr[u] + p[v]*C[u, v]*w[k]; tr[v] = tr[v] + p[u]*C[u, v]*w[k]
        e = np.zeros(m); e[u] = 1; e[v] = -1
        Hterms.append(p[u]*p[v]*C[u, v]*np.outer(e, e))
    H = sum(w[k]*Hterms[k] for k in range(len(iu)))
    Mp = np.diag(p) - np.outer(p, p)
    cons = [w >= 0, w <= 1]
    cons += [deg[u] >= mu for u in range(m)]
    cons += [tor[u] == 0 for u in range(m)]
    cons += [tr[u] >= tgap for u in range(m)]
    if kappa is None:
        Z = H - gamma*Mp
        cons += [(Z + Z.T)/2 >> 0]
        prob = cp.Problem(cp.Maximize(mu), cons)
    else:
        g = cp.Variable()
        Z = H - g*Mp
        cons += [(Z + Z.T)/2 >> 0, g <= gamma]
        prob = cp.Problem(cp.Maximize(mu + kappa*g), cons)
    try:
        prob.solve(solver=solver)
    except Exception:
        return (-1.0, None) if return_W else -1.0
    if prob.status not in ("optimal", "optimal_inaccurate"):
        return (-1.0, None) if return_W else -1.0
    val = float(mu.value)
    if return_W:
        W = np.eye(m)
        for k, (u, v) in enumerate(iu):
            W[u, v] = W[v, u] = float(np.clip(w.value[k], 0, 1))
        return val, W
    return val
