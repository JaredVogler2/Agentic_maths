#!/usr/bin/env python3
"""Exploratory (NOT a certificate): high-precision Binet analysis of k-bonacci
F_1=1, F_m = 0 (m<=0), F_m = F_{m-1}+...+F_{m-k}; note N(m) = F_{m+2}.
Prints, for each k: dominant root alpha, subdominant modulus and argument,
k*theta mod 2pi, and the signs of e_m = F_m - c*alpha^m at m = t*k+2."""
import mpmath as mp
from rt_bi import N_table
mp.mp.dps = 120

def roots_k(k):
    # k-bonacci characteristic polynomial x^k - x^(k-1) - ... - 1
    coeffs = [1] + [-1] * k
    return mp.polyroots(coeffs, maxsteps=500, extraprec=400)

for k in range(2, 13):
    r = roots_k(k)
    r = sorted(r, key=lambda z: -abs(z))
    alpha = mp.re(r[0])
    beta = r[1] if (k == 2 or mp.im(r[1]) > 0) else r[2]
    # Binet coefficient for F_m with F_1 = 1:  F_m = sum_r C_r r^m
    # Solve the Vandermonde system from F_1..F_k exactly enough
    Fm = [0, 1]
    for m in range(2, 400):
        Fm.append(sum(Fm[m - j] for j in range(1, k + 1) if m - j >= 0))
    V = mp.matrix([[rr ** m for rr in r] for m in range(1, k + 1)])
    C = mp.lu_solve(V, mp.matrix([Fm[m] for m in range(1, k + 1)]))
    c = mp.re(C[0])
    theta = mp.arg(beta)
    ktheta = (k * theta) % (2 * mp.pi)
    signs = []
    for t in range(1, 40):
        m = t * k + 2
        if m >= len(Fm): break
        e = Fm[m] - c * alpha ** m
        signs.append('+' if e > 0 else '-')
    print(f"k={k}: alpha={mp.nstr(alpha,12)} |beta|={mp.nstr(abs(beta),12)} arg(beta)={mp.nstr(theta,10)} "
          f"k*theta mod 2pi={mp.nstr(ktheta,10)} ; sign e_(tk+2), t=1..: {''.join(signs)}")
    # sanity: N(m) = F_{m+2}
    N = N_table(k, 50)
    assert all(N[m] == Fm[m + 2] for m in range(50))
