#!/usr/bin/env python3
"""P06 foundation: exact Gog / Magog triangles and (n, k) trapezoids.

Primary definitions (quoted conventions; see src/p06/README.md for the full reconciliation):

  Zeilberger, "Proof of the alternating sign matrix conjecture", Electron. J. Combin. 3(2)
  (1996) R13, arXiv:math/9407211.  Introduction and Acts I / II:

  * n-Gog triangle (= monotone triangle): a_{i,j}, 1 <= i <= n, 1 <= j <= n-i+1, positive
    integers, a_{i,j} < a_{i,j+1}, a_{i,j} <= a_{i+1,j} <= a_{i,j+1}, a_{1,j} = j.
  * n x k Gog trapezoid (Act II): d_{i,j}, 1 <= i <= n, 1 <= j <= min(k, n+1-i), with
      (i) d_{i,j} < d_{i,j+1}  (ii) d_{i,j} <= d_{i+1,j}  (iii) d_{i,j} >= d_{i+1,j-1}
      (iv) d_{1,j} = j         (v) d_{i,k} <= i+k-1.
    (Introduction: "the creatures obtained by chopping off all entries with j > k" of an
    n-Gog triangle.)
  * n-Magog triangle: c_{i,j}, 1 <= i <= n, 1 <= j <= n-i+1, with
      (i) 1 <= c_{i,j} <= j   (ii) c_{i,j} >= c_{i+1,j}   (iii) c_{i,j} <= c_{i,j+1}.
  * n x k Magog trapezoid: the same conditions, rows 1 <= i <= k only.
  * Lemma 1 (conjectured by Mills-Robbins-Rumsey 1986, proved by Zeilberger): for
    n >= k >= 1, #(n x k Gog trapezoids) = #(n x k Magog trapezoids).
    Zeilberger's worked example: 387 = #(5 x 3 Gog) = #(5 x 3 Magog).

We write (n, k) for Zeilberger's "n x k" (Bettinelli and Biane-Cheballah write (n, k)).

ENCODING (canonical, immutable, hashable):
  Gog (n, k) trapezoid   : tuple of n rows; row i (i = 1..n) is the tuple
                           (d_{i,1}, ..., d_{i,L_i}), L_i = min(k, n+1-i).
  Magog (n, k) trapezoid : tuple of k rows; row i (i = 1..k) is the tuple
                           (c_{i,1}, ..., c_{i,n+1-i}).
  Triangles are the case k = n of the same encodings (Gog: row 1 = (1, ..., n)).
  Entries are Python ints (bool rejected).  The *flat* encoding is the row-major
  concatenation; the *packed* encoding is bytes(flat) (all entries are in 1..n <= 255).
  The JSON encoding is the list-of-lists form of the canonical tuple.
  All generators yield objects in increasing lexicographic order of the flat encoding.

Independent code paths (used by the tests and the count tables):
  is_*            definition-level validators, written directly from the conditions above;
  iter_*          enumerators: DFS over whole rows (successor rows built cell by cell);
  count_*_dp      counters: cell-by-cell frontier transfer (Gog: row sweep; Magog: column
                  sweep), exact Python integers, no enumeration;
  count_*_ct      Zeilberger's constant-term formulas (GogTotal) / (MagogTotal), evaluated as
                  truncated multivariate power series (reconstruction documented below);
  brute force     (tests only) all arrays of the right shape with entries 1..n, filtered by
                  the validator;
  projections     (tests only) distinct first-k-columns (Gog) / first-k-rows (Magog) of the
                  enumerated triangles;
  closed forms    A005130 (product formula and OEIS data) for k = n, Catalan numbers for
                  k = 1, OEIS A006947 for k = 2.

Bijection certificates: JSONL, format "p06-gogmagog-bijection-v1" (see write_certificate /
check_certificate and src/p06/README.md).

CLI (run from the repository root):
  python3 src/p06/gogmagog.py counts --nmax 20 --enum-limit 20000000 --ct-kmax 4 \
          --out results/P06/counts
  python3 src/p06/gogmagog.py check-cert FILE [--enumerate] [--forward MOD:FUNC]
                                             [--inverse MOD:FUNC]
  python3 src/p06/gogmagog.py dump gog|magog N K        (JSONL of all objects)
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import math
import os
import platform
import sys
import time
from typing import Callable, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

Row = Tuple[int, ...]
Obj = Tuple[Row, ...]

FAMILIES = ("gog", "magog")
CERT_FORMAT = "p06-gogmagog-bijection-v1"


# --------------------------------------------------------------------------------------
# Shapes
# --------------------------------------------------------------------------------------

def _check_nk(n: int, k: int) -> None:
    if not (isinstance(n, int) and isinstance(k, int)) or isinstance(n, bool) or isinstance(k, bool):
        raise TypeError("n and k must be ints")
    if not (1 <= k <= n):
        raise ValueError(f"need 1 <= k <= n, got n={n}, k={k}")
    if n > 255:
        raise ValueError("n > 255 not supported by the packed encoding")


def gog_shape(n: int, k: int) -> Tuple[int, ...]:
    """Row lengths of an (n, k) Gog trapezoid: L_i = min(k, n+1-i), i = 1..n."""
    _check_nk(n, k)
    return tuple(min(k, n + 1 - i) for i in range(1, n + 1))


def magog_shape(n: int, k: int) -> Tuple[int, ...]:
    """Row lengths of an (n, k) Magog trapezoid: n+1-i, i = 1..k."""
    _check_nk(n, k)
    return tuple(n + 1 - i for i in range(1, k + 1))


def shape(family: str, n: int, k: int) -> Tuple[int, ...]:
    if family == "gog":
        return gog_shape(n, k)
    if family == "magog":
        return magog_shape(n, k)
    raise ValueError(f"unknown family {family!r}")


def num_cells(family: str, n: int, k: int) -> int:
    return sum(shape(family, n, k))


# --------------------------------------------------------------------------------------
# Definition-level validators (independent of the generators and counters)
# --------------------------------------------------------------------------------------

def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _shape_errors(x, lengths: Sequence[int]) -> List[str]:
    if not isinstance(x, (tuple, list)):
        return ["object is not a tuple/list of rows"]
    if len(x) != len(lengths):
        return [f"expected {len(lengths)} rows, got {len(x)}"]
    errs = []
    for i, (row, L) in enumerate(zip(x, lengths), start=1):
        if not isinstance(row, (tuple, list)):
            errs.append(f"row {i} is not a tuple/list")
            continue
        if len(row) != L:
            errs.append(f"row {i}: expected length {L}, got {len(row)}")
            continue
        for j, v in enumerate(row, start=1):
            if not _is_int(v):
                errs.append(f"entry ({i},{j}) = {v!r} is not an int")
    return errs


def gog_trapezoid_errors(x, n: int, k: int) -> List[str]:
    """All violated conditions of Zeilberger's Act II definition (empty list = valid)."""
    L = gog_shape(n, k)
    errs = _shape_errors(x, L)
    if errs:
        return errs

    def d(i, j):  # 1-based access
        return x[i - 1][j - 1]

    for i in range(1, n + 1):
        Li = L[i - 1]
        for j in range(1, Li + 1):
            if d(i, j) < 1:
                errs.append(f"positivity: d[{i},{j}] = {d(i, j)} < 1")
        # (i) rows strictly increasing
        for j in range(1, Li):
            if not d(i, j) < d(i, j + 1):
                errs.append(f"(i) d[{i},{j}] < d[{i},{j + 1}] fails")
        if i < n:
            Ln = L[i]
            # (ii) d_{i,j} <= d_{i+1,j} whenever both exist
            for j in range(1, min(Li, Ln) + 1):
                if not d(i, j) <= d(i + 1, j):
                    errs.append(f"(ii) d[{i},{j}] <= d[{i + 1},{j}] fails")
            # (iii) d_{i,j} >= d_{i+1,j-1} whenever both exist
            for j in range(2, Li + 1):
                if j - 1 <= Ln and not d(i, j) >= d(i + 1, j - 1):
                    errs.append(f"(iii) d[{i},{j}] >= d[{i + 1},{j - 1}] fails")
        # (v) d_{i,k} <= i + k - 1 whenever d_{i,k} exists
        if Li == k and not d(i, k) <= i + k - 1:
            errs.append(f"(v) d[{i},{k}] <= {i + k - 1} fails")
    # (iv) first row is 1..k
    for j in range(1, k + 1):
        if d(1, j) != j:
            errs.append(f"(iv) d[1,{j}] = {d(1, j)} != {j}")
    return errs


