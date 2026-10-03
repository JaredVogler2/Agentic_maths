#!/usr/bin/env python3
"""A4b: coefficient-positivity certificate for fixed M with sparse ring arithmetic (sympy.polys.rings over ZZ).

Same mathematics as positivity.py but with explicit denominators:
  S_ik = th_i + th_k,  Z = prod_{i<k} S_ik  (> 0),  qZ_ik = rho_k th_i Z / S_ik  (polynomial),
  B_dZ = Z * B_d  (polynomial matrix),  adjZ = adj(B_dZ) = Z^{M-2} adj(B_d),
  KZ_ij = rho_i rho_j th_i th_j (Z/S_ij)^2   (= q_ij q_ji Z^2; the factor T_i + T_j is split off below).
Since C_{m,l} is linear in T and T is non-decreasing, T = s 1 + sum_k v_k 1_[k+1..M] with s, v_k >= 0, so it suffices
that for every "T-part" w in {1} U {1_[k+1..M]}:
  N^w_{m,l} = sum_{i<=m<j} KZ_ij (w_i + w_j) sum_{r=i}^{j-1} adjZ[r][l]  has only non-negative coefficients.
N^w_{m,l} = Z^{2+M-2} det(B_d) C^w_{m,l}; also det(B_dZ) = Z^{M-1} det(B_d) is checked to have non-negative
coefficients and to be non-zero.  Theta is parametrised as th_M = 1 (degree-0 homogeneity),
th_k = 1 + u_k + ... + u_{M-1}, u >= 0; a = 1 - rho is a free positive variable; rho_k > 0 free.
A polynomial with non-negative coefficients (not identically zero) is >= 0 on the closed positive orthant.
Usage: python3 positivity_ring.py M   (prints term counts and the number of negative coefficients per polynomial)
"""
import sys
import time

from sympy import ZZ
from sympy.polys.rings import ring

M = int(sys.argv[1])
t0 = time.time()
names = ["a"] + [f"r{k}" for k in range(1, M + 1)] + [f"u{k}" for k in range(1, M)]
R, *gens = ring(",".join(names), ZZ)
a = gens[0]
rho = gens[1:M + 1]
u = gens[M + 1:]
one = R(1)
th = []
for k in range(M):
    e = one
    for j in range(k, M - 1):
        e = e + u[j]
    th.append(e)
pairs = [(i, k) for i in range(M) for k in range(i + 1, M)]
S = {}
for (i, k) in pairs:
    S[(i, k)] = S[(k, i)] = th[i] + th[k]
Zc = {}                   # Z / S_ik
for (i, k) in pairs:
    e = one
    for (p, q) in pairs:
        if (p, q) != (i, k):
            e = e * S[(p, q)]
    Zc[(i, k)] = Zc[(k, i)] = e
Z = Zc[pairs[0]] * S[pairs[0]]
qZ = [[(rho[k] * th[i] * Zc[(i, k)] if i != k else R(0)) for k in range(M)] for i in range(M)]
print(f"setup done ({time.time() - t0:.1f}s); Z has {len(Z.terms())} terms", flush=True)


def diffsum(i, k):
    if i < k:
        return [(r, 1) for r in range(i, k)]
    return [(r, -1) for r in range(k, i)]


n = M - 1
B = [[R(0) for _ in range(n)] for _ in range(n)]
for j in range(n):
    B[j][j] += a * Z
    for sign, i in ((1, j), (-1, j + 1)):
        for k in range(M):
            if k == i:
                continue
            for r, c in diffsum(i, k):
                B[j][r] += sign * c * qZ[i][k]


def det(Mx):
    m = len(Mx)
    if m == 1:
        return Mx[0][0]
    if m == 2:
        return Mx[0][0] * Mx[1][1] - Mx[0][1] * Mx[1][0]
    tot = R(0)
    for c in range(m):
        minor = [row[:c] + row[c + 1:] for row in Mx[1:]]
        term = Mx[0][c] * det(minor)
        tot = tot + term if c % 2 == 0 else tot - term
    return tot


def adjugate(Mx):
    m = len(Mx)
    if m == 1:
        return [[R(1)]]
    A = [[None] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            minor = [row[:j] + row[j + 1:] for k, row in enumerate(Mx) if k != i]
            c = det(minor)
            A[j][i] = c if (i + j) % 2 == 0 else -c       # adj = transpose of cofactor matrix
    return A


def report(P, name):
    coeffs = [c for _, c in P.terms()]
    neg = sum(1 for c in coeffs if c < 0)
    print(f"  {name}: terms={len(coeffs)} negative={neg} ({time.time() - t0:.1f}s)", flush=True)
    return neg == 0 and len(coeffs) > 0


ok = True
dB = det(B)
ok &= report(dB, "det(B_dZ)")
adjB = adjugate(B)
print(f"adjugate done ({time.time() - t0:.1f}s)", flush=True)
KZ = {}
for i in range(M):
    for j in range(i + 1, M):
        KZ[(i, j)] = rho[i] * rho[j] * th[i] * th[j] * Zc[(i, j)] ** 2
tparts = [("s(T=1)", [1] * M)] + [(f"v{k}(T=1_[{k + 1}..M])", [1 if x >= k else 0 for x in range(M)])
                                     for k in range(1, M)]
for m in range(1, M):
    for l in range(1, M):
        inner = {}
        for i in range(m):
            for j in range(m, M):
                acc = R(0)
                for r in range(i, j):
                    acc += adjB[r][l - 1]
                inner[(i, j)] = acc
        for tname, w in tparts:
            P = R(0)
            for (i, j), acc in inner.items():
                wij = w[i] + w[j]
                if wij:
                    P += KZ[(i, j)] * acc * wij
            if P == 0:
                print(f"  N_({m},{l}) part {tname}: identically zero")
                continue
            ok &= report(P, f"N_({m},{l}) part {tname}")
print(f"M={M}: ALL POLYNOMIALS HAVE NON-NEGATIVE COEFFICIENTS: {ok} ({time.time() - t0:.1f}s)")
