"""DPP-parameterised version of inner_sdp.solve_inner (same model, compiled once per m)."""
import numpy as np, cvxpy as cp
_cache = {}

def _build(m, soft):
    iu = [(u, v) for u in range(m) for v in range(u+1, m)]
    K = len(iu)
    w = cp.Variable(K); mu = cp.Variable(); g = cp.Variable()
    Pd = cp.Parameter((m, K)); Pt = cp.Parameter((m, K)); Pc = cp.Parameter((m, K))
    p0 = cp.Parameter(m); ch = cp.Parameter(K); Mp = cp.Parameter((m, m), symmetric=True)
    gam = cp.Parameter(); tg = cp.Parameter()
    B = np.zeros((m*m, K))
    for k, (u, v) in enumerate(iu):
        e = np.zeros(m); e[u] = 1; e[v] = -1
        B[:, k] = np.outer(e, e).reshape(-1)
    H = cp.reshape(B @ cp.multiply(ch, w), (m, m), order="C")
    # restrict the LMI to 1-perp: H 1 = 0 and Mp 1 = 0 exactly, so the full-space LMI is never strictly
    # feasible and interior-point solvers return garbage (bug found 2026-10-03, old_buggy/).
    Q = np.linalg.qr(np.column_stack([np.ones(m), np.eye(m)[:, :m-1]]))[0][:, 1:]
    HQ = Q.T @ H @ Q
    cons = [w >= 0, w <= 1, p0 + Pd @ w >= mu, Pt @ w == 0, p0 + Pc @ w >= tg]
    if soft:
        cons += [(HQ + HQ.T)/2 - g*(Q.T @ Mp @ Q) >> 0, g <= gam]; obj = mu + 20.0*g
    else:
        cons += [(HQ + HQ.T)/2 - gam*(Q.T @ Mp @ Q) >> 0]; obj = mu
    prob = cp.Problem(cp.Maximize(obj), cons)
    return dict(prob=prob, w=w, mu=mu, g=g, Pd=Pd, Pt=Pt, Pc=Pc, p0=p0, ch=ch, Mp=Mp, gam=gam, tg=tg, iu=iu)

def solve(p, phi, gamma=1e-6, tgap=1e-3, soft=False, return_W=False):
    m = len(p); key = (m, soft)
    if key not in _cache:
        _cache[key] = _build(m, soft)
    P = _cache[key]; iu = P["iu"]; K = len(iu)
    C = np.cos(phi[:, None] - phi[None, :]); S = np.sin(phi[None, :] - phi[:, None])
    Pd = np.zeros((m, K)); Pt = np.zeros((m, K)); Pc = np.zeros((m, K)); ch = np.zeros(K)
    for k, (u, v) in enumerate(iu):
        Pd[u, k] = p[v]; Pd[v, k] = p[u]
        Pt[u, k] = p[v]*S[u, v]; Pt[v, k] = p[u]*S[v, u]
        Pc[u, k] = p[v]*C[u, v]; Pc[v, k] = p[u]*C[u, v]
        ch[k] = p[u]*p[v]*C[u, v]
    P["Pd"].value = Pd; P["Pt"].value = Pt; P["Pc"].value = Pc; P["p0"].value = np.asarray(p, float)
    P["ch"].value = ch; P["Mp"].value = np.diag(p) - np.outer(p, p); P["gam"].value = gamma; P["tg"].value = tgap
    try:
        P["prob"].solve(solver="CLARABEL")
        ok = P["prob"].status == "optimal"
    except Exception:
        ok = False
    if not ok:
        return (-1.0, None) if return_W else -1.0
    val = float(P["prob"].value)
    W = np.eye(m)
    for k, (u, v) in enumerate(iu):
        W[u, v] = W[v, u] = float(np.clip(P["w"].value[k], 0, 1))
    from template import degree, torque, class_gap
    mu_true = degree(p, W).min(); tq = np.abs(torque(p, W, phi)).max(); gp = class_gap(p, W, phi)
    if abs(mu_true - float(P["mu"].value)) > 1e-6 or tq > 1e-6 or (not soft and gp < -1e-7):
        return (-1.0, None) if return_W else -1.0
    if return_W:
        W = np.eye(m)
        for k, (u, v) in enumerate(iu):
            W[u, v] = W[v, u] = float(np.clip(P["w"].value[k], 0, 1))
        return float(P["mu"].value), W
    return val
