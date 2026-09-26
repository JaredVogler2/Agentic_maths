#!/usr/bin/env python3
"""P06 / R3 common layer: frame F1 for Krattenthaler's (m,n,k) Gog and Magog trapezoids,
the statistics (s,t) / (s',t'), and conversions to the canonical Zeilberger encoding.

Frame F1 (research/P06_FROZEN_STATEMENT.md, research/P06_TECHNIQUES.md sec. 1):
  Gog   x_{r,s} = d_{s,r} - (r-1)      Magog  x_{r,s} = c_{r,s}
Both: k rows, row r (1-based) has n+1-r entries, 1 <= x_{r,s} <= s+m, rows weakly increasing.
  Magog: x_{r+1,s} <= x_{r,s}.
  Gog:   x_{r,s} <= x_{r+1,s}  and  x_{r,s+1} <= x_{r+1,s} + 1.
Krattenthaler statistics in F1 (0-based position s0 = s-1, bound s0+1+m):
  Gog   s = #{x_{k,s} = s+m}  (maxima of the last row),  t = #{x_{1,s} = 1} (ones of row 1)
  Magog s'= #{x_{k,s} = 1}    (ones of the last row),     t'= #{x_{1,s} = s+m} (maxima of row 1)

Objects are tuples of row tuples (0-based positions, entries as integers).
Nothing here is a bijection claim.
"""
from __future__ import annotations

import os
import sys
from typing import Iterator, List, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
if os.path.join(ROOT, "src") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "src"))

Row = Tuple[int, ...]
Obj = Tuple[Row, ...]


# ----------------------------------------------------------------------------------------
# single-row (Dyck) sequences
# ----------------------------------------------------------------------------------------

def weak_between(lo: Sequence[int], hi: Sequence[int], start: int = 1) -> List[Row]:
    """All weakly increasing z with lo[i] <= z[i] <= hi[i] and z[0] >= start."""
    out: List[Row] = []
    L = len(lo)
    cur = [0] * L

    def rec(i, prev):
        if i == L:
            out.append(tuple(cur))
            return
        a = lo[i] if lo[i] > prev else prev
        for v in range(a, hi[i] + 1):
            cur[i] = v
            rec(i + 1, v)

    rec(0, start)
    return out


def dyck_rows(n: int, m: int = 0) -> List[Row]:
    return weak_between([1] * n, [s + 1 + m for s in range(n)])


# ----------------------------------------------------------------------------------------
# generators in F1
# ----------------------------------------------------------------------------------------

def gen(fam: str, n: int, k: int, m: int = 0) -> Iterator[Obj]:
    """All (m,n,k) objects of family fam ('G' or 'M') in F1, in lexicographic order."""
    first = dyck_rows(n, m)
    cache = {}

    def succ(prev: Row, r: int) -> List[Row]:
        key = (prev, r)
        s = cache.get(key)
        if s is None:
            L = n - r
            if fam == 'M':
                lo = [1] * L
                hi = [min(i + 1 + m, prev[i]) for i in range(L)]
            else:
                lo = [max(1, prev[i], prev[i + 1] - 1) for i in range(L)]
                hi = [i + 1 + m for i in range(L)]
            s = weak_between(lo, hi)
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
        if k == 1:
            yield (r0,)
        else:
            yield from rec(1)


def is_valid(fam: str, X, n: int, k: int, m: int = 0) -> bool:
    if len(X) != k:
        return False
    for r in range(k):
        row = X[r]
        if len(row) != n - r:
            return False
        for i, v in enumerate(row):
            if not (1 <= v <= i + 1 + m):
                return False
            if i and row[i - 1] > v:
                return False
    for r in range(k - 1):
        up, lo = X[r], X[r + 1]
        for i in range(n - r - 1):
            if fam == 'M':
                if lo[i] > up[i]:
                    return False
            else:
                if up[i] > lo[i] or up[i + 1] > lo[i] + 1:
                    return False
    return True


# ----------------------------------------------------------------------------------------
# statistics
# ----------------------------------------------------------------------------------------

def st(fam: str, X, m: int = 0) -> Tuple[int, int]:
    """Krattenthaler pair: Gog (s,t); Magog (s',t'). Same slot order on both sides."""
    last, first = X[-1], X[0]
    if fam == 'G':
        s = sum(1 for i, v in enumerate(last) if v == i + 1 + m)
        t = sum(1 for v in first if v == 1)
    else:
        s = sum(1 for v in last if v == 1)
        t = sum(1 for i, v in enumerate(first) if v == i + 1 + m)
    return s, t


# ----------------------------------------------------------------------------------------
# conversions to the canonical (Zeilberger) encoding, m = 0
# ----------------------------------------------------------------------------------------

def gog_to_canon(X, n: int, k: int) -> Obj:
    return tuple(tuple(X[r][s] + r for r in range(min(k, n - s))) for s in range(n))


def canon_to_gog(d, n: int, k: int) -> Obj:
    return tuple(tuple(d[s][r] - r for s in range(n - r)) for r in range(k))


def magog_to_canon(X) -> Obj:
    return tuple(tuple(r) for r in X)


def canon_to_magog(c) -> Obj:
    return tuple(tuple(r) for r in c)


if __name__ == "__main__":
    from p06 import gogmagog as gm  # read-only use of the foundation module
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(1, N + 1):
        for k in range(1, min(n, 4) + 1):
            G = list(gen('G', n, k))
            M = list(gen('M', n, k))
            Gc = set(gog_to_canon(X, n, k) for X in G)
            Mc = set(magog_to_canon(X) for X in M)
            assert Gc == set(gm.iter_gog_trapezoids(n, k)), (n, k)
            assert Mc == set(gm.iter_magog_trapezoids(n, k)), (n, k)
            assert all(is_valid('G', X, n, k) for X in G)
            assert all(is_valid('M', X, n, k) for X in M)
            assert len(G) == len(Gc) == len(M) == len(Mc)
        print("n", n, "ok", flush=True)
