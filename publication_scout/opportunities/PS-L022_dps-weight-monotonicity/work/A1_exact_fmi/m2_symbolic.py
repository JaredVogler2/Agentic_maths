#!/usr/bin/env python3
"""M = 2: symbolic sign of dE[N]/dx_1 = K_12 (y_1 - y_2) (A0 Lemma 4).  Cross-check of the published M = 2 theorem
(VAB 2010 Prop. 6.1 eq. (19)); not a new result."""
import sympy as s

l1, l2, m1, m2, g = s.symbols('lambda1 lambda2 mu1 mu2 g', positive=True)   # g = g2/g1, g1 = 1
lam = [l1, l2]; mu = [m1, m2]; gg = [1, g]
C = [[lam[j] * gg[j] / (mu[j] * gg[j] + mu[k] * gg[k]) for j in range(2)] for k in range(2)]
A = s.Matrix(2, 2, lambda k, j: (1 - sum(C[k])) * (1 if k == j else 0) - C[k][j])
w = A.T.LUsolve(s.Matrix(lam))
y = [s.simplify(mu[k] * w[k] / lam[k]) for k in range(2)]
d = s.factor(s.simplify(y[0] - y[1]))
print("y1 - y2 =", d)
num, den = s.fraction(s.together(d))
print("numerator factored:", s.factor(num))
print("denominator factored:", s.factor(den))
# also E[N] closed form and its derivative in g
T = A.LUsolve(s.Matrix([1 / m1, 1 / m2]))
EN = s.simplify(l1 * T[0] + l2 * T[1])
dEN = s.factor(s.simplify(s.diff(EN, g)))
print("dE[N]/dg =", dEN)
