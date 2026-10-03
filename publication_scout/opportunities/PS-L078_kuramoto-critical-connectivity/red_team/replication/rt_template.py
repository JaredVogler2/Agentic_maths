#!/usr/bin/env python3
"""Red-team independent template (step-graphon) certifier for PS-L078.

Written by the red-team agent from the definitions only; it does NOT import or copy verification/ or work/.
Different algorithms from the discovery verifier (which used mpmath Newton + arb Kantorovich + arb LDL^T):
  * existence/uniqueness of the equilibrium: Krawczyk interval-Newton operator in mpmath.iv (outward rounding),
    gauge fixed by phi_0 := given value, equations g_1..g_{m-1} (g_0 follows from sum_u p_u g_u == 0);
  * class-Hessian positivity on 1-perp: interval Cholesky of the principal submatrix with row/col 0 deleted
    (valid because K 1 = 0, so y^T K y > 0 for all non-constant y  <=>  K[1:,1:] is PD);
  * Euclidean gap lower bound t: interval Cholesky of (K - t (I - J/m))[1:,1:];
  * transverse diagonal lam_u = sum_v p_v W_uv cos(phi_u - phi_v) > 0 as intervals;
  * non-consensus: some pair with cos(phi_u - phi_v) < 1 rigorously.
Template conventions (Lepsveridze-Zhang / Canale blow-up): class u has mass p_u and is a clique (W_uu = 1);
the blow-up's (deg+1)/N tends to deg_T(u) = sum_v p_v W_uv, and mu(T) = min_u deg_T(u) is computed exactly.
"""
import json, sys
from fractions import Fraction as Fr
import mpmath as mp
from mpmath import iv

DPS = 160

def ivq(q):
    q = Fr(q)
    return iv.mpf(q.numerator) / iv.mpf(q.denominator)

def interval_cholesky_ok(A):
    """A: list of lists of iv.mpf (symmetric). True iff every pivot is rigorously > 0 (=> PD)."""
    n = len(A)
    L = [[iv.mpf(0)] * n for _ in range(n)]
    for j in range(n):
        s = A[j][j]
        for k in range(j):
            s = s - L[j][k] * L[j][k]
        if not (s.a > 0):
            return False, j, s
        L[j][j] = iv.sqrt(s)
        for i in range(j + 1, n):
            t = A[i][j]
            for k in range(j):
                t = t - L[i][k] * L[j][k]
            L[i][j] = t / L[j][j]
    return True, None, None

