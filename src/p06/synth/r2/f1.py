#!/usr/bin/env python3
"""P06 / R2: the conjugate frame F1 for (n,k) Gog and Magog trapezoids, and Bettinelli's
(n,2) bijection rewritten in F1.

Frame F1 (research/P06_TECHNIQUES.md sec. 1; re-derived here, see research/P06_SYNTH_R2.md sec. 1):
  * Magog:  X[r][s] = c_{r+1,s+1}                 (0-based r = 0..k-1, s = 0..n-r-1)
  * Gog:    X[r][s] = d_{s+1,r+1} - r             (column r+1 of d, shifted down by r)
Both have k rows, row r of length n-r, weakly increasing, 1 <= X[r][s] <= s+1 (+m for
Krattenthaler's (m,n,k) extension).  The families differ only in the relation between
consecutive rows:
  * Magog:  X[r+1][s] <= X[r][s]                                  ("descending")
  * Gog:    X[r][s] <= X[r+1][s]  and  X[r][s+1] <= X[r+1][s] + 1   ("ascending, no jump")

"Chain view" used in the report: Magog chain R1=X[0] (len n) >= R2=X[1] (len n-1) >= R3=X[2];
Gog chain S1=X[k-1] (len n-k+1), S2=X[k-2], ..., S_k=X[0] (len n), with
S_{i+1}[s] <= min(S_i[s], S_i[s-1]+1).

Nothing here is a bijection claim beyond Bettinelli's published (n,2) map.
"""
from __future__ import annotations

import sys
from typing import Iterator, List, Sequence, Tuple

Row = Tuple[int, ...]
Obj = Tuple[Row, ...]


# ----------------------------------------------------------------------------------------
# conversions canonical <-> F1
# ----------------------------------------------------------------------------------------

def gog_to_f1(d: Sequence[Sequence[int]], n: int, k: int) -> Obj:
    """Canonical Gog d (n rows, row i has min(k, n+1-i) entries) -> F1 rows."""
    return tuple(tuple(d[s][r] - r for s in range(n - r)) for r in range(k))


def f1_to_gog(X: Sequence[Sequence[int]], n: int, k: int) -> Obj:
    """F1 Gog rows -> canonical Gog d."""
    return tuple(tuple(X[r][s] + r for r in range(min(k, n - s))) for s in range(n))


def magog_to_f1(c: Sequence[Sequence[int]]) -> Obj:
    return tuple(tuple(row) for row in c)


def f1_to_magog(X: Sequence[Sequence[int]]) -> Obj:
    return tuple(tuple(row) for row in X)


# ----------------------------------------------------------------------------------------
# validators in F1 (written from the frame statement above)
# ----------------------------------------------------------------------------------------

def _shape_ok(X, n, k):
    return len(X) == k and all(len(X[r]) == n - r for r in range(k))


def _rows_ok(X, n, k, m):
    for r in range(k):
        row = X[r]
        for s, v in enumerate(row):
            if not (1 <= v <= s + 1 + m):
                return False
            if s and row[s - 1] > v:
                return False
    return True


def is_magog_f1(X, n: int, k: int, m: int = 0) -> bool:
    if not _shape_ok(X, n, k) or not _rows_ok(X, n, k, m):
        return False
    for r in range(k - 1):
        up, lo = X[r], X[r + 1]
        for s in range(n - r - 1):
            if lo[s] > up[s]:
                return False
    return True


def is_gog_f1(X, n: int, k: int, m: int = 0) -> bool:
    if not _shape_ok(X, n, k) or not _rows_ok(X, n, k, m):
        return False
    for r in range(k - 1):
        up, lo = X[r], X[r + 1]
        for s in range(n - r - 1):
            if up[s] > lo[s]:
                return False
            if up[s + 1] > lo[s] + 1:
                return False
    return True


# ----------------------------------------------------------------------------------------
# generators in F1 (row DFS with cached successor lists)
# ----------------------------------------------------------------------------------------

def _weak(lo: Sequence[int], hi: Sequence[int]) -> List[Row]:
    out: List[Row] = []
    L = len(lo)
    cur = [0] * L

    def rec(t, prev):
        if t == L:
            out.append(tuple(cur))
            return
        a = lo[t] if lo[t] > prev else prev
        for v in range(a, hi[t] + 1):
            cur[t] = v
            rec(t + 1, v)

    rec(0, 1)
    return out


def gen_f1(n: int, k: int, fam: str, m: int = 0) -> Iterator[Obj]:
    """All (m,n,k) objects of family fam ('M' = Magog, 'G' = Gog) in F1, lexicographic order."""
    first = _weak([1] * n, [s + 1 + m for s in range(n)])
    cache = {}

    def succ(prev: Row, r: int) -> List[Row]:
        key = prev
        s = cache.get(key)
        if s is None:
            L = n - r
            if fam == 'M':
                lo = [1] * L
                hi = [min(s_ + 1 + m, prev[s_]) for s_ in range(L)]
            else:
                lo = [max(1, prev[s_], prev[s_ + 1] - 1) for s_ in range(L)]
                hi = [s_ + 1 + m for s_ in range(L)]
            s = _weak(lo, hi)
            cache[key] = s
        return s

    rows: List[Row] = [()] * k

    def rec(r):
        if r == k:
            yield tuple(rows)
            return
        for row in succ(rows[r - 1], r):
            rows[r] = row
            yield from rec(r + 1)

    for r0 in first:
        rows[0] = r0
        yield from rec(1)