def magog_trapezoid_errors(x, n: int, k: int) -> List[str]:
    """All violated conditions of Zeilberger's Magog definition (empty list = valid)."""
    M = magog_shape(n, k)
    errs = _shape_errors(x, M)
    if errs:
        return errs

    def c(i, j):
        return x[i - 1][j - 1]

    for i in range(1, k + 1):
        Mi = M[i - 1]
        for j in range(1, Mi + 1):
            # (i) 1 <= c_{i,j} <= j
            if not (1 <= c(i, j) <= j):
                errs.append(f"(i) 1 <= c[{i},{j}] = {c(i, j)} <= {j} fails")
        # (iii) rows weakly increasing
        for j in range(1, Mi):
            if not c(i, j) <= c(i, j + 1):
                errs.append(f"(iii) c[{i},{j}] <= c[{i},{j + 1}] fails")
        # (ii) columns weakly decreasing downwards
        if i < k:
            for j in range(1, M[i] + 1):
                if not c(i, j) >= c(i + 1, j):
                    errs.append(f"(ii) c[{i},{j}] >= c[{i + 1},{j}] fails")
    return errs


def is_gog_trapezoid(x, n: int, k: int) -> bool:
    return not gog_trapezoid_errors(x, n, k)


def is_magog_trapezoid(x, n: int, k: int) -> bool:
    return not magog_trapezoid_errors(x, n, k)


def gog_triangle_errors(x, n: int) -> List[str]:
    """Monotone-triangle definition from Zeilberger's introduction (written separately from
    the trapezoid validator): a_{i,j} < a_{i,j+1}, a_{i,j} <= a_{i+1,j} <= a_{i,j+1},
    a_{1,j} = j, positive integers."""
    L = tuple(n + 1 - i for i in range(1, n + 1))
    errs = _shape_errors(x, L)
    if errs:
        return errs
    for i in range(n):
        row = x[i]
        if any(v < 1 for v in row):
            errs.append(f"row {i + 1}: non-positive entry")
        if any(row[j] >= row[j + 1] for j in range(len(row) - 1)):
            errs.append(f"row {i + 1}: not strictly increasing")
        if i + 1 < n:
            nxt = x[i + 1]
            for j in range(len(nxt)):
                if not (row[j] <= nxt[j] <= row[j + 1]):
                    errs.append(f"interlacing fails at a[{i + 2},{j + 1}]")
    if tuple(x[0]) != tuple(range(1, n + 1)):
        errs.append("first row is not 1..n")
    return errs


def magog_triangle_errors(x, n: int) -> List[str]:
    return magog_trapezoid_errors(x, n, n)


def is_gog_triangle(x, n: int) -> bool:
    return not gog_triangle_errors(x, n)


def is_magog_triangle(x, n: int) -> bool:
    return not magog_triangle_errors(x, n)


def is_valid(family: str, x, n: int, k: int) -> bool:
    if family == "gog":
        return is_gog_trapezoid(x, n, k)
    if family == "magog":
        return is_magog_trapezoid(x, n, k)
    raise ValueError(f"unknown family {family!r}")


def errors(family: str, x, n: int, k: int) -> List[str]:
    if family == "gog":
        return gog_trapezoid_errors(x, n, k)
    if family == "magog":
        return magog_trapezoid_errors(x, n, k)
    raise ValueError(f"unknown family {family!r}")


# --------------------------------------------------------------------------------------
# Enumerators: DFS over whole rows; successor rows built cell by cell.
# Yield order = lexicographic order of the flat (row-major) encoding.
# --------------------------------------------------------------------------------------

def _gog_successor_rows(prev: Row, i: int, n: int, k: int) -> List[Row]:
    """All rows r of index i+1 (1-based) that may follow row `prev` of index i."""
    Lp = len(prev)
    Ln = min(k, n - i)  # length of row i+1
    out: List[Row] = []
    cur: List[int] = []

    def rec(j: int) -> None:  # j = 0-based position being filled
        if j == Ln:
            out.append(tuple(cur))
            return
        lo = prev[j]
        if j > 0 and cur[j - 1] + 1 > lo:
            lo = cur[j - 1] + 1
        if j + 1 < Lp:
            hi = prev[j + 1]
        else:  # only when Ln == Lp == k and j == k-1: condition (v) for row i+1
            hi = i + k
        for v in range(lo, hi + 1):
            cur.append(v)
            rec(j + 1)
            cur.pop()

    rec(0)
    return out


def iter_gog_trapezoids(n: int, k: int) -> Iterator[Obj]:
    """All (n, k) Gog trapezoids, lexicographic in the flat encoding.  Memory: the
    successor-row cache holds at most one entry per (row index, row) pair."""
    _check_nk(n, k)
    cache: Dict[Tuple[int, Row], List[Row]] = {}
    first: Row = tuple(range(1, k + 1))
    rows: List[Row] = [first]

    def succ(i: int, r: Row) -> List[Row]:
        key = (i, r)
        s = cache.get(key)
        if s is None:
            s = _gog_successor_rows(r, i, n, k)
            cache[key] = s
        return s

    if n == 1:
        yield (first,)
        return
    # explicit stack of iterators for depth n
    stack = [iter(succ(1, first))]
    while stack:
        depth = len(stack)  # we are choosing row index depth+1
        try:
            r = next(stack[-1])
        except StopIteration:
            stack.pop()
            rows.pop()
            continue
        rows.append(r)
        if depth + 1 == n:
            yield tuple(rows)
            rows.pop()
        else:
            stack.append(iter(succ(depth + 1, r)))


def _magog_first_rows(n: int) -> List[Row]:
    out: List[Row] = []
    cur: List[int] = []

    def rec(j: int) -> None:  # j = 0-based column; bound c <= j+1
        if j == n:
            out.append(tuple(cur))
            return
        lo = cur[-1] if cur else 1
        for v in range(lo, j + 2):
            cur.append(v)
            rec(j + 1)
            cur.pop()

    rec(0)
    return out


