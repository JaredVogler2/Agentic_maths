"""Red-team truncation-bound check at L=30 (bound in exact rationals; Delta_L by float policy iteration with
numpy dense solves -- margins are >= 1e-2, float error ~1e-10, so float suffices for the comparison).
Bound re-derived independently (see RED_TEAM_REPORT): eps(y) = B(2L) psi(|y|), err(Delta) = 2(mu1+mu2) eps."""
import json, sys
from fractions import Fraction as F
import numpy as np
from rt_replicate import Model, par_of, float_vi
cases = json.load(open('../work/A2_exact_certification/cases.json'))
def psi_prod(Lam, b, a, L, s):
    prev = F(0); phi = []
    for k in range(L):
        ph = Lam / (Lam + a + k * b * (1 - prev)); phi.append(ph); prev = ph
    out = F(1)
    for k in range(s, L): out *= phi[k]
    return out
def psi_lin(Lam, b, a, L, s):
    n = L; A = np.zeros((n, n)); r = np.zeros(n)
    for k in range(n):
        A[k, k] = float(Lam + k * b + a)
        if k + 1 < n: A[k, k + 1] -= float(Lam)
        else: r[k] += float(Lam)
        if k >= 1: A[k, k - 1] -= float(k * b)
    return np.linalg.solve(A, r)[s]
def float_pi(m, a):
    n = len(m.S); pol = float_vi(m, a, iters=20000, tol=1e-9)
    c = np.array([float(m.cost(s)) for s in m.S])
    def gen(pol):
        Q = np.zeros((n, n))
        for k, s in enumerate(m.S):
            for q, t in m.trans(s, pol[k]): Q[k, m.idx[t]] += float(q); Q[k, k] -= float(q)
        return Q
    for it in range(50):
        v = np.linalg.solve(float(a) * np.eye(n) - gen(pol), c)
        Qa = {act: gen([act] * n) for act in (1, 2)}
        q1, q2 = Qa[1] @ v, Qa[2] @ v
        new = [1 if q1[k] < q2[k] - 1e-12 else (2 if q2[k] < q1[k] - 1e-12 else pol[k]) for k in range(n)]
        if new == pol: return v, q1 - q2
        pol = new
L = int(sys.argv[1]); spec = json.loads(sys.argv[2])  # {"C1":[["x1",1,1]],...}
for nm, cl in spec.items():
    P = par_of(cases[nm]['par']); Lam = P['lam1'] + P['lam2']; b = min(P['b1'], P['b2'])
    cmax = max(P['h1'] + P['b1'] * P['K1'], P['h2'] + P['b2'] * P['K2'])
    m = Model(P, 'block', L)
    for a in (F(1, 10), F(1, 100)):
        v, D = float_pi(m, a)
        for half, i, j in cl:
            nxt = (i + 1, j) if half == 'x1' else (i, j + 1)
            d0, d1 = D[m.idx[(i, j)]], D[m.idx[nxt]]
            s_max = i + j + 1
            B = cmax * (F(2 * L) / (a + b) + Lam / (a * (a + b)))
            ps = psi_prod(Lam, b, a, L, s_max); pl = psi_lin(Lam, b, a, L, s_max)
            assert abs(float(ps) - pl) <= 1e-6 * float(ps)
            err = 2 * (P['mu1'] + P['mu2']) * B * ps
            ok = (d0 < 0 < d1) if half == 'x1' else (d0 > 0 > d1)
            print(f'{nm} alpha={a} L={L} {half}@({i},{j}) Delta={d0:+.4f},{d1:+.4f} sign_ok={ok} bound={float(err):.3e} lifted={ok and min(abs(d0),abs(d1)) > float(err)}', flush=True)