def certify(p, W, phi_seed, name="", box_radius="1e-90", newton_iters=80):
    out = {"name": name, "ok": False, "reason": ""}
    m = len(p)
    if m < 2 or len(W) != m or len(phi_seed) != m:
        raise ValueError("empty or inconsistent template")
    p = [Fr(x) for x in p]
    W = [[Fr(x) for x in r] for r in W]
    if sum(p) != 1 or min(p) <= 0:
        raise ValueError("masses must be positive and sum to 1")
    for u in range(m):
        if W[u][u] != 1:
            raise ValueError("diagonal density must be 1 (clique classes)")
        for v in range(m):
            if W[u][v] != W[v][u] or not (0 <= W[u][v] <= 1):
                raise ValueError("W must be symmetric in [0,1]")
    deg = [sum(p[v] * W[u][v] for v in range(m)) for u in range(m)]
    mu = min(deg)
    out["mu_exact"] = f"{mu.numerator}/{mu.denominator}"
    out["mu_float"] = float(mu)
    out["argmin_classes"] = [u for u in range(m) if deg[u] == mu]
    # --- floating Newton (high precision) on the gauge-fixed system
    mp.mp.dps = DPS
    pf = [mp.mpf(x.numerator) / x.denominator for x in p]
    Wf = [[mp.mpf(x.numerator) / x.denominator for x in r] for r in W]
    x = [mp.mpf(s) for s in phi_seed]

    def g(xx, lib, P, WW):
        return [sum((P[v] * WW[u][v] * lib.sin(xx[u] - xx[v]) for v in range(m) if v != u), lib.mpf(0) if lib is iv else mp.mpf(0)) for u in range(1, m)]

    def jac(xx, lib, P, WW):
        Jm = [[None] * (m - 1) for _ in range(m - 1)]
        for a in range(1, m):
            for b in range(1, m):
                if a == b:
                    Jm[a - 1][b - 1] = sum((P[v] * WW[a][v] * lib.cos(xx[a] - xx[v]) for v in range(m) if v != a), lib.mpf(0) if lib is iv else mp.mpf(0))
                else:
                    Jm[a - 1][b - 1] = -P[b] * WW[a][b] * lib.cos(xx[a] - xx[b])
        return Jm

    for _ in range(newton_iters):
        F = g(x, mp, pf, Wf)
        Jm = mp.matrix(jac(x, mp, pf, Wf))
        try:
            dx = mp.lu_solve(Jm, mp.matrix(F))
        except ZeroDivisionError:
            out["reason"] = "Jacobian singular in Newton"
            return out
        for a in range(1, m):
            x[a] -= dx[a - 1]
        if max(abs(t) for t in dx) < mp.mpf(10) ** (-(DPS - 20)):
            break
    res = max(abs(t) for t in g(x, mp, pf, Wf))
    out["newton_residual"] = mp.nstr(res, 5)
    out["phase_shift_from_seed_max"] = mp.nstr(max(abs(x[u] - mp.mpf(phi_seed[u])) for u in range(m)), 5)
    # --- Krawczyk
    iv.dps = DPS
    P = [ivq(t) for t in p]
    WW = [[ivq(t) for t in r] for r in W]
    r = iv.mpf(box_radius)
    xt = [iv.mpf(mp.nstr(t, DPS)) for t in x]          # point intervals (as decimal strings -> tight boxes)
    xt = [iv.mpf(t.mid) for t in xt]
    X = [xt[0]] + [xt[u] + iv.mpf([-r.b, r.b]) for u in range(1, m)]
    Jmid = mp.matrix(jac(x, mp, pf, Wf))
    try:
        Y = mp.inverse(Jmid)
    except ZeroDivisionError:
        out["reason"] = "Jacobian singular at the approximate root: Krawczyk not applicable"
        return out
    Yi = [[iv.mpf(mp.nstr(Y[i, j], DPS)) for j in range(m - 1)] for i in range(m - 1)]
    Fx = g(xt, iv, P, WW)
    JX = jac(X, iv, P, WW)
    n1 = m - 1
    K = []
    ok_k = True
    for i in range(n1):
        s = xt[i + 1] - sum((Yi[i][j] * Fx[j] for j in range(n1)), iv.mpf(0))
        for j in range(n1):
            cij = (iv.mpf(1) if i == j else iv.mpf(0)) - sum((Yi[i][l] * JX[l][j] for l in range(n1)), iv.mpf(0))
            s = s + cij * (X[j + 1] - xt[j + 1])
        K.append(s)
        if not (K[i].a > X[i + 1].a and K[i].b < X[i + 1].b):
            ok_k = False
    out["krawczyk_inclusion"] = ok_k
    if not ok_k:
        out["reason"] = "Krawczyk operator not contained in the box: equilibrium not certified"
        return out
    # --- Hessian on the certified box X (contains the unique root)
    Kh = [[None] * m for _ in range(m)]
    for u in range(m):
        for v in range(m):
            if u != v:
                Kh[u][v] = -P[u] * P[v] * WW[u][v] * iv.cos(X[u] - X[v])
        Kh[u][u] = sum((P[u] * P[v] * WW[u][v] * iv.cos(X[u] - X[v]) for v in range(m) if v != u), iv.mpf(0))
    sub = [[Kh[u][v] for v in range(1, m)] for u in range(1, m)]
    pd, idx, piv = interval_cholesky_ok(sub)
    out["hessian_pd_on_1perp"] = pd
    # non-consensus
    nonsync = any((iv.cos(X[u] - X[v])).b < 1 for u in range(m) for v in range(u + 1, m))
    out["non_consensus"] = nonsync
    # transverse diagonal
    lam = [sum((P[v] * WW[u][v] * iv.cos(X[u] - X[v]) for v in range(m)), iv.mpf(0)) for u in range(m)]
    out["transverse_lam_lower"] = [float(l.a) for l in lam]
    out["transverse_ok"] = all(l.a > 0 for l in lam)
    if not pd:
        out["reason"] = f"class Hessian not certified PD on 1-perp (pivot {idx} = [{mp.nstr(piv.a,5)}, {mp.nstr(piv.b,5)}])"
        return out
    # Euclidean gap lower bound: float estimate, then certify 0.99 of it
    Km = mp.matrix([[Kh[u][v].mid for v in range(m)] for u in range(m)])
    Pm = mp.eye(m) - mp.ones(m, m) / m
    ev = mp.eigsy(Pm * Km * Pm)[0]
    evs = sorted([ev[i] for i in range(m)], key=lambda z: z)
    # drop the eigenvalue closest to zero belonging to the 1 vector
    lam1perp = sorted(evs, key=lambda z: abs(z))[1:]
    t_est = min(lam1perp)
    t = t_est * mp.mpf("0.99")
    ti = iv.mpf(mp.nstr(t, 30))
    sub_t = [[Kh[u][v] - ti * ((iv.mpf(1) if u == v else iv.mpf(0)) - iv.mpf(1) / m) for v in range(1, m)] for u in range(1, m)]
    pdt, _, _ = interval_cholesky_ok(sub_t)
    out["euclid_gap_float_estimate"] = mp.nstr(t_est, 6)
    out["euclid_gap_certified_lower"] = mp.nstr(t, 6) if pdt else None
    out["phases"] = [mp.nstr(t, 25) for t in x]
    if not nonsync:
        out["reason"] = "equilibrium is a consensus (in-phase) state"
        return out
    if not out["transverse_ok"]:
        out["reason"] = "transverse diagonal not positive"
        return out
    out["ok"] = True
    return out