def _magog_successor_rows(prev: Row) -> List[Row]:
    """All rows r with len(r) = len(prev)-1, 1 <= r_1 <= r_2 <= ..., r_j <= prev_j."""
    m = len(prev) - 1
    out: List[Row] = []
    cur: List[int] = []

    def rec(j: int) -> None:
        if j == m:
            out.append(tuple(cur))
            return
        lo = cur[-1] if cur else 1
        for v in range(lo, prev[j] + 1):
            cur.append(v)
            rec(j + 1)
            cur.pop()

    rec(0)
    return out


def iter_magog_trapezoids(n: int, k: int) -> Iterator[Obj]:
    """All (n, k) Magog trapezoids, lexicographic in the flat encoding."""
    _check_nk(n, k)
    firsts = _magog_first_rows(n)
    if k == 1:
        for r in firsts:
            yield (r,)
        return
    cache: Dict[Row, List[Row]] = {}

    def succ(r: Row) -> List[Row]:
        s = cache.get(r)
        if s is None:
            s = _magog_successor_rows(r)
            cache[r] = s
        return s

    rows: List[Row] = []
    for f in firsts:
        rows.append(f)
        stack = [iter(succ(f))]
        while stack:
            try:
                r = next(stack[-1])
            except StopIteration:
                stack.pop()
                rows.pop()
                continue
            rows.append(r)
            if len(rows) == k:
                yield tuple(rows)
                rows.pop()
            else:
                stack.append(iter(succ(r)))
        # rows was popped back to empty by the final StopIteration


def iter_gog_triangles(n: int) -> Iterator[Obj]:
    return iter_gog_trapezoids(n, n)


def iter_magog_triangles(n: int) -> Iterator[Obj]:
    return iter_magog_trapezoids(n, n)


def iter_family(family: str, n: int, k: int) -> Iterator[Obj]:
    if family == "gog":
        return iter_gog_trapezoids(n, k)
    if family == "magog":
        return iter_magog_trapezoids(n, k)
    raise ValueError(f"unknown family {family!r}")


def count_by_enumeration(family: str, n: int, k: int) -> int:
    c = 0
    for _ in iter_family(family, n, k):
        c += 1
    return c


# --------------------------------------------------------------------------------------
# Counters: cell-by-cell frontier transfer (no enumeration, exact integers)
# --------------------------------------------------------------------------------------

def count_gog_dp(n: int, k: int) -> int:
    """Number of (n, k) Gog trapezoids.

    Row sweep.  While row i is being filled, the state is the frontier
    (d_{i,1..t}, d_{i-1,t+1..L_{i-1}}): new entries on the left, old ones on the right.
    Cell (i, t+1) takes v with
        max(d_{i-1,t+1}, d_{i,t} + 1) <= v <= d_{i-1,t+2}      (conditions ii, i, iii)
    and, when row i has length k and t+1 = k, v <= i + k - 1   (condition v).
    """
    _check_nk(n, k)
    states: Dict[Tuple[int, ...], int] = {tuple(range(1, k + 1)): 1}  # row 1, condition (iv)
    for i in range(2, n + 1):
        Lprev = min(k, n + 2 - i)
        Li = min(k, n + 1 - i)
        for t in range(Li):  # fill cell (i, t+1)
            nxt: Dict[Tuple[int, ...], int] = {}
            for st, cnt in states.items():
                lo = st[t]
                if t > 0 and st[t - 1] + 1 > lo:
                    lo = st[t - 1] + 1
                if t + 1 < Lprev:
                    hi = st[t + 1]
                else:
                    # t + 1 == Lprev can only happen when Li == Lprev == k, t = k-1
                    hi = i + k - 1
                pre = st[:t]
                post = st[t + 1:]
                for v in range(lo, hi + 1):
                    key = pre + (v,) + post
                    nxt[key] = nxt.get(key, 0) + cnt
            states = nxt
        if Li < Lprev:  # drop the old last entry
            merged: Dict[Tuple[int, ...], int] = {}
            for st, cnt in states.items():
                key = st[:Li]
                merged[key] = merged.get(key, 0) + cnt
            states = merged
    return sum(states.values())


def count_magog_dp(n: int, k: int) -> int:
    """Number of (n, k) Magog trapezoids.

    Column sweep.  Column j has height h_j = min(k, n+1-j) and entries in [1, j]
    (condition i), weakly decreasing downwards (condition ii).  While column j+1 is being
    filled, the state is (c_{1..t, j+1}, c_{t+1..h_j, j}); cell (t+1, j+1) takes v with
        c_{t+1,j} <= v <= min(j+1, c_{t,j+1})       (conditions iii, i, ii).
    """
    _check_nk(n, k)
    h1 = min(k, n)
    states: Dict[Tuple[int, ...], int] = {tuple([1] * h1): 1}  # column 1: all ones
    for j in range(1, n):  # build column j+1 from column j
        hj = min(k, n + 1 - j)
        hn = min(k, n - j)
        for t in range(hn):
            nxt: Dict[Tuple[int, ...], int] = {}
            for st, cnt in states.items():
                lo = st[t]
                hi = j + 1
                if t > 0 and st[t - 1] < hi:
                    hi = st[t - 1]
                pre = st[:t]
                post = st[t + 1:]
                for v in range(lo, hi + 1):
                    key = pre + (v,) + post
                    nxt[key] = nxt.get(key, 0) + cnt
            states = nxt
        if hn < hj:
            merged: Dict[Tuple[int, ...], int] = {}
            for st, cnt in states.items():
                key = st[:hn]
                merged[key] = merged.get(key, 0) + cnt
            states = merged
    return sum(states.values())


# --------------------------------------------------------------------------------------
# Constant-term formulas (Zeilberger 1996, Sublemmas 1.1 and 1.2) -- a third, formula-based
# count, sharing nothing with the DPs or the enumerators.
#
# The arXiv text extraction of the formulas is garbled; they were reconstructed as below,
# with xbar_i := 1 - x_i (the reflection of the hyperoctahedral group W(B_k) that Delta_k
# and Phi_k are (anti)symmetric under), and "CT" of a quotient by monomials read as a
# coefficient extraction in formal power series:
#
#   (MagogTotal)  b_k(n) = [prod_i x_i^{n+k-i-1}]  Delta_k(x) prod_i (1-x_i)^{-(n+k+1)}
#                                                   prod_{i<j} (1 - x_i x_j)^{-1},
#       Delta_k(x) = prod_i (1 - 2x_i) prod_{i<j} (x_j - x_i)(x_j + x_i - 1);
#   (GogTotal)    m_k(n) = [prod_i x_i^n]  Phi_k(x) prod_i (1-x_i)^{-(n+i+1)}
#                                          prod_{i<j} (1 - x_i x_j)^{-1} (1 - xbar_i x_j)^{-1},
#       Phi_k(x) = (-1)^k sum_{g in W(B_k)} sgn(g) g[ prod_i xbar_i^{k-i} x_i^k
#                                          prod_{i<j} (1 - x_i xbar_j)(1 - xbar_i xbar_j) ].
#
# The reconstruction is confirmed by exact agreement with count_*_dp (tests; count tables).
# --------------------------------------------------------------------------------------

def _ax(k: int, axis: int, s: slice) -> tuple:
    idx = [slice(None)] * k
    idx[axis] = s
    return tuple(idx)


def _shift(F, axis: int, t: int = 1):
    """Multiply a truncated multivariate series (numpy object array) by x_axis^t."""
    import numpy as np
    G = np.zeros(F.shape, dtype=object)
    L = F.shape[axis]
    if t < L:
        G[_ax(F.ndim, axis, slice(t, None))] = F[_ax(F.ndim, axis, slice(0, L - t))]
    return G


