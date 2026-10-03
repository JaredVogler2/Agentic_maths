#!/usr/bin/env python3
"""Red-team independent finite-graph certifier for Canale's k-spinnings S_k(G_p) (F02(a)).

Written from Canale, arXiv:2209.06362v3 (Sec. II definition of S_k, Sec. V graph G_p, Thm 2) without importing or
copying verification/ or work/. Algorithms differ from the discovery verifier (dense arb Hessian + a posteriori
Cholesky + Kantorovich):
  (E) EXACT equilibrium: phases are phi_u = m_u*pi/2 + e_u*alpha with tan(alpha) = c/(a-d); every
      sin(phi_v - phi_u) is an integer combination of {1, cos(alpha), sin(alpha)}, and with cos(alpha) = (a-d)/r,
      sin(alpha) = c/r the torque at every vertex is checked to be exactly 0 in integer arithmetic.
  (F) Hessian positivity on 1-perp via the Z_k symmetry (i -> i+1 in every class; checked exactly on the edge set):
      the Hessian is block-circulant, so its spectrum is the union of the spectra of 8x8 Hermitian blocks
      H_w = sum_t H[(u,0),(v,t)] zeta^{w t}; each block is certified PD (w != 0) or PD on 1_8-perp (w = 0) by
      interval Cholesky (mpmath.iv) of its 16x16 real embedding; a certified uniform lower bound t is reported.
  (X) for small n, a second exact check: H = L0 + cos(alpha) H1 + sin(alpha) H2 with L0 the (PSD) clique
      Laplacian, so r*H >= r_lo*L0 + (a-d)*H1 + c*H2 =: A (r_lo <= r rational); A[1:,1:] PD is verified by exact
      rational LDL^T (Fractions).
"""
import math, json, sys
from fractions import Fraction as Fr
import mpmath as mp
from mpmath import iv

def gp_weighted_edges(a, b, c, d):
    """Canale's G_p on Z_8 (edge sets as implied by the printed Hessian; the printed set formulas have typos)."""
    E = {}
    def put(u, v, w, tag):
        u %= 8; v %= 8
        key = frozenset((u, v))
        assert u != v and key not in E, (u, v)
        E[key] = (u, v, w, tag)
    for i in range(4):
        put(2 * i, 2 * i + 1, a, "a")
        put(2 * i + 1, 2 * i + 2, c, "c")
        put(2 * i, 2 * i + 5, d, "d")
    for j in range(8):
        put(j, j + 2, b, "b")
    return list(E.values())

def spinning(k, wedges):
    """S_k(G): vertices (u,i), u in Z8, i in Z_k; (u,i)~(u,j) for i != j; (u,i)~(v,j) iff j in i + {0..w-1} mod k."""
    assert all(1 <= w <= k for (_, _, w, _) in wedges if w > 0)
    adj = {(u, i): set() for u in range(8) for i in range(k)}
    def add(x, y):
        assert x != y
        adj[x].add(y); adj[y].add(x)
    for u in range(8):
        for i in range(k):
            for j in range(k):
                if i != j:
                    add((u, i), (u, j))
    for (u, v, w, _) in wedges:
        for i in range(k):
            for s in range(w):
                add((u, i), (v, (i + s) % k))
    return adj

