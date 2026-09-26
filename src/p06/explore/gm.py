#!/usr/bin/env python3
"""P06 explore: small exact Gog / Magog generators, restriction maps, fibre counts,
Bettinelli's (n,2) bijection and the Schuetzenberger involution.

This module is written independently of src/p06/gogmagog.py and src/p06/bettinelli.py
(owned by the foundation workflow); it only shares the frozen conventions of
research/P06_FROZEN_STATEMENT.md sec. 1 (Zeilberger 1996, arXiv:math/9407211):

  (n,k) Gog trapezoid  d_{i,j}, 1<=i<=n, 1<=j<=L_i = min(k, n+1-i):
      (i) d_{i,j} < d_{i,j+1}  (ii) d_{i,j} <= d_{i+1,j}  (iii) d_{i,j} >= d_{i+1,j-1}
      (iv) d_{1,j} = j          (v) d_{i,k} <= i+k-1
  (n,k) Magog trapezoid c_{i,j}, 1<=i<=k, 1<=j<=n+1-i:
      (i) 1 <= c_{i,j} <= j     (ii) c_{i,j} >= c_{i+1,j}  (iii) c_{i,j} <= c_{i,j+1}

ENCODING (canonical): Gog = tuple of n row-tuples (row i = (d_{i,1..L_i}));
Magog = tuple of k row-tuples (row i = (c_{i,1..n+1-i})).  All indices in comments are
1-based; Python lists are 0-based.

Labels: nothing here is a bijection claim.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache

# ---------------------------------------------------------------------------
# shapes and validators (written directly from the definitions)
# ---------------------------------------------------------------------------

def gog_rowlens(n, k):
    return [min(k, n + 1 - i) for i in range(1, n + 1)]


def magog_rowlens(n, k):
    return [n + 1 - i for i in range(1, k + 1)]


def is_gog(d, n, k):
    """Definition-level check of (i)-(v) plus shape."""
    L = gog_rowlens(n, k)
    if len(d) != n or any(len(d[i]) != L[i] for i in range(n)):
        return False
    D = lambda i, j: d[i - 1][j - 1]
    has = lambda i, j: 1 <= i <= n and 1 <= j <= L[i - 1]
    for i in range(1, n + 1):
        for j in range(1, L[i - 1] + 1):
            v = D(i, j)
            if not isinstance(v, int) or v < 1:
                return False
            if has(i, j + 1) and not v < D(i, j + 1):          # (i)
                return False
            if has(i + 1, j) and not v <= D(i + 1, j):         # (ii)
                return False
            if has(i + 1, j - 1) and not v >= D(i + 1, j - 1):  # (iii)
                return False
            if i == 1 and v != j:                              # (iv)
                return False
            if j == k and v > i + k - 1:                       # (v)
                return False
    return True


def is_magog(c, n, k):
    L = magog_rowlens(n, k)
    if len(c) != k or any(len(c[i]) != L[i] for i in range(k)):
        return False
    for i in range(1, k + 1):
        for j in range(1, L[i - 1] + 1):
            v = c[i - 1][j - 1]
            if not isinstance(v, int) or not 1 <= v <= j:        # (i)
                return False
            if i < k and j <= L[i] and not v >= c[i][j - 1]:      # (ii)
                return False
            if j < L[i - 1] and not v <= c[i - 1][j]:             # (iii)
                return False
    return True


def is_gog_triangle(a, n):
    """Monotone triangle (Zeilberger's Introduction definition), rows of length n+1-i."""
    if len(a) != n or any(len(a[i]) != n - i for i in range(n)):
        return False
    if tuple(a[0]) != tuple(range(1, n + 1)):
        return False
    for i in range(n):
        r = a[i]
        if any(r[j] >= r[j + 1] for j in range(len(r) - 1)):
            return False
        if i + 1 < n:
            s = a[i + 1]
            if any(not (r[j] <= s[j] <= r[j + 1]) for j in range(len(s))):
                return False
    return True


# ---------------------------------------------------------------------------
# generators: DFS over whole rows, successor lists cached per (row, i)
# ---------------------------------------------------------------------------

def _weak_seqs(lo, hi, strict=False):
    """All (weakly / strictly) increasing integer sequences z with lo[t] <= z[t] <= hi[t]."""
    m = len(lo)
    out = []
    cur = [0] * m

    def rec(t, prev):
        if t == m:
            out.append(tuple(cur))
            return
        a = lo[t]
        if prev is not None:
            a = max(a, prev + 1 if strict else prev)
        for v in range(a, hi[t] + 1):
            cur[t] = v
            rec(t + 1, v)

    rec(0, None)
    return out


def gog_successors(row, i, n, k):
    """All valid rows i+1 below row i (1-based i) in an (n,k) Gog trapezoid."""
    L1 = min(k, n - i)  # length of row i+1
    lo, hi = [], []
    for j in range(1, L1 + 1):
        lo.append(row[j - 1])                       # (ii)
        u = row[j] if j < len(row) else 10 ** 9      # (iii)
        if j == k:
            u = min(u, i + k)                        # (v) for row i+1: (i+1)+k-1
        hi.append(u)
    return _weak_seqs(lo, hi, strict=True)          # (i)


def gen_gog(n, k):
    cache = {}
    rows = [None] * n
    rows[0] = tuple(range(1, k + 1))

    def rec(i):  # rows[0..i-1] filled; i = number of filled rows
        if i == n:
            yield tuple(rows)
            return
        key = (rows[i - 1], i)
        s = cache.get(key)
        if s is None:
            s = gog_successors(rows[i - 1], i, n, k)
            cache[key] = s
        for r in s:
            rows[i] = r
            yield from rec(i + 1)

    yield from rec(1)


def magog_successors(row):
    """All rows below `row` (one shorter), c_{i+1,j} <= c_{i,j}, weakly increasing, >= 1."""
    m = len(row) - 1
    return _weak_seqs([1] * m, list(row[:m]), strict=False)


def magog_first_rows(n):
    return _weak_seqs([1] * n, list(range(1, n + 1)), strict=False)


def gen_magog(n, k):
    cache = {}
    rows = [None] * k

    def rec(i):
        if i == k:
            yield tuple(rows)
            return
        s = cache.get(rows[i - 1])
        if s is None:
            s = magog_successors(rows[i - 1])
            cache[rows[i - 1]] = s
        for r in s:
            rows[i] = r
            yield from rec(i + 1)

    for r1 in magog_first_rows(n):
        rows[0] = r1
        yield from rec(1)


def gen_gog_triangles(n):
    """Monotone triangles, rows of length n+1-i (independent generator)."""
    rows = [None] * n
    rows[0] = tuple(range(1, n + 1))

    def rec(i):
        if i == n:
            yield tuple(rows)
            return
        r = rows[i - 1]
        lo = [r[j] for j in range(len(r) - 1)]
        hi = [r[j + 1] for j in range(len(r) - 1)]
        for s in _weak_seqs(lo, hi, strict=True):
            rows[i] = s
            yield from rec(i + 1)

    yield from rec(1)


# ---------------------------------------------------------------------------
# restriction maps
# ---------------------------------------------------------------------------

def piG_last(d, k):
    """Gog(n,k) -> Gog(n,k-1): drop column k."""
    return tuple(r[:k - 1] for r in d)


def piM_last(c, k):
    """Magog(n,k) -> Magog(n,k-1): drop row k."""
    return c[:k - 1]


def piG_first(d):
    """Gog(n,k) -> Gog(n-1,k-1): drop column 1 (row n disappears), subtract 1."""
    return tuple(tuple(v - 1 for v in r[1:]) for r in d[:-1])


def piM_first(c):
    """Magog(n,k) -> Magog(n-1,k-1): drop row 1."""
    return c[1:]


def piG_size(d, n):
    """Gog(n,k) -> Gog(n-1,k): drop the cells with i+j-1 = n (last SW-NE diagonal)."""
    out = []
    for i in range(1, n):
        r = d[i - 1]
        out.append(r[:n - i] if len(r) > n - i else r)
    return tuple(out)


def piM_size(c, n):
    """Magog(n,k) -> Magog(n-1,k): drop the last entry of each row (last column)."""
    return tuple(r[:-1] for r in c if len(r) > 1)


# ---------------------------------------------------------------------------
# fibre counts by DP (no enumeration of the bigger family)
# ---------------------------------------------------------------------------

def count_weak(lo, hi):
    """Number of weakly increasing integer sequences with lo[t] <= z[t] <= hi[t]."""
    if not lo:
        return 1
    top = max(hi)
    bot = min(lo)
    # f[v] = number of valid prefixes ending with value v
    f = {v: 1 for v in range(lo[0], hi[0] + 1)}
    for t in range(1, len(lo)):
        g = {}
        acc = 0
        prevs = sorted(f)
        idx = 0
        for v in range(lo[t], hi[t] + 1):
            while idx < len(prevs) and prevs[idx] <= v:
                acc += f[prevs[idx]]
                idx += 1
            if acc:
                g[v] = acc
        f = g
        if not f:
            return 0
    return sum(f.values())


def fG_last(g, n, k):
    """#{d in Gog(n,k): piG_last(d) = g} for g in Gog(n,k-1).  New column k, rows
    i = 1..n+1-k: max(d_{i,k-1}+1, d_{i+1,k-1}) <= z_i <= i+k-1, z weakly increasing."""
    m = n + 1 - k
    lo = [max(g[i - 1][k - 2] + 1, g[i][k - 2]) for i in range(1, m + 1)]
    hi = [i + k - 1 for i in range(1, m + 1)]
    return count_weak(lo, hi)


def fM_last(c, n, k):
    """#{Magog(n,k) over c in Magog(n,k-1)}: new row k (length n+1-k), z_j <= c_{k-1,j}."""
    m = n + 1 - k
    return count_weak([1] * m, list(c[k - 2][:m]))


def fG_first(g, n, k):
    """#{d in Gog(n,k): piG_first(d) = g} for g in Gog(n-1,k-1).  New column 1 x (length n):
    x_1 = 1; x_i < d_{i,2} = g_{i,1}+1 (i<=n-1); x_{i+1} <= d_{i,2}; weakly increasing."""
    col = [g[i][0] + 1 for i in range(n - 1)]  # d_{i,2}, i = 1..n-1
    hi = []
    for i in range(1, n + 1):
        u = 10 ** 9
        if i <= n - 1:
            u = min(u, col[i - 1] - 1)
        if i >= 2:
            u = min(u, col[i - 2])
        hi.append(u)
    hi[0] = min(hi[0], 1)
    return count_weak([1] * n, hi)


def fM_first(c, n, k):
    """#{Magog(n,k) over c in Magog(n-1,k-1)}: new row 1 (length n), c_{2,j} <= z_j <= j."""
    lo = list(c[0]) + [1]
    hi = list(range(1, n + 1))
    return count_weak(lo, hi)


# ---------------------------------------------------------------------------
# Bettinelli (arXiv:1512.03305) Phi_n : Magog(n,2) -> Gog(n,2), Psi_n inverse.
# Written from the paper, sections 3-4 (third case of Psi read as g_{1,n} = g_{2,n-1},
# the complement of case 2; the printed "m_{1,n} = m_{2,n-1}" is a typo).
# His coordinates: Magog m1 (len n-1) = our row 2, m2 (len n) = our row 1;
#                  Gog   g1 (len n) = our column 1, g2 (len n-1) = our column 2.
# ---------------------------------------------------------------------------

def bett_phi(c, n, with_case=False):
    m1 = (None,) + tuple(c[1])  # 1-based, len n-1
    m2 = (None,) + tuple(c[0])  # 1-based, len n
    g1 = [None] * (n + 1)
    g2 = [None] * n
    bug = None
    for j in range(1, n - 1):
        if m1[j + 1] > m2[j] + 1:
            bug = j
            break
    if bug is not None:
        kk = bug
        case = 1
        for j in range(1, kk):
            g2[j] = m2[j] + 1
        for j in range(kk, n):
            g2[j] = m2[j + 1]
        for j in range(1, kk + 1):
            g1[j] = m1[j]
        g1[kk + 1] = m2[kk]
        for j in range(kk + 2, n + 1):
            g1[j] = m1[j - 1] - 2
    elif m2[n - 1] < m2[n]:
        case = 2
        for j in range(1, n - 1):
            g2[j] = m2[j] + 1
        for j in range(1, n):
            g1[j] = m1[j]
        g2[n - 1] = m2[n]
        g1[n] = m2[n - 1]
    else:
        case = 3
        for j in range(1, n):
            g2[j] = m2[j] + 1
        for j in range(1, n):
            g1[j] = m1[j]
        g1[n] = m2[n] + 1
    d = tuple((g1[i], g2[i]) for i in range(1, n)) + ((g1[n],),)
    return (d, case) if with_case else d


def bett_psi(d, n, with_case=False):
    g1 = (None,) + tuple(r[0] for r in d)          # len n
    g2 = (None,) + tuple(r[1] for r in d[:-1])     # len n-1
    kk = max(j for j in range(2, n) if g2[j - 1] <= g1[j + 1] + 1)
    m1 = [None] * n
    m2 = [None] * (n + 1)
    if kk <= n - 2:
        case = 1
        for j in range(1, kk):
            m2[j] = g2[j] - 1
        m2[kk] = g1[kk + 1]
        for j in range(kk + 1, n + 1):
            m2[j] = g2[j - 1]
        for j in range(1, kk + 1):
            m1[j] = g1[j]
        for j in range(kk + 1, n):
            m1[j] = g1[j + 1] + 2
    elif g1[n] < g2[n - 1]:
        case = 2
        for j in range(1, n - 1):
            m2[j] = g2[j] - 1
        m2[n - 1] = g1[n]
        m2[n] = g2[n - 1]
        for j in range(1, n):
            m1[j] = g1[j]
    else:
        case = 3
        for j in range(1, n):
            m2[j] = g2[j] - 1
        m2[n] = g1[n] - 1
        for j in range(1, n):
            m1[j] = g1[j]
    c = (tuple(m2[1:]), tuple(m1[1:]))
    return (c, case) if with_case else c


# ---------------------------------------------------------------------------
# Gelfand-Tsetlin (Biane-Cheballah) coordinates and the Schuetzenberger involution
# X[i][j] for n >= i >= j >= 1 stored as X[i-1][j-1]; row i has length i.
# GT condition: X_{i+1,j} <= X_{i,j} <= X_{i+1,j+1}.
# Magog: c_{r,s} = X_{s+r-1,s};  Gog triangle a (rows n+1-r): X_{i,j} = a_{n+1-i,j}.
# ---------------------------------------------------------------------------

def magog_to_gt(c, n):
    """Complete an (n,k) Magog trapezoid with 1s and return the GT triangle."""
    X = [[1] * i for i in range(1, n + 1)]
    for r, row in enumerate(c, start=1):
        for s, v in enumerate(row, start=1):
            X[s + r - 2][s - 1] = v
    return X


def gt_to_magog(X, n, k):
    """Inverse of magog_to_gt; checks that the NW part is all 1s (returns None if not)."""
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            if i - j >= k and X[i - 1][j - 1] != 1:
                return None
    return tuple(tuple(X[s + r - 2][s - 1] for s in range(1, n + 2 - r)) for r in range(1, k + 1))


def is_gt(X, n):
    for i in range(1, n):
        for j in range(1, i + 1):
            if not X[i][j - 1] <= X[i - 1][j - 1] <= X[i][j]:
                return False
    return True


def bk_s(X, kk):
    """Bender-Knuth type toggle s_k of CB12 (acts on row k, in place)."""
    n = len(X)
    row = X[kk - 1]
    up = X[kk] if kk < n else None       # row k+1
    dn = X[kk - 2] if kk >= 2 else None  # row k-1
    new = []
    for j in range(1, kk + 1):
        a = up[j - 1]
        if dn is not None and j >= 2:
            a = max(a, dn[j - 2])
        b = up[j]
        if dn is not None and j <= kk - 1:
            b = min(b, dn[j - 1])
        new.append(a + b - row[j - 1])
    X[kk - 1] = new


def schutz(X):
    """S = omega_1 omega_2 ... omega_{n-1}, omega_j = s_j ... s_1 (CB12 Def. 6);
    as an operator product: apply omega_{n-1} first, and inside omega_j apply s_1 first."""
    n = len(X)
    Y = [list(r) for r in X]
    for j in range(n - 1, 0, -1):
        for i in range(1, j + 1):
            bk_s(Y, i)
    return Y


def _gt_to_ssyt(X):
    n = len(X)
    # shape of entries <= i is row i sorted decreasingly
    shapes = [sorted(X[i], reverse=True) for i in range(n)]
    nrows = len(shapes[-1])
    T = [[] for _ in range(nrows)]
    prev = [0] * nrows
    for i in range(n):
        lam = shapes[i] + [0] * (nrows - len(shapes[i]))
        for r in range(nrows):
            T[r].extend([i + 1] * (lam[r] - prev[r]))
        prev = lam
    return T


def _rsk_insert(P, x):
    for row in P:
        # bump leftmost entry > x
        lo, hi = 0, len(row)
        while lo < hi:
            mid = (lo + hi) // 2
            if row[mid] > x:
                hi = mid
            else:
                lo = mid + 1
        if lo == len(row):
            row.append(x)
            return
        row[lo], x = x, row[lo]
    P.append([x])


def schutz_rsk(X):
    """Independent check: evacuation via RSK of the reversed complemented reading word."""
    n = len(X)
    T = _gt_to_ssyt(X)
    word = []
    for r in range(len(T) - 1, -1, -1):  # French: top row first
        word.extend(T[r])
    sw = [n + 1 - x for x in reversed(word)]
    P = []
    for x in sw:
        _rsk_insert(P, x)
    Y = []
    for i in range(1, n + 1):
        lam = [sum(1 for v in row if v <= i) for row in P]
        lam = [p for p in lam if p > 0]
        lam = lam + [0] * (i - len(lam))
        Y.append(sorted(lam))
    return Y


def gog_trap_to_gt_left(d, n):
    """Our Gog trapezoid as BC left trapezoid: X_{n+1-r, j} = d_{r,j} (partial triangle)."""
    return {(n + 1 - r, j): v for r, row in enumerate(d, 1) for j, v in enumerate(row, 1)}


def piM_S(c, n, k):
    """Magog(n,k) -> Magog(n,k-1) conjugated by S: m -> S( trunc_{k-1}( S(complete(m)) ) ).
    trunc_{k-1} = replace the SW-NE diagonal i-j = k-1 by 1s (right GOGAm restriction,
    canonical completion; BC 1401.6516 Def. 5.2, Prop. 5.4, Lemma 5.5 i)."""
    Y = schutz(magog_to_gt(c, n))
    for i in range(1, n + 1):
        for j in range(1, i + 1):
            if i - j == k - 1:
                Y[i - 1][j - 1] = 1
    Z = schutz(Y)
    return gt_to_magog(Z, n, k - 1)


def piM_S_first(c, n, k):
    """Magog(n,k) -> Magog(n-1,k-1) conjugated by S: drop the rightmost diagonal X_{i,i}
    of the GOGAm triangle, reindex as a size-(n-1) GT triangle, apply S back."""
    Y = schutz(magog_to_gt(c, n))
    Yp = [Y[i][:i] for i in range(1, n)]  # rows 2..n, drop last entry -> size n-1
    Z = schutz(Yp)
    if not is_gt(Z, n - 1):
        return None
    return gt_to_magog(Z, n - 1, k - 1)


# ---------------------------------------------------------------------------
# convenience
# ---------------------------------------------------------------------------

def fibre_counter(big, proj):
    """Counter over the image of `proj` on the iterable `big`."""
    return Counter(proj(x) for x in big)


def multiset(values):
    return tuple(sorted(Counter(values).items()))


def fmt(x):
    return ' / '.join(' '.join(str(v) for v in r) for r in x)