def _times_inv_one_minus_power(F, axis: int, m: int):
    """Multiply by (1 - x_axis)^(-m) (truncated)."""
    import numpy as np
    G = np.zeros(F.shape, dtype=object)
    L = F.shape[axis]
    for t in range(L):
        c = math.comb(m - 1 + t, t)
        G[_ax(F.ndim, axis, slice(t, None))] += c * F[_ax(F.ndim, axis, slice(0, L - t))]
    return G


def _times_inv_one_minus_xixj(F, i: int, j: int):
    """Multiply by (1 - x_i x_j)^(-1) (truncated)."""
    G = F.copy()
    H = F
    for _ in range(1, min(F.shape[i], F.shape[j])):
        H = _shift(_shift(H, i, 1), j, 1)
        G = G + H
    return G


def _times_inv_one_minus_xbari_xj(F, i: int, j: int):
    """Multiply by (1 - (1 - x_i) x_j)^(-1): solve G = F + x_j (G - x_i G) slice by slice."""
    import numpy as np
    k = F.ndim
    G = np.zeros(F.shape, dtype=object)
    ii = i - (1 if i > j else 0)  # axis of x_i inside a slice with axis j removed
    for t in range(F.shape[j]):
        cur = F[_ax(k, j, t)].copy()
        if t > 0:
            prev = G[_ax(k, j, t - 1)]
            cur = cur + prev - _shift(prev, ii, 1)
        G[_ax(k, j, t)] = cur
    return G


def count_magog_ct(n: int, k: int) -> int:
    """#(n, k) Magog trapezoids from Zeilberger's (MagogTotal) constant-term formula."""
    import numpy as np
    _check_nk(n, k)
    d = [n + k - i - 1 for i in range(1, k + 1)]
    F = np.zeros(tuple(x + 1 for x in d), dtype=object)
    F[(0,) * k] = 1
    for ax in range(k):
        F = _times_inv_one_minus_power(F, ax, n + k + 1)
    for i in range(k):
        for j in range(i + 1, k):
            F = _times_inv_one_minus_xixj(F, i, j)
    for i in range(k):
        F = F - 2 * _shift(F, i, 1)
    for i in range(k):
        for j in range(i + 1, k):
            # (x_j - x_i)(x_j + x_i - 1) = x_j^2 - x_i^2 - x_j + x_i
            F = _shift(F, j, 2) - _shift(F, i, 2) - _shift(F, j, 1) + _shift(F, i, 1)
    return int(F[tuple(d)])


def _reflect(F, axis: int):
    """p(x) -> p(1 - x) in the variable of `axis` (dense polynomial, object array)."""
    import numpy as np
    k = F.ndim
    L = F.shape[axis]
    G = np.zeros(F.shape, dtype=object)
    for a in range(L):
        Fa = F[_ax(k, axis, a)]
        for m in range(a + 1):
            G[_ax(k, axis, m)] = G[_ax(k, axis, m)] + (math.comb(a, m) * (-1) ** m) * Fa
    return G


def _perm_sign(p: Sequence[int]) -> int:
    p = list(p)
    sgn = 1
    for i in range(len(p)):
        while p[i] != i:
            j = p[i]
            p[i], p[j] = p[j], p[i]
            sgn = -sgn
    return sgn


_PHI_CACHE: Dict[int, object] = {}


def gog_phi_polynomial(k: int):
    """Zeilberger's Phi_k (eq. (Gog1)) as a dense numpy object array of coefficients,
    shape (4k-2,)*k, entry [a_1..a_k] = coefficient of x_1^a_1 ... x_k^a_k."""
    import itertools
    import numpy as np
    if k in _PHI_CACHE:
        return _PHI_CACHE[k]
    D = 4 * k - 3
    B = np.zeros((D + 1,) * k, dtype=object)
    B[(0,) * k] = 1
    for i in range(k):  # xbar_i^{k-i} x_i^k   (i is 0-based here: exponent k-(i+1))
        B = _shift(B, i, k)
        for _ in range(k - (i + 1)):
            B = B - _shift(B, i, 1)
    for i in range(k):
        for j in range(i + 1, k):
            # (1 - x_i xbar_j) = 1 - x_i + x_i x_j
            B = B - _shift(B, i, 1) + _shift(_shift(B, i, 1), j, 1)
            # (1 - xbar_i xbar_j) = x_i + x_j - x_i x_j
            B = _shift(B, i, 1) + _shift(B, j, 1) - _shift(_shift(B, i, 1), j, 1)
    total = np.zeros(B.shape, dtype=object)
    for p in itertools.permutations(range(k)):
        inv = [0] * k
        for a, b in enumerate(p):
            inv[b] = a
        for eps in itertools.product((0, 1), repeat=k):
            G = B
            for a in range(k):
                if eps[a]:
                    G = _reflect(G, a)
            # z_a = x_{p(a)}: the exponent of x_a moves to x_{p(a)}
            G = np.transpose(G, axes=inv)
            total = total + (_perm_sign(p) * (-1) ** sum(eps)) * G
    total = ((-1) ** k) * total
    _PHI_CACHE[k] = total
    return total


def count_gog_ct(n: int, k: int) -> int:
    """#(n, k) Gog trapezoids from Zeilberger's (GogTotal) constant-term formula.
    Cost grows like (2k)^k k! 2^k; practical for k <= 4."""
    import numpy as np
    _check_nk(n, k)
    P = gog_phi_polynomial(k)
    F = np.zeros((n + 1,) * k, dtype=object)
    m = min(n + 1, P.shape[0])
    F[tuple(slice(0, m) for _ in range(k))] = P[tuple(slice(0, m) for _ in range(k))]
    for ax in range(k):
        F = _times_inv_one_minus_power(F, ax, n + (ax + 1) + 1)
    for i in range(k):
        for j in range(i + 1, k):
            F = _times_inv_one_minus_xixj(F, i, j)
            F = _times_inv_one_minus_xbari_xj(F, i, j)
    return int(F[(n,) * k])


def count_dp(family: str, n: int, k: int) -> int:
    if family == "gog":
        return count_gog_dp(n, k)
    if family == "magog":
        return count_magog_dp(n, k)
    raise ValueError(f"unknown family {family!r}")


def a005130(n: int) -> int:
    """Number of n x n alternating sign matrices: prod_{i=0}^{n-1} (3i+1)!/(n+i)!."""
    num = 1
    den = 1
    for i in range(n):
        num *= math.factorial(3 * i + 1)
        den *= math.factorial(n + i)
    q, r = divmod(num, den)
    assert r == 0
    return q


def catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


# OEIS A006947 "Two-rowed truncated monotone triangles" (references: Mills-Robbins-Rumsey
# 1986; Zeilberger 1996), offset 1.  The 20 terms of its data section (%S/%T/%U lines,
# fetched from https://oeis.org/A006947 on 2026-09-26) are stored below; they match
# #(n, 2) trapezoids for n = 2..21, i.e. A006947(m) = #(m+1, 2).
A006947 = (2, 7, 35, 219, 1594, 12935, 113945, 1070324, 10586856, 109259633, 1168384157,
           12877168147, 145656436074, 1685157199175, 19886174611045, 238819338399054,
           2913166800256664, 36036122671902718, 451429953643336590, 5720172601392931006)


