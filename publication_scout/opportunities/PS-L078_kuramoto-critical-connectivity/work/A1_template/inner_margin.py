"""Margin formulation (always feasible): for fixed masses p, phases phi and a TARGET degree ratio mu0,
   maximise  g - 10 s   over densities W, slack s >= 0, gap g <= 1:
     sum_v p_v W_uv >= mu0 - s,  torque_u(W) = 0,  lam_u(W) >= tgap,  Q^T (H(W) - g Mp) Q >= 0  (Q basis of 1-perp).
   Value > 0 with s = 0  <=>  a template with mu >= mu0 and positive class gap g exists at these (p, phi)."""
import numpy as np, cvxpy as cp
from template import degree, torque, class_gap, transverse
_cache = {}

def _build(m):
    iu = [(u, v) for u in range(m) for v in range(u+1, m)]; K = len(iu)
    w = cp.Variable(K); g = cp.Variable(); s = cp.Variable()
    Pd = cp.Parameter((m, K)); Pt = cp.Parameter((m, K)); Pc = cp.Parameter((m, K))
    p0 = cp.Parameter(m); ch = cp.Parameter(K); MpQ = cp.Parameter((m-1, m-1), symmetric=True)
    mu0 = cp.Parameter(); tg = cp.Parameter()
    Q = np.linalg.qr(np.column_stack([np.ones(m), np.eye(m)[:, :m-1]]))[0][:, 1:]
    B = np.zeros(((m-1)*(m-1), K))
    for k, (u, v) in enumerate(iu):
        e = np.zeros(m); e[u] = 1; e[v] = -1; qe = Q.T @ e
        B[:, k] = np.outer(qe, qe).reshape(-1)
    HQ = cp.reshape(B @ cp.multiply(ch, w), (m-1, m-1), order="C")
    cons = [w >= 0, w <= 1, s >= 0, g <= 1, p0 + Pd @ w >= mu0 - s, Pt @ w == 0, p0 + Pc @ w >= tg,
            (HQ + HQ.T)/2 - g*MpQ >> 0]
    prob = cp.Problem(cp.Maximize(g - 10*s), cons)
    return dict(prob=prob, w=w, g=g, s=s, Pd=Pd, Pt=Pt, Pc=Pc, p0=p0, ch=ch, MpQ=MpQ, mu0=mu0, tg=tg, iu=iu, Q=Q)

def margin(p, phi, mu0, tgap=1e-3, return_W=False):
    m = len(p)
    if m not in _cache: _cache[m] = _build(m)
    P = _cache[m]; iu = P["iu"]; K = len(iu); Q = P["Q"]
    C = np.cos(phi[:, None] - phi[None, :]); S = np.sin(phi[None, :] - phi[:, None])
    Pd = np.zeros((m, K)); Pt = np.zeros((m, K)); Pc = np.zeros((m, K)); ch = np.zeros(K)
    for k, (u, v) in enumerate(iu):
        Pd[u, k] = p[v]; Pd[v, k] = p[u]; Pt[u, k] = p[v]*S[u, v]; Pt[v, k] = p[u]*S[v, u]
        Pc[u, k] = p[v]*C[u, v]; Pc[v, k] = p[u]*C[u, v]; ch[k] = p[u]*p[v]*C[u, v]
    Mp = np.diag(p) - np.outer(p, p); MpQ = Q.T @ Mp @ Q
    P["Pd"].value = Pd; P["Pt"].value = Pt; P["Pc"].value = Pc; P["p0"].value = np.asarray(p, float)
    P["ch"].value = ch; P["MpQ"].value = (MpQ + MpQ.T)/2; P["mu0"].value = mu0; P["tg"].value = tgap
    try:
        P["prob"].solve(solver="CLARABEL"); ok = P["prob"].status == "optimal"
    except Exception:
        ok = False
    if not ok:
        return (-10.0, None) if return_W else -10.0
    val = float(P["prob"].value)
    if return_W:
        W = np.eye(m)
        for k, (u, v) in enumerate(iu):
            W[u, v] = W[v, u] = float(np.clip(P["w"].value[k], 0, 1))
        return val, W
    return val
