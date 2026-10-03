#!/usr/bin/env python3
"""A4c: second, independent implementation of the coefficient-positivity certificate (python-flint fmpz_mpoly,
written separately from positivity_ring.py, with row-wise denominators instead of one global Z).

Mathematics (see positivity_ring.py / F04): h = (aI + L)^{-1} e for the killed chain with rates
q_ik = rho_k th_i/(th_i + th_k); differenced system B_d D = (e_j - e_{j+1})_j; for e = 1_[1..l] the RHS is the unit
vector e_l, so D^(l) = adj(B_d)[:, l]/det(B_d) and C^w_{m,l} = sum_{i<=m<j} q_ij q_ji (w_i + w_j) sum_{r=i}^{j-1}
D^(l)_r, w in {1, 1_[2..M], ..., 1_[M..M]}.

Scaling used here: row j of B_d (= eq_j - eq_{j+1}) involves denominators S_jk (k != j) and S_{j+1,k} (k != j+1);
multiply it by s_j = prod_{k != j} S_jk * prod_{k != j+1, k != j} S_{j+1,k} (> 0).  With D = diag(s_j):
det(DB) = det(D) det(B) and adj(DB)[:, l] = adj(B)[:, l] det(D)/s_l, so the sign of C^w_{m,l} det(B) equals the sign
of sum_{i<=m<j} qq_ij (w_i + w_j) sum_r adj(DB)[r][l], where qq_ij = q_ij q_ji * prod_{i'<=m<j'} S_{i'j'}^2 is a
polynomial (positive multiplier common to the whole sum).  theta_M = 1, theta_k = 1 + u_k + ... + u_{M-1}.
A polynomial with only non-negative coefficients is >= 0 on the positive orthant.
Usage: python3 positivity_flint.py M"""
import sys
import time

import flint

M = int(sys.argv[1])
t0 = time.time()
names = ["a"] + [f"r{k}" for k in range(1, M + 1)] + [f"u{k}" for k in range(1, M)]
ctx = flint.fmpz_mpoly_ctx.get(tuple(names), "lex")
G = ctx.gens()
a = G[0]
rho = list(G[1:M + 1])
u = list(G[M + 1:])
one = ctx.from_dict({(0,) * len(names): 1})
zero = ctx.from_dict({})
th = []
for k in range(M):
    e = one
    for j in range(k, M - 1):
        e = e + u[j]
    th.append(e)


def S(i, k):
    return th[i] + th[k]


def prod(xs):
    r = one
    for x in xs:
        r = r * x
    return r


# row scalings and scaled q's: q_ik * s_j = rho_k th_i * s_j / S_ik  (S_ik divides s_j for i in {j, j+1})
srow = []
for j in range(M - 1):
    facs = [(j, k) for k in range(M) if k != j] + [(j + 1, k) for k in range(M) if k not in (j + 1, j)]
    srow.append(facs)


def scaled_q(j, i, k):
    """q_ik * s_j as a polynomial (i in {j, j+1}, k != i)."""
    facs = list(srow[j])
    key = (i, k) if (i, k) in facs else (k, i)
    facs.remove(key)
    return rho[k] * th[i] * prod(S(p, q) for p, q in facs)


def diffsum(i, k):
    if i < k:
        return [(r, 1) for r in range(i, k)]
    return [(r, -1) for r in range(k, i)]


n = M - 1
B = [[zero for _ in range(n)] for _ in range(n)]
for j in range(n):
    sj = prod(S(p, q) for p, q in srow[j])
    B[j][j] = B[j][j] + a * sj
    for sign, i in ((1, j), (-1, j + 1)):
        for k in range(M):
            if k == i:
                continue
            qs = scaled_q(j, i, k)
            for r, c in diffsum(i, k):
                B[j][r] = B[j][r] + (sign * c) * qs
print(f"matrix built ({time.time() - t0:.1f}s); entry sizes {[len(B[j][j]) for j in range(n)]}", flush=True)


def det(Mx):
    m = len(Mx)
    if m == 1:
        return Mx[0][0]
    if m == 2:
        return Mx[0][0] * Mx[1][1] - Mx[0][1] * Mx[1][0]
    tot = zero
    for c in range(m):
        minor = [row[:c] + row[c + 1:] for row in Mx[1:]]
        t = Mx[0][c] * det(minor)
        tot = tot + t if c % 2 == 0 else tot - t
    return tot


def cofactor_col(Mx, l):
    """adj(Mx)[:, l] = cofactors C_{l, r} for r = 0..m-1 (adj = transpose of cofactor matrix)."""
    m = len(Mx)
    col = []
    for r in range(m):
        minor = [row[:r] + row[r + 1:] for k, row in enumerate(Mx) if k != l]
        c = det(minor) if m > 1 else one
        col.append(c if (l + r) % 2 == 0 else -c)
    return col


def report(P, name):
    cs = P.coeffs()
    neg = sum(1 for c in cs if c < 0)
    print(f"  {name}: terms={len(cs)} negative={neg} ({time.time() - t0:.1f}s)", flush=True)
    return neg == 0 and len(cs) > 0


ok = True
ok &= report(det(B), "det(D B_d)")
tparts = [("s", [1] * M)] + [(f"v{k}", [1 if x >= k else 0 for x in range(M)]) for k in range(1, M)]
for l in range(1, M):
    col = cofactor_col(B, l - 1)
    for m in range(1, M):
        crosspairs = [(i, j) for i in range(m) for j in range(m, M)]
        Lm = prod(S(i, j) ** 2 for i, j in crosspairs)
        for tname, w in tparts:
            P = zero
            for (i, j) in crosspairs:
                wij = w[i] + w[j]
                if not wij:
                    continue
                others = prod(S(p, q) ** 2 for p, q in crosspairs if (p, q) != (i, j))
                qq = rho[i] * rho[j] * th[i] * th[j] * others          # = q_ij q_ji * Lm
                acc = zero
                for r in range(i, j):
                    acc = acc + col[r]
                P = P + qq * acc * wij
            if P.is_zero():
                print(f"  C_({m},{l}) part {tname}: identically zero")
                continue
            ok &= report(P, f"C_({m},{l}) part {tname}")
print(f"M={M}: ALL POLYNOMIALS HAVE NON-NEGATIVE COEFFICIENTS: {ok} ({time.time() - t0:.1f}s)")