# OEIS A005130 (Robbins numbers), offset 0: data section fetched from https://oeis.org/A005130
# on 2026-09-26; A005130_OEIS[n] = number of n x n ASMs = number of n-Gog triangles.
A005130_OEIS = (1, 1, 2, 7, 42, 429, 7436, 218348, 10850216, 911835460, 129534272700,
                31095744852375, 12611311859677500, 8639383518297652500,
                9995541355448167482000, 19529076234661277104897200,
                64427185703425689356896743840, 358869201916137601447486156417296)


def a006947_n2(n: int) -> Optional[int]:
    """Published #(n, 2) trapezoids from OEIS A006947, or None outside the stored range."""
    m = n - 1
    if 1 <= m <= len(A006947):
        return A006947[m - 1]
    return None


# --------------------------------------------------------------------------------------
# Encodings
# --------------------------------------------------------------------------------------

def flatten(x: Obj) -> Tuple[int, ...]:
    return tuple(v for row in x for v in row)


def unflatten(flat: Sequence[int], lengths: Sequence[int]) -> Obj:
    if len(flat) != sum(lengths):
        raise ValueError("flat length does not match shape")
    out = []
    p = 0
    for L in lengths:
        out.append(tuple(int(v) for v in flat[p:p + L]))
        p += L
    return tuple(out)


def pack(x: Obj) -> bytes:
    """Packed encoding: bytes of the flat encoding (entries must lie in 0..255)."""
    return bytes(flatten(x))


def unpack(family: str, b: bytes, n: int, k: int) -> Obj:
    return unflatten(list(b), shape(family, n, k))


def packed_array(family: str, n: int, k: int):
    """All objects of a family as a numpy uint8 array of shape (count, cells), one packed
    object per row, in enumeration (= lexicographic) order.  Memory: count * cells bytes."""
    import numpy as np
    width = num_cells(family, n, k)
    buf = bytearray()
    for x in iter_family(family, n, k):
        buf += pack(x)
    return np.frombuffer(bytes(buf), dtype=np.uint8).reshape(-1, width)


def rank_in_array(arr, x: Obj) -> int:
    """Lexicographic rank of x in a sorted packed_array (binary search); -1 if absent."""
    key = pack(x)
    lo, hi = 0, arr.shape[0]
    while lo < hi:
        mid = (lo + hi) // 2
        if bytes(arr[mid]) < key:
            lo = mid + 1
        else:
            hi = mid
    if lo < arr.shape[0] and bytes(arr[lo]) == key:
        return lo
    return -1


def canonical(x) -> Obj:
    """Convert a list-of-lists (e.g. parsed JSON) to the canonical tuple-of-tuples."""
    return tuple(tuple(row) for row in x)


def to_json(x: Obj) -> list:
    return [list(row) for row in x]


def format_obj(x: Obj) -> str:
    return "\n".join(" ".join(str(v) for v in row) for row in x)


# --------------------------------------------------------------------------------------
# Triangles <-> trapezoids, conversions
# --------------------------------------------------------------------------------------

def gog_truncate(tri: Obj, k: int) -> Obj:
    """First k columns of a Gog triangle (Zeilberger's chopping)."""
    return tuple(tuple(row[:k]) for row in tri)


def magog_truncate(tri: Obj, k: int) -> Obj:
    """First k rows of a Magog triangle."""
    return tuple(tuple(r) for r in tri[:k])


def gog_min_completion(x: Obj, n: int, k: int) -> Obj:
    """Smallest Gog triangle whose first k columns are x.

    Biane-Cheballah (arXiv:1209.4799, Prop. 2.5(2)) give, for a left trapezoid in their
    coordinates (which are Zeilberger's first k columns, rows read bottom-up):
        X_{i,j} = max(X_{i,k} + j - k, X_{i-1,k} + j - k - 1, ..., X_{i-j+k,k}),  j >= k.
    In Zeilberger's coordinates (row r = n+1-i, same column j) this reads
        a_{r,j} = max_{t = 0..j-k} (a_{r+t,k} + (j - k) - t).
    Raises ValueError if x is not an (n, k) Gog trapezoid.
    """
    if not is_gog_trapezoid(x, n, k):
        raise ValueError("not an (n, k) Gog trapezoid")
    rows = []
    for r in range(1, n + 1):
        length = n + 1 - r
        row = list(x[r - 1])
        for j in range(k + 1, length + 1):
            row.append(max(x[r + t - 1][k - 1] + (j - k) - t for t in range(0, j - k + 1)))
        rows.append(tuple(row))
    return tuple(rows)


def magog_min_completion(x: Obj, n: int, k: int) -> Obj:
    """Smallest Magog triangle whose first k rows are x: rows k+1..n are all ones."""
    if not is_magog_trapezoid(x, n, k):
        raise ValueError("not an (n, k) Magog trapezoid")
    return tuple(x) + tuple(tuple([1] * (n + 1 - i)) for i in range(k + 1, n + 1))


def gog_left_to_right(x: Obj, n: int) -> Obj:
    """Biane-Cheballah involution (their eq. (8)) X~_{i,j} = n+1 - X_{i,i+1-j}, in Zeilberger's
    row order: row r of the result is (n+1-v for v in reversed(row r)).  It maps the first k
    columns of a Gog triangle (Zeilberger / BC-left trapezoid) to the last k entries of each
    row of the image triangle (BC right trapezoid: the k rightmost SW-NE diagonals).  It is
    an involution on rows of any length; applied to a whole triangle it is the vertical
    symmetry of the associated ASM."""
    return tuple(tuple(n + 1 - v for v in reversed(row)) for row in x)


def magog_to_gt(x: Obj, n: int, k: int) -> Dict[Tuple[int, int], int]:
    """Magog trapezoid -> the k rightmost SW-NE diagonals of a Biane-Cheballah
    Gelfand-Tsetlin triangle X_{i,j} (n >= i >= j >= 1): X_{j+i-1, j} = c_{i,j}.  Returned
    as a dict {(i, j): value} in BC indices."""
    out = {}
    for i in range(1, k + 1):
        for j in range(1, n + 2 - i):
            out[(j + i - 1, j)] = x[i - 1][j - 1]
    return out


# --------------------------------------------------------------------------------------
# Bijection certificates
# --------------------------------------------------------------------------------------
#
# JSONL.  Line 1 (header):
#   {"format": "p06-gogmagog-bijection-v1", "n": N, "k": K, "count": C,
#    "direction": "gog->magog", "map": "<free text name>", ...optional metadata}
# Then exactly C lines, one per pair:
#   {"gog": [[...], ...], "magog": [[...], ...]}
# The objects use the canonical encodings above (JSON lists of rows).  The certificate
# claims that the pairs are the graph of a bijection Gog(n,k) -> Magog(n,k).

def write_certificate(path: str, n: int, k: int, pairs: Iterable[Tuple[Obj, Obj]],
                      map_name: str, meta: Optional[dict] = None) -> dict:
    """Write pairs (gog, magog) as a certificate; returns {"count", "sha256"}."""
    pairs = list(pairs)
    header = {"format": CERT_FORMAT, "n": n, "k": k, "count": len(pairs),
              "direction": "gog->magog", "map": map_name}
    if meta:
        for key, val in meta.items():
            if key not in header:
                header[key] = val
    h = hashlib.sha256()
    with open(path, "w", encoding="utf-8") as f:
        line = json.dumps(header, sort_keys=True) + "\n"
        f.write(line)
        h.update(line.encode())
        for g, m in pairs:
            line = json.dumps({"gog": to_json(g), "magog": to_json(m)}, separators=(",", ":")) + "\n"
            f.write(line)
            h.update(line.encode())
    return {"count": len(pairs), "sha256": h.hexdigest()}


