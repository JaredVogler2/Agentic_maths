#!/usr/bin/env python3
"""P06 synthesis R1 -- core layer (Gelfand-Tsetlin / GOGAm frame F3).

Owned by the R1 synthesis worker (src/p06/synth/r1/).  Imports src/p06/gogmagog.py read-only
for enumeration and validation; nothing here modifies foundation files.

Conventions (research/P06_FROZEN_STATEMENT.md sec. 1-3; Cheballah-Biane arXiv:1105.4986 = CB12):

* Canonical Gog trapezoid d (n rows, row i = (d_{i,1..min(k,n+1-i)})) and Magog trapezoid c
  (k rows, row i = (c_{i,1..n+1-i})), exactly as in src/p06/gogmagog.py.
* GT triangle X (BC indexing): X_{i,j}, n >= i >= j >= 1, stored as a tuple of rows,
  X[i-1][j-1] = X_{i,j}; row n is the TOP row.  GT condition X_{i+1,j} <= X_{i,j} <= X_{i+1,j+1}.
* Right (n,k) Gog trapezoid = rho(d) completed: X_{i,j} = D_{n+1-i, j} where D = rho(max completion of d);
  X_{i,j} = j for i-j >= k, top row (1..n).
* Magog triangle (BC): X_{s+r-1,s} = c_{r,s}, and 1 for i-j >= k (right Magog trapezoid).
* GOGAm = S(Magog) with S = omega_1 ... omega_{n-1}, omega_j = s_j ... s_1 (apply s_1 first,
  omega_{n-1} first), s_k the Berenstein-Kirillov toggle of row k.

Diagonal ("Z") coordinates used by the sequential algorithms:
    Z[d][t] = X_{n-t+d, n-t}   for d = 0..k-1 and t = d..n-1,
i.e. Z[d] is the SW-NE diagonal i-j = d read from the top row (t = d) downwards; step t of
the sequential algorithms adds the NW-SE diagonal j = n-t, whose entries are Z[0][t], Z[1][t], ...
Everything outside the k free diagonals is "fixed" (Gog: X_{i,j}=j; GOGAm/Magog: 1).

Labels: nothing in this module is a bijection claim.
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))  # .../src
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from p06 import gogmagog as gm  # noqa: E402  (read-only use)

# ----------------------------------------------------------------------------------------
# canonical <-> GT triangles
# ----------------------------------------------------------------------------------------


def gog_to_gt(d, n, k):
    """Canonical Gog(n,k) trapezoid -> BC right-trapezoid GT triangle (full, completed)."""
    full = []
    for i in range(1, n + 1):
        row = list(d[i - 1]) + [i + j - 1 for j in range(len(d[i - 1]) + 1, n + 2 - i)]
        full.append(row)
    X = []
    for r in range(1, n + 1):  # GT row r  <->  canonical row n+1-r, reflected (rho)
        x = full[n - r]
        X.append(tuple(n + 1 - x[r - p] for p in range(1, r + 1)))
    return tuple(X)


def gt_to_gog(X, n, k):
    """Inverse of gog_to_gt (no validity check)."""
    rows = []
    for i in range(1, n + 1):
        r = n + 1 - i
        xr = X[r - 1]
        full = [n + 1 - xr[r - q] for q in range(1, r + 1)]
        rows.append(tuple(full[:min(k, n + 1 - i)]))
    return tuple(rows)


def magog_to_gt(c, n, k):
    """Canonical Magog(n,k) trapezoid -> BC Magog GT triangle (1 for i-j >= k)."""
    X = [[1] * i for i in range(1, n + 1)]
    for r in range(1, k + 1):
        for s in range(1, n + 2 - r):
            X[s + r - 2][s - 1] = c[r - 1][s - 1]
    return tuple(tuple(r) for r in X)


def gt_to_magog(X, n, k):
    return tuple(tuple(X[s + r - 2][s - 1] for s in range(1, n + 2 - r)) for r in range(1, k + 1))


# ----------------------------------------------------------------------------------------
# GT tests, Schuetzenberger involution
# ----------------------------------------------------------------------------------------


def is_gt(X):
    n = len(X)
    for i in range(1, n):
        lo = X[i]
        cur = X[i - 1]
        for j in range(i):
            v = cur[j]
            if lo[j] > v or v > lo[j + 1]:
                return False
    return True


def schutz(X):
    """Schuetzenberger involution S = omega_1 ... omega_{n-1} (Berenstein-Kirillov toggles)."""
    n = len(X)
    Y = [list(r) for r in X]
    for jj in range(n - 1, 0, -1):          # apply omega_{n-1} first
        for kk in range(1, jj + 1):         # omega_jj = s_jj ... s_1 : s_1 first
            row = Y[kk - 1]
            up = Y[kk]                      # row kk+1 (kk+1 entries)
            if kk >= 2:
                dn = Y[kk - 2]              # row kk-1 (kk-1 entries)
                for j in range(kk):         # 0-based j  <->  X_{kk, j+1}
                    lo = up[j]
                    if j >= 1 and dn[j - 1] > lo:
                        lo = dn[j - 1]
                    hi = up[j + 1]
                    if j <= kk - 2 and dn[j] < hi:
                        hi = dn[j]
                    row[j] = lo + hi - row[j]
            else:
                row[0] = up[0] + up[1] - row[0]
    return tuple(tuple(r) for r in Y)


def is_bc_magog_trap(X, k):
    """GT triangle X is a BC right Magog (n,k) trapezoid: GT, entries >= 1, X_jj <= j,
    X_ij = 1 for i-j >= k."""
    n = len(X)
    if not is_gt(X):
        return False
    for i in range(1, n + 1):
        row = X[i - 1]
        for j in range(1, i + 1):
            v = row[j - 1]
            if v < 1:
                return False
            if i - j >= k and v != 1:
                return False
        if row[i - 1] > i:
            return False
    return True


def is_gogam_trap(Y, k):
    """Y is in GOGAm(n,k) (right trapezoid): GT with 1s for i-j >= k and S(Y) a Magog trapezoid."""
    n = len(Y)
    if not is_gt(Y):
        return False
    for i in range(1, n + 1):
        row = Y[i - 1]
        for j in range(1, i - k + 1):
            if row[j - 1] != 1:
                return False
    return is_bc_magog_trap(schutz(Y), k)


# ----------------------------------------------------------------------------------------
# Z (diagonal) coordinates
# ----------------------------------------------------------------------------------------


def gt_to_Z(X, k):
    n = len(X)
    return [[X[n - t + d - 1][n - t - 1] if t >= d else None for t in range(n)] for d in range(k)]


def Z_to_gt(Z, n, k, fixed):
    """Build a GT-shaped array from diagonals; entries with i-j >= k get `fixed(i,j)`."""
    X = [[fixed(i, j) for j in range(1, i + 1)] for i in range(1, n + 1)]
    for d in range(k):
        for t in range(d, n):
            X[n - t + d - 1][n - t - 1] = Z[d][t]
    return tuple(tuple(r) for r in X)


def gogam_Z_to_gt(Z, n, k):
    return Z_to_gt(Z, n, k, lambda i, j: 1)


def gog_Z_to_gt(Z, n, k):
    return Z_to_gt(Z, n, k, lambda i, j: j)


def Z_key(Z, n, k):
    """Compact hashable key (bytes) of the free entries of a right trapezoid."""
    out = bytearray()
    for d in range(k):
        for t in range(d, n):
            out.append(Z[d][t])
    return bytes(out)


def key_to_Z(key, n, k):
    Z = []
    p = 0
    for d in range(k):
        z = [None] * n
        for t in range(d, n):
            z[t] = key[p]
            p += 1
        Z.append(z)
    return Z


# ----------------------------------------------------------------------------------------
# inversions and the plain standard procedure (global form)
# ----------------------------------------------------------------------------------------


def inversions(X):
    n = len(X)
    return [(i, j) for i in range(1, n) for j in range(1, i + 1) if X[i - 1][j - 1] == X[i][j - 1]]


def std_proc(X):
    """Y = X - c, c_{i,j} = number of inversions (a,b) with (i,j) = (a+p,b+p), p >= 1."""
    n = len(X)
    Y = [list(r) for r in X]
    for (a, b) in inversions(X):
        p = 1
        while a + p <= n:
            Y[a + p - 1][b + p - 1] -= 1
            p += 1
    return tuple(tuple(r) for r in Y)


def std_proc_inverse(Y):
    """Inverse of the plain standard procedure as a map on arrays: peel NW-SE diagonals from
    the left (j = 1, 2, ...); the leftmost diagonal of Y equals that of X, and its inversions
    tell which SW-NE diagonals of the rest were decremented.  Defined for every array."""
    n = len(Y)
    X = [list(r) for r in Y]
    for j in range(1, n + 1):
        # diagonal j of X is final now; add back its inversions to the NE parts
        for i in range(j, n):
            if X[i - 1][j - 1] == X[i][j - 1]:
                p = 1
                while i + p <= n:
                    X[i + p - 1][j + p - 1] += 1
                    p += 1
    return tuple(tuple(r) for r in X)


# ----------------------------------------------------------------------------------------
# enumeration helpers (via the foundation generator; read-only)
# ----------------------------------------------------------------------------------------


def iter_gog_gt(n, k):
    for d in gm.iter_gog_trapezoids(n, k):
        yield d, gog_to_gt(d, n, k)


def iter_magog_gt(n, k):
    for c in gm.iter_magog_trapezoids(n, k):
        yield c, magog_to_gt(c, n, k)


def gogam_set(n, k, with_magog=False):
    """{Z_key(S(magog)) : magog in Magog(n,k)} (optionally -> magog canonical)."""
    out = {} if with_magog else set()
    for c, M in iter_magog_gt(n, k):
        Y = schutz(M)
        key = Z_key(gt_to_Z(Y, k), n, k)
        if with_magog:
            out[key] = c
        else:
            out.add(key)
    return out


def gogam_to_magog(Y, n, k):
    """GOGAm GT triangle -> canonical Magog trapezoid (via S)."""
    return gt_to_magog(schutz(Y), n, k)


def magog_to_gogam(c, n, k):
    return schutz(magog_to_gt(c, n, k))


if __name__ == "__main__":
    # smoke tests: conversions are inverse, S is an involution, S(Magog) in GOGAm, counts
    import itertools
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(2, N + 1):
        for k in range(1, min(4, n) + 1):
            ng = 0
            for d, X in iter_gog_gt(n, k):
                assert gt_to_gog(X, n, k) == d
                assert is_gt(X)
                assert all(X[i - 1][j - 1] == j for i in range(1, n + 1) for j in range(1, i - k + 1))
                assert X[n - 1] == tuple(range(1, n + 1))
                ng += 1
            keys = set()
            nm = 0
            for c, M in iter_magog_gt(n, k):
                assert gt_to_magog(M, n, k) == c
                assert is_bc_magog_trap(M, k)
                Y = schutz(M)
                assert schutz(Y) == M
                assert is_gogam_trap(Y, k)
                keys.add(Z_key(gt_to_Z(Y, k), n, k))
                nm += 1
            assert len(keys) == nm == ng, (n, k, ng, nm, len(keys))
            print(f"n={n} k={k}: |Gog|=|Magog|=|GOGAm|={ng} conversions/S involution OK", flush=True)
