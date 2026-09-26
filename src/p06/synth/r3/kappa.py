#!/usr/bin/env python3
"""Krattenthaler's k = 1 involution kappa (reconstruction of research/P06_TECHNIQUES.md sec. 2.1),
written for arbitrary bound vectors so that it can be used inside two-row rules.

kappa on an (m,n,1) array a_1 <= ... <= a_n, a_i <= m+i:
  while nonempty (current length l), give the entries right-aligned bounds m+n-l+1..m+n,
  delete the LEFTMOST entry of minimal slack (bound - value) and output slack+1.
The output sequence (in deletion order) is the image.
"""
from __future__ import annotations

from typing import List, Sequence, Tuple


def kappa(a: Sequence[int], m: int = 0) -> Tuple[int, ...]:
    n = len(a)
    cur = list(a)
    out: List[int] = []
    while cur:
        l = len(cur)
        base = m + n - l + 1
        best = None
        bi = -1
        for i, v in enumerate(cur):
            sl = base + i - v
            if best is None or sl < best:
                best = sl
                bi = i
        out.append(best + 1)
        del cur[bi]
    return tuple(out)


def nmax(a, m=0):
    return sum(1 for i, v in enumerate(a) if v == i + 1 + m)


def nmin(a):
    return sum(1 for v in a if v == 1)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    import common as C
    assert kappa((1, 3, 3, 5, 5, 6), 1) == (1, 1, 2, 2, 5, 7)
    for m in range(0, 4):
        for n in range(1, 10):
            rows = C.dyck_rows(n, m)
            S = set(rows)
            for a in rows:
                b = kappa(a, m)
                assert b in S, (a, b)
                assert kappa(b, m) == a
                assert (nmax(b, m), nmin(b)) == (nmin(a), nmax(a, m))
        print("kappa ok m =", m)