def _load_callable(spec: Optional[str]) -> Optional[Callable]:
    """'module:function' or 'path/to/file.py:function'."""
    if spec is None:
        return None
    mod, _, fn = spec.rpartition(":")
    if not mod or not fn:
        raise ValueError(f"callable spec must be MODULE:FUNC, got {spec!r}")
    if mod.endswith(".py"):
        s = importlib.util.spec_from_file_location("_p06_cert_callable", mod)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
    else:
        m = importlib.import_module(mod)
    return getattr(m, fn)


def check_certificate(path: str, forward: Optional[Callable] = None,
                      inverse: Optional[Callable] = None, enumerate_sets: bool = False,
                      max_errors: int = 20) -> dict:
    """Check a bijection certificate.  Returns a report dict with "ok": bool.

    Checks, in order:
      1. header format / n / k / count; exactly `count` pair lines;
      2. every gog side satisfies the Gog definition, every magog side the Magog definition
         (definition-level validators, independent of generators and counters);
      3. no gog appears twice and no magog appears twice (sorting of packed encodings);
      4. count == count_gog_dp(n,k) == count_magog_dp(n,k).  With 2 and 3 this proves that
         the pairs are the graph of a bijection between the full sets;
      5. (enumerate_sets) the sorted gog column equals the enumerated Gog set and the sorted
         magog column equals the enumerated Magog set (independent of step 4's counters);
      6. (forward) forward(n, k, gog) == magog for every pair;
         (inverse) inverse(n, k, magog) == gog for every pair, i.e. inverse o map = id on
         Gog(n,k); together with 3-4 this also gives map o inverse = id on Magog(n,k).
         The hooks are evaluated twice, in certificate order and then in reverse order, and
         must agree both times: a hook whose output depends on its call history (greedy
         collision repair, an iterator over an enumeration) would otherwise reproduce a
         certificate written in the same order without being a function of its argument.
    """
    report = {"path": path, "ok": False, "errors": []}
    errs: List[str] = report["errors"]
    h = hashlib.sha256()
    gpacked = bytearray()
    mpacked = bytearray()
    npairs = 0
    nlines = 0
    header = None
    n = k = count = None
    gcells = mcells = 0
    t0 = time.time()
    with open(path, "rb") as f:
        for lineno, ln in enumerate(f, start=1):
            h.update(ln)
            if header is None:
                try:
                    header = json.loads(ln)
                except json.JSONDecodeError as e:
                    errs.append(f"header is not JSON: {e}")
                    return report
                if not isinstance(header, dict) or header.get("format") != CERT_FORMAT:
                    errs.append(f"header format must be {CERT_FORMAT!r}")
                    return report
                n, k, count = header.get("n"), header.get("k"), header.get("count")
                if not all(_is_int(v) for v in (n, k, count)) or not (1 <= k <= n <= 255):
                    errs.append("header n/k/count invalid")
                    return report
                if header.get("direction") != "gog->magog":
                    errs.append("header direction must be 'gog->magog'")
                    return report
                report.update(n=n, k=k, count=count)
                gcells = num_cells("gog", n, k)
                mcells = num_cells("magog", n, k)
                continue
            if not ln.strip():
                continue
            nlines += 1
            if len(errs) >= max_errors:
                continue  # keep hashing / counting lines, stop recording errors
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError as e:
                errs.append(f"line {lineno}: not JSON ({e})")
                continue
            if not isinstance(rec, dict) or set(rec) != {"gog", "magog"}:
                errs.append(f"line {lineno}: record must have exactly keys 'gog' and 'magog'")
                continue
            g, m = rec["gog"], rec["magog"]
            ge = gog_trapezoid_errors(g, n, k)
            me = magog_trapezoid_errors(m, n, k)
            if ge:
                errs.append(f"line {lineno}: invalid Gog: {ge[0]}")
            if me:
                errs.append(f"line {lineno}: invalid Magog: {me[0]}")
            if ge or me:
                continue
            g = canonical(g)
            m = canonical(m)
            if forward is not None:
                try:
                    if canonical(forward(n, k, g)) != m:
                        errs.append(f"line {lineno}: forward map disagrees with the certificate")
                except Exception as e:  # a crashing map is a failed check, not a crash
                    errs.append(f"line {lineno}: forward map raised {type(e).__name__}: {e}")
            if inverse is not None:
                try:
                    if canonical(inverse(n, k, m)) != g:
                        errs.append(f"line {lineno}: inverse(magog) != gog")
                except Exception as e:
                    errs.append(f"line {lineno}: inverse map raised {type(e).__name__}: {e}")
            gpacked += pack(g)
            mpacked += pack(m)
            npairs += 1
    report["sha256"] = h.hexdigest()
    if header is None:
        errs.append("empty file")
        return report
    if nlines != count:
        errs.append(f"header count {count} != number of pair lines {nlines}")
    report["valid_pairs"] = npairs
    report["validate_seconds"] = round(time.time() - t0, 3)
    if errs:
        return report

    import numpy as np  # only needed for the duplicate / set-equality checks

    def sorted_unique_rows(buf: bytearray, width: int):
        a = np.frombuffer(bytes(buf), dtype=np.uint8).reshape(-1, width)
        return np.unique(a, axis=0)  # lexicographically sorted distinct rows

    gs = sorted_unique_rows(gpacked, gcells)
    ms = sorted_unique_rows(mpacked, mcells)
    report["distinct_gog"] = int(gs.shape[0])
    report["distinct_magog"] = int(ms.shape[0])
    if gs.shape[0] != npairs:
        errs.append(f"{npairs - gs.shape[0]} repeated Gog trapezoid(s): not the graph of a function")
    if ms.shape[0] != npairs:
        errs.append(f"{npairs - ms.shape[0]} repeated Magog trapezoid(s): map not injective")
    t1 = time.time()
    cg = count_gog_dp(n, k)
    cm = count_magog_dp(n, k)
    report["count_gog_dp"] = cg
    report["count_magog_dp"] = cm
    report["dp_seconds"] = round(time.time() - t1, 3)
    if cg != cm:
        errs.append(f"DP counts differ: Gog {cg} vs Magog {cm} (contradicts Zeilberger)")
    if npairs != cg:
        errs.append(f"{npairs} pairs but |Gog({n},{k})| = {cg}: not surjective / not total")
    if npairs != cm:
        errs.append(f"{npairs} pairs but |Magog({n},{k})| = {cm}: not surjective onto Magog")
    if enumerate_sets and not errs:
        t2 = time.time()
        eg = bytearray()
        for x in iter_gog_trapezoids(n, k):
            eg += pack(x)
        em = bytearray()
        for x in iter_magog_trapezoids(n, k):
            em += pack(x)
        egs = sorted_unique_rows(eg, gcells)
        ems = sorted_unique_rows(em, mcells)
        if egs.shape != gs.shape or not np.array_equal(egs, gs):
            errs.append("gog column != enumerated Gog set")
        if ems.shape != ms.shape or not np.array_equal(ems, ms):
            errs.append("magog column != enumerated Magog set")
        report["enumerate_seconds"] = round(time.time() - t2, 3)
        report["enumerated"] = True
    if (forward is not None or inverse is not None) and not errs:
        # second evaluation of the hooks, in reverse certificate order (see docstring item 6)
        gshape, mshape = gog_shape(n, k), magog_shape(n, k)
        for idx in range(npairs - 1, -1, -1):
            if len(errs) >= max_errors:
                break
            g = unflatten(gpacked[idx * gcells:(idx + 1) * gcells], gshape)
            m = unflatten(mpacked[idx * mcells:(idx + 1) * mcells], mshape)
            for name, fn, arg, want in (("forward", forward, g, m), ("inverse", inverse, m, g)):
                if fn is None:
                    continue
                try:
                    same = canonical(fn(n, k, arg)) == want
                except Exception as e:
                    errs.append(f"pair {idx + 1}: {name} map raised {type(e).__name__} when re-evaluated "
                                f"in reverse order: {e}")
                    continue
                if not same:
                    errs.append(f"pair {idx + 1}: {name} map gives a different result when re-evaluated in "
                                "reverse certificate order (it must depend only on its argument)")
        report["hooks_rechecked_in_reverse_order"] = True
    report["forward_checked"] = forward is not None
    report["inverse_checked"] = inverse is not None
    report["ok"] = not errs
    return report