# ---------------- instances built by the red team from the primary sources ----------------

def canale_template(d, a=1, b=1, c=1):
    """Canale (arXiv:2209.06362v3, Sec. V) graph G_p on Z_8, weights normalised by k.
    Edge sets as implied by Canale's printed 8x8 Hessian (the printed set definitions contain typos):
    E_a = {2i,2i+1}, E_b = {i,i+2}, E_c = {2i+1,2i+2}, E_d = {2i,2i+5}; masses 1/8; each class a clique."""
    W = [[Fr(0)] * 8 for _ in range(8)]
    for u in range(8):
        W[u][u] = Fr(1)
    def put(u, v, w):
        u %= 8; v %= 8
        assert u != v and W[u][v] == 0, (u, v)
        W[u][v] = W[v][u] = Fr(w)
    for i in range(4):
        put(2 * i, 2 * i + 1, a)
        put(2 * i + 1, 2 * i + 2, c)
        put(2 * i, 2 * i + 5, d)
    for j in range(8):   # b edges j ~ j+2, j in Z8 (8 distinct pairs)
        put(j, j + 2, b)
    # equilibrium geometry: phi_{2i} = i pi/2, phi_{2i+1} = i pi/2 + alpha, tan alpha = c/(a-d)
    mp.mp.dps = DPS
    a_, c_, d_ = (mp.mpf(Fr(t).numerator) / Fr(t).denominator for t in (a, c, d))
    al = mp.atan2(c_, a_ - d_)
    phi = [mp.nstr((j // 2) * mp.pi / 2 + (al if j % 2 else 0), DPS) for j in range(8)]
    return [Fr(1, 8)] * 8, W, phi

def s7_template(spec_path):
    """S7 graph_spec.json -> template: p_u = size_u / N, W_uv = shift_count/modulus (residue orbits),
    1 (complete), 0 (absent); phases from the phase_rule [t0,-t0,t1,-t1,t2,-t2]."""
    S = json.load(open(spec_path))
    N = int(S["vertex_count"])
    sizes = [int(c["size"]) for c in S["classes"]]
    assert sum(sizes) == N
    m = len(sizes)
    W = [[Fr(1) if u == v else None for v in range(m)] for u in range(m)]
    for blk in S["cross_blocks"]:
        u, v = blk["classes"]
        if blk["type"] == "complete":
            w = Fr(1)
        elif blk["type"] == "absent":
            w = Fr(0)
        elif blk["type"] == "residue_orbits":
            w = Fr(int(blk["shift_count"]), int(blk["modulus"]))
        else:
            raise ValueError(blk["type"])
        W[u][v] = W[v][u] = w
    assert all(W[u][v] is not None for u in range(m) for v in range(m))
    t = S["equilibrium"]["angle_seed"]
    neg = lambda z: z[1:] if z.startswith("-") else "-" + z
    phi = [t[0], neg(t[0]), t[1], neg(t[1]), t[2], neg(t[2])]
    assert S["equilibrium"]["phase_rule"] == "[theta0,-theta0,theta1,-theta1,theta2,-theta2]"
    return [Fr(s, N) for s in sizes], W, phi, S

if __name__ == "__main__":
    print(json.dumps(certify(*canale_template(Fr(499, 1000)), name="canale d=0.499"), indent=1))
