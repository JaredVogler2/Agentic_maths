"""Interval certification (mpmath.iv, NOT python-flint) of the N-vortex relative equilibria found by search.py.

Reduction used here (chosen to differ from the discovery agent's bordered/multiplier formulation):
  * normalised RE equations R_i = sum_{j!=i}(p_i-p_j)/r_ij^2 - 2 p_i = 0 (10 real equations, N=5);
  * rotation gauge: vortex 0 (the one farthest from the centre) is put on the positive x-axis, y_0 = 0;
  * the equation R_{0,y} is DROPPED: the identity sum_i (x_i R_{i,y} - y_i R_{i,x}) == 0 (angular-momentum
    identity, checked symbolically in selfcheck.py) shows R_{0,y} = 0 follows from the others when x_0 != 0;
  * translation needs no gauge: sum_i R_i = -2 sum_i p_i forces centre 0.
  => square 9x9 system in u = (x_0, x_1, y_1, ..., x_4, y_4); Krawczyk test on a box.
Morse index: Hessian of the unconstrained invariant function F = H + c log Ic (core.py), whose kernel at an RE
  contains the 4 symmetry generators.  We take a fixed exact 2N x (2N-4) matrix E (rounded float eigenvectors of
  the non-null part) and certify the inertia of S = E^T HessF(box) E by interval LDL^T (Sylvester).  If S is
  nonsingular, then rank HessF = 2N-4 exactly (non-degenerate modulo symmetry) and index = #negative pivots.
Linear instability: Krawczyk test for a real eigenpair (v, mu) of A = J HessL, L = H + I, with A an interval matrix.
"""
import os, sys, json
import numpy as np
import mpmath
from mpmath import mp, iv, mpf
from core import *

PREC = 200
mp.prec = PREC
iv.prec = PREC

def ivs(x, d=20):
    """mid +- halfwidth of an mpmath.iv interval, as text."""
    return "%s +- %s" % (mpmath.nstr(mpmath.mpf(x.mid), d), mpmath.nstr(mpmath.mpf(x.delta) / 2, 3))

def ivp(a):  # exact point interval from a float / mpf
    return iv.mpf(mpmath.mpf(a)) if not isinstance(a, type(iv.mpf(1))) else a

def full_from_u(u, N):
    """u = [x0, x1, y1, ..., x_{N-1}, y_{N-1}]  ->  p as list of 2N numbers with y0 = 0."""
    zero = u[0] * 0
    return [u[0], zero] + list(u[1:])

def residual(p, N):
    R = []
    for i in range(N):
        rx = -2 * p[2*i]; ry = -2 * p[2*i+1]
        for j in range(N):
            if j == i: continue
            dx = p[2*i] - p[2*j]; dy = p[2*i+1] - p[2*j+1]
            r2 = dx*dx + dy*dy
            rx += dx / r2; ry += dy / r2
        R += [rx, ry]
    return R

def jac_full(p, N, one):
    """d R / d p, 2N x 2N, entries built from A(d) = I/r2 - 2 d d^T/r2^2."""
    n = 2 * N
    Jm = [[one * 0 for _ in range(n)] for _ in range(n)]
    for i in range(N):
        Jm[2*i][2*i] += -2 * one; Jm[2*i+1][2*i+1] += -2 * one
        for j in range(N):
            if j == i: continue
            dx = p[2*i] - p[2*j]; dy = p[2*i+1] - p[2*j+1]
            r2 = dx*dx + dy*dy; r4 = r2 * r2
            a11 = 1/r2 - 2*dx*dx/r4; a12 = -2*dx*dy/r4; a22 = 1/r2 - 2*dy*dy/r4
            for (s, t, a) in ((0, 0, a11), (0, 1, a12), (1, 0, a12), (1, 1, a22)):
                Jm[2*i+s][2*i+t] += a
                Jm[2*i+s][2*j+t] -= a
    return Jm

def reduced(u, N, one):
    p = full_from_u(u, N)
    R = residual(p, N)
    Jm = jac_full(p, N, one)
    keep_r = [k for k in range(2*N) if k != 1]
    keep_c = [k for k in range(2*N) if k != 1]
    return [R[k] for k in keep_r], [[Jm[a][b] for b in keep_c] for a in keep_r]