# --------------------------------------------------------------------------------------
# Count tables (CLI)
# --------------------------------------------------------------------------------------

def _env_info() -> dict:
    info = {"python": sys.version.split()[0], "platform": platform.platform(),
            "machine": platform.machine(), "cpu_count": os.cpu_count()}
    try:
        import subprocess
        here = os.path.dirname(os.path.abspath(__file__))
        info["git_commit"] = subprocess.run(["git", "-C", here, "rev-parse", "HEAD"],
                                            capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", here, "status", "--porcelain", "--", here],
                               capture_output=True, text=True).stdout.strip()
        info["src_p06_uncommitted"] = bool(dirty)
    except Exception:  # pragma: no cover
        pass
    return info


def build_count_table(nmax: int, enum_limit: int, ct_kmax: int = 4, log=print) -> dict:
    rows = []
    for n in range(1, nmax + 1):
        for k in range(1, n + 1):
            t = time.time()
            cg = count_gog_dp(n, k)
            tg = time.time() - t
            t = time.time()
            cm = count_magog_dp(n, k)
            tm = time.time() - t
            entry = {"n": n, "k": k, "gog_dp": cg, "magog_dp": cm, "equal": cg == cm,
                     "gog_dp_seconds": round(tg, 3), "magog_dp_seconds": round(tm, 3)}
            if k <= ct_kmax:
                t = time.time()
                entry["gog_ct"] = count_gog_ct(n, k)
                entry["gog_ct_seconds"] = round(time.time() - t, 3)
                t = time.time()
                entry["magog_ct"] = count_magog_ct(n, k)
                entry["magog_ct_seconds"] = round(time.time() - t, 3)
                entry["ct_matches_dp"] = (entry["gog_ct"] == cg and entry["magog_ct"] == cm)
            if cg <= enum_limit and cm <= enum_limit:
                t = time.time()
                eg = count_by_enumeration("gog", n, k)
                entry["gog_enum"] = eg
                entry["gog_enum_seconds"] = round(time.time() - t, 3)
                t = time.time()
                em = count_by_enumeration("magog", n, k)
                entry["magog_enum"] = em
                entry["magog_enum_seconds"] = round(time.time() - t, 3)
                entry["enum_matches_dp"] = (eg == cg and em == cm)
            if k == n:
                entry["a005130"] = a005130(n)
                entry["matches_a005130"] = (cg == cm == a005130(n))
                if n < len(A005130_OEIS):
                    entry["matches_a005130_oeis_data"] = (cg == A005130_OEIS[n])
            if k == 1:
                entry["catalan"] = catalan(n)
                entry["matches_catalan"] = (cg == cm == catalan(n))
            if k == 2 and a006947_n2(n) is not None:
                entry["oeis_a006947"] = a006947_n2(n)
                entry["matches_a006947"] = (cg == cm == a006947_n2(n))
            rows.append(entry)
            log(json.dumps(entry))
    return {"rows": rows}


