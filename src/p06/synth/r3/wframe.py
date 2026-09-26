#!/usr/bin/env python3
"""R3: the "W-frame" in which Gog and Magog trapezoids are subsets of ONE set with the SAME (s,t) formula.

Definition (k rows R_1..R_k, row r has length n+1-r, 1-based positions i, m = 0):
  W(n,k) = { R : R_r(1) = 1, 1 <= R_r(i) <= i, R_r <= R_{r+1} pointwise,
                 R_r(i+1) <= R_{r+1}(i) + 1 }.
  Gog(n,k)  = W  with every row weakly increasing   (identity on frame F1: R_r = x_r).
  Mo(n,k)   = W  with every row having up-steps <= 1 (Magog via R_r(i) = i + 1 - c_{r,i}).
  Statistics (same formula on both):  s = #{i : R_k(i) = i},  t = #{i : R_1(i) = 1}.
  (Gog: s = #max of the last F1 row, t = #ones of F1 row 1;  Magog: s' = #ones of the last row,
   t' = #maxima of row 1.)

Everything here is checked against the frame-F1 generators and statistics of common.py.
"""
from __future__ import annotations

import sys
from collections import Counter
from typing import Tuple

import common as C

Obj = Tuple[Tuple[int, ...], ...]


def magog_to_w(X) -> Obj:
    return tuple(tuple(i + 2 - v for i, v in enumerate(row)) for row in X)


def w_to_magog(R) -> Obj:
    return tuple(tuple(i + 2 - v for i, v in enumerate(row)) for row in R)


def gog_to_w(X) -> Obj:
    return tuple(tuple(r) for r in X)


def w_to_gog(R) -> Obj:
    return tuple(tuple(r) for r in R)


def in_W(R, n, k) -> bool:
    if len(R) != k:
        return False
    for r in range(k):
        row = R[r]
        if len(row) != n - r or row[0] != 1:
            return False
        for i, v in enumerate(row):
            if not (1 <= v <= i + 1):
                return False
    for r in range(k - 1):
        up, lo = R[r], R[r + 1]
        for i in range(n - r - 1):
            if up[i] > lo[i]:
                return False
            if up[i + 1] > lo[i] + 1:
                return False
    return True


def is_gog_w(R, n, k) -> bool:
    return in_W(R, n, k) and all(row[i + 1] >= row[i] for row in R for i in range(len(row) - 1))


def is_mo_w(R, n, k) -> bool:
    return in_W(R, n, k) and all(row[i + 1] <= row[i] + 1 for row in R for i in range(len(row) - 1))


def st_w(R) -> Tuple[int, int]:
    last, first = R[-1], R[0]
    return (sum(1 for i, v in enumerate(last) if v == i + 1), sum(1 for v in first if v == 1))


def gen_gog_w(n, k):
    for X in C.gen('G', n, k):
        yield gog_to_w(X)


def gen_mo_w(n, k):
    for X in C.gen('M', n, k):
        yield magog_to_w(X)


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    for k in range(1, K + 1):
        for n in range(k, N + 1):
            G = set()
            for X in C.gen('G', n, k):
                R = gog_to_w(X)
                assert is_gog_w(R, n, k) and st_w(R) == C.st('G', X)
                G.add(R)
            M = set()
            for X in C.gen('M', n, k):
                R = magog_to_w(X)
                assert is_mo_w(R, n, k) and st_w(R) == C.st('M', X) and w_to_magog(R) == X
                M.add(R)
            I = G & M
            dG = Counter(st_w(R) for R in G - M)
            dM = Counter(st_w(R) for R in M - G)
            print(f"k={k} n={n} |Gog|={len(G)} |Mo|={len(M)} |Gog&Mo|={len(I)} "
                  f"|Gog\\Mo|={len(G - M)}  (s,t) of differences equal: {dG == dM}", flush=True)
