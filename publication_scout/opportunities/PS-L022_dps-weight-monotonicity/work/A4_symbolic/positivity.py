#!/usr/bin/env python3
"""A4: symbolic positivity of the Delta_l-coefficients C_{m,l} (computer-assisted route to fixed-M proofs).

For fixed M: unknowns D_r = h_r - h_{r+1} of h = (aI + L)^{-1} e (killed chain, rates q_ik = rho_k th_i/(th_i+th_k));
the differenced system B_d D = (e_j - e_{j+1})_j.  For e = 1_[1..l] the RHS is the unit vector e_l, so
D^(l) = adj(B_d)[:, l] / det(B_d) and
   C_{m,l} det(B_d) = sum_{i<=m<j} K_ij sum_{r=i}^{j-1} adj(B_d)[r, l],   K_ij = q_ij q_ji (T_i + T_j).
We substitute th_M = t, th_k = t + u_k + ... + u_{M-1} (u >= 0, theta non-increasing), T_1 = s, T_{k+1} = T_k + v_k
(v >= 0, T non-decreasing; the ordering lemma), keep a = 1 - rho as a free positive symbol, clear the (positive)
denominators and test whether every coefficient of the numerator polynomial is >= 0 (a sufficient condition for
positivity on the whole positive orthant).  Same for det(B_d).
Usage: python3 positivity.py M"""
import sys, time
import sympy as sp

M = int(sys.argv[1])
t0 = time.time()
a, t, s = sp.symbols('a t s', positive=True)
rho = sp.symbols('r1:%d' % (M + 1), positive=True)
u = sp.symbols('u1:%d' % M, positive=True)
v = sp.symbols('v1:%d' % M, positive=True)
th = [t + sum(u[k:], sp.Integer(0)) for k in range(M - 1)] + [t]          # th_1 >= ... >= th_M = t
T = [s + sum(v[:k], sp.Integer(0)) for k in range(M)]                        # T_1 <= ... <= T_M
q = [[rho[k] * th[i] / (th[i] + th[k]) if i != k else sp.Integer(0) for k in range(M)] for i in range(M)]


def diffsum(i, k):           # h_i - h_k in terms of D (0-based, D[r] = h_r - h_{r+1})
    if i < k:
        return [(r, 1) for r in range(i, k)]
    return [(r, -1) for r in range(k, i)]


# eq_i: a h_i + sum_k q_ik (h_i - h_k) = e_i ; eq_j - eq_{j+1} in the D variables
Bd = sp.zeros(M - 1, M - 1)
for j in range(M - 1):
    # a (h_j - h_{j+1}) = a D_j
    Bd[j, j] += a
    for sign, i in ((1, j), (-1, j + 1)):
        for k in range(M):
            if k == i:
                continue
            for r, c in diffsum(i, k):
                Bd[j, r] += sign * q[i][k] * c
adj = Bd.adjugate()
det = Bd.det()


def numer_positive(expr, name):
    num, den = sp.fraction(sp.together(sp.expand(expr)))
    num = sp.expand(num)
    P = sp.Poly(num, a, t, s, *rho, *u, *v)
    coeffs = P.coeffs()
    neg = [c for c in coeffs if c < 0]
    # denominator must be a product of positive factors
    print(f"{name}: numerator terms={len(coeffs)}, negative coefficients={len(neg)}, "
          f"denominator={sp.factor(den) if len(str(den)) < 200 else '(long)'}", flush=True)
    return len(neg) == 0, len(coeffs)


ok_all = True
ok, _ = numer_positive(det, "det(B_d)")
ok_all &= ok
for m in range(1, M):
    for l in range(1, M):
        expr = 0
        for i in range(m):
            for j in range(m, M):
                Kij = q[i][j] * q[j][i] * (T[i] + T[j])
                expr += Kij * sum(adj[r, l - 1] for r in range(i, j))
        ok, n = numer_positive(expr, f"C_({m},{l}) * det")
        ok_all &= ok
print(f"M={M}: all coefficient polynomials non-negative: {ok_all}  ({time.time() - t0:.1f}s)")
