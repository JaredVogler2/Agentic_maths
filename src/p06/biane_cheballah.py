#!/usr/bin/env python3
"""P06: the Biane-Cheballah constructions for the Gog-Magog problem, reimplemented from the papers.

Sources (all read in full; the notes are research/P06_BC_NOTES.md):
  [CB12]  H. Cheballah, P. Biane, "Gog and Magog triangles, and the Schutzenberger involution",
          Sem. Lothar. Combin. 66 (2012) B66d; arXiv:1105.4986 v1.
  [BC13]  P. Biane, H. Cheballah, "Gog, Magog and Schutzenberger II: left trapezoids",
          FPSAC 2013 (DMTCS proc.); arXiv:1209.4799 v2.
  [BC14]  P. Biane, H. Cheballah, "Inversions and the Gog-Magog problem", arXiv:1401.6516 v1
          (Jan 2014).  NOT identical to the journal version [BC16].
  [BC16]  P. Biane, H. Cheballah, "Gog and GOGAm pentagons", J. Combin. Theory Ser. A 138 (2016)
          133-154, doi:10.1016/j.jcta.2015.10.001; author copy HAL hal-01249327 (dated 7 Oct 2015).
  [Bia18] P. Biane, "Gog and Magog triangles", Abel Symposia 13 (2018); HAL hal-01829708.

COORDINATES.  Everything here uses the Biane-Cheballah Gelfand-Tsetlin (GT) indexing
X_{i,j}, n >= i >= j >= 1: row i (i = 1 is the bottom, i = n the top) has i entries, and
      X_{i+1,j} <= X_{i,j} <= X_{i+1,j+1}          (interlacing).
Fixed j is a NW-SE diagonal (j = 1 leftmost), fixed i-j is a SW-NE diagonal (i-j = 0 rightmost).
A GT triangle is stored as a tuple of n rows, T[i-1] = (X_{i,1}, ..., X_{i,i}).

Dictionary to the canonical P06 (Zeilberger) coordinates of src/p06/gogmagog.py:
  * Gog triangle a (rows r = 1..n, a_{1,.} = 1..n):  X_{i,j} = a_{n+1-i,j}   (T = reversed(a)).
  * Gog (n,k) trapezoid d (first k columns) = BC *left* trapezoid (X_{i,j}, j <= k), same rule.
  * BC *right* Gog trapezoid (X_{i,j}, i-j <= k-1) = rho(left), rho X_{i,j} = n+1-X_{i,i+1-j}
    (BC (3.1)/(8); vertical mirror of the ASM).
  * Magog triangle c (rows r = 1..n, c_{r,s} <= s):  X_{s+r-1,s} = c_{r,s}.
  * Magog (n,k) trapezoid (first k rows) = BC right Magog trapezoid, completed by X_{i,j} = 1 for
    i-j >= k.  GOGAm = S(Magog) (S = Schutzenberger involution of Berenstein-Kirillov).

Nothing here is a new bijection.  Results produced by the runners are labelled
VERIFIED_FINITE_RESULT (exhaustive, finite range) or EXPERIMENTAL_SIGNAL; the labels are those of
prompts/00_VERIFICATION_PROTOCOL.md.

CLI (from the repository root):
  python3 src/p06/biane_cheballah.py examples                 # paper examples, printed
  python3 src/p06/biane_cheballah.py run --out results/P06/bc  # every exhaustive check (default ranges)
  python3 src/p06/biane_cheballah.py run --only cb12,left2 --range cb12=2-8   # a selection
Environment: P06_BC_CWORK (where the C helper is compiled; default <tmp>/p06_bc_c), P06_BC_BIGDIR
(where certificates with n >= 9 are written; default <tmp>/p06_bc_certs).  The CB12 certificates
for n <= 8 go to results/P06/bc/certs/.  Check names, default ranges and JSON names: CHECKS below.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import platform
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))

from p06 import gogmagog as gm  # noqa: E402

Row = Tuple[int, ...]
Tri = Tuple[Row, ...]

REPO = os.path.dirname(os.path.dirname(HERE))


def _file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# SHA-256 of the code that is actually running (computed once, at import).  Result files record
# this value; _env() also reports whether the file on disk changed after the import.
MODULE_SHA256 = _file_sha256(os.path.abspath(__file__))


# ======================================================================================
# A. GT basics and coordinate changes
# ======================================================================================

def size(T: Sequence[Sequence[int]]) -> int:
    return len(T)


def X(T: Sequence[Sequence[int]], i: int, j: int) -> int:
    """X_{i,j} (1-based BC indices)."""
    return T[i - 1][j - 1]


def to_tri(rows: Iterable[Iterable[int]]) -> Tri:
    return tuple(tuple(int(v) for v in r) for r in rows)


def mutable(T: Sequence[Sequence[int]]) -> List[List[int]]:
    return [list(r) for r in T]


def is_triangle_shape(T) -> bool:
    return all(len(T[i - 1]) == i for i in range(1, len(T) + 1))


def gt_errors(T) -> List[str]:
    """Violations of the GT interlacing X_{i+1,j} <= X_{i,j} <= X_{i+1,j+1} (and shape)."""
    n = len(T)
    if not is_triangle_shape(T):
        return ["shape"]
    errs = []
    for i in range(1, n):
        for j in range(1, i + 1):
            if not (T[i][j - 1] <= T[i - 1][j - 1] <= T[i][j]):
                errs.append("interlace(%d,%d)" % (i, j))
    return errs


def is_gt(T) -> bool:
    n = len(T)
    if not is_triangle_shape(T):
        return False
    for i in range(1, n):
        lo, up = T[i - 1], T[i]
        for j in range(i):
            if not (up[j] <= lo[j] <= up[j + 1]):
                return False
    return True


def is_positive(T) -> bool:
    return all(v >= 1 for r in T for v in r)


def gt_from_gog(a) -> Tri:
    """Canonical (Zeilberger) Gog triangle or Gog (n,k) trapezoid -> BC rows (bottom first)."""
    return to_tri(reversed(a))


def gog_from_gt(T) -> Tuple[Row, ...]:
    return to_tri(reversed(T))


def gt_from_magog(c, n: int, k: Optional[int] = None) -> Tri:
    """Canonical Magog (n,k) trapezoid (k rows; k = n for a triangle) -> completed BC GT triangle
    (X_{i,j} = c_{i-j+1,j} for i-j < k, and 1 for i-j >= k)."""
    if k is None:
        k = len(c)
    rows = []
    for i in range(1, n + 1):
        rows.append(tuple(c[i - j][j - 1] if i - j < k else 1 for j in range(1, i + 1)))
    return tuple(rows)


def magog_from_gt(T, k: Optional[int] = None) -> Tuple[Row, ...]:
    """BC GT triangle -> canonical Magog rows c_{r,s} = X_{s+r-1,s}, r = 1..k."""
    n = len(T)
    if k is None:
        k = n
    return tuple(tuple(T[s + r - 2][s - 1] for s in range(1, n + 2 - r)) for r in range(1, k + 1))


def rho(T) -> Tri:
    """BC involution X~_{i,j} = n+1-X_{i,i+1-j} on a full triangle (vertical ASM mirror)."""
    n = len(T)
    return tuple(tuple(n + 1 - v for v in reversed(r)) for r in T)


# ---- regions (sets of cells) ----------------------------------------------------------

def right_cells(n: int, k: int) -> List[Tuple[int, int]]:
    """The k rightmost SW-NE diagonals: i - j <= k - 1."""
    return [(i, j) for i in range(1, n + 1) for j in range(1, i + 1) if i - j <= k - 1]


def left_cells(n: int, k: int) -> List[Tuple[int, int]]:
    """The k leftmost NW-SE diagonals: j <= k."""
    return [(i, j) for i in range(1, n + 1) for j in range(1, min(i, k) + 1)]


def pentagon_cells(n: int, kr: int, ll: int, m: int) -> List[Tuple[int, int]]:
    """[BC16] Def. 4.1, parameters (k, l, m, n) = (kr, ll, m, n): the kr rightmost SW-NE diagonals
    (i-j <= kr-1), the ll leftmost NW-SE diagonals (j <= ll) and the m bottom rows (i <= m).
    ([BC14]/[Bia18] write the same object as (n, ll, kr, m).)"""
    return [(i, j) for i in range(1, n + 1) for j in range(1, i + 1)
            if i - j <= kr - 1 and j <= ll and i <= m]


def restrict(T, cells) -> Tuple[int, ...]:
    return tuple(T[i - 1][j - 1] for (i, j) in cells)


def left_rows(T, k: int) -> Tri:
    """Left (n,k) trapezoid of a triangle as rows (row i has min(i,k) entries)."""
    return tuple(tuple(r[:k]) for r in T)


def right_rows(T, k: int) -> Tri:
    """Right (n,k) trapezoid of a triangle as rows (row i: X_{i,max(1,i-k+1)}, ..., X_{i,i})."""
    return tuple(tuple(r[max(0, len(r) - k):]) for r in T)


def complete_right(R, k: int, fill: str) -> Tri:
    """Canonical completion of a right trapezoid given as rows (see right_rows).
    fill = 'gog': X_{i,j} = j for i-j >= k   ([BC13] Prop 2.5(1));
    fill = 'one': X_{i,j} = 1 for i-j >= k   (Magog / GOGAm, [BC13] Prop 2.9(1))."""
    rows = []
    for i, r in enumerate(R, start=1):
        pre = i - len(r)
        head = tuple(range(1, pre + 1)) if fill == "gog" else (1,) * pre
        rows.append(head + tuple(r))
    return tuple(rows)


def complete_left_gog(L, k: int) -> Tri:
    """[BC13] Prop 2.5(2) / [BC14] Prop 3.4(2): minimal Gog completion of a left trapezoid,
    X_{i,j} = max_{t=0..j-k} (X_{i-t,k} + j - k - t) for j > k."""
    n = len(L)
    rows = []
    for i in range(1, n + 1):
        r = list(L[i - 1])
        for j in range(k + 1, i + 1):
            r.append(max(L[i - t - 1][k - 1] + j - k - t for t in range(0, j - k + 1)))
        rows.append(tuple(r))
    return tuple(rows)


def complete_left_gogam(L, k: int) -> Tri:
    """[BC13] Prop 2.9(2) / [BC14] Prop 5.4(2): X_{i,j} = X_{i-j+k,k} for i >= j > k."""
    n = len(L)
    rows = []
    for i in range(1, n + 1):
        r = list(L[i - 1])
        for j in range(k + 1, i + 1):
            r.append(L[i - j + k - 1][k - 1])
        rows.append(tuple(r))
    return tuple(rows)


def complete_pentagon_gogam(vals: Dict[Tuple[int, int], int], n: int, kr: int) -> Tri:
    """[BC16] Section 4.1: smallest GT triangle containing a GOGAm pentagon: each of the kr
    rightmost SW-NE diagonals is continued to the NE with its largest (= last) given value, the
    remaining entries (i-j >= kr) are 1."""
    rows = [[1] * i for i in range(1, n + 1)]
    for d in range(kr):
        last = None
        for j in range(1, n - d + 1):
            i = j + d
            if (i, j) in vals:
                last = vals[(i, j)]
                rows[i - 1][j - 1] = last
            else:
                if last is None:
                    raise ValueError("pentagon diagonal %d does not start at the bottom" % d)
                rows[i - 1][j - 1] = last
    return to_tri(rows)


# ======================================================================================
# B. Families: Gog, Magog, GOGAm; the GOGAm inequalities ([CB12] Prop 1) and Lemma 1
# ======================================================================================

def is_gog_gt(T) -> bool:
    """[CB12] Def. 2: GT, strictly increasing rows, top row 1..n."""
    n = len(T)
    if not is_gt(T):
        return False
    if tuple(T[n - 1]) != tuple(range(1, n + 1)):
        return False
    return all(r[j] < r[j + 1] for r in T for j in range(len(r) - 1))


def is_magog_gt(T) -> bool:
    """[CB12] Def. 4: GT of positive integers with X_{j,j} <= j."""
    return is_gt(T) and is_positive(T) and all(T[j - 1][j - 1] <= j for j in range(1, len(T) + 1))


def zigzag_maxima(T) -> List[int]:
    """M[d] = max over chains n = j_0 > j_1 > ... > j_d >= 1 of
         sum_{i=0}^{d-1} (X_{j_i+i, j_i} - X_{j_{i+1}+i, j_{i+1}}) + X_{j_d+d, j_d},
    for d = 0..n-1 (the left side of [CB12] Prop 1 / [BC16] (3.1) with d = n-k).
    DP over SW-NE diagonals: F_0(n) = X_{n,n};
    F_{d+1}(j) = max_{j' > j} F_d(j') - X_{j+d,j} + X_{j+d+1,j}."""
    n = len(T)
    NEG = None
    F = [NEG] * (n + 1)          # F[j] for the current d, j = 1..n-d
    F[n] = T[n - 1][n - 1]
    M = [F[n]]
    for d in range(0, n - 1):
        G = [NEG] * (n + 1)
        best = NEG
        # j runs downward so that best = max_{j' > j} F[j'] is available
        for j in range(n - d, 0, -1):
            if best is not NEG and j + d + 1 <= n:
                G[j] = best - T[j + d - 1][j - 1] + T[j + d][j - 1]
            if F[j] is not NEG and (best is NEG or F[j] > best):
                best = F[j]
        F = G
        M.append(max(v for v in F if v is not NEG))
    return M


def is_gogam(T) -> bool:
    """[CB12] Prop 1: X is GOGAm iff GT, X_{n,n} <= n and for 1 <= k <= n-1 every zigzag sum
    ending on the SW-NE diagonal d = n-k is <= k.  (Positivity is also required.)"""
    n = len(T)
    if not (is_gt(T) and is_positive(T)):
        return False
    M = zigzag_maxima(T)
    return all(M[d] <= n - d for d in range(n))


def lemma1_right_diagonal(T) -> List[int]:
    """[CB12] Lemma 1: the right diagonal (Y_{k,k})_{k=1..n} of Y = S(X).  Y_{k,k} = M[n-k]."""
    n = len(T)
    M = zigzag_maxima(T)
    return [M[n - k] for k in range(1, n + 1)]


# ======================================================================================
# C. Schutzenberger involution: Berenstein-Kirillov toggles, and an RSK cross-check
# ======================================================================================

def bk_toggle_inplace(A: List[List[int]], k: int) -> None:
    """s_k ([CB12] 2.4.1): X_{k,j} -> max(X_{k+1,j}, X_{k-1,j-1}) + min(X_{k+1,j+1}, X_{k-1,j})
    - X_{k,j}, undefined neighbours being ignored.  A is 0-based: A[i-1][j-1] = X_{i,j}."""
    up = A[k]
    lo = A[k - 2] if k >= 2 else None
    row = A[k - 1]
    for j in range(1, k + 1):
        a = up[j - 1]
        if lo is not None and j >= 2 and lo[j - 2] > a:
            a = lo[j - 2]
        b = up[j]
        if lo is not None and j <= k - 1 and lo[j - 1] < b:
            b = lo[j - 1]
        row[j - 1] = a + b - row[j - 1]


def bk_toggle(T, k: int) -> Tri:
    A = mutable(T)
    bk_toggle_inplace(A, k)
    return to_tri(A)


def schutzenberger(T) -> Tri:
    """S = omega_1 omega_2 ... omega_{n-1}, omega_j = s_j s_{j-1} ... s_1 ([CB12] Def. 6):
    omega_{n-1} acts first; inside omega_j, s_1 acts first."""
    n = len(T)
    A = mutable(T)
    for j in range(n - 1, 0, -1):
        for k in range(1, j + 1):
            bk_toggle_inplace(A, k)
    return to_tri(A)


def schutzenberger_trace(T) -> List[Tuple[str, Tri]]:
    """The successive images s_1(X), s_2 s_1(X), ... used in the [BC16] Section 2.2.2 example."""
    n = len(T)
    A = mutable(T)
    out = []
    word = []
    for j in range(n - 1, 0, -1):
        for k in range(1, j + 1):
            bk_toggle_inplace(A, k)
            word.insert(0, "s%d" % k)
            out.append(("".join(word), to_tri(A)))
    return out


def gt_to_ssyt(T) -> List[List[int]]:
    """GT triangle -> SSYT with entries 1..n: the entries <= i form the shape
    (X_{i,i} >= X_{i,i-1} >= ... >= X_{i,1}) ([CB12] proof of Lemma 1)."""
    n = len(T)
    shapes = [[0] * n]
    for i in range(1, n + 1):
        lam = sorted(T[i - 1], reverse=True) + [0] * (n - i)
        shapes.append(lam)
    rows = []
    for r in range(n):
        row = []
        for i in range(1, n + 1):
            row += [i] * (shapes[i][r] - shapes[i - 1][r])
        rows.append(row)
    return rows


def ssyt_to_gt(P: List[List[int]], n: int) -> Tri:
    rows = []
    for i in range(1, n + 1):
        lam = [sum(1 for v in (P[r] if r < len(P) else []) if v <= i) for r in range(i)]
        rows.append(tuple(reversed(lam)))
    return tuple(rows)


def rsk_insert(P: List[List[int]], x: int) -> None:
    for row in P:
        # bump the leftmost entry strictly greater than x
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


def schutzenberger_rsk(T) -> Tri:
    """Independent evacuation: P(reverse-complement of the row reading word), transported back to
    GT.  Reading word: rows of the tableau from the shortest to the longest, left to right."""
    n = len(T)
    tab = gt_to_ssyt(T)
    word = [v for row in reversed(tab) for v in row]
    w2 = [n + 1 - v for v in reversed(word)]
    P: List[List[int]] = []
    for x in w2:
        rsk_insert(P, x)
    return ssyt_to_gt(P, n)


def is_gogam_via_S(T) -> bool:
    """[CB12] Def. 7: GT triangle whose S-image is a Magog triangle."""
    return is_gt(T) and is_positive(T) and is_magog_gt(schutzenberger(T))


# ======================================================================================
# D. Inversions, coinversions, the standard procedure
# ======================================================================================

def inversions(T) -> List[Tuple[int, int]]:
    """[CB12] Def. 9: (i,j) with X_{i,j} = X_{i+1,j} (1 <= j <= i <= n-1)."""
    n = len(T)
    return [(i, j) for i in range(1, n) for j in range(1, i + 1) if T[i - 1][j - 1] == T[i][j - 1]]


def coinversions(T) -> List[Tuple[int, int]]:
    """[BC14] Def. 11.1: (i,j) with X_{i,j} = X_{i+1,j+1}."""
    n = len(T)
    return [(i, j) for i in range(1, n) for j in range(1, i + 1) if T[i - 1][j - 1] == T[i][j]]


def scan_order_inversions(T) -> List[Tuple[int, int]]:
    """Inversions in the order of the standard procedure ([BC13] 4.2.2): NW-SE diagonals from the
    rightmost (j = n-1) to the leftmost (j = 1); each diagonal from NW to SE (i decreasing)."""
    n = len(T)
    out = []
    for j in range(n - 1, 0, -1):
        for i in range(n - 1, j - 1, -1):
            if T[i - 1][j - 1] == T[i][j - 1]:
                out.append((i, j))
    return out


def covering_counts(T) -> List[List[int]]:
    """c_{i,j} = number of inversions (k,l) covering (i,j), i.e. (i,j) = (k+p, l+p), p >= 1."""
    n = len(T)
    c = [[0] * i for i in range(1, n + 1)]
    for (k, l) in inversions(T):
        for p in range(1, n - k + 1):
            c[k + p - 1][l + p - 1] += 1
    return c


def standard_procedure(T, trace: bool = False):
    """[BC13] 4.2.2 / [BC16] 5.2.2.  Scan the inversions of X (order: scan_order_inversions) and
    subtract 1 from every entry covered by each.  Returns (Y, admissible, first_failure, steps):
    admissible = every intermediate triangle is GT; first_failure = index (1-based) of the first
    step whose result is not GT (None if admissible)."""
    n = len(T)
    A = mutable(T)
    admissible = True
    first_fail = None
    steps = []
    for s, (k, l) in enumerate(scan_order_inversions(T), start=1):
        for p in range(1, n - k + 1):
            A[k + p - 1][l + p - 1] -= 1
        if trace:
            steps.append(((k, l), to_tri(A)))
        if admissible and not is_gt(A):
            admissible = False
            first_fail = s
    return to_tri(A), admissible, first_fail, steps


def standard_procedure_inverse(Y, trace: bool = False):
    """Inverse of the standard procedure, [BC16] 5.2.2 ("scan the inversions of the GOGAm
    triangle in the reverse order and add one to the entries covered by each"): NW-SE diagonals
    from the leftmost to the rightmost, each from SE to NW; the inversions of diagonal j are read
    off the current triangle when diagonal j is reached (its entries are final at that moment).
    Returns (X, admissible, first_failure, steps).  SP_inverse(SP(X)) = X for every integer array."""
    n = len(Y)
    A = mutable(Y)
    admissible = True
    first_fail = None
    steps = []
    s = 0
    for j in range(1, n):
        invs = [i for i in range(j, n) if A[i - 1][j - 1] == A[i][j - 1]]
        for i in invs:                       # SE to NW
            s += 1
            for p in range(1, n - i + 1):
                A[i + p - 1][j + p - 1] += 1
            if trace:
                steps.append(((i, j), to_tri(A)))
            if admissible and not is_gt(A):
                admissible = False
                first_fail = s
    return to_tri(A), admissible, first_fail, steps


# ======================================================================================
# E. [CB12] Section 3: the (n,2) right-trapezoid bijection Gog -> GOGAm (and its inverse)
# ======================================================================================

class CB12Error(ValueError):
    pass


def _cb12_gt_ok(u, v, f, k):
    """GT test for the size-(k+1) triangle with right diagonal u[0..k] (u[t] = X_{n-t,n-t}),
    second diagonal v[1..k] (v[t] = X_{n-t+1,n-t}) and all other entries equal to f.
    Written out entry by entry from the GT inequalities of the embedded triangle."""
    # rows of the embedded triangle W (size k+1): W_{i,i} = u[k+1-i], W_{i+1,i} = v[k+1-i]
    m = k + 1
    W = []
    for i in range(1, m + 1):
        row = []
        for j in range(1, i + 1):
            if i == j:
                row.append(u[m - i])
            elif i == j + 1:
                row.append(v[m - j])
            else:
                row.append(f)
        W.append(row)
    return is_gt(W)


def cb12_forward_uv(a: Sequence[int], b: Sequence[int], n: int, log: Optional[list] = None):
    """[CB12] Section 3.3 on the diagonal data of a right (n,2) Gog trapezoid:
    a[k] = X_{n-k,n-k}, b[k] = X_{n-k+1,n-k} (k = 1..n-1; a[0] = X_{n,n} = n unused).
    Returns (alpha, beta) with alpha[t] = Y_{n-t,n-t} (t = 0..n-1), beta[t] = Y_{n-t+1,n-t}
    (t = 1..n-1) of the right GOGAm trapezoid.  If log is a list, the rule names are appended."""
    u = [n] + [None] * (n - 1)
    v = [None] * n
    for k in range(1, n):
        f = n - k
        uk, vk = a[k], b[k]
        uu = list(u)
        vv = list(v)
        uu[k], vv[k] = uk, vk
        if vk == f and uk == f:                                   # (i)
            rule = "i"
            for i in range(0, k):
                uu[i] -= 1
            for i in range(1, k):
                vv[i] -= 1
        elif vk == f < uk:                                        # (ii)
            rule = "ii"
            for i in range(1, k):
                vv[i] -= 1
        elif f < vk == uk:                                        # (iii)
            for i in range(0, k):
                uu[i] -= 1
            if _cb12_gt_ok(uu, vv, f, k):
                rule = "iiia"
            else:                                                 # (iiib)
                rule = "iiib"
                if not any(vv[j] == uu[j] + 1 for j in range(1, k)):   # vv not yet decreased
                    raise CB12Error("(iiib) without a pair v_j = u_j")
                for i in range(1, k):
                    vv[i] -= 1
                vv[k] = f
        elif f < vk < uk:                                         # (iv)
            if vk <= vv[k - 1]:
                rule = "iva"
            else:                                                 # (ivb)
                rule = "ivb"
                ls = [i for i in range(1, k) if vv[k - i] <= vk - i]
                l = max(ls)
                if ls != list(range(1, l + 1)):
                    raise CB12Error("(ivb): {i : v_{k-i} <= v_k - i} is not an initial segment")
                for i in range(k - l + 1, k + 1):
                    vv[i] = f
                vv[k - l] = vk - l
        else:
            raise CB12Error("input is not a right (n,2) Gog trapezoid (step %d)" % k)
        if not _cb12_gt_ok(uu, vv, f, k):
            raise CB12Error("rule (%s) produced a non-GT triangle at step %d" % (rule, k))
        if log is not None:
            log.append(rule)
        u, v = uu, vv
    return u, v


def cb12_inverse_uv(alpha: Sequence[int], beta: Sequence[int], n: int,
                    log: Optional[list] = None):
    """[CB12] Section 3.4 (inverse algorithm).  Input: alpha[t] = Y_{n-t,n-t} (t = 0..n-1),
    beta[t] = Y_{n-t+1,n-t} (t = 1..n-1) of a right (n,2) GOGAm trapezoid.  Output (a, b) as in
    cb12_forward_uv.  Case selection uses (3.9) l = 1 + max{j : v'_{k-j} = n-k} and Lemma 7.
    Convention (not printed; needed when every v'_1..v'_k equals n-k, so v'_{k-l} is undefined):
    rule (iiib) is chosen, since (ivb) always leaves v'_{k-l} > n-k with k-l >= 1."""
    u = list(alpha)
    v = [None] + list(beta[1:]) if len(beta) == n else list(beta)
    if len(v) != n:
        raise ValueError("beta must have indices 1..n-1")
    a = [None] * n
    b = [None] * n
    for k in range(n - 1, 0, -1):
        f = n - k
        uk, vk = u[k], v[k]
        uu = list(u)
        vv = list(v)
        if vk == f and uk == f:                                   # (i)
            rule = "i"
            for i in range(0, k):
                uu[i] += 1
            for i in range(1, k):
                vv[i] += 1
        elif vk == f < uk:
            pair = any(u[i] == v[i] for i in range(1, k))
            if not pair:                                          # (ii)
                rule = "ii"
                for i in range(1, k):
                    vv[i] += 1
            else:
                jmax = max(j for j in range(0, k) if v[k - j] == f)
                l = 1 + jmax
                if k - l >= 1 and v[k - l] + l < uk:              # (ivb)
                    rule = "ivb"
                    for i in range(k - l, k):
                        vv[i] = f + 1
                    vv[k] = v[k - l] + l
                else:                                             # (iiib)
                    rule = "iiib"
                    for i in range(0, k):
                        uu[i] += 1
                    for i in range(1, k):
                        vv[i] += 1
                    vv[k] = uk
        elif f < vk == uk:                                        # (iiia)
            rule = "iiia"
            for i in range(0, k):
                uu[i] += 1
        elif f < vk < uk:                                         # (iva)
            rule = "iva"
        else:
            raise CB12Error("input is not a right (n,2) GOGAm trapezoid (step %d)" % k)
        a[k], b[k] = uu[k], vv[k]
        if log is not None:
            log.append(rule)
        u, v = uu[:k] + [None] * (n - k), vv[:k] + [None] * (n - k)
    if u[0] != n:
        raise CB12Error("inverse did not end with X^(1) = n")
    a[0] = n
    return a, b


def right2_uv_from_rows(R) -> Tuple[List[int], List[int]]:
    """Right (n,2) trapezoid rows (row i = (X_{i,i-1}, X_{i,i}), row 1 = (X_{1,1},)) -> (u, v)
    with u[t] = X_{n-t,n-t}, v[t] = X_{n-t+1,n-t}."""
    n = len(R)
    u = [R[n - t - 1][-1] for t in range(n)]
    v = [None] + [R[n - t][0] for t in range(1, n)]
    return u, v


def right2_rows_from_uv(u, v, n: int) -> Tri:
    rows = [(u[n - 1],)]
    for i in range(2, n + 1):
        rows.append((v[n - i + 1], u[n - i]))
    return tuple(rows)


def cb12_gog_to_gogam_right(R, log: Optional[list] = None) -> Tri:
    """Right (n,2) Gog trapezoid (rows, see right_rows) -> right (n,2) GOGAm trapezoid (rows)."""
    n = len(R)
    u, v = right2_uv_from_rows(R)
    al, be = cb12_forward_uv(u, v, n, log)
    return right2_rows_from_uv(al, be, n)


def cb12_gogam_to_gog_right(Rg, log: Optional[list] = None) -> Tri:
    n = len(Rg)
    al, be = right2_uv_from_rows(Rg)
    a, b = cb12_inverse_uv(al, be, n, log)
    return right2_rows_from_uv(a, b, n)


def cb12_gog_to_magog(d, n: int, log: Optional[list] = None):
    """The full [CB12] map on canonical objects: Gog(n,2) (first two columns, Zeilberger) ->
    Magog(n,2) (first two rows).  d -> left GT rows -> rho -> right trapezoid -> CB12 ->
    right GOGAm -> complete with 1s -> S -> Magog GT triangle -> first two canonical rows."""
    L = gt_from_gog(d)
    Rt = rho_rows(L, n)
    Rg = cb12_gog_to_gogam_right(Rt, log)
    Y = complete_right(Rg, 2, "one")
    M = schutzenberger(Y)
    return magog_from_gt(M, 2)


def cb12_magog_to_gog(c, n: int, log: Optional[list] = None):
    Mt = gt_from_magog(c, n, 2)
    Y = schutzenberger(Mt)
    Rg = right_rows(Y, 2)
    Rt = cb12_gogam_to_gog_right(Rg, log)
    L = rho_rows(Rt, n)
    return gog_from_gt(L)


def rho_rows(rows, n: int) -> Tri:
    """rho on trapezoid rows: reverse and complement each row (left <-> right trapezoids)."""
    return tuple(tuple(n + 1 - v for v in reversed(r)) for r in rows)


# ======================================================================================
# F. [BC13] 4.2 / [BC14] 9.2 / [BC16] 5.5: the (n,2) left-trapezoid bijection
# ======================================================================================

def left2_forward(L, trace: Optional[list] = None) -> Tri:
    """Left (n,2) Gog trapezoid (GT rows: row i = (X_{i,1}, X_{i,2}), row 1 = (X_{1,1},)) ->
    left (n,2) GOGAm trapezoid, [BC13] 4.2.4.  Inversions n > i_1 > ... > i_k >= 1 of the
    leftmost diagonal are scanned from NW; at step l+1, m = the largest index with
    Y_{m,2} = Y_{i_{l+1}+1,2}; Y_{i,1} := Y_{i+1,1} for i_{l+1} < i <= m-1 and
    Y_{i,2} := Y_{i,2} - 1 for i_{l+1}+1 <= i <= m.  If trace is a list, (i_l, m) are appended."""
    n = len(L)
    c1 = [None] + [L[i - 1][0] for i in range(1, n + 1)]
    c2 = [None, None] + [L[i - 1][1] for i in range(2, n + 1)]
    invs = [i for i in range(n - 1, 0, -1) if c1[i] == c1[i + 1]]
    for il in invs:
        target = c2[il + 1]
        m = max(i for i in range(il + 1, n + 1) if c2[i] == target)
        new1 = list(c1)
        for i in range(il + 1, m):
            new1[i] = c1[i + 1]
        for i in range(il + 1, m + 1):
            c2[i] -= 1
        c1 = new1
        if trace is not None:
            trace.append((il, m, _left2_rows(c1, c2, n)))
    return _left2_rows(c1, c2, n)


def _left2_rows(c1, c2, n) -> Tri:
    return tuple([(c1[1],)] + [(c1[i], c2[i]) for i in range(2, n + 1)])


def left2_inverse(Lg, literal: bool = False, trace: Optional[list] = None) -> Tri:
    """[BC13] 4.2.5 / [BC16] 5.5.2.  Inversions n-1 >= iota_1 > ... > iota_k >= 1 of the leftmost
    diagonal of Y are undone from the last one; p = the smallest index with
    Y_{p,2} = Y_{iota_l+1,2}; Y_{i,1} := Y_{i-1,1} for p <= i <= iota_l and
    Y_{i,2} := Y_{i,2} + 1 for p <= i <= iota_l + 1.
    Printed text: "Y^{(l-1)}_{i,2} = X^{(l)}_{i,2} - 1" (sign typo, must be +1) and the range
    "p >= i" for the unchanged part of the first diagonal (must be p-1 >= i; the two readings
    differ only when a shift happens).  literal=True applies the printed ranges in the printed
    order (unchanged part last), to show the effect of the range typo."""
    n = len(Lg)
    c1 = [None] + [Lg[i - 1][0] for i in range(1, n + 1)]
    c2 = [None, None] + [Lg[i - 1][1] for i in range(2, n + 1)]
    iotas = [i for i in range(n - 1, 0, -1) if c1[i] == c1[i + 1]]
    for io in reversed(iotas):
        target = c2[io + 1]
        p = min(i for i in range(2, io + 2) if c2[i] == target)
        new1 = list(c1)
        for i in range(p, io + 1):
            new1[i] = c1[i - 1]
        if literal:
            for i in range(1, p + 1):
                new1[i] = c1[i]
        for i in range(p, io + 2):
            c2[i] += 1
        c1 = new1
        if trace is not None:
            trace.append((io, p, _left2_rows(c1, c2, n)))
    return _left2_rows(c1, c2, n)


def is_left2_gogam_ineq(L) -> bool:
    """[BC13] (21)-(22) / [BC14] (9.1)-(9.2): X_{i,2} <= n-i+2 and
    X_{i,2} - X_{i-1,1} + X_{i,1} <= n-i+1 (i = 2..n), plus GT inside the trapezoid, positivity."""
    n = len(L)
    for i in range(2, n + 1):
        if not (L[i - 1][0] <= L[i - 2][0] <= L[i - 1][1]):
            return False
        if i >= 3 and not (L[i - 1][1] <= L[i - 2][1]):
            return False
        if L[i - 1][1] > n - i + 2:
            return False
        if L[i - 1][1] - L[i - 2][0] + L[i - 1][0] > n - i + 1:
            return False
    return all(v >= 1 for r in L for v in r)


# ======================================================================================
# G. [BC14] Section 10 / [BC16] 5.3: the (n,3,3,3) pentagon bijection (8 inversion patterns)
# ======================================================================================
# The pentagon is the size-3 GT triangle of the bottom three rows:
#     row 3 = (a, d, f),  row 2 = (b, e),  row 1 = (c).
# Inversion places: (2,1): b = a;  (2,2): e = d;  (1,1): c = b.

def pent3_is_gog(p, n: int) -> bool:
    """Printed conditions: GT, a < d < f, b < e, f <= n."""
    a, b, c, d, e, f = p
    gt = a <= b <= d <= e <= f and b <= c <= e and a >= 1
    return gt and a < d < f and b < e and f <= n


def pent3_is_gogam(p, n: int) -> bool:
    """Printed conditions: GT (positive), f <= n, f-e+d <= n-1, f-c+b <= n-1, f-e+d-b+a <= n-2."""
    a, b, c, d, e, f = p
    gt = 1 <= a <= b <= d <= e <= f and b <= c <= e
    return gt and f <= n and f - e + d <= n - 1 and f - c + b <= n - 1 and f - e + d - b + a <= n - 2


def pent3_pattern(p) -> Tuple[int, int, int]:
    a, b, c, d, e, f = p
    return (int(b == a), int(e == d), int(c == b))


_PENT3_TABLE = {
    # pattern ([b=a],[e=d],[c=b]) -> image (a',b',c',d',e',f') as a function of (a,b,c,d,e,f)
    (0, 0, 0): lambda a, b, c, d, e, f: (a, b, c, d, e, f),
    (0, 1, 0): lambda a, b, c, d, e, f: (a, b, c, d, d, f - 1),
    (1, 0, 0): lambda a, b, c, d, e, f: (a, a, c, d - 1, e, f),
    (0, 0, 1): lambda a, b, c, d, e, f: (a, b, b, d, e - 1, f - 1),
    (0, 1, 1): lambda a, b, c, d, e, f: (a, a, b, d - 1, d - 1, f - 2),   # the exceptional case
    (1, 1, 0): lambda a, b, c, d, e, f: (a, a, c, d - 1, d, f - 1),
    (1, 0, 1): lambda a, b, c, d, e, f: (a, a, a, d - 1, e - 1, f - 1),
    (1, 1, 1): lambda a, b, c, d, e, f: (a, a, a, d - 1, d - 1, f - 2),
}


def pent3_forward(p, n: int) -> Tuple[int, ...]:
    """The [BC16] 5.3 table (Gog -> GOGAm).  Seven patterns are the standard procedure; pattern
    (0,1,1) (inversions e = d and c = b, b > a) is the exception (a,d-1,f-2 / a,d-1 / b)."""
    if not pent3_is_gog(p, n):
        raise ValueError("not a Gog pentagon")
    return _PENT3_TABLE[pent3_pattern(p)](*p)


def pent3_standard(p) -> Tuple[int, ...]:
    """The standard procedure on the size-3 triangle (for comparison with the table)."""
    a, b, c, d, e, f = p
    T = ((c,), (b, e), (a, d, f))
    Y = standard_procedure(T)[0]
    return (Y[2][0], Y[1][0], Y[0][0], Y[2][1], Y[1][1], Y[2][2])


def pent3_inverse(q, n: int) -> Tuple[int, ...]:
    """Explicit inverse: invert each of the 8 case formulas (they are affine and invertible on
    their pattern class) and keep the unique candidate that is a Gog pentagon of that pattern."""
    a2, b2, c2, d2, e2, f2 = q
    cands = {
        (0, 0, 0): (a2, b2, c2, d2, e2, f2),
        (0, 1, 0): (a2, b2, c2, d2, d2, f2 + 1),
        (1, 0, 0): (a2, a2, c2, d2 + 1, e2, f2),
        (0, 0, 1): (a2, b2, b2, d2, e2 + 1, f2 + 1),
        (0, 1, 1): (a2, c2, c2, e2 + 1, e2 + 1, f2 + 2),
        (1, 1, 0): (a2, a2, c2, d2 + 1, d2 + 1, f2 + 1),
        (1, 0, 1): (a2, a2, a2, d2 + 1, e2 + 1, f2 + 1),
        (1, 1, 1): (a2, a2, a2, d2 + 1, d2 + 1, f2 + 2),
    }
    hits = []
    for pat, p in cands.items():
        if pent3_is_gog(p, n) and pent3_pattern(p) == pat and _PENT3_TABLE[pat](*p) == tuple(q):
            hits.append(p)
    if len(hits) != 1:
        raise ValueError("pent3_inverse: %d preimages" % len(hits))
    return hits[0]


def bia18_bottom_map(a: int, b: int, c: int) -> Tuple[int, int, int]:
    """[Bia18] 4.3, the smallest instance of 'standard procedure, then S': the bottom two rows (a b / c)
    of a Gog triangle (1 <= a <= c <= b <= n, a < b) -> the triangle (a' b' / c') on the two rightmost
    NW-SE diagonals of a Magog triangle (a' <= c' <= b' <= n, c' <= n-1), all other entries 1:
    a < c: (a, b, a+b-c);  a = c: (a, b-1, b-1).  It sends c = beta_Gog to a'+b'-c' = beta_Magog."""
    if a < c:
        return (a, b, a + b - c)
    return (a, b - 1, b - 1)


def check_bia18_bottom_map(nmax: int = 12) -> bool:
    """Bijection, statistic, and the two-step factorisation (SP on the 2-row triangle, then the
    toggle s_1 = S of size 2) of bia18_bottom_map, for 2 <= n <= nmax."""
    for n in range(2, nmax + 1):
        dom = [(a, b, c) for a in range(1, n + 1) for b in range(a + 1, n + 1) for c in range(a, b + 1)]
        cod = set((a, b, c) for a in range(1, n + 1) for c in range(a, n) for b in range(c, n + 1))
        img = [bia18_bottom_map(*t) for t in dom]
        if len(set(img)) != len(dom) or set(img) != cod:
            return False
        for (a, b, c), (a2, b2, c2) in zip(dom, img):
            if a2 + b2 - c2 != c:
                return False
            Y = standard_procedure(((c,), (a, b)))[0]          # size-2 triangle: rows (c), (a, b)
            Z = schutzenberger(Y)
            if (Z[1][0], Z[1][1], Z[0][0]) != (a2, b2, c2):
                return False
    return True


# ======================================================================================
# H. Statistics
# ======================================================================================

def stat_bottom(T) -> int:
    """X_{1,1}: [CB12] 3.5.3 statistic, [BC14] beta_Gog / beta_GOGAm, [BC16] alpha_Gog."""
    return T[0][0]


def stat_magog_top_diff(T) -> int:
    """sum_i X_{n,i} - sum_i X_{n-1,i}: [BC14] beta_Magog = [BC16] alpha_Magog."""
    n = len(T)
    return sum(T[n - 1]) - (sum(T[n - 2]) if n >= 2 else 0)


def stat_right_n(T) -> int:
    """#{k : X_{k,k} = n}: [BC14] gamma_Gog = [BC16] beta_Gog."""
    n = len(T)
    return sum(1 for k in range(1, n + 1) if T[k - 1][k - 1] == n)


def stat_left_one(T) -> int:
    """#{k : X_{k,1} = 1}: [BC14] alpha_Gog."""
    return sum(1 for r in T if r[0] == 1)


def stat_magog_path(T) -> int:
    """[BC14] gamma_Magog = [BC16] beta_Magog: k = largest index with X_{k,k} = k (0 if none);
    from (i,j) = (k,k) step to (i, j-1) if X_{i,j-1} = X_{i-1,j-1}, else to (i-1, j-1); the
    value is the final row index i when j = 1."""
    n = len(T)
    ks = [k for k in range(1, n + 1) if T[k - 1][k - 1] == k]
    if not ks:
        return 0
    i = j = max(ks)
    while j > 1:
        if T[i - 1][j - 2] == T[i - 2][j - 2]:
            j -= 1
        else:
            i -= 1
            j -= 1
    return i


def stat_magog_path_trace(T) -> List[Tuple[int, int]]:
    n = len(T)
    ks = [k for k in range(1, n + 1) if T[k - 1][k - 1] == k]
    if not ks:
        return []
    i = j = max(ks)
    out = [(i, j)]
    while j > 1:
        if T[i - 1][j - 2] == T[i - 2][j - 2]:
            j -= 1
        else:
            i -= 1
            j -= 1
        out.append((i, j))
    return out


def stat_alpha_gogam_bc14(T) -> int:
    """[BC14] 8.1: l = #{i : X_{i,1} = 1} (largest l with X_{n-l+1,1} = 1); alpha = l-1 if some
    inversion (n-l+k, k+1) with 1 <= k <= l-1 exists, else l."""
    n = len(T)
    l = 0
    while l < n and T[n - l - 1][0] == 1:
        l += 1
    for k in range(1, l):
        i, j = n - l + k, k + 1
        if 1 <= j <= i <= n - 1 and T[i - 1][j - 1] == T[i][j - 1]:
            return l - 1
    return l


def gog_to_asm(T) -> List[List[int]]:
    """[CB12] 2.2.1: row i of the Gog triangle = the columns of the 1s in row n-i+1 of
    Mbar_{ij} = sum_{k >= i} M_{kj}.  Hence the bottom i rows of M sum to the indicator of
    row i of X; M is recovered by differences."""
    n = len(T)
    ind = [[0] * (n + 1)]
    for i in range(1, n + 1):
        v = [0] * (n + 1)
        for x in T[i - 1]:
            v[x] = 1
        ind.append(v)
    # sum of the bottom i matrix rows = ind[i]; matrix row n-i+1 = ind[i] - ind[i-1]
    M = [[0] * n for _ in range(n)]
    for i in range(1, n + 1):
        for col in range(1, n + 1):
            M[n - i][col - 1] = ind[i][col] - ind[i - 1][col]
    return M


def is_asm(M) -> bool:
    for line in list(M) + [list(c) for c in zip(*M)]:
        nz = [v for v in line if v != 0]
        if sum(nz) != 1 or any(v not in (1, -1) for v in nz):
            return False
        for t, v in enumerate(nz):
            if v != (1 if t % 2 == 0 else -1):
                return False
    return True


def asm_mrr_inversions(M) -> int:
    """MRR (1983): inv(A) = sum_{i<k, j>l} A_{ij} A_{kl}."""
    n = len(M)
    s = 0
    for i in range(n):
        for j in range(n):
            if M[i][j]:
                for k in range(i + 1, n):
                    for l in range(0, j):
                        s += M[i][j] * M[k][l]
    return s


# ======================================================================================
# I. [BC14] Section 11 / [Bia18] Section 5: inversions and coinversions, standardizations
# ======================================================================================

def in_A(n: int, i: int, j: int) -> bool:
    """(i,j) in A_n = union_{k=0}^{n-1} A_{n,k}, A_{n,k} = {i >= k(k+1)/2, j >= (n-k-1)(n-k)/2,
    i+j <= n(n-1)/2}."""
    if i < 0 or j < 0 or i + j > n * (n - 1) // 2:
        return False
    return any(i >= k * (k + 1) // 2 and j >= (n - k - 1) * (n - k) // 2 for k in range(n))


def diamond_triangle(n: int, k: int) -> Tri:
    """[BC14] (11.5)-(11.7): the unique triangle with k(k+1)/2 inversions and (n-k-1)(n-k)/2
    coinversions."""
    rows = []
    for i in range(1, n + 1):
        r = []
        for j in range(1, i + 1):
            if j <= i - n + k:
                r.append(j)
            elif j >= k + 1:
                r.append(n + j - i)
            else:
                r.append(n - k + 2 * j - i - 1)
        rows.append(tuple(r))
    return tuple(rows)


def projection_P(T) -> Tri:
    """[BC14] 11.3.2: cut the top row."""
    return tuple(T[:-1])


def _row_n_minus_1_k(T) -> int:
    """Row n-1 of a Gog triangle is 1,...,k,k+2,...,n; return k (0 <= k <= n-1)."""
    n = len(T)
    r = T[n - 2]
    k = 0
    while k < n - 1 and r[k] == k + 1:
        k += 1
    return k


def left_standardization(T) -> Tri:
    """[BC14] 11.3.3 = [Bia18] 5.3.3.  For j <= k let m_j be the smallest index with
    X_{n-1,j} = X_{m_j,j} = j (on P X); LX_{i,j} = X_{i,j} = j for j <= k, i >= m_j; LX = X - 1
    elsewhere (rows 1..n-1)."""
    n = len(T)
    k = _row_n_minus_1_k(T)
    P = [list(r) for r in T[:-1]]
    L = [list(r) for r in P]
    keep = set()
    for j in range(1, k + 1):
        i = n - 1
        while i >= j and P[i - 1][j - 1] == j:
            keep.add((i, j))
            i -= 1
    for i in range(1, n):
        for j in range(1, i + 1):
            if (i, j) not in keep:
                L[i - 1][j - 1] = P[i - 1][j - 1] - 1
    return to_tri(L)


def right_standardization(T) -> Tri:
    """[BC14] 11.3.4 = [Bia18] 5.3.4: for j >= k+1 let p_j >= 1 be the largest integer with
    X_{n-1,j} = X_{n-p_j, j+1-p_j} = j+1 (on P X); RX_{n-l,j+1-l} = X_{n-l,j+1-l} - 1 = j for
    1 <= l <= p_j; RX = X elsewhere."""
    n = len(T)
    k = _row_n_minus_1_k(T)
    P = [list(r) for r in T[:-1]]
    R = [list(r) for r in P]
    for j in range(k + 1, n):
        l = 1
        while l <= n - 1 and j + 1 - l >= 1 and P[n - l - 1][j - l] == j + 1:
            R[n - l - 1][j - l] = j
            l += 1
    return to_tri(R)


def z_matrix(n: int):
    """[BC14] Prop 11.2 / [Bia18] Prop 5.2 (from Behrend-Di Francesco-Zinn-Justin): the matrix
    (-y^i delta_{i,j+1} + sum_{k=0}^{min(i,j+1)} binom(i-1, i-k) binom(j+1, k) x^k)_{0<=i,j<=n-1}
    as polynomials {(ex, ey): coeff}.  binom(-1, 0) = 1 and binom(i-1, i-k) = 0 if i-k < 0."""
    from math import comb

    def binom(a, b):
        if b < 0:
            return 0
        if a < 0:
            # generalised: binom(-1, b) = (-1)^b
            r = 1
            for t in range(b):
                r = r * (a - t) // (t + 1) if False else r * (a - t)
            f = 1
            for t in range(1, b + 1):
                f *= t
            return r // f
        return comb(a, b) if b <= a else 0

    Mx = []
    for i in range(n):
        row = []
        for j in range(n):
            poly = defaultdict(int)
            if i == j + 1:
                poly[(0, i)] -= 1
            for k in range(0, min(i, j + 1) + 1):
                c = binom(i - 1, i - k) * binom(j + 1, k)
                if c:
                    poly[(k, 0)] += c
            row.append(dict((key, val) for key, val in poly.items() if val))
        Mx.append(row)
    return Mx


def _pmul(p, q):
    r = defaultdict(int)
    for (a1, b1), c1 in p.items():
        for (a2, b2), c2 in q.items():
            r[(a1 + a2, b1 + b2)] += c1 * c2
    return {k: v for k, v in r.items() if v}


def _padd(p, q, sign=1):
    r = defaultdict(int, p)
    for k, v in q.items():
        r[k] += sign * v
    return {k: v for k, v in r.items() if v}


def poly_det(Mx):
    """Determinant of a matrix of bivariate integer polynomials (Laplace, fine for n <= 8)."""
    n = len(Mx)
    memo = {}

    def rec(r, cols):
        if r == n:
            return {(0, 0): 1}
        key = (r, cols)
        if key in memo:
            return memo[key]
        total = {}
        sign = 1
        for idx, c in enumerate(cols):
            if Mx[r][c]:
                sub = rec(r + 1, cols[:idx] + cols[idx + 1:])
                total = _padd(total, _pmul(Mx[r][c], sub), sign)
            sign = -sign
        memo[key] = total
        return total

    return rec(0, tuple(range(n)))


# ======================================================================================
# J. Enumerators
# ======================================================================================

def iter_gog_gt(n: int) -> Iterator[Tri]:
    for a in gm.iter_gog_triangles(n):
        yield gt_from_gog(a)


def iter_magog_gt(n: int) -> Iterator[Tri]:
    for c in gm.iter_magog_triangles(n):
        yield gt_from_magog(c, n, n)


def iter_gogam_gt(n: int) -> Iterator[Tri]:
    for T in iter_magog_gt(n):
        yield schutzenberger(T)


def iter_gt_with_top(top: Sequence[int]) -> Iterator[Tri]:
    """All GT triangles with the given top row (independent enumerator, rows built downward)."""

    def rec(rows):
        up = rows[-1]
        m = len(up) - 1
        if m == 0:
            yield tuple(reversed(rows))
            return
        for r in itertools.product(*[range(up[j], up[j + 1] + 1) for j in range(m)]):
            yield from rec(rows + [tuple(r)])

    yield from rec([tuple(top)])


def iter_gt_bounded(n: int, lo: int, hi: int) -> Iterator[Tri]:
    """All GT triangles of size n with entries in [lo, hi] (independent brute force)."""
    for top in itertools.combinations_with_replacement(range(lo, hi + 1), n):
        yield from iter_gt_with_top(top)


def iter_gog_gt_bruteforce(n: int) -> Iterator[Tri]:
    """Gog triangles straight from [CB12] Def. 2 (independent of gogmagog)."""
    for T in iter_gt_with_top(tuple(range(1, n + 1))):
        if all(r[j] < r[j + 1] for r in T for j in range(len(r) - 1)):
            yield T


# ======================================================================================
# K. Runners (exhaustive checks); results are written as JSON by the CLI
# ======================================================================================

def _fmt(T) -> str:
    return " / ".join(" ".join(str(v) for v in r) for r in reversed(T))


def dist(counter: Counter) -> Dict[str, int]:
    return {json.dumps(list(k) if isinstance(k, tuple) else k): v for k, v in sorted(counter.items())}


def check_schutzenberger(n: int, log=print) -> dict:
    """S on all Magog and all Gog triangles of size n: involution, BK = RSK evacuation, top row
    preserved, Lemma 1 (right diagonal), Prop 1 (GOGAm inequalities), X_11 identity."""
    out = {"n": n}
    t0 = time.time()
    mag = list(iter_magog_gt(n))
    gogam = []
    ok_inv = ok_rsk = ok_top = ok_l1 = ok_p1 = ok_x11 = True
    for T in mag:
        Y = schutzenberger(T)
        gogam.append(Y)
        if schutzenberger(Y) != T:
            ok_inv = False
        if n <= 6 and schutzenberger_rsk(T) != Y:
            ok_rsk = False
        if Y[-1] != T[-1]:
            ok_top = False
        if lemma1_right_diagonal(T) != [Y[k - 1][k - 1] for k in range(1, n + 1)]:
            ok_l1 = False
        if not is_gogam(Y):
            ok_p1 = False
        if Y[0][0] != stat_magog_top_diff(T):
            ok_x11 = False
    out.update(magog=len(mag), gogam_distinct=len(set(gogam)), S_involution=ok_inv,
               S_equals_rsk_evacuation=(ok_rsk if n <= 6 else "not run (n > 6)"),
               S_preserves_top_row=ok_top, lemma1=ok_l1, prop1_on_images=ok_p1,
               x11_of_S_equals_top_diff=ok_x11)
    # Gog triangles: S on them too (not a BC family; recorded for completeness)
    gog = list(iter_gog_gt(n))
    s_gog = [schutzenberger(T) for T in gog]
    out["gog"] = len(gog)
    out["S_gog_involution"] = all(schutzenberger(Y) == T for T, Y in zip(gog, s_gog))
    out["S_gog_is_gogam"] = sum(1 for Y in s_gog if is_gogam(Y))
    out["seconds"] = round(time.time() - t0, 2)
    log("S n=%d: %s" % (n, out))
    return out


def check_gogam_characterisation(n: int, hi: Optional[int] = None, log=print) -> dict:
    """Brute force over every GT triangle with entries in [1, hi] (hi = n): Prop 1 test ==
    'S-image is Magog', and the Prop 1 set equals S(Magog_n)."""
    hi = n if hi is None else hi
    t0 = time.time()
    total = agree = 0
    prop1 = set()
    for T in iter_gt_bounded(n, 1, hi):
        total += 1
        a = is_gogam(T)
        b = is_magog_gt(schutzenberger(T))
        agree += (a == b)
        if a:
            prop1.add(T)
    images = set(iter_gogam_gt(n))
    out = {"n": n, "entries_in": [1, hi], "gt_triangles": total, "prop1_equals_S_test": agree == total,
           "prop1_set_size": len(prop1), "prop1_set_equals_S_of_magog": prop1 == images,
           "seconds": round(time.time() - t0, 2)}
    log("GOGAm characterisation n=%d: %s" % (n, out))
    return out


def check_standard_procedure(n: int, log=print, keep_examples: int = 3) -> dict:
    """Admissibility counts on Gog triangles, GOGAm images, permutation matrices, and the
    reverse side."""
    t0 = time.time()
    gogam = set(iter_gogam_gt(n))
    counts = Counter()
    images_adm = set()
    images_gt_only = set()
    examples = []
    for T in iter_gog_gt(n):
        Y, adm, ff, _ = standard_procedure(T)
        gt = is_gt(Y)
        gga = Y in gogam
        perm = (len(inversions(T)) + len(coinversions(T)) == n * (n - 1) // 2)
        counts["total"] += 1
        counts["admissible"] += adm
        counts["result_GT"] += gt
        counts["result_GOGAm"] += gga
        counts["result_GT_and_not_GOGAm"] += (gt and not gga)
        counts["admissible_and_not_GOGAm"] += (adm and not gga)
        counts["permutation"] += perm
        counts["permutation_admissible"] += (perm and adm)
        counts["GOGAm_not_admissible"] += (gga and not adm)
        if adm:
            images_adm.add(Y)
        if gga:
            images_gt_only.add(Y)
        if not adm and len(examples) < keep_examples:
            examples.append({"gog": _fmt(T), "sp": _fmt(Y), "first_failure_step": ff})
    # reverse side
    rev = Counter()
    for Y in gogam:
        Xb, adm, ff, _ = standard_procedure_inverse(Y)
        isg = is_gog_gt(Xb)
        rev["total"] += 1
        rev["reverse_admissible"] += adm
        rev["inverse_is_gog"] += isg
        rev["reverse_admissible_and_gog"] += (adm and isg)
    out = {"n": n, "gog_side": dict(counts), "gogam_side": dict(rev),
           "SP_injective_on_admissible": len(images_adm) == counts["admissible"],
           "admissible_images_are_reverse_admissible_gogam":
               all(standard_procedure_inverse(Y)[1] for Y in images_adm),
           "non_admissible_examples": examples, "seconds": round(time.time() - t0, 2)}
    log("standard procedure n=%d: %s" % (n, {k: v for k, v in out.items() if k != 'non_admissible_examples'}))
    return out


def check_sp_right(n: int, log=print, kmax: Optional[int] = None) -> dict:
    """The standard procedure on right (n,k) Gog trapezoids (completed by X_ij = j for i-j >= k), for
    k = 1..min(n, kmax).  The completed region is sent to 1s and the right part only depends on the
    right part, so SP is a map from right (n,k) Gog trapezoids to arrays of that shape.  Counts: output
    GT, output in the right GOGAm (n,k) set (S of completed Magog (n,k) trapezoids), injectivity on
    the GT outputs, holes (right GOGAm trapezoids not hit by a GT output), admissible in BC's scan
    order.  k = 2: the sets {CB12 uses only rules i, ii, iiia, iva} (where CB12 = SP), {admissible}
    and {GT output} are compared.  k = 3 reproduces, independently, the defect-set
    sizes |D_n| of research/P06_SYNTH_R1.md section 4.1 (D_n = Gog(n,3) minus {GT output})."""
    t0 = time.time()
    if kmax is None:
        kmax = 4 if n <= 7 else 3
    rows = []
    for k in range(1, min(n, kmax) + 1):
        cells = right_cells(n, k)
        target = set()
        for c in gm.iter_magog_trapezoids(n, k):
            target.add(restrict(schutzenberger(gt_from_magog(c, n, k)), cells))
        cnt = Counter()
        images = set()
        std_rule_set = adm_set = gt_set = None
        if k == 2:
            std_rule_set, adm_set, gt_set = set(), set(), set()
        for d in gm.iter_gog_trapezoids(n, k):
            R = rho_rows(gt_from_gog(d), n)
            Xc = complete_right(R, k, "gog")
            Y, adm, _, _ = standard_procedure(Xc)
            gt = is_gt(Y)
            ones = all(Y[i - 1][j - 1] == 1 for (i, j) in itertools.product(range(1, n + 1), repeat=2)
                       if j <= i and i - j >= k)
            key = restrict(Y, cells)
            cnt["total"] += 1
            cnt["admissible"] += adm
            cnt["output_GT"] += gt
            cnt["ones_region_to_1"] += ones
            cnt["output_in_right_GOGAm"] += (key in target)
            cnt["GT_and_not_GOGAm"] += (gt and key not in target)
            cnt["admissible_not_GT"] += (adm and not gt)
            if gt:
                images.add(key)
            if k == 2:
                lg: List[str] = []
                C = complete_right(cb12_gog_to_gogam_right(R, lg), 2, "one")
                if set(lg) <= {"i", "ii", "iiia", "iva"}:
                    std_rule_set.add(d)
                if adm:
                    adm_set.add(d)
                    cnt["cb12_equals_SP_on_admissible"] += (C == Y)
                if gt:
                    gt_set.add(d)
                    cnt["GT_output_but_cb12_differs"] += (C != Y)
        row = {"k": k, "count": cnt["total"], "admissible": cnt["admissible"], "output_GT": cnt["output_GT"],
               "defects_(not_GT)": cnt["total"] - cnt["output_GT"],
               "output_in_right_GOGAm": cnt["output_in_right_GOGAm"], "GT_and_not_GOGAm": cnt["GT_and_not_GOGAm"],
               "admissible_not_GT": cnt["admissible_not_GT"],
               "ones_region_to_1_always": cnt["ones_region_to_1"] == cnt["total"],
               "injective_on_GT_outputs": len(images) == cnt["output_GT"],
               "holes_(GOGAm_not_hit)": len(target) - len(images & target), "right_GOGAm_count": len(target)}
        if k == 2:
            row["cb12_standard_rules_only"] = len(std_rule_set)
            row["standard_rules_only_==_admissible"] = std_rule_set == adm_set
            row["admissible_subset_of_GT_output"] = adm_set <= gt_set
            row["GT_output_not_admissible"] = len(gt_set - adm_set)
            row["cb12_equals_SP_on_all_admissible"] = cnt["cb12_equals_SP_on_admissible"] == len(adm_set)
            row["GT_output_but_cb12_differs"] = cnt["GT_output_but_cb12_differs"]
        rows.append(row)
    out = {"n": n, "rows": rows, "seconds": round(time.time() - t0, 2)}
    log("SP on right trapezoids n=%d: %s" % (n, [(r["k"], r["count"], r["output_GT"], r["admissible"],
                                                    r["GT_and_not_GOGAm"], r["injective_on_GT_outputs"],
                                                    r["holes_(GOGAm_not_hit)"]) for r in rows]))
    return out


def check_cb12(n: int, log=print, with_stats: bool = True) -> dict:
    """Exhaustive test of the [CB12] (n,2) bijection on canonical Gog(n,2) -> Magog(n,2), with
    the inverse, the rule usage, and the statistics claims."""
    t0 = time.time()
    rule_use = Counter()
    images = {}
    ok_inverse = True
    ok_valid = True
    stat_x11 = stat_beta16 = 0
    both = 0
    gog_all = list(gm.iter_gog_trapezoids(n, 2))
    for d in gog_all:
        log_rules: List[str] = []
        c = cb12_gog_to_magog(d, n, log_rules)
        for r in set(log_rules):
            rule_use[r] += 1
        if not gm.is_magog_trapezoid(c, n, 2):
            ok_valid = False
        images[c] = d
        if cb12_magog_to_gog(c, n) != d:
            ok_inverse = False
        if with_stats:
            Xc = complete_right(rho_rows(gt_from_gog(d), n), 2, "gog")      # completed right Gog
            Mt = gt_from_magog(c, n, 2)                                      # completed Magog
            s1 = stat_bottom(Xc) == stat_magog_top_diff(Mt)
            s2 = stat_right_n(Xc) == stat_magog_path(Mt)
            stat_x11 += s1
            stat_beta16 += s2
            both += (s1 and s2)
    mag_all = set(gm.iter_magog_trapezoids(n, 2))
    out = {"n": n, "count": len(gog_all), "images_valid_magog": ok_valid,
           "injective": len(images) == len(gog_all), "onto": set(images) == mag_all,
           "inverse_recovers": ok_inverse,
           "objects_using_rule": dict(sorted(rule_use.items())),
           "seconds": round(time.time() - t0, 2)}
    if with_stats:
        out["preserves_X11_(BC14_beta,BC16_alpha)"] = stat_x11
        out["preserves_BC16_beta"] = stat_beta16
        out["preserves_both"] = both
    log("CB12 n=%d: %s" % (n, out))
    return out


def check_left2(n: int, log=print) -> dict:
    """[BC13] left (n,2) bijection: Gog(n,2) (= left trapezoids) -> left GOGAm(n,2)."""
    t0 = time.time()
    gogam_left = set(left_rows(Y, 2) for Y in iter_gogam_gt(n)) if n <= 8 else None
    images = {}
    ok_inv = ok_inv_lit = True
    ok_x11 = True
    ok_ineq = True
    ninv_same = True
    for d in gm.iter_gog_trapezoids(n, 2):
        L = gt_from_gog(d)
        Y = left2_forward(L)
        images[Y] = L
        if left2_inverse(Y) != L:
            ok_inv = False
        if left2_inverse(Y, literal=True) != L:
            ok_inv_lit = False
        if Y[0][0] != L[0][0]:
            ok_x11 = False
        if not is_left2_gogam_ineq(Y):
            ok_ineq = False
        c1 = [r[0] for r in L]
        c1y = [r[0] for r in Y]
        if sum(c1[i] == c1[i + 1] for i in range(n - 1)) != sum(c1y[i] == c1y[i + 1] for i in range(n - 1)):
            ninv_same = False
    out = {"n": n, "count": len(images), "injective": True, "inverse_recovers": ok_inv,
           "printed_inverse_literal_recovers": ok_inv_lit, "preserves_X11": ok_x11,
           "images_satisfy_(9.1)-(9.2)": ok_ineq, "number_of_diag1_inversions_preserved": ninv_same}
    if gogam_left is not None:
        out["onto_left_GOGAm"] = set(images) == gogam_left
        out["left_GOGAm_count"] = len(gogam_left)
    out["seconds"] = round(time.time() - t0, 2)
    log("left (n,2) n=%d: %s" % (n, out))
    return out


def left_gogam_sets(n: int, kmax: Optional[int] = None):
    """Distinct left (n,k) trapezoids (rows) of all GOGAm triangles, and of all Gog triangles."""
    kmax = n if kmax is None else kmax
    gl = {k: set() for k in range(1, kmax + 1)}
    for Y in iter_gogam_gt(n):
        for k in range(1, kmax + 1):
            gl[k].add(left_rows(Y, k))
    return gl


def check_left_conjectures(n: int, log=print) -> dict:
    """[BC13] Conj 3.2 / 4.4 = [BC14] Conj 7.2 / 9.5: #left Gog(n,k) = #left GOGAm(n,k), refined by
    the bottom entry X_{1,1}; plus the completion claims (Prop 2.9(2)) and (9.1)-(9.2)."""
    t0 = time.time()
    gogam = list(iter_gogam_gt(n))
    gogam_set = set(gogam)
    gog = list(iter_gog_gt(n))
    rows = []
    for k in range(1, n + 1):
        GL = Counter()
        seen = set()
        for T in gog:
            L = left_rows(T, k)
            if L not in seen:
                seen.add(L)
                GL[L[0][0]] += 1
        ML = Counter()
        seen_m = set()
        compl_ok = True
        for Y in gogam:
            L = left_rows(Y, k)
            if L not in seen_m:
                seen_m.add(L)
                ML[L[0][0]] += 1
                if complete_left_gogam(L, k) not in gogam_set:
                    compl_ok = False
        rows.append({"k": k, "left_gog": sum(GL.values()), "left_gogam": sum(ML.values()),
                     "equal": sum(GL.values()) == sum(ML.values()),
                     "refined_by_X11_equal": GL == ML,
                     "by_X11_gog": dict(sorted(GL.items())), "by_X11_gogam": dict(sorted(ML.items())),
                     "gogam_completion_is_gogam": compl_ok})
    out = {"n": n, "rows": rows, "seconds": round(time.time() - t0, 2)}
    log("left conjectures n=%d: %s" % (n, [(r['k'], r['left_gog'], r['left_gogam'], r['refined_by_X11_equal']) for r in rows]))
    return out


def pentagon_params(n: int):
    """All [BC16] Def 4.1 parameter sets (k, l, m) for size n: max(k,l,m) <= n,
    max(k,l) <= m <= k+l-1."""
    out = []
    for k in range(1, n + 1):
        for l in range(1, n + 1):
            for m in range(max(k, l), min(n, k + l - 1) + 1):
                out.append((k, l, m))
    return out


def check_pentagons(n: int, log=print, params=None) -> dict:
    """[BC16] Conj 4.4 (= [BC14] Conj 7.3 refined; contains [BC13] Conj 3.2/4.4/4.7 and [Bia18]
    Conj 4.6/4.8/4.9): Gog and GOGAm (k,l,m,n) pentagons with bottom entry x are equinumerous,
    for all parameter triples at size n.  Pentagons are the distinct restrictions of all Gog
    (resp. GOGAm = S(Magog)) triangles; computed hierarchically through the right-k restrictions."""
    t0 = time.time()
    params = pentagon_params(n) if params is None else params
    byk = defaultdict(list)
    for (k, l, m) in params:
        byk[k].append((l, m))
    gog = list(iter_gog_gt(n))
    gogam = list(iter_gogam_gt(n))
    res = []
    bad = []
    for k in sorted(byk):
        rc = right_cells(n, k)
        RG = set(restrict(T, rc) for T in gog)
        RM = set(restrict(Y, rc) for Y in gogam)
        for (l, m) in byk[k]:
            pc = pentagon_cells(n, k, l, m)
            idx = [rc.index(c) for c in pc]
            i11 = pc.index((1, 1))
            G = Counter(v[i11] for v in set(tuple(r[i] for i in idx) for r in RG))
            M = Counter(v[i11] for v in set(tuple(r[i] for i in idx) for r in RM))
            ok = G == M
            res.append({"k": k, "l": l, "m": m, "gog": sum(G.values()), "gogam": sum(M.values()),
                        "by_x_equal": ok, "by_x": [G.get(x, 0) for x in range(1, n + 1)]})
            if not ok:
                bad.append({"k": k, "l": l, "m": m, "gog": dict(G), "gogam": dict(M)})
    out = {"n": n, "parameter_sets": len(params), "all_equal_by_x": not bad,
           "failures": bad, "table": res, "seconds": round(time.time() - t0, 2)}
    log("pentagons n=%d: %d parameter sets, all equal by x: %s (%.1fs)" % (n, len(params), not bad, time.time() - t0))
    return out


def check_pent3(nmax: int, log=print) -> dict:
    """[BC16] 5.3 table: bijection (3,3,3,n) Gog -> GOGAm pentagons; which cases are standard;
    the printed characterisations against restrictions of whole triangles (small n)."""
    rows = []
    for n in range(3, nmax + 1):
        rng = range(1, n + 1)
        gog = [p for p in itertools.product(rng, repeat=6) if pent3_is_gog(p, n)]
        img = {}
        std_same = Counter()
        for p in gog:
            q = pent3_forward(p, n)
            img[q] = p
            std_same[(pent3_pattern(p), pent3_standard(p) == q)] += 1
        gogam = set(p for p in itertools.product(rng, repeat=6) if pent3_is_gogam(p, n))
        inv_ok = all(pent3_inverse(q, n) == p for q, p in img.items())
        rows.append({"n": n, "gog": len(gog), "gogam": len(gogam), "injective": len(img) == len(gog),
                     "onto": set(img) == gogam, "inverse_ok": inv_ok,
                     "pattern_vs_standard": {"%s%s" % ("".join(map(str, k[0])), "=SP" if k[1] else "!=SP"): v
                                             for k, v in sorted(std_same.items())}})
    log("pent3: %s" % [(r['n'], r['gog'], r['gogam'], r['onto'], r['inverse_ok']) for r in rows])
    return {"rows": rows}


def check_pent3_characterisation(n: int, log=print) -> dict:
    cells = [(3, 1), (2, 1), (1, 1), (3, 2), (2, 2), (3, 3)]     # (a, b, c, d, e, f)
    G = set(restrict(T, cells) for T in iter_gog_gt(n))
    M = set(restrict(T, cells) for T in iter_gogam_gt(n))
    rng = range(1, n + 1)
    Gp = set(p for p in itertools.product(rng, repeat=6) if pent3_is_gog(p, n))
    Mp = set(p for p in itertools.product(rng, repeat=6) if pent3_is_gogam(p, n))
    out = {"n": n, "gog_restrictions": len(G), "gog_printed": len(Gp), "gog_equal": G == Gp,
           "gogam_restrictions": len(M), "gogam_printed": len(Mp), "gogam_equal": M == Mp}
    log("pent3 characterisation n=%d: %s" % (n, out))
    return out


def check_statistics_triangles(n: int, log=print) -> dict:
    """[BC14] Conj 8.1 and [BC16] Conj 3.3 on triangles: joint distributions."""
    t0 = time.time()
    G = Counter()
    for T in iter_gog_gt(n):
        G[(stat_left_one(T), stat_bottom(T), stat_right_n(T))] += 1
    Mg = Counter()
    Ga = Counter()
    for T in iter_magog_gt(n):
        Y = schutzenberger(T)
        a = stat_alpha_gogam_bc14(Y)
        b = stat_magog_top_diff(T)
        c = stat_magog_path(T)
        Mg[(a, b, c)] += 1
        # GOGAm side (by construction the same numbers; recorded as a sanity check)
        Ga[(stat_alpha_gogam_bc14(Y), stat_bottom(Y), stat_magog_path(schutzenberger(Y)))] += 1

    def marg(C, idx):
        out = Counter()
        for key, v in C.items():
            out[tuple(key[i] for i in idx)] += v
        return out

    res = {"n": n}
    names = ["alpha", "beta", "gamma"]
    for idx in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
        nm = "".join(names[i][0] for i in idx)
        res["equal_" + nm] = marg(G, idx) == marg(Mg, idx)
    res["gogam_equals_magog_triple"] = Ga == Mg
    res["bc16_table_beta_gamma"] = {"%d,%d" % key: v for key, v in sorted(marg(G, (1, 2)).items())}
    res["seconds"] = round(time.time() - t0, 2)
    log("statistics triangles n=%d: %s" % (n, {k: v for k, v in res.items() if k.startswith('equal')}))
    return res


def check_statistics_trapezoids(n: int, log=print) -> dict:
    """[BC16] Conj 3.4: (alpha, beta) = (X_11, #{k: X_kk = n}) on completed right Gog (n,k)
    trapezoids vs (top difference, path statistic) on completed Magog (n,k) trapezoids."""
    t0 = time.time()
    rows = []
    for k in range(1, n + 1):
        G = Counter()
        for d in gm.iter_gog_trapezoids(n, k):
            Xc = complete_right(rho_rows(gt_from_gog(d), n), k, "gog")
            G[(stat_bottom(Xc), stat_right_n(Xc))] += 1
        M = Counter()
        for c in gm.iter_magog_trapezoids(n, k):
            Mt = gt_from_magog(c, n, k)
            M[(stat_magog_top_diff(Mt), stat_magog_path(Mt))] += 1
        rows.append({"k": k, "count": sum(G.values()), "joint_equal": G == M,
                     "alpha_equal": marg1(G, 0) == marg1(M, 0), "beta_equal": marg1(G, 1) == marg1(M, 1)})
    out = {"n": n, "rows": rows, "seconds": round(time.time() - t0, 2)}
    log("statistics trapezoids n=%d: %s" % (n, [(r['k'], r['joint_equal']) for r in rows]))
    return out


def marg1(C: Counter, i: int) -> Counter:
    out = Counter()
    for key, v in C.items():
        out[key[i]] += v
    return out


def check_inversions_coinversions(n: int, log=print) -> dict:
    """[BC14] Table 1, Prop 11.2 (determinant), Thm 11.3 (A_n), uniqueness, Mahonian antidiagonal,
    #(-1) = n(n-1)/2 - mu - nu, MRR inversion number, Prop 11.5 (both versions)."""
    t0 = time.time()
    J = Counter()
    ok_minus = ok_mrr = ok_asm = True
    ok_mrr_plus = True
    prop_exact = prop_atmost = True
    prop_R_exact = prop_R_atmost = True
    L_gog = R_gog = True
    for T in iter_gog_gt(n):
        mu = len(inversions(T))
        nu = len(coinversions(T))
        J[(mu, nu)] += 1
        M = gog_to_asm(T)
        if not is_asm(M):
            ok_asm = False
        if sum(1 for r in M for v in r if v == -1) != n * (n - 1) // 2 - mu - nu:
            ok_minus = False
        I = asm_mrr_inversions(M)
        if I != mu:
            ok_mrr = False
        if I != mu + sum(1 for r in M for v in r if v == -1):
            ok_mrr_plus = False
        if n >= 3:
            k = _row_n_minus_1_k(T)
            LX = left_standardization(T)
            RX = right_standardization(T)
            if not is_gog_gt(LX):
                L_gog = False
            if not is_gog_gt(RX):
                R_gog = False
            lmu, lnu = len(inversions(LX)), len(coinversions(LX))
            rmu, rnu = len(inversions(RX)), len(coinversions(RX))
            if not (lnu == nu - n + k + 1 and lmu <= mu):
                prop_exact = False
            if not (lnu <= nu - n + k + 1 and lmu <= mu):
                prop_atmost = False
            if not (rmu == mu - k and rnu <= nu):
                prop_R_exact = False
            if not (rmu <= mu - k and rnu <= nu):
                prop_R_atmost = False
    # Theorem 11.3
    N = n * (n - 1) // 2
    occurring = set(J)
    predicted = set((i, j) for i in range(N + 1) for j in range(N + 1) if in_A(n, i, j))
    uniq = {}
    for k in range(n):
        key = (k * (k + 1) // 2, (n - k - 1) * (n - k) // 2)
        D = diamond_triangle(n, k)
        uniq[k] = {"count": J.get(key, 0), "diamond_is_gog": is_gog_gt(D),
                   "diamond_mu_nu": [len(inversions(D)), len(coinversions(D))] == list(key),
                   "bottom_is_n_minus_k": D[0][0] == n - k}
    # determinant
    det_ok = None
    if n <= 7:
        P = poly_det(z_matrix(n))
        Z = {(nu, mu): c for (mu, nu), c in J.items()}      # x^nu y^mu
        det_ok = (P == Z)
    # Mahonian antidiagonal
    mahon = Counter()
    for perm in itertools.permutations(range(n)):
        mahon[sum(1 for a in range(n) for b in range(a + 1, n) if perm[a] > perm[b])] += 1
    anti_ok = all(J.get((i, N - i), 0) == mahon[i] for i in range(N + 1))
    symmetric = all(J.get((b, a), 0) == v for (a, b), v in J.items())
    table1 = {3: PAPER_EXAMPLES["table1_n3"], 4: PAPER_EXAMPLES["table1_n4"]}.get(n)
    out = {"n": n, "joint_mu_nu": {"%d,%d" % k: v for k, v in sorted(J.items())},
           "thm11_3_set_equal": occurring == predicted, "unique_extremal": uniq,
           "prop11_2_determinant": det_ok, "antidiagonal_mahonian": anti_ok, "distribution_symmetric": symmetric,
           "table1_equal": (None if table1 is None else Counter(table1) == J),
           "gog_to_asm_valid": ok_asm, "minus_ones_formula": ok_minus, "mu_equals_MRR_inv": ok_mrr,
           "MRR_inv_equals_mu_plus_minus_ones": ok_mrr_plus,
           "L_is_gog": L_gog, "R_is_gog": R_gog,
           "prop11_5_arxiv_exact_L": prop_exact, "prop11_5_bia18_atmost_L": prop_atmost,
           "prop11_5_arxiv_R": prop_R_exact, "prop11_5_bia18_atmost_R": prop_R_atmost,
           "seconds": round(time.time() - t0, 2)}
    log("inv/coinv n=%d: %s" % (n, {k: v for k, v in out.items() if k not in ('joint_mu_nu', 'unique_extremal')}))
    return out


# ---- restriction / completion claims ------------------------------------------------------

def fibre_minima(objs: Iterable[Tuple[int, ...]], idx: Sequence[int]):
    """Group tuples by their projection onto positions idx; return {projection: entrywise min}
    and whether every minimum is itself one of the grouped tuples (min attained)."""
    groups: Dict[Tuple[int, ...], List[int]] = {}
    members: Dict[Tuple[int, ...], set] = defaultdict(set)
    for o in objs:
        key = tuple(o[i] for i in idx)
        cur = groups.get(key)
        groups[key] = list(o) if cur is None else [min(a, b) for a, b in zip(cur, o)]
        members[key].add(o)
    mins = {k: tuple(v) for k, v in groups.items()}
    attained = all(mins[k] in members[k] for k in mins)
    return mins, attained


def check_cb12_restrictions(n: int, log=print) -> dict:
    """[CB12] 3.5.1 ((n,1) sub-case = standard procedure, only rules (i),(ii)); [CB12] 3.5.2
    ((n,2,k) sub-trapezoids); [BC16] 5.1 / [BC13] 4.4 ((2,l,m,n) pentagons = (n,l,2) rectangles
    via minimal completions)."""
    t0 = time.time()
    out = {"n": n}
    cells2 = right_cells(n, 2)
    # right (n,2) Gog trapezoids as tuples over cells2, and their CB12 images
    gog_r = {}
    for d in gm.iter_gog_trapezoids(n, 2):
        R = rho_rows(gt_from_gog(d), n)
        Xc = complete_right(R, 2, "gog")
        key = restrict(Xc, cells2)
        Yr = cb12_gog_to_gogam_right(R)
        gog_r[key] = restrict(complete_right(Yr, 2, "one"), cells2)
    gogam_r = set()
    for c in gm.iter_magog_trapezoids(n, 2):
        Y = schutzenberger(gt_from_magog(c, n, 2))
        gogam_r.add(restrict(Y, cells2))
    out["cb12_image_is_right_gogam_set"] = set(gog_r.values()) == gogam_r
    # (n,1): second diagonal minimal, X_{i+1,i} = i
    ok_sp = ok_rules = True
    imgs = set()
    for a in gm.iter_gog_trapezoids(n, 1):
        # embed: left column d_{r,1}, second column d_{r,2} = r+1 (maximal); rows of length 2 except last
        d = tuple((row[0], r + 1) if r <= n - 1 else (row[0],) for r, row in enumerate(a, start=1))
        R = rho_rows(gt_from_gog(d), n)
        lg: List[str] = []
        Yr = cb12_gog_to_gogam_right(R, lg)
        if not set(lg) <= {"i", "ii"}:
            ok_rules = False
        Xc = complete_right(R, 2, "gog")
        Ysp = standard_procedure(Xc)[0]
        if complete_right(Yr, 2, "one") != Ysp:
            ok_sp = False
        imgs.add(restrict(complete_right(Yr, 2, "one"), cells2))
    gogam1 = set(restrict(schutzenberger(gt_from_magog(c, n, 1)), cells2) for c in gm.iter_magog_trapezoids(n, 1))
    out["n1_only_rules_i_ii"] = ok_rules
    out["n1_equals_standard_procedure"] = ok_sp
    out["n1_onto_gogam_n1"] = imgs == gogam1
    # (n,2,k): Gog: X_jj = n for j >= k and X_{j,j-1} = max(X_{k,k-1}, j-1) for j >= k;
    #          Magog: X_{ij} = 1 for j <= k (canonical c_{r,s} = 1 for s <= k)
    sub = {}
    for k in range(1, n + 1):
        G = set()
        for key, img in gog_r.items():
            vals = dict(zip(cells2, key))
            okg = all(vals[(j, j)] == n for j in range(max(k, 1), n + 1))
            okg = okg and all(vals[(j, j - 1)] == max(vals[(k, k - 1)] if k >= 2 else 0, j - 1)
                              for j in range(max(k, 2), n + 1))
            if okg:
                G.add(key)
        M = set()
        for c in gm.iter_magog_trapezoids(n, 2):
            if all(v == 1 for row in c for v in row[:k]):
                M.add(restrict(schutzenberger(gt_from_magog(c, n, 2)), cells2))
        sub[k] = {"gog": len(G), "magog": len(M), "bijection": set(gog_r[g] for g in G) == M}
    out["n2k_subtrapezoids_as_printed"] = sub
    # variant that holds for our implementation: Gog X_{ij} = j (j <= k) <-> GOGAm X_{ij} = 1 (j <= k)
    var = {}
    for k in range(1, n + 1):
        G = set(key for key in gog_r if all(v == j for (i, j), v in zip(cells2, key) if j <= k))
        M = set(key for key in gogam_r if all(v == 1 for (i, j), v in zip(cells2, key) if j <= k))
        var[k] = {"gog": len(G), "gogam": len(M), "bijection": set(gog_r[g] for g in G) == M,
                  "size_is_#(n-k,2)": len(G) == (gm.count_gog_dp(n - k, 2) if n - k >= 2 else 1)}
    out["n2k_variant_gogam"] = var
    # (2,l,m,n) pentagons with minimal completions inside right (n,2) trapezoids
    pent = {}
    allok = True
    for l in range(1, n + 1):
        for m in range(max(2, l), min(n, l + 1) + 1):
            pc = pentagon_cells(n, 2, l, m)
            idx = [cells2.index(c) for c in pc]
            gmins, g_att = fibre_minima(gog_r.keys(), idx)
            mmins, m_att = fibre_minima(gogam_r, idx)
            imgs = set(gog_r[v] for v in gmins.values())
            ok = imgs == set(mmins.values())
            # Prop 4.2 completion restricted to the trapezoid equals the GOGAm fibre minimum
            p42 = all(restrict(complete_pentagon_gogam(dict(zip(pc, k)), n, 2), cells2) == v
                      for k, v in mmins.items())
            pent["l=%d,m=%d" % (l, m)] = {"pentagons": len(gmins), "gogam_pentagons": len(mmins),
                                          "min_attained": [g_att, m_att], "bijection_on_min_completions": ok,
                                          "prop4_2_completion_is_min": p42}
            allok &= ok
    out["pentagons_2lmn"] = pent
    out["pentagons_2lmn_all_ok"] = allok
    out["seconds"] = round(time.time() - t0, 2)
    log("CB12 restrictions n=%d: image=%s n1=%s/%s/%s n2k=%s pent=%s" % (
        n, out["cb12_image_is_right_gogam_set"], ok_rules, ok_sp, out["n1_onto_gogam_n1"],
        [k for k, v in sub.items() if v["bijection"]], allok))
    log("   (n,2,k) variant Gog X_ij=j (j<=k) <-> GOGAm X_ij=1 (j<=k): %s" % (all(v["bijection"] for v in var.values())))
    return out


def check_left2_restrictions(n: int, log=print) -> dict:
    """[BC16] 5.5: the left (n,2) bijection restricts to (k,2,m,n) pentagons (minimal completions
    inside left (n,2) trapezoids); [BC13] 4.4: on (n,2,2) rectangles it agrees with [CB12]."""
    t0 = time.time()
    cellsL = left_cells(n, 2)
    gog_l = {}
    for d in gm.iter_gog_trapezoids(n, 2):
        L = gt_from_gog(d)
        key = tuple(v for r in L for v in r)
        Y = left2_forward(L)
        gog_l[key] = tuple(v for r in Y for v in r)
    gogam_l = set()
    for c in gm.iter_magog_triangles(n):
        Y = schutzenberger(gt_from_magog(c, n, n))
        gogam_l.add(tuple(v for r in left_rows(Y, 2) for v in r))
    out = {"n": n, "left_image_is_left_gogam_set": set(gog_l.values()) == gogam_l}
    pent = {}
    allok = True
    for k in range(1, n + 1):
        for m in range(max(k, 2), min(n, k + 1) + 1):
            pc = pentagon_cells(n, k, 2, m)
            idx = [cellsL.index(c) for c in pc]
            gmins, g_att = fibre_minima(gog_l.keys(), idx)
            mmins, m_att = fibre_minima(gogam_l, idx)
            imgs = set(gog_l[v] for v in gmins.values())
            ok = imgs == set(mmins.values())
            pent["k=%d,m=%d" % (k, m)] = {"pentagons": len(gmins), "gogam_pentagons": len(mmins),
                                          "min_attained": [g_att, m_att], "bijection_on_min_completions": ok}
            allok &= ok
    out["pentagons_k2mn"] = pent
    out["pentagons_k2mn_all_ok"] = allok
    # (n,2,2) rectangle: cells (1,1),(2,1),(2,2),(3,2); compare the two induced maps
    rect = [(1, 1), (2, 1), (2, 2), (3, 2)]
    if n >= 3:
        cells2 = right_cells(n, 2)
        # right side: minimal right (n,2) Gog completion of each rectangle, CB12, restrict
        gog_r = {}
        for d in gm.iter_gog_trapezoids(n, 2):
            R = rho_rows(gt_from_gog(d), n)
            gog_r[restrict(complete_right(R, 2, "gog"), cells2)] = restrict(
                complete_right(cb12_gog_to_gogam_right(R), 2, "one"), cells2)
        idxR = [cells2.index(c) for c in rect]
        gminsR, _ = fibre_minima(gog_r.keys(), idxR)
        mapR = {k: tuple(gog_r[v][i] for i in idxR) for k, v in gminsR.items()}
        idxL = [cellsL.index(c) for c in rect]
        gminsL, _ = fibre_minima(gog_l.keys(), idxL)
        mapL = {k: tuple(gog_l[v][i] for i in idxL) for k, v in gminsL.items()}
        out["rectangle_n22"] = {"rectangles": len(mapL), "same_domain": set(mapL) == set(mapR),
                                "maps_equal": mapL == mapR,
                                "disagreements": sum(1 for k in mapL if mapR.get(k) != mapL[k])}
    out["seconds"] = round(time.time() - t0, 2)
    log("left restrictions n=%d: image=%s pent=%s rect=%s" % (n, out["left_image_is_left_gogam_set"], allok,
                                                                 out.get("rectangle_n22")))
    return out


def check_completions(n: int, log=print) -> dict:
    """[BC13] Prop 2.5, Prop 2.9 / Lemma 2.10, Prop 4.3; [BC16] Lemma 4.3(1), Prop 4.2."""
    t0 = time.time()
    gog = list(iter_gog_gt(n))
    gogam = list(iter_gogam_gt(n))
    gogam_set = set(gogam)
    out = {"n": n}
    for k in range(1, n + 1):
        # Prop 2.5(2): left Gog completion = fibre minimum and is Gog
        fib = defaultdict(list)
        for T in gog:
            fib[left_rows(T, k)].append(T)
        ok25 = True
        for L, Ts in fib.items():
            mn = to_tri(tuple(min(v) for v in zip(*[T[i] for T in Ts])) for i in range(n))
            if complete_left_gog(L, k) != mn or mn not in set(Ts):
                ok25 = False
                break
        # Prop 2.9(2): left GOGAm completion is GOGAm and is the fibre minimum
        fibm = defaultdict(list)
        for Y in gogam:
            fibm[left_rows(Y, k)].append(Y)
        ok29 = True
        for L, Ys in fibm.items():
            mn = to_tri(tuple(min(v) for v in zip(*[Y[i] for Y in Ys])) for i in range(n))
            if complete_left_gogam(L, k) != mn or mn not in gogam_set:
                ok29 = False
                break
        # Lemma 2.10(i) / [BC16] Lemma 4.3(1): replacing X_{ij} (i-j >= k) by 1 keeps GOGAm
        ok210 = all(complete_right(right_rows(Y, k), k, "one") in gogam_set for Y in gogam)
        # Prop 4.3: SP on the n-k+1 rightmost NW-SE diagonals of the left Gog completion
        ok43 = True
        for L in fib:
            Xc = complete_left_gog(L, k)
            A = mutable(Xc)
            for (i, j) in scan_order_inversions(Xc):
                if j >= k:
                    for p in range(1, n - i + 1):
                        A[i + p - 1][j + p - 1] -= 1
            Yc = to_tri(A)
            if not is_gt(Yc) or any(Yc[i + l - 1][k + l - 1] != Xc[i - 1][k - 1]
                                    for i in range(k, n + 1) for l in range(1, n - i + 1)):
                ok43 = False
                break
        out["k=%d" % k] = {"prop2_5_left_gog_min_completion": ok25, "prop2_9_left_gogam_min_completion": ok29,
                           "lemma2_10_ones_region": ok210, "prop4_3_sp_on_right_part": ok43}
    # [BC16] Prop 4.2: pentagon completion is GOGAm, for every pentagon of every GOGAm triangle
    ok42 = True
    for (kr, ll, m) in pentagon_params(n):
        pc = pentagon_cells(n, kr, ll, m)
        for Y in gogam:
            C = complete_pentagon_gogam({c: Y[c[0] - 1][c[1] - 1] for c in pc}, n, kr)
            if C not in gogam_set:
                ok42 = False
                break
        if not ok42:
            break
    out["bc16_prop4_2_pentagon_completion_gogam"] = ok42
    out["seconds"] = round(time.time() - t0, 2)
    log("completions n=%d: %s" % (n, out))
    return out


def iter_left2_gogam_ineq(n: int) -> Iterator[Tri]:
    """All left (n,2) GT trapezoids of positive integers satisfying (9.1)-(9.2) (DFS from the
    top row down).  Rows are returned bottom first (left_rows format)."""
    rows: List[Tuple[int, ...]] = [None] * (n + 1)

    def rec(i):
        if i == 0:
            yield tuple(rows[1:])
            return
        up = rows[i + 1] if i < n else None
        if i == n:
            cands = [(x1, x2) for x2 in range(1, min(2, n) + 1) for x1 in range(1, x2 + 1)] if n >= 2 else [(1,)]
            if n == 1:
                cands = [(1,)]
        elif i >= 2:
            cands = [(x1, x2) for x1 in range(up[0], up[1] + 1)
                     for x2 in range(up[1], n - i + 2 + 1)]
        else:
            cands = [(x1,) for x1 in range(up[0], up[1] + 1)]
        for r in cands:
            if i < n and up[1] - r[0] + up[0] > n - (i + 1) + 1:
                continue            # (9.2) for row i+1
            if i >= 2 and r[1] > n - i + 2:
                continue            # (9.1)
            rows[i] = r
            yield from rec(i - 1)

    yield from rec(n)


def check_left2_large(n: int, log=print) -> dict:
    """Left (n,2) bijection against the (9.1)-(9.2) set (no S needed); feasible for n <= 10."""
    t0 = time.time()
    target = set(iter_left2_gogam_ineq(n))
    images = set()
    ok_inv = ok_x11 = True
    cnt = 0
    for d in gm.iter_gog_trapezoids(n, 2):
        cnt += 1
        L = gt_from_gog(d)
        Y = left2_forward(L)
        images.add(Y)
        if left2_inverse(Y) != L:
            ok_inv = False
        if Y[0][0] != L[0][0]:
            ok_x11 = False
    out = {"n": n, "gog": cnt, "ineq_set": len(target), "injective": len(images) == cnt,
           "onto_ineq_set": images == target, "inverse_recovers": ok_inv, "preserves_X11": ok_x11,
           "seconds": round(time.time() - t0, 2)}
    log("left (n,2) vs (9.1)-(9.2) n=%d: %s" % (n, out))
    return out


def check_left2_ineq_characterisation(n: int, log=print) -> dict:
    """(9.1)-(9.2) set == left (n,2) restrictions of all GOGAm triangles (S-based)."""
    t0 = time.time()
    A = set(iter_left2_gogam_ineq(n))
    B = set(left_rows(Y, 2) for Y in iter_gogam_gt(n))
    out = {"n": n, "ineq": len(A), "S_based": len(B), "equal": A == B, "seconds": round(time.time() - t0, 2)}
    log("(9.1)-(9.2) characterisation n=%d: %s" % (n, out))
    return out


# ---- fast statistics on canonical (Zeilberger) coordinates -------------------------------

def fast_stats_gog_triangle(a) -> Tuple[int, int, int]:
    """(alpha_BC14, X_11, #{X_kk = n}) of the BC Gog triangle X = reversed(a)."""
    n = len(a)
    return (sum(1 for r in a if r[0] == 1), a[n - 1][0], sum(1 for r in a if r[-1] == n))


def fast_top_diff(c, n: int) -> int:
    """sum X_{n,.} - sum X_{n-1,.} of the completed Magog triangle of canonical rows c (k rows)."""
    k = len(c)
    s = 1 if k < n else 0          # row n (= (1,)) when not stored
    for r in range(1, k + 1):
        row = c[r - 1]
        s += row[-1]
        if r <= n - 1:
            s -= row[-2]
    for r in range(k + 1, n):      # stored rows end at k; rows k+1..n-1 contribute 1 - 1 = 0
        pass
    return s


def fast_path_stat(c, n: int) -> int:
    """[BC16] beta_Magog on the completed Magog triangle of canonical rows c (k rows)."""
    k = len(c)
    first = c[0]
    top = 0
    for s in range(len(first), 0, -1):
        if first[s - 1] == s:
            top = s
            break
    if top == 0:
        return 0
    r, s = 1, top
    while s > 1:
        a = c[r][s - 2] if r < k else 1          # c_{r+1, s-1}
        b = c[r - 1][s - 2] if r <= k else 1     # c_{r, s-1}
        if a == b:
            r += 1
        s -= 1
    return r


def check_statistics_fast(n: int, log=print, with_alpha_bc14: bool = True) -> dict:
    """Streaming version (no storage) of the triangle and trapezoid statistics checks:
    [BC16] Conj 3.3 (triangles), Conj 3.4 (all k), [BC14] Conj 8.1 (triangles; the Magog alpha
    needs S)."""
    t0 = time.time()
    G = Counter()
    for a in gm.iter_gog_triangles(n):
        G[fast_stats_gog_triangle(a)] += 1
    M = Counter()
    for c in gm.iter_magog_triangles(n):
        al = stat_alpha_gogam_bc14(schutzenberger(gt_from_magog(c, n, n))) if with_alpha_bc14 else 0
        M[(al, fast_top_diff(c, n), fast_path_stat(c, n))] += 1
    res = {"n": n, "triangles": sum(G.values())}
    names = ["alpha", "beta", "gamma"]
    for idx in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
        if not with_alpha_bc14 and 0 in idx:
            continue
        mg = Counter()
        mm = Counter()
        for key, v in G.items():
            mg[tuple(key[i] for i in idx)] += v
        for key, v in M.items():
            mm[tuple(key[i] for i in idx)] += v
        res["tri_equal_" + "".join(names[i][0] for i in idx)] = mg == mm
    bg = Counter()
    for key, v in G.items():
        bg[(key[1], key[2])] += v
    bm = Counter()
    for key, v in M.items():
        bm[(key[1], key[2])] += v
    res["tri_joint_X11_rightn_gog"] = {"%d,%d" % k: v for k, v in sorted(bg.items())}
    res["tri_joint_topdiff_path_magog"] = {"%d,%d" % k: v for k, v in sorted(bm.items())}
    if n == 8:
        # [BC16] 3.3.3 prints the joint (alpha, beta) table for n = 8 (rows and columns labelled 8..1)
        ref = PAPER_EXAMPLES["bc16_n8_table_rows_8_to_1"]
        tg = [[bg.get((a, b), 0) for b in range(8, 0, -1)] for a in range(8, 0, -1)]
        tm = [[bm.get((a, b), 0) for b in range(8, 0, -1)] for a in range(8, 0, -1)]
        res["bc16_n8_table_equals_gog"] = tg == ref
        res["bc16_n8_table_equals_magog"] = tm == ref
    if with_alpha_bc14:
        res["alpha_bc14_gog"] = {str(k): v for k, v in sorted(marg1(G, 0).items())}
        res["alpha_bc14_magog"] = {str(k): v for k, v in sorted(marg1(M, 0).items())}
    trap = []
    for k in range(1, n + 1):
        GG = Counter()
        for d in gm.iter_gog_trapezoids(n, k):
            GG[(n + 1 - d[n - 1][0], sum(1 for r in d if r[0] == 1))] += 1
        MM = Counter()
        for c in gm.iter_magog_trapezoids(n, k):
            MM[(fast_top_diff(c, n), fast_path_stat(c, n))] += 1
        trap.append({"k": k, "count": sum(GG.values()), "joint_equal": GG == MM,
                     "alpha_equal": marg1(GG, 0) == marg1(MM, 0), "beta_equal": marg1(GG, 1) == marg1(MM, 1)})
    res["trapezoids"] = trap
    res["seconds"] = round(time.time() - t0, 2)
    log("fast statistics n=%d: %s; trapezoids %s" % (
        n, {k: v for k, v in res.items() if k.startswith("tri_equal")}, [(r["k"], r["joint_equal"]) for r in trap]))
    return res


# ---- k >= 3: are the structures respected by [CB12] at k = 2 count-compatible? ------------

def right_trapezoid_sets(n: int, k: int):
    """Right (n,k) Gog trapezoids (rho of the canonical first-k-column trapezoids, completed by
    X_ij = j) and right (n,k) GOGAm trapezoids (S of the completed Magog (n,k) trapezoids), as
    tuples over right_cells(n,k); plus the [BC16] beta statistic of each (Gog: #{X_kk = n};
    GOGAm: path statistic of the Magog preimage)."""
    cells = right_cells(n, k)
    G = {}
    for d in gm.iter_gog_trapezoids(n, k):
        Xc = complete_right(rho_rows(gt_from_gog(d), n), k, "gog")
        G[restrict(Xc, cells)] = stat_right_n(Xc)
    M = {}
    for c in gm.iter_magog_trapezoids(n, k):
        Mt = gt_from_magog(c, n, k)
        M[restrict(schutzenberger(Mt), cells)] = stat_magog_path(Mt)
    return cells, G, M


def check_k_constraints(n: int, k: int, log=print) -> dict:
    """For right (n,k) trapezoids compare, Gog side vs GOGAm side, the joint distribution of the
    features that the [CB12] map respects at k = 2:
      x   = X_{1,1}                                   ([CB12] 3.5.3)
      b   = [BC16] beta                               (verified for CB12 here)
      e_j = embedded (n,j) objects, j < k             (last k-j SW-NE diagonals at the minimum:
                                                       j on the Gog side, 1 on the GOGAm side)
      v_q = lower-left block X_ij minimal for j <= q  (Gog: X_ij = j; GOGAm: X_ij = 1)
      p_{l,m} = being the minimal completion of its (k,l,m,n) pentagon (inside right (n,k)).
    A bijection respecting a set of features exists iff the joint distributions agree."""
    t0 = time.time()
    cells, G, M = right_trapezoid_sets(n, k)
    pos = {c: t for t, c in enumerate(cells)}

    def feats(obj, side):
        f = {}
        f["x"] = obj[pos[(1, 1)]]
        low = (lambda i, j: j) if side == "gog" else (lambda i, j: 1)
        f["e"] = tuple(all(obj[pos[(i, j)]] == low(i, j) for (i, j) in cells if i - j >= jj)
                       for jj in range(1, k))
        f["v"] = tuple(all(obj[pos[(i, j)]] == low(i, j) for (i, j) in cells if j <= q)
                       for q in range(1, n + 1))
        return f

    FG = {o: feats(o, "gog") for o in G}
    FM = {o: feats(o, "gogam") for o in M}
    for o in G:
        FG[o]["b"] = G[o]
    for o in M:
        FM[o]["b"] = M[o]
    # pentagon minimal completions
    pl = [(l, m) for (kk, l, m) in pentagon_params(n) if kk == k and not (l == n and m == n)]
    for side, S_, F in (("gog", G, FG), ("gogam", M, FM)):
        for o in F:
            F[o]["p"] = []
        for (l, m) in pl:
            idx = [pos[c] for c in pentagon_cells(n, k, l, m)]
            mins, att = fibre_minima(S_.keys(), idx)
            if not att:
                log("  warning: fibre minimum not attained (%s, l=%d, m=%d)" % (side, l, m))
            mset = set(mins.values())
            for o in F:
                F[o]["p"].append(o in mset)
        for o in F:
            F[o]["p"] = tuple(F[o]["p"])

    def compare(keys):
        cg = Counter(tuple(FG[o][q] for q in keys) for o in FG)
        cm = Counter(tuple(FM[o][q] for q in keys) for o in FM)
        diff = sum(abs(cg[t] - cm[t]) for t in set(cg) | set(cm)) // 2
        return cg == cm, diff, len(cg)

    combos = [("x",), ("b",), ("x", "b"), ("e",), ("v",), ("p",), ("x", "e"), ("x", "v"), ("x", "p"),
              ("x", "b", "e"), ("x", "b", "v"), ("x", "b", "p"), ("e", "v"), ("e", "p"), ("v", "p"),
              ("x", "e", "v"), ("x", "e", "p"), ("x", "v", "p"), ("x", "b", "e", "v"),
              ("x", "b", "e", "p"), ("x", "b", "v", "p"), ("x", "e", "v", "p"), ("x", "b", "e", "v", "p")]
    res = {}
    for keys in combos:
        eq, diff, ncls = compare(keys)
        res["+".join(keys)] = {"equal": eq, "misplaced": diff, "classes": ncls}
    # the individual pentagon families and variant families (one at a time, refined by x)
    single_p = {}
    for t, (l, m) in enumerate(pl):
        cg = Counter((FG[o]["x"], FG[o]["p"][t]) for o in FG)
        cm = Counter((FM[o]["x"], FM[o]["p"][t]) for o in FM)
        single_p["l=%d,m=%d" % (l, m)] = {"gog_members": sum(v for (x_, b_), v in cg.items() if b_),
                                          "gogam_members": sum(v for (x_, b_), v in cm.items() if b_),
                                          "equal_by_x": cg == cm}
    out = {"n": n, "k": k, "objects": len(G), "pentagon_families": len(pl), "comparisons": res,
           "single_pentagon_families": single_p, "seconds": round(time.time() - t0, 2)}
    log("k-constraints n=%d k=%d: %s" % (n, k, {q: (v["equal"], v["misplaced"]) for q, v in res.items()}))
    return out


def check_k3_partial_maps(n: int, log=print) -> dict:
    """The two published maps that live inside right (n,3) trapezoids, as partial maps
    Gog -> GOGAm on right (n,3) trapezoids:
      T  = the [BC16] 5.3 (3,3,3,n) pentagon table, lifted to the minimal completions (inside
           right (n,3) trapezoids) of the Gog and GOGAm (3,3,3,n) pentagons;
      C  = [CB12] on the embedded (n,2) objects (third SW-NE diagonal at its minimum).
    Checks: both preserve x = X_11, [BC16] beta, the embeddings, the lower-left families and every
    (3,l,m,n) pentagon minimal-completion family; T and C agree on their overlap; T u C is
    injective.  Also the minimal conflicting feature set (beta + one pentagon family)."""
    t0 = time.time()
    k = 3
    cells, G, M = right_trapezoid_sets(n, k)
    pos = {c: t for t, c in enumerate(cells)}
    pl = [(l, m) for (kk, l, m) in pentagon_params(n) if kk == k and not (l == n and m == n)]
    mins = {"gog": {}, "gogam": {}}
    mem = {"gog": {}, "gogam": {}}
    for side, S_ in (("gog", G), ("gogam", M)):
        for (l, m) in pl:
            idx = [pos[c] for c in pentagon_cells(n, k, l, m)]
            mn, _ = fibre_minima(S_.keys(), idx)
            mins[side][(l, m)] = mn
            mem[side][(l, m)] = set(mn.values())

    def F(o, side):
        low = (lambda i, j: j) if side == "gog" else (lambda i, j: 1)
        e = tuple(all(o[pos[(i, j)]] == low(i, j) for (i, j) in cells if i - j >= jj) for jj in range(1, k))
        v = tuple(all(o[pos[(i, j)]] == low(i, j) for (i, j) in cells if j <= q) for q in range(1, n + 1))
        p = tuple(o in mem[side][q] for q in pl)
        b = (G if side == "gog" else M)[o]
        return {"x": o[pos[(1, 1)]], "b": b, "e": e, "v": v, "p": p}

    # T: lifted pentagon table
    pc = pentagon_cells(n, 3, 3, 3)
    order = [(3, 1), (2, 1), (1, 1), (3, 2), (2, 2), (3, 3)]       # (a, b, c, d, e, f)
    T = {}
    if (3, 3) in mins["gog"]:
        for key, og in mins["gog"][(3, 3)].items():
            vals = dict(zip(pc, key))
            q = pent3_forward(tuple(vals[c] for c in order), n)
            qd = dict(zip(order, q))
            T[og] = mins["gogam"][(3, 3)][tuple(qd[c] for c in pc)]
    # C: CB12 on embedded (n,2)
    C = {}
    for d in gm.iter_gog_trapezoids(n, 2):
        d3 = tuple(tuple(list(r) + ([ri + 2] if len(r) == 2 and ri <= n - 2 else [])) for ri, r in enumerate(d, start=1))
        og = restrict(complete_right(rho_rows(gt_from_gog(d3), n), 3, "gog"), cells)
        c = cb12_gog_to_magog(d, n)
        c3 = tuple(c) + (tuple([1] * (n - 2)),)
        C[og] = restrict(schutzenberger(gt_from_magog(c3, n, 3)), cells)
    agree = {}
    for name, mp in (("table", T), ("cb12_embedded", C)):
        cnt = Counter()
        for og, om in mp.items():
            fg, fm = F(og, "gog"), F(om, "gogam")
            for q in ("x", "b", "e", "v", "p"):
                cnt[q] += fg[q] == fm[q]
        agree[name] = {"size": len(mp), "feature_preserved": {q: cnt[q] == len(mp) for q in ("x", "b", "e", "v", "p")}}
    ov = set(T) & set(C)
    union = dict(C)
    union.update(T)
    # minimal conflicts: beta together with a single pentagon family
    conflicts = []
    for q in pl:
        a = Counter((G[o], o in mem["gog"][q]) for o in G)
        b = Counter((M[o], o in mem["gogam"][q]) for o in M)
        if a != b:
            conflicts.append({"l": q[0], "m": q[1], "misplaced": sum(abs(a[t] - b[t]) for t in set(a) | set(b)) // 2})
    out = {"n": n, "objects": len(G), "partial_maps": agree, "overlap": len(ov),
           "agree_on_overlap": all(T[o] == C[o] for o in ov), "union_size": len(union),
           "union_injective": len(set(union.values())) == len(union),
           "beta_conflicts_single_pentagon_family": conflicts, "seconds": round(time.time() - t0, 2)}
    log("k=3 partial maps n=%d: %s" % (n, {q: v for q, v in out.items() if q not in ("partial_maps",)}))
    return out


# ---- certificate hooks (format p06-gogmagog-bijection-v1 of src/p06/gogmagog.py) ----------

def cert_forward_cb12(n: int, k: int, g):
    """forward(n, k, gog) hook: the [CB12] map Gog(n,2) -> Magog(n,2) on canonical objects."""
    if k != 2:
        raise ValueError("CB12 is an (n,2) map")
    return cb12_gog_to_magog(gm.canonical(g), n)


def cert_inverse_cb12(n: int, k: int, m):
    if k != 2:
        raise ValueError("CB12 is an (n,2) map")
    return cb12_magog_to_gog(gm.canonical(m), n)


def write_cb12_certificate(path: str, n: int) -> dict:
    pairs = ((d, cb12_gog_to_magog(d, n)) for d in gm.iter_gog_trapezoids(n, 2))
    return gm.write_certificate(path, n, 2, pairs, "CB12 (Cheballah-Biane 2012, arXiv:1105.4986 sec. 3) "
                                "composed with rho and the Schutzenberger involution; src/p06/biane_cheballah.py",
                                {"module_sha256": _env()["module_sha256"]})


RUST_VERIFIER = os.path.join(REPO, "verifiers", "p06", "target", "release", "p06_verify")
R1_CERT_DIR = os.path.join(REPO, "results", "P06", "synth", "r1", "certs")
CERT_DIR = os.path.join(REPO, "results", "P06", "bc", "certs")
# certificates for n >= BIG_CERT_N are large (n = 9: about 120 MB) and go to BIG_CERT_DIR
BIG_CERT_N = 9
BIG_CERT_DIR = os.environ.get("P06_BC_BIGDIR") or os.path.join(__import__("tempfile").gettempdir(), "p06_bc_certs")


def rust_check(path: str, compare: Optional[str] = None) -> dict:
    """The independent Rust certificate checker (verifiers/p06, used read-only), convention
    zeilberger (it reads the p06-gogmagog-bijection-v1 header format directly).  With compare, it
    also requires that the other certificate is accepted and defines the same map."""
    import subprocess
    if not os.path.exists(RUST_VERIFIER):
        return {"available": False, "binary": os.path.relpath(RUST_VERIFIER, REPO)}
    args = [RUST_VERIFIER, "check", path, "--convention", "zeilberger"]
    if compare:
        args += ["--compare", compare, "--compare-convention", "zeilberger"]
    t0 = time.time()
    p = subprocess.run(args, capture_output=True, text=True)
    lines = p.stdout.strip().splitlines()
    dig = [ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("map digest")]
    res = [ln for ln in lines if ln.startswith("RESULT")]
    return {"available": True, "binary": os.path.relpath(RUST_VERIFIER, REPO),
            "binary_sha256": _file_sha256(RUST_VERIFIER), "exit": p.returncode,
            "result": res[-1] if res else None, "map_digest": dig[0] if dig else None,
            "stdout_tail": lines[-6:], "stderr_tail": p.stderr.strip().splitlines()[-3:],
            "seconds": round(time.time() - t0, 2)}


def read_cert_map(path: str):
    """(header, {gog: magog}) of a p06-gogmagog-bijection-v1 certificate (canonical tuples)."""
    mp = {}
    with open(path, "r", encoding="utf-8") as fh:
        header = json.loads(fh.readline())
        for ln in fh:
            if ln.strip():
                rec = json.loads(ln)
                g = gm.canonical(rec["gog"])
                if g in mp:
                    raise ValueError("%s: repeated Gog trapezoid" % path)
                mp[g] = gm.canonical(rec["magog"])
    return header, mp


def check_cb12_certificates(n: int, log=print) -> dict:
    """Write the [CB12] (n,2) certificate and check it with BOTH checkers: the Python checker of
    src/p06/gogmagog.py (definition-level validity, no repeats, DP counts, --enumerate, forward and
    inverse hooks in two orders) and the independent Rust checker (verifiers/p06).  If synthesis
    agent R1's independent CB12 certificate exists (results/P06/synth/r1/certs, read-only), compare
    the two maps object by object (Python) and with the Rust checker's --compare."""
    d = CERT_DIR if n < BIG_CERT_N else BIG_CERT_DIR
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "cb12_n%d_k2.jsonl" % n)
    t0 = time.time()
    w = write_cb12_certificate(path, n)
    t1 = time.time()
    rep = gm.check_certificate(path, forward=cert_forward_cb12, inverse=cert_inverse_cb12, enumerate_sets=True)
    t2 = time.time()
    rust = rust_check(path)
    out = {"n": n, "k": 2, "path": os.path.relpath(path, REPO) if path.startswith(REPO) else path,
           "count": w["count"], "sha256": w["sha256"], "write_seconds": round(t1 - t0, 2),
           "python_checker": {"ok": rep["ok"], "errors": rep["errors"][:5], "enumerated": rep.get("enumerated"),
                              "forward_checked": rep.get("forward_checked"),
                              "inverse_checked": rep.get("inverse_checked"),
                              "count_gog_dp": rep.get("count_gog_dp"), "seconds": round(t2 - t1, 2)},
           "rust_checker": rust}
    r1 = os.path.join(R1_CERT_DIR, "cb12_n%d_k2.jsonl" % n)
    if os.path.exists(r1):
        _, ours = read_cert_map(path)
        h1, theirs = read_cert_map(r1)
        dis = [g for g in ours if theirs.get(g) != ours[g]]
        out["r1_comparison"] = {
            "r1_path": os.path.relpath(r1, REPO), "r1_sha256": _file_sha256(r1), "r1_header_map": h1.get("map"),
            "r1_pairs": len(theirs), "same_gog_set": set(ours) == set(theirs),
            "same_magog_set": set(ours.values()) == set(theirs.values()),
            "objects_compared": len(ours), "disagreements": len(dis),
            "first_disagreements": [[list(map(list, g)), list(map(list, ours[g])), list(map(list, theirs.get(g, ())))]
                                    for g in dis[:3]],
            "rust_compare": rust_check(path, compare=r1)}
        out["r1_comparison"]["rust_compare_digest_equal"] = (
            out["r1_comparison"]["rust_compare"].get("map_digest") == rust.get("map_digest"))
    else:
        out["r1_comparison"] = None
    out["seconds"] = round(time.time() - t0, 2)
    log("CB12 certificate n=%d: %d pairs, python ok=%s, rust=%s, R1 %s" % (
        n, w["count"], rep["ok"], rust.get("result"),
        "absent" if out["r1_comparison"] is None else
        "disagreements=%d, rust compare=%s" % (out["r1_comparison"]["disagreements"],
                                                out["r1_comparison"]["rust_compare"].get("result"))))
    return out


# ---- C helper: pentagon counts for larger n (source kept here; compiled on demand) ----------

C_PENTAGON_SOURCE = r"""
/* bc_pent (v2): count Gog and GOGAm (k,l,m,n) pentagons ([BC16] Def. 4.1) by bottom entry x.
   Pentagons are the distinct restrictions of all Gog (resp. GOGAm = S(Magog)) triangles of size N.
   BC GT indexing X_{i,j}, N >= i >= j >= 1, stored bottom row first: off(i,j) = i(i-1)/2 + j-1.
   A pentagon key packs 4 bits per cell (entries <= N <= 15) into 3 x 64 bits (up to 48 cells), with
   the cell (1,1) in the top nibble of word 0, so x = w[0] >> 60.
   Usage:  bc_pent N store [k l m]           N <= 8: all triangles kept in memory; every [BC16]
                                             parameter set (or the one given); keys sorted.
           bc_pent N stream k l m [log2cap]  one parameter set; triangles streamed into a hash set.
   Output: one line per parameter set: "k l m g_1 .. g_N | q_1 .. q_N" (g: Gog, q: GOGAm, by x). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { uint64_t w[3]; } key3;
static int N, NC;
static int OFF[17][17];
static unsigned char cur[160], tmp[160];
static int pcoff[48], npc;
static int mode_store = 0;
static unsigned char *storeG = 0, *storeM = 0; static size_t nG = 0, nM = 0, capG = 0, capM = 0;
static key3 *H = 0; static unsigned char *Hu = 0; static size_t Hcap = 0, Hn = 0;
static long long cntx[2][17];
static void mkkey(const unsigned char *X, key3 *K) {
  int t; K->w[0] = K->w[1] = K->w[2] = 0;
  for (t = 0; t < npc; t++) K->w[t >> 4] |= (uint64_t)(X[pcoff[t]] & 15) << (4 * (15 - (t & 15)));
}
static void setcells(int k, int l, int m) {
  int i, j; npc = 0; pcoff[npc++] = OFF[1][1];
  for (i = 1; i <= N; i++) for (j = 1; j <= i; j++)
    if (!(i == 1 && j == 1) && i - j <= k - 1 && j <= l && i <= m) {
      if (npc >= 48) { fprintf(stderr, "too many cells\n"); exit(3); }
      pcoff[npc++] = OFF[i][j];
    }
}
static void hinit(size_t cap) { Hcap = cap; H = calloc(cap, sizeof(key3)); Hu = calloc(cap, 1); Hn = 0;
  if (!H || !Hu) { fprintf(stderr, "oom (hash)\n"); exit(4); } }
static void hins(const key3 *K, int side) {
  uint64_t h = (K->w[0] * 0x9E3779B97F4A7C15ULL) ^ (K->w[1] * 0xC2B2AE3D27D4EB4FULL) ^ (K->w[2] * 0x165667B19E3779F9ULL);
  h ^= h >> 29; size_t i = h % Hcap;
  while (Hu[i]) {
    if (H[i].w[0] == K->w[0] && H[i].w[1] == K->w[1] && H[i].w[2] == K->w[2]) return;
    i++; if (i == Hcap) i = 0;
  }
  Hu[i] = 1; H[i] = *K; Hn++;
  if (Hn * 2 > Hcap) { fprintf(stderr, "hash half full; increase log2cap\n"); exit(2); }
  cntx[side][(int)(K->w[0] >> 60)]++;
}
static void emit(unsigned char *X, int side) {
  if (mode_store) {
    unsigned char **st = side ? &storeM : &storeG; size_t *nn = side ? &nM : &nG; size_t *cp = side ? &capM : &capG;
    if (*nn == *cp) { *cp = *cp ? 2 * *cp : (size_t)1 << 20; *st = realloc(*st, *cp * NC); if (!*st) { fprintf(stderr, "oom\n"); exit(4); } }
    memcpy(*st + *nn * NC, X, NC); (*nn)++;
  } else { key3 K; mkkey(X, &K); hins(&K, side); }
}
/* Gog: top row N = 1..N; rows filled downwards; GT interlacing plus strictly increasing rows. */
static void gog_row(int i, int j) {
  if (i == 0) { emit(cur, 0); return; }
  if (j > i) { gog_row(i - 1, 1); return; }
  int lo = cur[OFF[i + 1][j]], hi = cur[OFF[i + 1][j + 1]], v;
  if (j > 1 && cur[OFF[i][j - 1]] + 1 > lo) lo = cur[OFF[i][j - 1]] + 1;
  for (v = lo; v <= hi; v++) { cur[OFF[i][j]] = (unsigned char)v; gog_row(i, j + 1); }
}
/* Berenstein-Kirillov toggle s_k and S = omega_1 ... omega_{N-1} (omega_{N-1} acts first). */
static void toggle(unsigned char *A, int k) {
  int j;
  for (j = 1; j <= k; j++) {
    int a = A[OFF[k + 1][j]], b = A[OFF[k + 1][j + 1]];
    if (k >= 2 && j >= 2 && A[OFF[k - 1][j - 1]] > a) a = A[OFF[k - 1][j - 1]];
    if (k >= 2 && j <= k - 1 && A[OFF[k - 1][j]] < b) b = A[OFF[k - 1][j]];
    A[OFF[k][j]] = (unsigned char)(a + b - A[OFF[k][j]]);
  }
}
static void schutz(unsigned char *A) { int j, k; for (j = N - 1; j >= 1; j--) for (k = 1; k <= j; k++) toggle(A, k); }
/* Magog: X_11 = 1, rows filled upwards: X_{i-1,j-1} <= X_{i,j} <= X_{i-1,j}, X_{i,i} <= i, X >= 1. */
static void magog_row(int i, int j) {
  if (i > N) { memcpy(tmp, cur, NC); schutz(tmp); emit(tmp, 1); return; }
  if (j > i) { magog_row(i + 1, 1); return; }
  int lo, hi, v;
  if (j == 1) { lo = 1; hi = cur[OFF[i - 1][1]]; }
  else if (j == i) { lo = cur[OFF[i - 1][i - 1]]; hi = i; }
  else { lo = cur[OFF[i - 1][j - 1]]; hi = cur[OFF[i - 1][j]]; }
  for (v = lo; v <= hi; v++) { cur[OFF[i][j]] = (unsigned char)v; magog_row(i, j + 1); }
}
static int cmpk(const void *a, const void *b) {
  const key3 *x = a, *y = b; int t;
  for (t = 0; t < 3; t++) if (x->w[t] != y->w[t]) return x->w[t] < y->w[t] ? -1 : 1;
  return 0;
}
static key3 *KB = 0; static size_t KBcap = 0;
static void count_store(unsigned char *st, size_t nn, int side) {
  size_t t;
  if (nn > KBcap) { free(KB); KB = malloc(nn * sizeof(key3)); KBcap = nn; if (!KB) { fprintf(stderr, "oom (keys)\n"); exit(4); } }
  for (t = 0; t < nn; t++) mkkey(st + t * NC, &KB[t]);
  qsort(KB, nn, sizeof(key3), cmpk);
  for (t = 0; t < nn; t++) if (t == 0 || cmpk(&KB[t], &KB[t - 1]) != 0) cntx[side][(int)(KB[t].w[0] >> 60)]++;
}
static void out_line(int k, int l, int m) {
  int x; printf("%d %d %d", k, l, m);
  for (x = 1; x <= N; x++) printf(" %lld", cntx[0][x]);
  printf(" |");
  for (x = 1; x <= N; x++) printf(" %lld", cntx[1][x]);
  printf("\n");
  fflush(stdout);
}
int main(int argc, char **argv) {
  int i, j, k, l, m, pk = 0, pl = 0, pm = 0;
  if (argc < 3) { fprintf(stderr, "usage: bc_pent N store [k l m] | bc_pent N stream k l m [log2cap]\n"); return 1; }
  N = atoi(argv[1]); mode_store = strcmp(argv[2], "store") == 0;
  if (N < 1 || N > 15) { fprintf(stderr, "N out of range\n"); return 1; }
  if (mode_store && N > 8) { fprintf(stderr, "store mode needs N <= 8\n"); return 1; }
  NC = N * (N + 1) / 2;
  for (i = 1; i <= N; i++) for (j = 1; j <= i; j++) OFF[i][j] = i * (i - 1) / 2 + j - 1;
  int single = argc >= 6;
  if (single) { pk = atoi(argv[3]); pl = atoi(argv[4]); pm = atoi(argv[5]); setcells(pk, pl, pm); }
  if (!mode_store) {
    int lg = argc >= 7 ? atoi(argv[6]) : 25;
    if (!single) { fprintf(stderr, "stream needs k l m\n"); return 1; }
    hinit((size_t)1 << lg);
  }
  memset(cntx, 0, sizeof cntx);
  memset(cur, 0, sizeof cur);
  for (j = 1; j <= N; j++) cur[OFF[N][j]] = (unsigned char)j;
  if (N == 1) emit(cur, 0); else gog_row(N - 1, 1);
  if (!mode_store) { memset(Hu, 0, Hcap); Hn = 0; }
  memset(cur, 0, sizeof cur);
  cur[0] = 1;
  if (N == 1) { memcpy(tmp, cur, NC); emit(tmp, 1); } else magog_row(2, 1);
  if (!mode_store) { out_line(pk, pl, pm); return 0; }
  fprintf(stderr, "stored %zu gog, %zu gogam\n", nG, nM);
  for (k = 1; k <= N; k++) for (l = 1; l <= N; l++)
    for (m = (k > l ? k : l); m <= (k + l - 1 < N ? k + l - 1 : N); m++) {
      if (single && !(k == pk && l == pl && m == pm)) continue;
      setcells(k, l, m); memset(cntx, 0, sizeof cntx);
      count_store(storeG, nG, 0); count_store(storeM, nM, 1); out_line(k, l, m);
    }
  return 0;
}
"""


C_PENTAGON_SHA256 = hashlib.sha256(C_PENTAGON_SOURCE.encode()).hexdigest()


def build_c_pentagon(workdir: str) -> str:
    """Compile C_PENTAGON_SOURCE into workdir (the binary name carries the source hash, so a stale
    binary is never reused)."""
    import subprocess
    os.makedirs(workdir, exist_ok=True)
    tag = C_PENTAGON_SHA256[:12]
    src = os.path.join(workdir, "bc_pent_%s.c" % tag)
    exe = os.path.join(workdir, "bc_pent_%s" % tag)
    if not os.path.exists(exe):
        with open(src, "w") as fh:
            fh.write(C_PENTAGON_SOURCE)
        subprocess.run(["gcc", "-O2", "-Wall", "-o", exe, src], check=True)
    return exe


def run_c_pentagons(exe: str, n: int, mode: str = "store", klm=None, log=print, log2cap=None) -> dict:
    """Run the C helper; returns {(k,l,m): (gog_by_x, gogam_by_x)} (lists indexed by x = 1..n)."""
    import subprocess
    args = [exe, str(n), mode] + ([str(v) for v in klm] if klm else [])
    if mode == "stream" and log2cap is not None:
        args.append(str(log2cap))
    t0 = time.time()
    p = subprocess.run(args, capture_output=True, text=True, check=True)
    out = {}
    for line in p.stdout.strip().splitlines():
        left, right = line.split("|")
        a = [int(v) for v in left.split()]
        b = [int(v) for v in right.split()]
        if len(a) != 3 + n or len(b) != n:
            raise ValueError("malformed C output line: %r" % line)
        out[tuple(a[:3])] = (a[3:], b)
    log("C pentagons n=%d mode=%s klm=%s: %d parameter sets in %.1fs" % (n, mode, klm, len(out), time.time() - t0))
    return out


C_WORKDIR = os.environ.get("P06_BC_CWORK") or os.path.join(__import__("tempfile").gettempdir(), "p06_bc_c")


def check_pentagons_c(n: int, log=print, python_cross_check: Optional[bool] = None) -> dict:
    """[BC16] Conj 4.4 (bottom-entry refined pentagon conjecture) for every [BC16] parameter set at
    size n, with the C helper (store mode, n <= 8).  For n <= 7 the C table is also compared, set by
    set and value by value, with the independent Python computation check_pentagons (both sides)."""
    exe = build_c_pentagon(C_WORKDIR)
    t0 = time.time()
    res = run_c_pentagons(exe, n, "store", log=log)
    bad = [{"k": k, "l": l, "m": m, "gog": g, "gogam": q} for (k, l, m), (g, q) in sorted(res.items()) if g != q]
    table = [{"k": k, "l": l, "m": m, "count": sum(g), "by_x_equal": g == q, "by_x": g}
             for (k, l, m), (g, q) in sorted(res.items())]
    expected = set(pentagon_params(n))
    out = {"n": n, "parameter_sets": len(res), "expected_parameter_sets": len(expected),
           "parameter_sets_as_expected": set(res) == expected,
           "all_equal_by_x": not bad and set(res) == expected, "failures": bad, "table": table,
           "implementation": "C helper (C_PENTAGON_SOURCE), store mode", "c_source_sha256": C_PENTAGON_SHA256}
    if python_cross_check is None:
        python_cross_check = n <= 7
    if python_cross_check:
        py = check_pentagons(n, log=lambda m: None)
        pyt = {(r["k"], r["l"], r["m"]): r["by_x"] for r in py["table"]}
        diff = [klm for klm in expected if pyt.get(klm) != res[klm][0] or pyt.get(klm) != res[klm][1]]
        out["python_cross_check"] = {"sets_compared": len(expected), "disagreements": sorted(diff)}
    out["seconds"] = round(time.time() - t0, 2)
    log("C pentagons n=%d: %d sets, all equal by x: %s%s" % (
        n, len(res), out["all_equal_by_x"],
        "" if not python_cross_check else "; C == Python on all sets: %s" % (not out["python_cross_check"]["disagreements"])))
    return out


def check_bc16_sample_5369(n: int = 9, log=print) -> dict:
    """[BC16] 4.3: the (5,3,6,9) pentagon counts by bottom entry (needs all 911,835,460 triangles
    of size 9 on each side; C helper, stream mode)."""
    exe = build_c_pentagon(C_WORKDIR)
    t0 = time.time()
    res = run_c_pentagons(exe, 9, "stream", (5, 3, 6), log=log, log2cap=24)
    g, q = res[(5, 3, 6)]
    ref = PAPER_EXAMPLES["bc16_pentagon_counts"][(5, 3, 6, 9)]
    out = {"gog_by_x": g, "gogam_by_x": q, "published": ref, "gog_equals_published": g == ref,
           "gogam_equals_published": q == ref, "c_source_sha256": C_PENTAGON_SHA256,
           "seconds": round(time.time() - t0, 2)}
    log("[BC16] (5,3,6,9) sample: %s" % out)
    return out


# ======================================================================================
# L. Paper examples (all quoted from the PDFs; used by the tests)
# ======================================================================================

def T_(*rows_top_first) -> Tri:
    """Build a GT triangle from rows written top row first (as printed)."""
    return to_tri(reversed(rows_top_first))


PAPER_EXAMPLES = {
    # [BC16] 2.2.2 (HAL p. 5): X and its successive images; S(X).
    "bc16_S_example": {
        "X": T_((1, 3, 3, 5), (1, 3, 4), (2, 4), (3,)),
        "trace": [
            ("s1", T_((1, 3, 3, 5), (1, 3, 4), (2, 4), (3,))),
            ("s2s1", T_((1, 3, 3, 5), (1, 3, 4), (2, 3), (3,))),
            ("s3s2s1", T_((1, 3, 3, 5), (2, 3, 4), (2, 3), (3,))),
            ("s1s3s2s1", T_((1, 3, 3, 5), (2, 3, 4), (2, 3), (2,))),
            ("s2s1s3s2s1", T_((1, 3, 3, 5), (2, 3, 4), (2, 4), (2,))),
            ("s1s2s1s3s2s1", T_((1, 3, 3, 5), (2, 3, 4), (2, 4), (4,))),
        ],
    },
    # [CB12] 3.1 / [BC14] 9.2.1: Gog triangle with inversions (2,2), (3,1), (4,1).
    "cb12_inversions": {"X": T_((1, 2, 3, 4, 5), (1, 3, 4, 5), (1, 4, 5), (2, 4), (3,)),
                        "inversions": [(2, 2), (3, 1), (4, 1)],
                        "coinversions": [(3, 2), (3, 3), (4, 2), (4, 3), (4, 4)]},
    # [BC16] 3.3.2 (HAL p. 7): beta_Magog = 3; path entries 5,3,3,2,1.
    "bc16_beta_magog": {"X": T_((1, 1, 2, 2, 4, 5), (1, 1, 2, 3, 5), (1, 1, 3, 3), (1, 2, 3), (1, 2), (1,)),
                        "value": 3, "path_values": [5, 3, 3, 2, 1]},
    # [BC16] 5.2.3 (HAL p. 14): n = 3 table (Gog, GOGAm, Magog, (alpha, beta)).
    "bc16_n3_table": [
        (T_((1, 2, 3), (1, 2), (1,)), T_((1, 1, 1), (1, 1), (1,)), T_((1, 1, 1), (1, 1), (1,)), (1, 1)),
        (T_((1, 2, 3), (1, 2), (2,)), T_((1, 1, 2), (1, 2), (2,)), T_((1, 1, 2), (1, 1), (1,)), (2, 1)),
        (T_((1, 2, 3), (1, 3), (1,)), T_((1, 1, 2), (1, 2), (1,)), T_((1, 1, 2), (1, 2), (1,)), (1, 2)),
        (T_((1, 2, 3), (1, 3), (2,)), T_((1, 1, 3), (1, 3), (2,)), T_((1, 1, 3), (1, 2), (1,)), (2, 2)),
        (T_((1, 2, 3), (1, 3), (3,)), T_((1, 1, 3), (1, 3), (3,)), T_((1, 1, 3), (1, 1), (1,)), (3, 3)),
        (T_((1, 2, 3), (2, 3), (2,)), T_((1, 2, 2), (2, 2), (2,)), T_((1, 2, 2), (1, 2), (1,)), (2, 2)),
        (T_((1, 2, 3), (2, 3), (3,)), T_((1, 2, 3), (2, 3), (3,)), T_((1, 2, 3), (1, 2), (1,)), (3, 3)),
    ],
    # [BC16] 5.2.3: the unique non-admissible Gog and GOGAm triangles of size 4.
    "bc16_n4_nonadmissible_gog": T_((1, 2, 3, 4), (1, 3, 4), (2, 3), (2,)),
    "bc16_n4_nonadmissible_gogam": T_((1, 1, 2, 2), (1, 2, 2), (1, 2), (2,)),
    # [BC16] 5.2.2 (HAL p. 12): admissible Gog triangle with three inversions and the three steps.
    "bc16_sp_example": {
        "X": T_((1, 2, 3, 4), (1, 3, 4), (1, 3), (2,)),
        "inversions_scan_order": [(2, 2), (3, 1), (2, 1)],
        "steps": [T_((1, 2, 3, 3), (1, 3, 3), (1, 3), (2,)),
                  T_((1, 1, 3, 3), (1, 3, 3), (1, 3), (2,)),
                  T_((1, 1, 2, 3), (1, 2, 3), (1, 3), (2,))],
    },
    # [BC13] 4.3 / [BC14] 9.3 / [BC16] 5.6: the left (7,2) example (rows top first).
    "left2_example": {
        "X": T_((1, 2), (1, 2), (1, 4), (2, 4), (3, 4), (3, 4), (3,)),
        "steps": [(6, 7, T_((1, 1), (1, 2), (1, 4), (2, 4), (3, 4), (3, 4), (3,))),
                  (5, 6, T_((1, 1), (1, 1), (1, 4), (2, 4), (3, 4), (3, 4), (3,))),
                  (2, 5, T_((1, 1), (1, 1), (1, 3), (1, 3), (2, 3), (3, 4), (3,))),
                  (1, 2, T_((1, 1), (1, 1), (1, 3), (1, 3), (2, 3), (3, 3), (3,)))],
    },
    # [BC14] 11.3.5 / [Bia18] 5.3.4: Gog triangle of size 6 with its standardizations.
    "standardization_example": {
        "X": T_((1, 2, 3, 4, 5, 6), (1, 2, 3, 5, 6), (1, 3, 5, 6), (1, 4, 6), (3, 5), (4,)),
        "LX": T_((1, 2, 3, 4, 5), (1, 2, 4, 5), (1, 3, 5), (2, 4), (3,)),
        "RX": T_((1, 2, 3, 4, 5), (1, 3, 4, 5), (1, 4, 5), (3, 5), (4,)),
    },
    # [BC14] 11.3.1 / [Bia18] 5.3.1: n = 6, k = 3 diamond triangle.
    "diamond_6_3": T_((1, 2, 3, 4, 5, 6), (1, 2, 3, 5, 6), (1, 2, 4, 6), (1, 3, 5), (2, 4), (3,)),
    "diamond_6_3_asm": [[0, 0, 0, 1, 0, 0], [0, 0, 1, -1, 1, 0], [0, 1, -1, 1, -1, 1],
                        [1, -1, 1, -1, 1, 0], [0, 1, -1, 1, 0, 0], [0, 0, 1, 0, 0, 0]],
    # [BC16] 3.1 (HAL p. 5): Gog triangle and its ASM.
    "bc16_asm_example": (T_((1, 2, 3, 4, 5), (1, 3, 4, 5), (1, 4, 5), (2, 4), (3,)),
                         [[0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [1, -1, 0, 0, 1], [0, 1, -1, 1, 0], [0, 0, 1, 0, 0]]),
    # [BC16] 4 (HAL p. 10): a (4,5,6,7) Gog pentagon inside a Gog triangle of size 7.
    "bc16_pentagon_gog_triangle": T_((1, 2, 3, 4, 5, 6, 7), (1, 2, 4, 5, 6, 7), (1, 3, 5, 6, 7), (2, 3, 5, 6),
                                     (3, 5, 6), (4, 5), (4,)),
    "bc16_pentagon_gog_rows_top_first": ((4, 5, 6), (3, 5, 6, 7), (2, 3, 5, 6), (3, 5, 6), (4, 5), (4,)),
    # [BC16] 4.1: (4,4,5,7) GOGAm pentagon completion.
    "bc16_pentagon_gogam_completion": T_((1, 1, 1, 1, 2, 3, 5), (1, 1, 1, 2, 3, 5), (1, 1, 2, 3, 5), (1, 1, 2, 5),
                                         (1, 2, 3), (1, 3), (2,)),
    # [BC16] 4.3: pentagon counts by bottom entry x.
    "bc16_pentagon_counts": {
        (5, 4, 7, 7): [4862, 17488, 32839, 40903, 35699, 20920, 6578],
        (5, 3, 6, 9): [22402, 98264, 239686, 419076, 570857, 620188, 528820, 330255, 120763],
    },
    # [BC16] 3.3.3 (HAL p. 7): joint (alpha, beta) on triangles of size 8 (symmetric table).
    "bc16_n8_table_rows_8_to_1": [
        [218348, 0, 0, 0, 0, 0, 0, 0],
        [0, 218348, 210912, 184886, 137566, 80782, 33462, 7436],
        [0, 210912, 377208, 444548, 390104, 253214, 111956, 26026],
        [0, 184886, 444548, 620256, 604890, 421486, 196014, 47320],
        [0, 137566, 390104, 604890, 635180, 467740, 227136, 56784],
        [0, 80782, 253214, 421486, 467740, 360880, 182546, 47320],
        [0, 33462, 111956, 196014, 227136, 182546, 96252, 26026],
        [0, 7436, 26026, 47320, 56784, 47320, 26026, 7436],
    ],
    # [BC14] Table 1 (mu inversions, nu coinversions), n = 3 and n = 4, and Z(3,x,y).
    "table1_n3": {(3, 0): 1, (1, 1): 1, (0, 3): 1, (1, 2): 2, (2, 1): 2},
    # [BC14] Table 1(b), n = 4, keys (mu, nu) = (inversions, coinversions), read from the PDF page 15.
    "table1_n4": {(6, 0): 1, (3, 1): 1, (4, 1): 2, (5, 1): 3, (3, 2): 6, (4, 2): 5, (1, 3): 1, (2, 3): 6,
                  (3, 3): 6, (1, 4): 2, (2, 4): 5, (1, 5): 3, (0, 6): 1},
}


def run_examples(log=print) -> dict:
    """Recompute every quoted paper example; returns {name: bool}."""
    E = PAPER_EXAMPLES
    res = {}
    ex = E["bc16_S_example"]
    tr = schutzenberger_trace(ex["X"])
    res["bc16_S_example_trace"] = [(w, T) for (w, T) in tr] == ex["trace"]
    res["bc16_S_example_rsk"] = schutzenberger_rsk(ex["X"]) == ex["trace"][-1][1]
    ex = E["cb12_inversions"]
    res["cb12_inversions"] = (sorted(inversions(ex["X"])) == sorted(ex["inversions"]) and
                              sorted(coinversions(ex["X"])) == sorted(ex["coinversions"]))
    ex = E["bc16_beta_magog"]
    path = stat_magog_path_trace(ex["X"])
    res["bc16_beta_magog"] = (is_magog_gt(ex["X"]) and stat_magog_path(ex["X"]) == ex["value"] and
                              [ex["X"][i - 1][j - 1] for (i, j) in path] == ex["path_values"])
    ok = True
    for G, Ga, Mg, (al, be) in E["bc16_n3_table"]:
        Y, adm, _, _ = standard_procedure(G)
        ok &= adm and Y == Ga and schutzenberger(Ga) == Mg and is_magog_gt(Mg)
        ok &= stat_bottom(G) == al == stat_bottom(Ga) and stat_right_n(G) == be == stat_magog_path(Mg)
    res["bc16_n3_table"] = ok
    G4, M4 = E["bc16_n4_nonadmissible_gog"], E["bc16_n4_nonadmissible_gogam"]
    gog4 = list(iter_gog_gt(4))
    gogam4 = list(iter_gogam_gt(4))
    nonadm_g = [T for T in gog4 if not standard_procedure(T)[1]]
    nonadm_m = [Y for Y in gogam4 if not standard_procedure_inverse(Y)[1]]
    res["bc16_n4_nonadmissible"] = (nonadm_g == [G4] and nonadm_m == [M4] and len(gog4) == 42)
    ex = E["bc16_sp_example"]
    Y, adm, _, steps = standard_procedure(ex["X"], trace=True)
    res["bc16_sp_example"] = (adm and [s[0] for s in steps] == ex["inversions_scan_order"] and
                              [s[1] for s in steps] == ex["steps"] and is_gogam(Y))
    ex = E["left2_example"]
    tr: list = []
    Y = left2_forward(left_rows(ex["X"], 2), trace=tr)
    res["left2_example_forward"] = [(a, b, c) for (a, b, c) in tr] == ex["steps"]
    res["left2_example_inverse"] = left2_inverse(Y) == ex["X"]
    ex = E["standardization_example"]
    res["standardization_example"] = (left_standardization(ex["X"]) == ex["LX"] and
                                      right_standardization(ex["X"]) == ex["RX"])
    D = diamond_triangle(6, 3)
    res["diamond_6_3"] = (D == E["diamond_6_3"] and len(inversions(D)) == 6 and len(coinversions(D)) == 3
                          and gog_to_asm(D) == E["diamond_6_3_asm"] and D[0][0] == 3)
    Ta, Ma = E["bc16_asm_example"]
    res["bc16_asm_example"] = gog_to_asm(Ta) == Ma and is_asm(Ma)
    Tp = E["bc16_pentagon_gog_triangle"]
    cells = pentagon_cells(7, 4, 5, 6)
    rows = defaultdict(list)
    for (i, j) in cells:
        rows[i].append(Tp[i - 1][j - 1])
    res["bc16_pentagon_example"] = (is_gog_gt(Tp) and tuple(tuple(rows[i]) for i in range(6, 0, -1))
                                    == E["bc16_pentagon_gog_rows_top_first"])
    Cq = E["bc16_pentagon_gogam_completion"]
    cells = pentagon_cells(7, 4, 4, 5)
    res["bc16_pentagon_completion"] = (complete_pentagon_gogam({c: Cq[c[0] - 1][c[1] - 1] for c in cells}, 7, 4) == Cq
                                       and is_gogam(Cq))
    res["table1_n3"] = Counter((len(inversions(T)), len(coinversions(T))) for T in iter_gog_gt(3)) == Counter(E["table1_n3"])
    res["table1_n4"] = Counter((len(inversions(T)), len(coinversions(T))) for T in iter_gog_gt(4)) == Counter(E["table1_n4"])
    res["bia18_bottom_map"] = check_bia18_bottom_map(12)
    # [BC16] 5.2.3: n = 4 bijection = SP on the 41 admissible triangles, plus the exceptional pair;
    # it preserves alpha = X_11 and beta = #{X_kk = n} (GOGAm side: the path statistic of S(Y))
    mp = {}
    for T in gog4:
        Y, adm, _, _ = standard_procedure(T)
        mp[T] = Y if adm else (M4 if T == G4 else None)
    ok4 = None not in mp.values() and set(mp.values()) == set(gogam4) and len(set(mp.values())) == 42
    ok4 = ok4 and all(stat_bottom(T) == stat_bottom(Y) and stat_right_n(T) == stat_magog_path(schutzenberger(Y))
                      for T, Y in mp.items())
    res["bc16_n4_bijection_preserves_alpha_beta"] = ok4
    for k, v in res.items():
        log("%-34s %s" % (k, v))
    return res


# ======================================================================================
# M. CLI
# ======================================================================================

def _env() -> dict:
    """Provenance record.  module_sha256 is the hash of the module as imported (the code that ran);
    module_file_changed_since_import flags an edit of the file during a run."""
    try:
        import subprocess
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                                cwd=os.path.dirname(HERE)).stdout.strip()
    except Exception:  # pragma: no cover
        commit = None
    try:
        changed = _file_sha256(os.path.abspath(__file__)) != MODULE_SHA256
    except OSError:  # pragma: no cover
        changed = None
    return {"python": sys.version.split()[0], "platform": platform.platform(),
            "module_sha256": MODULE_SHA256, "module_file_changed_since_import": changed,
            "gogmagog_sha256": _file_sha256(os.path.abspath(gm.__file__)),
            "git_head": commit, "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def _json_default(o):
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    if isinstance(o, Counter):
        return dict(o)
    if isinstance(o, Fraction):
        return str(o)
    return str(o)


CHECKS = {
    # name: (function, default n range, json file)
    "schutzenberger": (check_schutzenberger, "2-7", "schutzenberger"),
    "gogam_char": (check_gogam_characterisation, "2-5", "gogam_characterisation"),
    "standard": (check_standard_procedure, "2-7", "standard_procedure"),
    "cb12": (check_cb12, "2-9", "cb12_right_n2"),
    "cb12_certs": (check_cb12_certificates, "3-9", "cb12_certificates"),
    "sp_right": (check_sp_right, "2-7", "sp_right_trapezoids"),
    "cb12_restr": (check_cb12_restrictions, "3-7", "cb12_restrictions"),
    "left2": (check_left2, "2-7", "left_n2"),
    "left2_large": (check_left2_large, "2-9", "left_n2_vs_inequalities"),
    "left2_char": (check_left2_ineq_characterisation, "2-7", "left_n2_inequality_characterisation"),
    "left2_restr": (check_left2_restrictions, "3-7", "left_n2_restrictions"),
    "completions": (check_completions, "2-6", "completions"),
    "left": (check_left_conjectures, "2-7", "left_conjectures"),
    "pent3_char": (check_pent3_characterisation, "3-7", "pentagon_333_characterisation"),
    "pentagons": (check_pentagons, "2-7", "pentagons"),
    "stats_tri": (check_statistics_triangles, "2-7", "statistics_triangles"),
    "stats_trap": (check_statistics_trapezoids, "2-7", "statistics_trapezoids"),
    "stats_fast": (check_statistics_fast, "8-8", "statistics_fast"),
    "invcoinv": (check_inversions_coinversions, "2-7", "inversions_coinversions"),
    "k2_constraints": (lambda n, log=print: check_k_constraints(n, 2, log), "3-7", "k2_constraints"),
    "k3_constraints": (lambda n, log=print: check_k_constraints(n, 3, log), "4-7", "k3_constraints"),
    "k4_constraints": (lambda n, log=print: check_k_constraints(n, 4, log), "5-7", "k4_constraints"),
    "k3_partial": (check_k3_partial_maps, "4-7", "k3_partial_maps"),
    "pentagons_c": (check_pentagons_c, "2-8", "pentagons_c"),
    "sample_5369": (lambda n, log=print: check_bc16_sample_5369(n, log), "9-9", "bc16_sample_5369"),
}


def _parse_range(r: str) -> List[int]:
    a, b = r.split("-")
    return list(range(int(a), int(b) + 1))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("examples")
    r = sub.add_parser("run")
    r.add_argument("--only", default="", help="comma list of checks (default: all); names: examples,pent3,"
                   + ",".join(CHECKS))
    r.add_argument("--range", action="append", default=[],
                   help="override a range, e.g. --range cb12=2-9 (repeatable)")
    r.add_argument("--pent3-nmax", type=int, default=14)
    r.add_argument("--out", default="results/P06/bc")
    r.add_argument("--suffix", default="", help="suffix for the JSON file names")
    r.add_argument("--logname", default="run", help="log file stem (a second, parallel run can use another)")
    args = ap.parse_args(argv)
    if args.cmd == "examples":
        res = run_examples()
        return 0 if all(res.values()) else 1
    os.makedirs(args.out, exist_ok=True)
    only = [x for x in args.only.split(",") if x] or (["examples", "pent3"] + list(CHECKS))
    ranges = {k: v[1] for k, v in CHECKS.items()}
    for item in args.range:
        name, rr = item.split("=")
        ranges[name] = rr
    logf = open(os.path.join(args.out, "%s%s.log" % (args.logname, args.suffix)), "a")

    def log(msg):
        line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    def dump(name, obj, cmdinfo):
        path = os.path.join(args.out, name + args.suffix + ".json")
        with open(path, "w") as fh:
            json.dump({"meta": dict(_env(), command=cmdinfo), "data": obj}, fh, indent=1, default=_json_default)
        log("wrote %s" % path)

    log("run: only=%s ranges=%s module_sha256=%s" % (only, {k: ranges[k] for k in only if k in ranges}, MODULE_SHA256))
    for name in only:
        t0 = time.time()
        if name == "examples":
            dump("examples", run_examples(log), "examples")
        elif name == "pent3":
            dump("pentagon_333", check_pent3(args.pent3_nmax, log), "pent3 nmax=%d" % args.pent3_nmax)
        else:
            fn, _, fname = CHECKS[name]
            ns = _parse_range(ranges[name])
            dump(fname, [fn(n, log=log) for n in ns], "%s n=%s" % (name, ranges[name]))
        log("%s finished in %.1fs" % (name, time.time() - t0))
    log("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