def gauge(x, N):
    P = x.reshape(N, 2)
    k = int(np.argmax((P*P).sum(1)))
    order = [k] + [i for i in range(N) if i != k]
    P = P[order]
    th = np.arctan2(P[0, 1], P[0, 0])
    c, s = np.cos(-th), np.sin(-th)
    P = P @ np.array([[c, s], [-s, c]])
    return P.ravel()

def mp_newton(u, N, iters=12):
    u = [mpf(float(a)) for a in u]
    for _ in range(iters):
        F_, J_ = reduced(u, N, mpf(1))
        du = mp.lu_solve(mp.matrix(J_), mp.matrix(F_))
        u = [u[k] - du[k] for k in range(len(u))]
    F_, _ = reduced(u, N, mpf(1))
    return u, max(abs(f) for f in F_)

def krawczyk(fun, m, rad, extra=None):
    """Generic Krawczyk test. fun(X, one) -> (F list, J list-of-lists). m: list of mpf. Returns (ok, X)."""
    n = len(m)
    one_iv = iv.mpf(1)
    X = [iv.mpf([mi - rad, mi + rad]) for mi in m]
    mI = [iv.mpf(mi) for mi in m]
    Fm, _ = fun(mI, one_iv)
    _, JX = fun(X, one_iv)
    # C = approximate inverse of midpoint Jacobian (plain mp, exact point values afterwards)
    _, Jmid = fun([mpf(mi) for mi in m], mpf(1))
    C = mp.inverse(mp.matrix(Jmid))
    Civ = [[iv.mpf(C[i, j]) for j in range(n)] for i in range(n)]
    K = []
    ok = True
    for i in range(n):
        s = mI[i]
        for j in range(n):
            s -= Civ[i][j] * Fm[j]
        for j in range(n):
            mij = (one_iv if i == j else iv.mpf(0))
            for k in range(n):
                mij -= Civ[i][k] * JX[k][j]
            s += mij * (X[j] - mI[j])
        K.append(s)
        if not (K[i].a > X[i].a and K[i].b < X[i].b):
            ok = False
    return ok, X, K

def hessF_generic(p, N, one):
    n = 2 * N
    Hm = [[one * 0 for _ in range(n)] for _ in range(n)]
    for i in range(N):
        for j in range(i + 1, N):
            dx = p[2*i] - p[2*j]; dy = p[2*i+1] - p[2*j+1]
            r2 = dx*dx + dy*dy; r4 = r2*r2
            B = [[-(1/r2 - 2*dx*dx/r4), 2*dx*dy/r4], [2*dx*dy/r4, -(1/r2 - 2*dy*dy/r4)]]
            for s in range(2):
                for t in range(2):
                    Hm[2*i+s][2*i+t] += B[s][t]; Hm[2*j+s][2*j+t] += B[s][t]
                    Hm[2*i+s][2*j+t] -= B[s][t]; Hm[2*j+s][2*i+t] -= B[s][t]
    mx = sum(p[2*i] for i in range(N)) / N
    my = sum(p[2*i+1] for i in range(N)) / N
    q = []
    for i in range(N):
        q += [p[2*i] - mx, p[2*i+1] - my]
    Ic = sum(a*a for a in q)
    c = one * N * (N - 1) / 4
    for a in range(n):
        for b in range(n):
            hI = (2 * one * ((1 if a == b else 0) - (1.0 / N if a % 2 == b % 2 else 0)))
            Hm[a][b] += c * (hI / Ic - (2*q[a]) * (2*q[b]) / (Ic*Ic))
    return Hm

def hessL_generic(p, N, one):
    n = 2 * N
    Hm = [[(2*one if a == b else one*0) for b in range(n)] for a in range(n)]
    for i in range(N):
        for j in range(i + 1, N):
            dx = p[2*i] - p[2*j]; dy = p[2*i+1] - p[2*j+1]
            r2 = dx*dx + dy*dy; r4 = r2*r2
            B = [[-(1/r2 - 2*dx*dx/r4), 2*dx*dy/r4], [2*dx*dy/r4, -(1/r2 - 2*dy*dy/r4)]]
            for s in range(2):
                for t in range(2):
                    Hm[2*i+s][2*i+t] += B[s][t]; Hm[2*j+s][2*j+t] += B[s][t]
                    Hm[2*i+s][2*j+t] -= B[s][t]; Hm[2*j+s][2*i+t] -= B[s][t]
    return Hm

