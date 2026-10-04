#!/usr/bin/env python3
"""PS-L059 F04: exact check that every parameter of the Competition model (log-coordinates z = log x) is
non-identifiable: an explicit one-parameter family (b11 -> b11+e, b22 -> b22-e, with b21, a2 and z2(0) compensated)
leaves the output z1(t) unchanged. Checks (1) the IO equation coefficients are invariant, and (2) the Taylor
coefficients of z1 at t=0 up to order K agree identically (sympy, exact rational functions), and also checks the
scaling family z2 -> c*z2 + d (b12 -> b12/c, b21 -> c*b21, a1 -> a1 + b12*d/c, a2 -> c*a2 + b22*d)."""
import sympy as sp
a1, a2, b11, b12, b21, b22, z10, z20, e, c, d = sp.symbols('a1 a2 b11 b12 b21 b22 z10 z20 e c d')
K = 8

def taylor(P, z0):
    A1, A2, B11, B12, B21, B22 = P
    z = list(z0); out = [z[0]]
    # exact Taylor coefficients of the linear ODE via repeated differentiation of the vector field
    Z1, Z2 = sp.symbols('Z1 Z2')
    f1 = A1 - B11 * Z1 - B12 * Z2; f2 = A2 - B21 * Z1 - B22 * Z2
    g = Z1
    for k in range(1, K):
        g = sp.diff(g, Z1) * f1 + sp.diff(g, Z2) * f2
        out.append(g.subs({Z1: z[0], Z2: z[1]}))
    return out

P = (a1, a2, b11, b12, b21, b22)
base = taylor(P, (z10, z20))
s, q, r = b11 + b22, b11 * b22 - b12 * b21, b22 * a1 - b12 * a2
# family 1: shift trace split
B11, B22 = b11 + e, b22 - e
B21 = (B11 * B22 - q) / b12
A2 = (B22 * a1 - r) / b12
z1p0 = a1 - b11 * z10 - b12 * z20            # z1'(0) must be kept
Z20 = (a1 - B11 * z10 - z1p0) / b12
P1 = (a1, A2, B11, b12, B21, B22)
fam1 = taylor(P1, (z10, Z20))
ok1 = all(sp.simplify(x - y) == 0 for x, y in zip(base, fam1))
inv1 = [sp.simplify(x) for x in (B11 + B22 - s, B11 * B22 - b12 * B21 - q, B22 * a1 - b12 * A2 - r)]
# family 2: affine change of the unobserved coordinate
P2 = (a1 + b12 * d / c, c * a2 + b22 * d, b11, b12 / c, c * b21, b22)
fam2 = taylor(P2, (z10, c * z20 + d))
ok2 = all(sp.simplify(x - y) == 0 for x, y in zip(base, fam2))
print('family 1 (b11 -> b11+e): IO invariants preserved:', inv1 == [0, 0, 0], '; Taylor coeffs equal up to order', K - 1, ':', ok1)
print('family 2 (z2 -> c z2 + d): Taylor coeffs equal up to order', K - 1, ':', ok2)
print('objects checked: 2 families x %d Taylor coefficients' % K)
# Parameters moved by the families: family 1 moves b11, b22, b21, a2 (for generic e); family 2 moves a1, a2, b12, b21.
# Hence every one of the 6 parameters is non-identifiable (each is moved by a family that fixes the output).
# Since z1(t) is analytic, equal Taylor coefficients of ALL orders are needed; orders >= 2 follow from the second-order
# IO equation z1'' + s z1' + q z1 = r, whose coefficients (s, q, r) are invariant (checked above) together with z1(0), z1'(0).
