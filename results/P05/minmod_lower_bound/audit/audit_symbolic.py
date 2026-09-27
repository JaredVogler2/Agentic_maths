#!/usr/bin/env python3
"""Independent sympy re-derivation of every algebraic step of Theorem LB (audit, 2026-09-27)."""
import sympy as sp
from fractions import Fraction as Fr
N, d, a, m, K, Th, t = sp.symbols('N d a m K Theta t', real=True)
R = sp.Rational
ok = lambda e: sp.simplify(e) == 0
# Lemma 2: bounds via G<=x, G<=N-x, G<=K
assert ok((a + (N - (a + m))) - (N - m))                                   # h=2
assert ok((a + K + (N - (a + 2*m))) - (N - 2*m + K))                       # h=3
assert ok((a + (a + m) + (N - (a + 2*m)) + (N - (a + 3*m))) - (2*N - 4*m))  # h=4
kap = (1 - d)/2; th = R(1, 12) + 3*d/4
T = lambda mm, KK, TT: N - 2*mm + KK - 3*TT
Q = lambda mm, TT: 2*N - 4*mm - 4*TT
P = lambda mm, TT: N - mm - 2*TT
Ms = (R(1, 3) - d)*N
# T-Q at m=M*, K=kap N - 1 (worst case), Theta=th N
assert ok(T(Ms, kap*N - 1, th*N) - Q(Ms, th*N) - (N*(R(1, 4) - 7*d/4) - 1))
assert ok(T(N/3, kap*N - 1, th*N) - (N*(R(7, 12) - 11*d/4) - 1))
assert ok((N/3 - kap*N + th*N) - N*(5*d/4 - R(1, 12)))                     # P-T at m=N/3, K=kap N
# integral of T with K = kap N (upper bound since K<=kap N)
IT = sp.integrate(T(t, kap*N, th*N), (t, Ms - 1, N/3))
claimT = N**2*((1 + kap - 3*th)*d - d*(R(2, 3) - d)) + N*(R(7, 12) - 3*d/4) + 2
print("claimT - int T =", sp.expand(claimT - IT))                           # should be the constant 1
t0 = N - 2*th*N
IP = sp.integrate(P(t, th*N), (t, N/3 - 1, t0))
claimP = N**2*(1 - 3*d)**2/8 + N*(R(1, 2) - 3*d/2) + R(1, 2)
assert ok(IP - claimP)
assert ok(t0 - N/3 - N*(R(1, 2) - 3*d/2))
# Sum G = K(N-K): check for all integer 1<=K<=N/2, N<=200
for NN in range(2, 201):
    for KK in range(1, NN//2 + 1):
        assert sum(min(x, NN - x, KK) for x in range(1, NN)) == KK*(NN - KK)
# K(N-K) >= kap(1-kap)N^2 - dN - 1 at K = kap N - 1
assert ok((kap*N - 1)*(N - kap*N + 1) - (kap*(1 - kap)*N**2 - d*N - 1))
# final assembly
C = kap*(1 - kap)*N**2 - th*N**2 - d*N - 1 - claimT - claimP
F = R(1, 24) - 7*d/12 + 3*d**2/8
assert ok(sp.expand(C) - (N**2*F - N*(R(13, 12) - 5*d/4) - R(7, 2)))
ds = (7 - 2*sp.sqrt(10))/9; d2 = (7 + 2*sp.sqrt(10))/9
assert ok(F - R(3, 8)*(ds - d)*(d2 - d))
assert ok(d2 - ds - 4*sp.sqrt(10)/9)
assert ok(R(3, 8)*4*sp.sqrt(10)/9 - sp.sqrt(10)/6)
lam = R(1, 3) - ds
assert ok(lam - (2*sp.sqrt(10) - 4)/9) and ok(1/lam - (6 + 3*sp.sqrt(10))/4)
c = sp.sqrt(10)/6*R(216, 100) - R(13, 12)
print("margin const =", sp.N(c, 15), " N threshold 3.5/c =", sp.N(R(7, 2)/c, 10))
assert c > 0 and 64*c > R(7, 2) and 63*c < R(7, 2)
# range of d: need d* - 3.16/N >= 1/15 for N >= 377, and d* < 1/12 (=> 4M*>N>n-1, T-Q>0, T(N/3)>0)
g = ds - R(1, 15)
print("d* - 1/15 =", sp.N(g, 12), " 3.16/377 =", sp.N(R(316, 37700), 12), " 3.16/376 =", sp.N(R(316, 37600), 12))
assert g - R(316, 37700) > 0 and g - R(316, 37600) < 0
assert ds < R(1, 12)
# with d<=d*: coefficients positive
for e in (R(1, 4) - 7*ds/4, R(7, 12) - 11*ds/4, 4*(R(1, 3) - ds) - 1):
    assert e > 0, e
print("  1/4-7d*/4 =", sp.N(R(1, 4) - 7*ds/4), " so T-Q>0 needs N >", sp.N(1/(R(1, 4) - 7*ds/4)))
print("  4(1/3-d*)-1 =", sp.N(4*(R(1, 3) - ds) - 1), "; 4M*>N-2 holds since 4M* >= 4(1/3-d*)N")
# continuous optimum: stationary point
kk, tt, mu = sp.symbols('k th mu')
Fg = kk*(1 - kk) - tt - sp.integrate(1 + kk - 3*tt - 2*t, (t, mu, R(1, 3))) - sp.integrate(1 - 2*tt - t, (t, R(1, 3), 1 - 2*tt))
sol = sp.solve([sp.diff(Fg, kk), sp.diff(Fg, tt)], [kk, tt], dict=True)
print("stationary points:", sol)
print("ALL SYMBOLIC CHECKS PASSED")