def interval_ldl_inertia(S):
    n = len(S)
    S = [row[:] for row in S]
    pivots = []
    for k in range(n):
        piv = S[k][k]
        if piv.a <= 0 <= piv.b:
            return None, pivots + [piv]
        pivots.append(piv)
        for i in range(k + 1, n):
            f = S[i][k] / piv
            for j in range(k + 1, n):
                S[i][j] = S[i][j] - f * S[k][j]
    neg = sum(1 for pv in pivots if pv.b < 0)
    pos = sum(1 for pv in pivots if pv.a > 0)
    assert neg + pos == n
    return (pos, neg), pivots

def certify_class(x, N, rad=mpf("1e-30"), log=print):
    out = {}
    xg = gauge(np.array(x), N)
    u0 = [xg[0]] + list(xg[2:])
    u, res = mp_newton(u0, N)
    out["mp_newton_residual"] = mpmath.nstr(res, 5)
    ok, X, K = krawczyk(lambda U, one: reduced(U, N, one), u, rad)
    out["krawczyk_pass"] = ok
    out["box_radius"] = mpmath.nstr(rad, 3)
    out["x0"] = ivs(X[0], 12)
    if not ok:
        return out
    assert X[0] > 0   # x_0 bounded away from 0: dropping R_{0,y} is legitimate
    P = full_from_u(X, N)
    # Delta = prod r_ij^2
    D = iv.mpf(1)
    for i in range(N):
        for j in range(i + 1, N):
            dx = P[2*i] - P[2*j]; dy = P[2*i+1] - P[2*j+1]
            D *= dx*dx + dy*dy
    out["Delta_iv"] = ivs(D, 25)
    out["_Delta"] = D
    # Morse index via HessF and exact basis E
    pmid = np.array([float(mpmath.mpf(t.mid)) if hasattr(t, "mid") else float(t) for t in P])
    idx_f, ev = morse_index_float(pmid, N)
    Hm = hessF_np(pmid, N)
    G = sym_generators(pmid, N)
    Qo, _ = np.linalg.qr(G)
    U_, s_, _ = np.linalg.svd(np.eye(2*N) - Qo @ Qo.T)
    Bc = U_[:, :2*N-4]
    b, V = np.linalg.eigh(Bc.T @ Hm @ Bc)
    E = Bc @ V                         # float matrix, treated as EXACT rational entries below
    HF = hessF_generic(P, N, iv.mpf(1))
    n = 2*N; m = 2*N - 4
    Eiv = [[iv.mpf(float(E[a, k])) for k in range(m)] for a in range(n)]
    HE = [[sum((HF[a][c] * Eiv[c][k] for c in range(n)), iv.mpf(0)) for k in range(m)] for a in range(n)]
    S = [[sum((Eiv[a][k] * HE[a][l] for a in range(n)), iv.mpf(0)) for l in range(m)] for k in range(m)]
    inert, piv = interval_ldl_inertia(S)
    out["inertia_pos_neg"] = inert
    out["morse_index_certified"] = None if inert is None else inert[1]
    out["pivots"] = [ivs(pv, 10) for pv in piv]
    out["float_shape_hessF_eigs"] = [round(float(t), 8) for t in b]
    # linearisation A = J HessL
    HL = hessL_generic(P, N, iv.mpf(1))
    # Inertia of HessL itself on the complement of the rotation generator (2N-1 columns).
    # If (2N-1, 0): L = H + I (a conserved quantity) has a strict local minimum transverse to the
    # rotation orbit => Lyapunov (orbital) stability modulo rotation, directly.
    HLm = hessL_np(pmid, N)
    rotv = sym_generators(pmid, N)[:, 3]; rotv = rotv / np.linalg.norm(rotv)
    U2, _, _ = np.linalg.svd(np.eye(n) - np.outer(rotv, rotv))
    B2 = U2[:, :n-1]
    b2, V2 = np.linalg.eigh(B2.T @ HLm @ B2)
    E2 = B2 @ V2
    E2iv = [[iv.mpf(float(E2[a, k])) for k in range(n-1)] for a in range(n)]
    HE2 = [[sum((HL[a][c] * E2iv[c][k] for c in range(n)), iv.mpf(0)) for k in range(n-1)] for a in range(n)]
    S2 = [[sum((E2iv[a][k] * HE2[a][l] for a in range(n)), iv.mpf(0)) for l in range(n-1)] for k in range(n-1)]
    inert2, piv2 = interval_ldl_inertia(S2)
    out["hessL_mod_rotation_inertia_pos_neg"] = inert2
    out["hessL_float_eigs"] = [round(float(t), 8) for t in b2]
    Jn = Jmat(N)
    A = [[sum((iv.mpf(Jn[a, c]) * HL[c][bb] for c in range(n) if Jn[a, c] != 0), iv.mpf(0)) for bb in range(n)] for a in range(n)]
    Amid = np.array([[float(mpmath.mpf(A[a][bb].mid)) for bb in range(n)] for a in range(n)])
    w, Vv = np.linalg.eig(Amid)
    out["float_eigs_JHessL"] = sorted([complex(round(t.real, 8), round(t.imag, 8)) for t in w], key=lambda t: (-t.real, -t.imag))
    out["float_max_re"] = float(max(w.real))
    Amp = [[mpmath.mpf(A[a][bb].mid) for bb in range(n)] for a in range(n)]
    cert_real = []
    for t, vec in zip(w, Vv.T):
        if abs(t.imag) < 1e-9 and t.real > 1e-6:
            v = np.real(vec); k = int(np.argmax(abs(v))); v = v / v[k]
            # mp Newton on point problem with A_mid
            z = [mpf(float(a)) for a in v] + [mpf(float(t.real))]
            def efun(Z, one, AA):
                vv = Z[:n]; mu = Z[n]
                Fv = [sum((AA[a][c] * vv[c] for c in range(n)), one*0) - mu * vv[a] for a in range(n)] + [vv[k] - one]
                Jv = [[(AA[a][c] - (mu if a == c else 0)) for c in range(n)] + [-vv[a]] for a in range(n)]
                Jv.append([(one if c == k else one*0) for c in range(n)] + [one*0])
                return Fv, Jv
            for _ in range(8):
                Fv, Jv = efun(z, mpf(1), Amp)
                dz = mp.lu_solve(mp.matrix(Jv), mp.matrix(Fv))
                z = [z[i] - dz[i] for i in range(n + 1)]
            okk, Z, _ = krawczyk(lambda Z, one: efun(Z, one, A if isinstance(one, type(iv.mpf(1))) else Amp), z, mpf("1e-20"))
            if okk:
                cert_real.append(Z[n])
    # disjointness of certified eigenvalue boxes
    for i in range(len(cert_real)):
        for j in range(i + 1, len(cert_real)):
            assert (cert_real[i] - cert_real[j]).a > 0 or (cert_real[j] - cert_real[i]).a > 0
    out["certified_real_positive_eigs"] = [ivs(e, 15) for e in cert_real]
    out["n_certified_real_positive"] = len(cert_real)
    out["symmetry_order"] = symmetry_order(pmid.reshape(N, 2))
    out["x_gauged"] = [float(mpmath.mpf(t.mid)) for t in P]
    return out

if __name__ == "__main__":
    N = int(sys.argv[1])
    data = json.load(open("search_N%d.json" % N))
    results = []
    for c in data["classes"]:
        r = certify_class(c["x"], N)
        results.append(r)
        print({k: v for k, v in r.items() if not k.startswith("_") and k not in ("x_gauged", "float_eigs_JHessL")})
        print("  float eigs J*HessL:", r.get("float_eigs_JHessL"))
        sys.stdout.flush()
    # pairwise disjointness of Delta enclosures -> pairwise distinct classes
    Ds = [r["_Delta"] for r in results if "_Delta" in r]
    for i in range(len(Ds)):
        for j in range(i + 1, len(Ds)):
            assert (Ds[i] - Ds[j]).a > 0 or (Ds[j] - Ds[i]).a > 0, "Delta enclosures overlap"
    print("Delta enclosures pairwise disjoint: %d classes" % len(Ds))
    for r in results:
        r.pop("_Delta", None)
    json.dump(results, open("certify_N%d.json" % N, "w"), indent=1, default=str)
    npass = sum(1 for r in results if r.get("krawczyk_pass"))
    print("CHECKED %d classes, Krawczyk pass %d" % (len(results), npass))