# ----------------------------------------------------------------------------------------
# Bettinelli's (n,2) bijection in F1  (arXiv:1512.03305v2, Sections 3-4)
# ----------------------------------------------------------------------------------------
# Dictionary (research/P06_FROZEN_STATEMENT.md sec. 3):  Bettinelli's Magog m_2 = our row a = X[0]
# (length n), m_1 = row b = X[1] (length n-1); his Gog g_1 = our x = X[0] (length n) and
# g_2 = y + 1 with y = X[1] (length n-1).
#
# Phi (Magog (a,b) -> Gog (x,y)).  A *bug* is j in [1,n-2] with b_{j+1} > a_j + 1.
#   case 1 (first bug k):   x = b_1..b_k, a_k, b_{k+1}-2, ..., b_{n-1}-2
#                           y = a_1..a_{k-1}, a_{k+1}-1, ..., a_n-1
#   case 2 (no bug, a_{n-1} < a_n): the same formulas with k = n-1
#   case 3 (no bug, a_{n-1} = a_n): x = b, a_n + 1 ;  y = a_1..a_{n-1}
# Psi (Gog (x,y) -> Magog (a,b)).  k := max{ j in [2,n-1] : y_{j-1} <= x_{j+1} }.
#   k <= n-2 or (k = n-1 and x_n <= y_{n-1}):   a = y_1..y_{k-1}, x_{k+1}, y_k+1, ..., y_{n-1}+1
#                                               b = x_1..x_k, x_{k+2}+2, ..., x_n+2
#   k = n-1 and x_n = y_{n-1}+1:                a = y_1..y_{n-1}, x_n - 1 ;  b = x_1..x_{n-1}
# (1-based indices; the third case of Psi uses the erratum reading g_{1,n} = g_{2,n-1}.)

def bett_phi_f1(a: Row, b: Row) -> Tuple[Row, Row, int]:
    n = len(a)
    for j in range(1, n - 1):                  # 1-based bug index j = 1..n-2
        if b[j] > a[j - 1] + 1:                # b_{j+1} > a_j + 1
            x = b[:j] + (a[j - 1],) + tuple(v - 2 for v in b[j:])
            y = a[:j - 1] + tuple(v - 1 for v in a[j:])
            return x, y, 1
    if a[n - 2] < a[n - 1]:
        return b + (a[n - 2],), a[:n - 2] + (a[n - 1] - 1,), 2
    return b + (a[n - 1] + 1,), a[:n - 1], 3


def bett_psi_f1(x: Row, y: Row) -> Tuple[Row, Row, int]:
    n = len(x)
    k = max(j for j in range(2, n) if y[j - 2] <= x[j])   # y_{j-1} <= x_{j+1}
    if k <= n - 2 or x[n - 1] <= y[n - 2]:
        a = y[:k - 1] + (x[k],) + tuple(v + 1 for v in y[k - 1:])
        b = x[:k] + tuple(v + 2 for v in x[k + 1:])
        return a, b, (1 if k <= n - 2 else 2)
    return y + (x[n - 1] - 1,), x[:n - 1], 3


# canonical-coordinate wrappers (signatures used by src/p06/gogmagog.check_certificate)

def bett_magog_to_gog(n: int, k: int, c) -> Obj:
    assert k == 2
    x, y, _ = bett_phi_f1(tuple(c[0]), tuple(c[1]))
    return f1_to_gog((x, y), n, 2)


def bett_gog_to_magog(n: int, k: int, d) -> Obj:
    assert k == 2
    X = gog_to_f1(d, n, 2)
    a, b, _ = bett_psi_f1(X[0], X[1])
    return (a, b)


if __name__ == "__main__":
    # quick self-test: frame statement vs the project generator, and Bettinelli round trips
    sys.path.insert(0, __file__.rsplit("/src/", 1)[0] + "/src")
    from p06 import gogmagog as gm  # read-only import of the foundation module
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(2, N + 1):
        for k in range(1, n + 1):
            G = set(gog_to_f1(d, n, k) for d in gm.iter_gog_trapezoids(n, k))
            M = set(magog_to_f1(c) for c in gm.iter_magog_trapezoids(n, k))
            FG = set(gen_f1(n, k, 'G'))
            FM = set(gen_f1(n, k, 'M'))
            assert G == FG and M == FM, (n, k)
            assert all(is_gog_f1(X, n, k) for X in FG) and all(is_magog_f1(X, n, k) for X in FM)
            assert all(f1_to_gog(gog_to_f1(d, n, k), n, k) == d for d in gm.iter_gog_trapezoids(n, k))
        print("frame F1 ok n =", n, flush=True)
