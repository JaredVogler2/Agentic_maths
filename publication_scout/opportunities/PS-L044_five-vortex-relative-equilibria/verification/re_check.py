#!/usr/bin/env python3
"""PS-L044 re_check.py -- ball-arithmetic certificate for relative equilibria of N identical point vortices.

Normalisation (Wang): sum_{j!=i} 1/(z_i - z_j) = 2 conj(z_i).  Summing over i gives sum z_i = 0 (centroid fixed);
multiplying by z_i and summing gives sum |z_i|^2 = N(N-1)/4 (scale fixed).  In real coordinates x in R^{2N} the
equations are grad U(x) = 0 with
    U(x) = sum_{i<j} log|z_i - z_j| - |x|^2      (rotation invariant, so <grad U(x), Jx> = 0 identically).
Kirchhoff H = -(1/2pi) sum log|z_i-z_j| (Gamma=1); U = -2pi H - I with Lagrange multiplier 1, so critical points of U
are exactly the relative equilibria at this scale (lambda>0 is forced: lambda*2*I = N(N-1)/2 > 0).

Existence/uniqueness: Krawczyk test on the square (2N+1)-system
    G(x, mu) = ( grad U(x) + mu * J x ,  y_0 - y0_ref ) = 0,
which removes the rotation (mu = 0 is forced at any zero since <grad U, Jx> = 0 and |x| > 0).
If K(X) is in the interior of X, a unique zero of G lies in X (hence a unique relative equilibrium in X with the
gauge y_0 = y0_ref), and the Jacobian is nonsingular there, i.e. the critical point is nondegenerate modulo rotation.

Morse index: Hess U restricted to W = {v : sum v_x = sum v_y = 0, v.x = 0, v.Jx = 0} (dim 2N-4).  By the
bordered-matrix inertia identity In([[A, C^T],[C, 0]]) = In(A|ker C) + (m, m, 0) (C full row rank m = 4), the number
of positive eigenvalues of Hess U|W = (#positive eigenvalues of the bordered interval matrix) - 4.  Inertia of the
interval bordered matrix is certified by an exact congruence with a float (rational) eigenvector matrix P followed by
Gershgorin discs (Sylvester's law of inertia; P nonsingular is certified by Gershgorin on P^T P).
Morse index of H on {I = const}/rotation = #positive eigenvalues of Hess U|W (H = -U/2pi + const on the level set).
Roberts (SIADS 2013, abstract read by the openness agent): for positive circulations linear stability <=>
nondegenerate minimum of H on the level set of I, and linear stability implies nonlinear (Lyapunov, mod rotation)
stability.  So index 0 => stable; index >= 1 => (by Roberts 2013/2018, UNVERIFIED_FROM_MEMORY: index = number of real
eigenvalue pairs) linearly unstable.  A float eigenvalue computation of the rotating-frame linearisation is printed as
an independent (uncertified) cross-check.
"""
import sys
import numpy as np
from flint import arb, arb_mat, ctx

ctx.prec = 200


def ball(lo_mid, rad):
    return arb(lo_mid, rad)


def gradU(x):
    """x: list of arb, length 2N. returns list of arb."""
    n = len(x) // 2
    g = [-2 * x[k] for k in range(2 * n)]
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[2 * i] - x[2 * j]
            dy = x[2 * i + 1] - x[2 * j + 1]
            r2 = dx * dx + dy * dy
            g[2 * i] += dx / r2
            g[2 * i + 1] += dy / r2
            g[2 * j] -= dx / r2
            g[2 * j + 1] -= dy / r2
    return g


def hessU(x):
    n = len(x) // 2
    H = [[arb(0)] * (2 * n) for _ in range(2 * n)]
    H = [[arb(0) for _ in range(2 * n)] for _ in range(2 * n)]
    for k in range(2 * n):
        H[k][k] = arb(-2)
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[2 * i] - x[2 * j]
            dy = x[2 * i + 1] - x[2 * j + 1]
            r2 = dx * dx + dy * dy
            r4 = r2 * r2
            h = [[(dy * dy - dx * dx) / r4, (-2 * dx * dy) / r4],
                 [(-2 * dx * dy) / r4, (dx * dx - dy * dy) / r4]]
            for a, b, s in ((i, i, 1), (j, j, 1), (i, j, -1), (j, i, -1)):
                for p in range(2):
                    for q in range(2):
                        H[2 * a + p][2 * b + q] += s * h[p][q]
    return H


