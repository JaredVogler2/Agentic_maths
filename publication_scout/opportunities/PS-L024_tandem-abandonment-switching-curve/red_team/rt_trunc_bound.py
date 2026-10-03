"""Red-team re-derivation of the discounted truncation-error bound (own code; lemma re-derived in the report).
|v - v_L|(y) <= B * psi(|y|) with B = cmax*(2L/(a+b) + Lam/(a(a+b))), psi(s) = E_s exp(-a tau_Z(L)),
Z = M/M/inf(Lam, b), b = min(b1,b2). Error on Delta <= 2(mu1+mu2) * max over stencil.
Independently, psi is cross-checked by solving the (L+1)-state linear system for E_s[e^{-a tau}] directly."""
import json, sys
from fractions import Fraction as F
from rt_replicate import *
import numpy as np
cases = json.load(open('../work/A2_exact_certification/cases.json'))
def psi_prod(Lam, b, a, L, s):
    phi = []; prev = F(0)
    for k in range(L):
        ph = Lam / (Lam + a + k * b * (1 - prev)); phi.append(ph); prev = ph
    out = F(1)
    for k in range(s, L): out *= phi[k]
    return out
def psi_lin(Lam, b, a, L, s):  # float cross-check: u_k = E_k e^{-a tau_L}, u_L = 1
    n = L; A = np.zeros((n, n)); r = np.zeros(n)
    for k in range(n):
        tot = float(Lam + k * b + a); A[k, k] = tot
        if k + 1 < n: A[k, k + 1] -= float(Lam)
        else: r[k] += float(Lam)
        if k >= 1: A[k, k - 1] -= float(k * b)
    return np.linalg.solve(A, r)[s]
L = int(sys.argv[1]); names = sys.argv[2:]
claims = {'C1': ('x1', 1, 1), 'C2': ('x1', 1, 1), 'C3': ('x2', 1, 2), 'P55': ('x1', 1, 1), 'P46': ('x1', 1, 1), 'C6': ('x2', 1, 1)}
for nm in names:
    P = par_of(cases[nm]['par'])
    Lam = P['lam1'] + P['lam2']; b = min(P['b1'], P['b2'])
    cmax = max(P['h1'] + P['b1'] * P['K1'], P['h2'] + P['b2'] * P['K2'])
    for a in (F(1, 10), F(1, 100)):
        r = run(nm, P, 'block', L, a); m, f = r['m'], r['f']
        vs = r['viol']
        for (half, i, j, d0, d1) in vs:
            if i > 8 or j > 8: continue
            s_max = i + j + 1
            B = cmax * (F(2 * L) / (a + b) + Lam / (a * (a + b)))
            ps = psi_prod(Lam, b, a, L, s_max)
            assert abs(float(ps) - psi_lin(Lam, b, a, L, s_max)) <= 1e-9 * max(1e-300, float(ps)) + 1e-300
            err = 2 * (P['mu1'] + P['mu2']) * B * ps
            lifted = min(abs(d0), abs(d1)) > float(err)
            print(f'{nm} alpha={a} L={L} {half}@({i},{j}) Delta={d0:+.4f},{d1:+.4f} bound={float(err):.3e} lifted={lifted}', flush=True)