# phase = (m, e): m*pi/2 + e*alpha
def phase_classes():
    return [((j // 2) % 4, j % 2) for j in range(8)]

def sin_cos_lin(m, e):
    """sin and cos of m*pi/2 + e*alpha (e in {-1,0,1}) as integer triples (const, coef_cos_alpha, coef_sin_alpha)."""
    m %= 4
    s0, c0 = [(0, 1), (1, 0), (0, -1), (-1, 0)][m]   # sin(m pi/2), cos(m pi/2)
    if e == 0:
        return (s0, 0, 0), (c0, 0, 0)
    # sin(x + e a) = sin x cos a + e cos x sin a ; cos(x + e a) = cos x cos a - e sin x sin a
    return (0, s0, e * c0), (0, c0, -e * s0)

def certify(k, a, b, c, d, phases=None, adj=None, alpha_ratio=None, exact_dense=False, name=""):
    out = {"name": name, "k": k, "p": [a, b, c, d], "ok": False, "reason": ""}
    wedges = gp_weighted_edges(a, b, c, d)
    if adj is None:
        adj = spinning(k, wedges)
    n = len(adj)
    if n == 0:
        raise ValueError("empty graph")
    degs = [len(adj[x]) for x in adj]
    delta = min(degs)
    nedges = sum(degs) // 2
    out.update(n=n, edges=nedges, delta=delta, regular=(min(degs) == max(degs)),
               mu_delta_over_n_minus_1=f"{delta}/{n-1}", mu_dnm1=float(Fr(delta, n - 1)),
               mu_delta_plus_1_over_n=f"{delta+1}/{n}", mu_d1n=float(Fr(delta + 1, n)),
               mu_delta_over_n=float(Fr(delta, n)))
    ph = phases if phases is not None else phase_classes()
    # cos(alpha) : sin(alpha) = (a-d) : c   (alpha_ratio lets a control use a wrong formula)
    A_, C_ = alpha_ratio if alpha_ratio is not None else (a - d, c)
    # ---- (E) exact torque at every vertex
    bad = 0
    for (u, i), nb in adj.items():
        tot = [0, 0, 0]
        for (v, j) in nb:
            m = ph[v][0] - ph[u][0]; e = ph[v][1] - ph[u][1]
            s, _ = sin_cos_lin(m, e)
            for q in range(3):
                tot[q] += s[q]
        if not (tot[0] == 0 and tot[1] * A_ + tot[2] * C_ == 0):
            bad += 1
    out["vertices_checked_torque"] = n
    out["vertices_with_nonzero_torque"] = bad
    if bad:
        out["reason"] = f"not an exact equilibrium at {bad} vertices"
        return out
    nonconsensus = len(set(ph)) > 1 and not all(p == ph[0] for p in ph)
    if not nonconsensus:
        out["reason"] = "consensus state"
        return out
    # ---- (F) Z_k symmetry, exactly
    for (u, i), nb in adj.items():
        shifted = {(v, (j + 1) % k) for (v, j) in nb}
        if shifted != adj[(u, (i + 1) % k)]:
            out["reason"] = "edge set not invariant under the Z_k shift: block-circulant reduction invalid"
            return out
    iv.dps = 40
    r = iv.sqrt(iv.mpf(A_ * A_ + C_ * C_))
    ca, sa = iv.mpf(A_) / r, iv.mpf(C_) / r
    def ivlin(t):
        return iv.mpf(t[0]) + iv.mpf(t[1]) * ca + iv.mpf(t[2]) * sa
    # row data: for class u, vertex (u,0): list of (v, t, cosval)
    rows = {u: [] for u in range(8)}
    for u in range(8):
        for (v, t) in adj[(u, 0)]:
            m = ph[v][0] - ph[u][0]; e = ph[v][1] - ph[u][1]
            _, cs = sin_cos_lin(m, e)
            rows[u].append((v, t, cs))
    def block(w):
        R = [[iv.mpf(0)] * 8 for _ in range(8)]
        I = [[iv.mpf(0)] * 8 for _ in range(8)]
        for u in range(8):
            for (v, t, cs) in rows[u]:
                cv = ivlin(cs)
                R[u][u] += cv
                ang = 2 * iv.pi * w * t / k
                R[u][v] -= cv * iv.cos(ang)
                I[u][v] -= cv * iv.sin(ang)
        return R, I
    def chol_ok(Mx):
        nn = len(Mx); L = [[iv.mpf(0)] * nn for _ in range(nn)]
        for j in range(nn):
            s = Mx[j][j]
            for q in range(j):
                s -= L[j][q] * L[j][q]
            if not s.a > 0:
                return False
            L[j][j] = iv.sqrt(s)
            for i2 in range(j + 1, nn):
                t2 = Mx[i2][j]
                for q in range(j):
                    t2 -= L[i2][q] * L[j][q]
                L[i2][j] = t2 / L[j][j]
        return True
    mp.mp.dps = 30
    minev = None; blocks_checked = 0; all_ok = True
    for w in range(0, k // 2 + 1):
        R, I = block(w)
        Rm = mp.matrix([[R[x][y].mid for y in range(8)] for x in range(8)])
        Im = mp.matrix([[I[x][y].mid for y in range(8)] for x in range(8)])
        Hc = mp.matrix(8, 8)
        for x in range(8):
            for y in range(8):
                Hc[x, y] = mp.mpc(Rm[x, y], Im[x, y])
        evs = sorted([mp.re(z) for z in mp.eighe(Hc)[0]])
        if w == 0:
            evs = sorted(evs, key=abs)[1:]   # drop the eigenvalue of the all-ones vector (exactly 0)
        est = min(evs)
        tcert = est * mp.mpf("0.99") if est > 0 else mp.mpf(0)
        ti = iv.mpf(mp.nstr(tcert, 20))
        if w == 0:
            Msub = [[R[x][y] - ti * ((1 if x == y else 0) - iv.mpf(1) / 8) for y in range(1, 8)] for x in range(1, 8)]
            # imaginary part is exactly zero for w = 0
            ok = est > 0 and chol_ok(Msub)
        else:
            E16 = [[None] * 16 for _ in range(16)]
            for x in range(8):
                for y in range(8):
                    sh = ti if x == y else iv.mpf(0)
                    E16[x][y] = R[x][y] - sh; E16[x + 8][y + 8] = R[x][y] - sh
                    E16[x][y + 8] = -I[x][y]; E16[x + 8][y] = I[x][y]
            ok = est > 0 and chol_ok(E16)
        blocks_checked += 1
        minev = est if minev is None else min(minev, est)
        if not ok:
            all_ok = False
            out["failed_block"] = w; out["failed_block_min_eig_float"] = float(est)
            break
    out["fourier_blocks_checked"] = blocks_checked
    out["min_eig_on_1perp_float"] = float(minev)
    out["min_eig_certified_lower"] = float(minev * mp.mpf("0.99")) if all_ok else None
    if not all_ok:
        out["reason"] = "Hessian not certified PD on 1-perp"
        return out
    # ---- (X) optional exact rational dense check
    if exact_dense:
        idx = {x: q for q, x in enumerate(sorted(adj))}
        N = len(idx)
        rr = math.isqrt(A_ * A_ + C_ * C_)
        r_lo = Fr(rr) if rr * rr <= A_ * A_ + C_ * C_ else None
        # tighter rational lower bound for r
        r2 = A_ * A_ + C_ * C_
        S = 10 ** 8
        r_lo = Fr(math.isqrt(r2 * S * S), S)
        assert r_lo * r_lo <= r2
        Am = [[Fr(0)] * N for _ in range(N)]
        for x, nb in adj.items():
            for y in nb:
                m = ph[y[0]][0] - ph[x[0]][0]; e = ph[y[0]][1] - ph[x[0]][1]
                _, cs = sin_cos_lin(m, e)
                if cs[0] != 0:
                    assert cs[0] == 1 and cs[1] == 0 and cs[2] == 0, "only the in-class cos 0 = 1 is a constant term"
                val = r_lo * cs[0] + A_ * cs[1] + C_ * cs[2]      # lower model of r * cos(phi_y - phi_x)
                Am[idx[x]][idx[y]] -= val
                Am[idx[x]][idx[x]] += val
        assert all(sum(row) == 0 for row in Am)
        M = [row[1:] for row in Am[1:]]
        nn = len(M); okx = True
        for j in range(nn):
            pj = M[j][j]
            if pj <= 0:
                okx = False; break
            for i2 in range(j + 1, nn):
                if M[i2][j] != 0:
                    f = M[i2][j] / pj
                    rowj = M[j]; rowi = M[i2]
                    for q in range(j, nn):
                        if rowj[q] != 0:
                            rowi[q] -= f * rowj[q]
        out["exact_rational_ldl_pd"] = okx
        if not okx:
            out["reason"] = "exact rational LDL failed"
            return out
    out["ok"] = True
    return out

if __name__ == "__main__":
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    print(json.dumps(certify(k, k, k, k, math.ceil(k / 2) - 1, exact_dense=(k <= 10)), indent=1))