def Jx(x):
    n = len(x) // 2
    out = []
    for i in range(n):
        out += [-x[2 * i + 1], x[2 * i]]
    return out


GAUGE = [1]  # index of the coordinate fixed by the gauge (y of the vortex farthest from the centroid)


def G(xm, gauge):
    x, mu = xm[:-1], xm[-1]
    g = gradU(x)
    jx = Jx(x)
    return [g[k] + mu * jx[k] for k in range(len(x))] + [x[GAUGE[0]] - gauge]


def DG(xm):
    x, mu = xm[:-1], xm[-1]
    m = len(x)
    H = hessU(x)
    jx = Jx(x)
    D = [[arb(0) for _ in range(m + 1)] for _ in range(m + 1)]
    for a in range(m):
        for b in range(m):
            D[a][b] = H[a][b]
        D[a][m] = jx[a]
    # d(mu*Jx)/dx = mu*J
    n = m // 2
    for i in range(n):
        D[2 * i][2 * i + 1] += -mu
        D[2 * i + 1][2 * i] += mu
    D[m][GAUGE[0]] = arb(1)
    return D


def mid(M):
    return np.array([[float(e.mid()) for e in row] for row in M])


def newton_refine(z, iters=60):
    """float/mpmath-free refinement in arb at high precision using midpoints."""
    x = []
    for c in z:
        x += [arb(c.real), arb(c.imag)]
    xm = x + [arb(0)]
    k = int(np.argmax([abs(c) for c in z]))
    GAUGE[0] = 2 * k + 1
    gauge = x[GAUGE[0]]
    for _ in range(iters):
        g = arb_mat([[e] for e in G(xm, gauge)])
        D = arb_mat(DG(xm))
        step = D.solve(g, nonstop=True) if hasattr(D, 'solve') else D.inv() * g
        xm = [arb((xm[k] - step[k, 0]).mid()) for k in range(len(xm))]
    return xm, gauge


def krawczyk(xm, gauge, r=1e-30):
    m = len(xm)
    xt = [arb(e.mid()) for e in xm]
    X = [arb(e.mid(), r) for e in xm]
    Y = arb_mat(np.linalg.inv(mid(DG(xt))).tolist())
    Gx = arb_mat([[e] for e in G(xt, gauge)])
    DX = arb_mat(DG(X))
    I = arb_mat([[1 if i == j else 0 for j in range(m)] for i in range(m)])
    dX = arb_mat([[X[k] - xt[k]] for k in range(m)])
    K = arb_mat([[e] for e in xt]) - Y * Gx + (I - Y * DX) * dX
    ok = all((K[k, 0].lower() > X[k].lower()) and (K[k, 0].upper() < X[k].upper()) for k in range(m))
    return ok, X


def certified_inertia(A):
    """A: list-of-lists arb symmetric. returns (npos, nneg) certified, or None."""
    n = len(A)
    Am = mid(A)
    Am = (Am + Am.T) / 2
    w, P = np.linalg.eigh(Am)
    Pa = arb_mat(P.tolist())
    M = Pa.transpose() * arb_mat(A) * Pa
    PtP = Pa.transpose() * Pa
    # P nonsingular: Gershgorin on P^T P excludes 0
    for i in range(n):
        rad = sum(abs(PtP[i, j]) for j in range(n) if j != i)
        if not (PtP[i, i] - rad > 0):
            return None
    npos = nneg = 0
    for i in range(n):
        rad = arb(0)
        for j in range(n):
            if j != i:
                rad += abs(M[i, j])
        if M[i, i] - rad > 0:
            npos += 1
        elif M[i, i] + rad < 0:
            nneg += 1
        else:
            return None
    return npos, nneg


def morse_index(X):
    x = X[:-1]
    m = len(x)
    n = m // 2
    H = hessU(x)
    C = [[arb(1 if k % 2 == 0 else 0) for k in range(m)],
         [arb(1 if k % 2 == 1 else 0) for k in range(m)],
         list(x), Jx(x)]
    B = [[arb(0) for _ in range(m + 4)] for _ in range(m + 4)]
    for a in range(m):
        for b in range(m):
            B[a][b] = H[a][b]
    for r in range(4):
        for a in range(m):
            B[m + r][a] = C[r][a]
            B[a][m + r] = C[r][a]
    res = certified_inertia(B)
    if res is None:
        return None
    npos, nneg = res
    assert npos + nneg == m + 4
    return npos - 4, nneg - 4