def _write_tables(outdir: str, table: dict, meta: dict) -> None:
    os.makedirs(outdir, exist_ok=True)
    data = dict(meta)
    data.update(table)
    with open(os.path.join(outdir, "counts.json"), "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    rows = table["rows"]
    nmax = max(r["n"] for r in rows)
    by = {(r["n"], r["k"]): r for r in rows}
    lines = []
    lines.append("# P06 count table: (n, k) Gog and Magog trapezoids")
    lines.append("")
    lines.append("Label: `VERIFIED_FINITE_RESULT`: exact counts of both families for every (n, k) with "
                 f"1 <= k <= n <= {nmax},")
    lines.append("from two independent DPs, cross-checked as listed under *Checks*.")
    lines.append("")
    lines.append("Conventions: Zeilberger (arXiv:math/9407211) — (n, k) Gog trapezoid = first k columns of an")
    lines.append("n-monotone triangle with top row 1..n; (n, k) Magog trapezoid = first k rows of an n-Magog")
    lines.append("triangle. See `src/p06/README.md`.")
    lines.append("")
    lines.append(f"Command: `{meta['command']}`  ")
    lines.append(f"Started {meta.get('started_utc')}, finished {meta['generated_utc']}; wall-clock "
                 f"{meta['wall_seconds']} s; Python {meta['env'].get('python')}; "
                 f"{meta['env'].get('cpu_count')} shared CPUs, single process, nice 5; "
                 f"HEAD {meta['env'].get('git_commit', '?')[:12]}"
                 f"{' + uncommitted src/p06 changes' if meta['env'].get('src_p06_uncommitted') else ''}; "
                 f"sha256(gogmagog.py) = `{meta.get('src_sha256', '?')[:16]}...`.")
    lines.append("")
    mmax = min(nmax, 12)
    lines.append(f"## Common count |Gog(n,k)| = |Magog(n,k)|, n <= {mmax}")
    lines.append("")
    lines.append("Rows n, columns k. Every cell: Gog DP == Magog DP. `*` = both families also fully enumerated "
                 f"(count <= enumeration limit {meta['enum_limit']:,}); for k <= {meta.get('ct_kmax')} the value "
                 "also matches both constant-term formulas. All values up to "
                 f"n = {nmax} are in the long table below and in `counts.json`.")
    lines.append("")
    lines.append("| n \\ k | " + " | ".join(str(k) for k in range(1, mmax + 1)) + " |")
    lines.append("|---|" + "---|" * mmax)
    for n in range(1, mmax + 1):
        cells = []
        for k in range(1, mmax + 1):
            r = by.get((n, k))
            if r is None:
                cells.append("")
                continue
            val = f"{r['gog_dp']}" if r["equal"] else f"**{r['gog_dp']} != {r['magog_dp']}**"
            if r.get("enum_matches_dp"):
                val += "*"
            cells.append(val)
        lines.append(f"| {n} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## Checks")
    lines.append("")
    alleq = all(r["equal"] for r in rows)
    enum_rows = [r for r in rows if "gog_enum" in r]
    lines.append(f"* Gog DP == Magog DP for all {len(rows)} pairs (n, k), n <= {nmax}: **{alleq}** "
                 "(Zeilberger's Lemma 1).")
    ct_rows = [r for r in rows if "gog_ct" in r]
    if ct_rows:
        lines.append(f"* Zeilberger's constant-term formulas (GogTotal) and (MagogTotal) (as reconstructed in "
                     f"`count_gog_ct` / `count_magog_ct`) == DP for all {len(ct_rows)} pairs with "
                     f"k <= {max(r['k'] for r in ct_rows)}: **{all(r['ct_matches_dp'] for r in ct_rows)}**.")
    lines.append(f"* Enumeration == DP for all {len(enum_rows)} enumerated pairs: "
                 f"**{all(r['enum_matches_dp'] for r in enum_rows)}** "
                 f"({sum(r['gog_enum'] + r['magog_enum'] for r in enum_rows):,} objects enumerated; "
                 f"largest: ({max(enum_rows, key=lambda r: r['gog_enum'])['n']}, "
                 f"{max(enum_rows, key=lambda r: r['gog_enum'])['k']}) with "
                 f"{max(r['gog_enum'] for r in enum_rows):,} per family).")
    tri = [r for r in rows if r["k"] == r["n"]]
    oeis_tri = [r for r in tri if "matches_a005130_oeis_data" in r]
    lines.append(f"* k = n equals the A005130 product formula (1, 2, 7, 42, 429, 7436, 218348, ...) for n <= {nmax}: "
                 f"**{all(r['matches_a005130'] for r in tri)}**; and the OEIS A005130 data for n <= "
                 f"{max(r['n'] for r in oeis_tri) if oeis_tri else '-'}: "
                 f"**{all(r['matches_a005130_oeis_data'] for r in oeis_tri)}**.")
    k1 = [r for r in rows if r["k"] == 1]
    lines.append(f"* k = 1 equals the Catalan number C_n: **{all(r['matches_catalan'] for r in k1)}**.")
    k2 = [r for r in rows if "matches_a006947" in r]
    if k2:
        lines.append(f"* k = 2 equals OEIS A006947 (two-rowed truncated monotone triangles, MRR 1986) for "
                     f"n = {min(r['n'] for r in k2)}..{max(r['n'] for r in k2)}: "
                     f"**{all(r['matches_a006947'] for r in k2)}**.")
    if (5, 3) in by:
        lines.append(f"* (5, 3) = {by[(5, 3)]['gog_dp']} (Zeilberger's worked example: 387).")
    lines.append("")
    lines.append("## All values, with the methods that confirmed them, and timing (seconds)")
    lines.append("")
    lines.append("Methods: DP = both DPs agree (always); CT = both constant-term formulas; E = both full "
                 "enumerations; F = closed form / OEIS (A005130, Catalan, A006947).")
    lines.append("")
    lines.append("| n | k | count | methods | Gog DP | Magog DP | Gog CT | Magog CT | Gog enum | Magog enum |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        meth = ["DP"] if r["equal"] else ["DP-MISMATCH"]
        if r.get("ct_matches_dp"):
            meth.append("CT")
        if r.get("enum_matches_dp"):
            meth.append("E")
        if r.get("matches_a005130") or r.get("matches_catalan") or r.get("matches_a006947"):
            meth.append("F")
        lines.append(f"| {r['n']} | {r['k']} | {r['gog_dp']} | {'+'.join(meth)} | {r['gog_dp_seconds']} | "
                     f"{r['magog_dp_seconds']} | {r.get('gog_ct_seconds', '')} | {r.get('magog_ct_seconds', '')} | "
                     f"{r.get('gog_enum_seconds', '')} | {r.get('magog_enum_seconds', '')} |")
    lines.append("")
    with open(os.path.join(outdir, "counts.md"), "w") as f:
        f.write("\n".join(lines))


def _cmd_counts(args) -> int:
    t0 = time.time()
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    env = _env_info()  # recorded before the run
    with open(os.path.abspath(__file__), "rb") as f:
        src_sha = hashlib.sha256(f.read()).hexdigest()
    table = build_count_table(args.nmax, args.enum_limit, ct_kmax=args.ct_kmax,
                              log=lambda s: print(s, flush=True))
    meta = {
        "description": "Counts of (n,k) Gog and Magog trapezoids (Zeilberger conventions).",
        "label": "VERIFIED_FINITE_RESULT",
        "command": "python3 " + " ".join([os.path.relpath(__file__)] + sys.argv[1:]),
        "started_utc": started,
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "wall_seconds": None,
        "src_sha256": src_sha,
        "enum_limit": args.enum_limit,
        "nmax": args.nmax,
        "ct_kmax": args.ct_kmax,
        "methods": {
            "gog_dp / magog_dp": "cell-by-cell frontier transfer (count_gog_dp row sweep, count_magog_dp column sweep)",
            "gog_ct / magog_ct": "Zeilberger 1996 constant-term formulas (GogTotal)/(MagogTotal), reconstructed with xbar = 1-x",
            "gog_enum / magog_enum": "full streaming enumeration (iter_*_trapezoids), counted",
            "a005130 / catalan / oeis_a006947": "closed forms and OEIS data (k = n, k = 1, k = 2)",
        },
        "env": env,
    }
    meta["wall_seconds"] = round(time.time() - t0, 1)
    _write_tables(args.out, table, meta)
    ok = all(r["equal"] and r.get("enum_matches_dp", True) and r.get("ct_matches_dp", True)
             and r.get("matches_a005130", True) and r.get("matches_catalan", True)
             and r.get("matches_a006947", True) and r.get("matches_a005130_oeis_data", True)
             for r in table["rows"])
    print(f"wrote {args.out}/counts.json and counts.md; all checks ok: {ok}")
    return 0 if ok else 1


def _cmd_check_cert(args) -> int:
    rep = check_certificate(args.file, forward=_load_callable(args.forward),
                            inverse=_load_callable(args.inverse), enumerate_sets=args.enumerate)
    print(json.dumps(rep, indent=1))
    return 0 if rep["ok"] else 1


def _cmd_dump(args) -> int:
    for x in iter_family(args.family, args.n, args.k):
        sys.stdout.write(json.dumps(to_json(x), separators=(",", ":")) + "\n")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("counts", help="build the count tables")
    p.add_argument("--nmax", type=int, default=12)
    p.add_argument("--enum-limit", type=int, default=5_000_000)
    p.add_argument("--ct-kmax", type=int, default=4, help="constant-term formula columns for k <= this")
    p.add_argument("--out", default="results/P06/counts")
    p.set_defaults(func=_cmd_counts)
    p = sub.add_parser("check-cert", help="check a bijection certificate (JSONL)")
    p.add_argument("file")
    p.add_argument("--enumerate", action="store_true", help="also compare with the enumerated sets")
    p.add_argument("--forward", help="MODULE:FUNC or FILE.py:FUNC, called as f(n, k, gog) -> magog")
    p.add_argument("--inverse", help="MODULE:FUNC or FILE.py:FUNC, called as g(n, k, magog) -> gog")
    p.set_defaults(func=_cmd_check_cert)
    p = sub.add_parser("dump", help="print all objects of a family as JSONL")
    p.add_argument("family", choices=FAMILIES)
    p.add_argument("n", type=int)
    p.add_argument("k", type=int)
    p.set_defaults(func=_cmd_dump)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