def invariants(X):
    x = X[:-1]
    n = len(x) // 2
    D = arb(1)
    Q = arb(0)
    for i in range(n):
        Q += x[2 * i] * x[2 * i] + x[2 * i + 1] * x[2 * i + 1]
        for j in range(i + 1, n):
            dx = x[2 * i] - x[2 * j]
            dy = x[2 * i + 1] - x[2 * j + 1]
            D *= dx * dx + dy * dy
    return D, Q, X[-1]


def float_lin_maxre(X):
    x = np.array([float(e.mid()) for e in X[:-1]])
    H = mid(hessU([arb(v) for v in x]))
    n = len(x) // 2
    Jb = np.kron(np.eye(n), np.array([[0, -1], [1, 0]]))
    return float(np.max(np.linalg.eigvals(Jb @ H).real))


def check(name, z, r=1e-30, expect_ok=True):
    xm, gauge = newton_refine(z) if expect_ok else (None, None)
    if not expect_ok:
        # negative control: do NOT refine; centre the box at the perturbed point
        x = []
        for c in z:
            x += [arb(c.real), arb(c.imag)]
        k = int(np.argmax([abs(c) for c in z]))
        GAUGE[0] = 2 * k + 1
        xm, gauge = x + [arb(0)], x[GAUGE[0]]
    ok, X = krawczyk(xm, gauge, r)
    line = f"{name:28s} N={len(z)} krawczyk={'PASS' if ok else 'FAIL'}"
    out = {'name': name, 'ok': ok}
    if ok:
        D, Q, mu = invariants(X)
        mi = morse_index(X)
        out.update(D=D, Q=Q, index=mi)
        line += f" Delta={D.str(20, radius=False)}(+/-{float(D.rad()):.1e}) sum|z|^2={Q.str(15, radius=False)} mu_in={mu.str(3)}"
        line += f" MorseIndex(H|I,mod rot)={'UNCERTIFIED' if mi is None else mi[0]}"
        line += f" stable={'?' if mi is None else (mi[0] == 0)} float_maxRe(lin)={float_lin_maxre(X):.4f}"
    print(line, flush=True)
    return out


if __name__ == '__main__':
    print("re_check.py self-test (controls N=3, N=4, negative controls)")
    s = np.sqrt
    from numpy.polynomial.hermite import hermroots
    tests = []
    tests.append(('N3 equilateral', [s(2 / 4) * np.exp(2j * np.pi * k / 3) for k in range(3)], True))
    tests.append(('N3 collinear', list(hermroots([0] * 3 + [1]) / s(2)), True))
    tests.append(('N4 square', [s(3 / 4) * np.exp(2j * np.pi * k / 4) for k in range(4)], True))
    tests.append(('N4 triangle+centre', [0] + [s(1) * np.exp(2j * np.pi * k / 3 + 0.3j) for k in range(3)], True))
    tests.append(('N4 collinear', list(hermroots([0] * 4 + [1]) / s(2)), True))
    bad = [s(3 / 4) * np.exp(2j * np.pi * k / 4) for k in range(4)]
    bad[0] += 1e-6
    tests.append(('NEG N4 square perturbed 1e-6', bad, False))
    bad3 = [s(2 / 4) * np.exp(2j * np.pi * k / 3) for k in range(3)]
    bad3[1] *= 1.001
    tests.append(('NEG N3 triangle perturbed', bad3, False))
    res = [check(nm, [complex(c) for c in z], expect_ok=e) for nm, z, e in tests]
    exp_ok = [True, True, True, False, True, False, False]
    # N4 triangle+centre: a true RE, but DEGENERATE (float shape-Hessian eigenvalues -4,-4,0,0 found 2026-10-03),
    # so a Krawczyk test on the rotation-reduced system cannot pass; its failure is the expected, correct outcome.
    exp_idx = [0, 1, 0, None, None]  # known: equilateral & square stable, N=3 collinear unstable; others reported only
    assert [r['ok'] for r in res] == exp_ok, "Krawczyk outcome mismatch"
    for r, ei in zip(res[:5], exp_idx):
        if not r['ok']:
            continue
        assert r['index'] is not None, r['name']
        if ei is not None:
            assert r['index'][0] == ei, (r['name'], r['index'], ei)
    print("note: N4 triangle+centre fails because it is degenerate mod rotation; Hessian test cannot decide its stability")
    print(f"self-test passed: {len(res)} objects checked ({sum(exp_ok)} positive, {len(exp_ok)-sum(exp_ok)} negative controls)")
