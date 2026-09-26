#!/usr/bin/env python3
"""Bettinelli's explicit bijection between (n,2) Magog and Gog trapezoids (P06).

Primary source (fetched from arXiv and read in full on 2026-09-26):
  J. Bettinelli, "A simple explicit bijection between (n,2)-Gog and Magog trapezoids",
  Sem. Lothar. Combin. 75 (2016), Art. B75e; arXiv:1512.03305v2 (11 Apr 2016).
  PDF SHA-256 804e08b2e7054a70bbcb392985add0db02ba81779c44a17351cd91d64c4f93c4 (identical to the
  copy phase 1 fetched into the session scratchpad).
  Sections used: Definitions 1-2 (Sec. 2), Phi_n (Sec. 3), Psi_n (Sec. 4), Theorem 1 (Sec. 5),
  the (l,n,2) extension (Sec. 6), and the worked examples of Figures 1-3 (read from the PDF's
  character positions; see tests/p06/test_bettinelli.py).

Everything here is a reproduction of published results or an exhaustively checked reformulation
of them.  Nothing is a new bijection or a novelty claim.  Result labels follow
prompts/00_VERIFICATION_PROTOCOL.md; see research/P06_BETTINELLI_NOTES.md.

COORDINATES.  Bettinelli's own coordinates (1-based in the formulas, stored as Python tuples):
  Magog M = (m1, m2):  m1 = (m_{1,1}, ..., m_{1,n-1}),  m2 = (m_{2,1}, ..., m_{2,n})
      Def. 1: (i) m_{i,j} <= m_{i,j+1};  (ii) m_{1,j} <= m_{2,j} <= j (j <= n-1), m_{2,n} <= n.
  Gog G = (g1, g2):    g1 = (g_{1,1}, ..., g_{1,n}),    g2 = (g_{2,1}, ..., g_{2,n-1})
      Def. 2: (i) g_{i,j} <= g_{i,j+1};  (ii) g_{1,j} < g_{2,j} < j+2;  (iii) g_{1,j+1} <= g_{2,j}.
  Sec. 6, (l,n,2): the bound j becomes j+l (and n becomes n+l); the bound j+2 becomes j+2+l.
  All entries are positive integers.

DICTIONARY to the project's canonical (Zeilberger) encoding of src/p06/gogmagog.py
(research/P06_FROZEN_STATEMENT.md sec. 3, and checked by the tests here):
  Magog:  m2 = c_1 (canonical first row, length n),  m1 = c_2 (canonical second row, length n-1)
  Gog:    g1 = (d_{1,1}, ..., d_{n,1}) (canonical column 1),  g2 = (d_{1,2}, ..., d_{n-1,2}) (column 2)

ERRATUM (arXiv v2, Sec. 4, third case of Psi_n).  It is printed "k = n-1 and m_{1,n} = m_{2,n-1}",
a condition on the *output*.  It must read g_{1,n} = g_{2,n-1}, the complement of the second case
g_{1,n} < g_{2,n-1} (Def. 2 (iii) at j = n-1 gives g_{1,n} <= g_{2,n-1}).  Also recorded in
research/P06_FROZEN_STATEMENT.md sec. 5 and verifiers/P06_VERIFIERS.md.

SECTION-6 GAP (found here; see the notes).  For l >= 1 the set in Bettinelli's (1),
{j in [2, n-1] : g_{2,j-1} <= g_{1,j+1} + 1}, can be empty (e.g. g1 = (1,...,1), g2 = (3,...,3)),
because a bug at j = 1 exists when l >= 1.  The fix that keeps Phi and Psi mutually inverse is to
take k = 1 when that set is empty (`psi_bet(..., k_default=1)`).  For l = 0 the set always
contains j = 2, so the fix is invisible.

CERTIFICATE HOOKS.  The project format p06-gogmagog-bijection-v1 has direction "gog->magog":
`cert_forward(n, 2, gog) = Psi_n(gog)` and `cert_inverse(n, 2, magog) = Phi_n(magog)`.

CLI (run from the repository root; see `python3 src/p06/bettinelli.py -h`):
  verify, certs, examples, ell, structure, stats, n1, k3, stream-crosscheck
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter, defaultdict
from typing import Callable, Dict, Iterator, List, Optional, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.dirname(SRC)
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from p06 import gogmagog as gm  # noqa: E402

Row = Tuple[int, ...]
Pair = Tuple[Row, Row]          # Bettinelli coordinates: (m1, m2) or (g1, g2)
Obj = Tuple[Row, ...]           # canonical (Zeilberger) encoding

PAPER = "Bettinelli, arXiv:1512.03305v2 = Sem. Lothar. Combin. 75 (2016) B75e"
PAPER_PDF_SHA256 = "804e08b2e7054a70bbcb392985add0db02ba81779c44a17351cd91d64c4f93c4"
RUST_VERIFIER = os.path.join(ROOT, "verifiers", "p06", "target", "release", "p06_verify")


class PsiUndefined(ValueError):
    """Bettinelli's k in (1) is the maximum of an empty set (possible only when l >= 1)."""


# ======================================================================================
# 1. Definitions 1 and 2 (and Sec. 6), literally, in Bettinelli's coordinates
# ======================================================================================

def _ints(row) -> bool:
    return isinstance(row, (tuple, list)) and all(isinstance(v, int) and not isinstance(v, bool)
                                                  for v in row)


def bet_magog_errors(M, ell: int = 0) -> List[str]:
    """Violated conditions of Def. 1 (Sec. 6 (ii') when ell >= 1); empty list = valid."""
    if not (isinstance(M, (tuple, list)) and len(M) == 2 and _ints(M[0]) and _ints(M[1])):
        return ["shape: need (m1, m2), two rows of ints"]
    m1, m2 = M
    n = len(m2)
    if n < 3 or len(m1) != n - 1:
        return [f"shape: need len(m2) = n >= 3 and len(m1) = n-1, got {len(m1)}, {len(m2)}"]
    errs = []
    for row, name in ((m1, "m1"), (m2, "m2")):
        for j, v in enumerate(row, start=1):
            if v < 1:
                errs.append(f"positivity: {name}[{j}] = {v}")
        for j in range(1, len(row)):
            if not row[j - 1] <= row[j]:
                errs.append(f"(i) {name}[{j}] <= {name}[{j + 1}] fails")
    for j in range(1, n):  # (ii) m_{1,j} <= m_{2,j} <= j (+ell), j = 1..n-1
        if not m1[j - 1] <= m2[j - 1]:
            errs.append(f"(ii) m1[{j}] <= m2[{j}] fails")
        if not m2[j - 1] <= j + ell:
            errs.append(f"(ii) m2[{j}] <= {j + ell} fails")
    if not m2[n - 1] <= n + ell:
        errs.append(f"(ii) m2[{n}] <= {n + ell} fails")
    return errs


def bet_gog_errors(G, ell: int = 0) -> List[str]:
    """Violated conditions of Def. 2 (Sec. 6 (ii') when ell >= 1); empty list = valid."""
    if not (isinstance(G, (tuple, list)) and len(G) == 2 and _ints(G[0]) and _ints(G[1])):
        return ["shape: need (g1, g2), two rows of ints"]
    g1, g2 = G
    n = len(g1)
    if n < 3 or len(g2) != n - 1:
        return [f"shape: need len(g1) = n >= 3 and len(g2) = n-1, got {len(g1)}, {len(g2)}"]
    errs = []
    for row, name in ((g1, "g1"), (g2, "g2")):
        for j, v in enumerate(row, start=1):
            if v < 1:
                errs.append(f"positivity: {name}[{j}] = {v}")
        for j in range(1, len(row)):
            if not row[j - 1] <= row[j]:
                errs.append(f"(i) {name}[{j}] <= {name}[{j + 1}] fails")
    for j in range(1, n):
        if not g1[j - 1] < g2[j - 1]:            # (ii) g_{1,j} < g_{2,j}
            errs.append(f"(ii) g1[{j}] < g2[{j}] fails")
        if not g2[j - 1] < j + 2 + ell:          # (ii) g_{2,j} < j+2 (+ell)
            errs.append(f"(ii) g2[{j}] < {j + 2 + ell} fails")
        if not g1[j] <= g2[j - 1]:               # (iii) g_{1,j+1} <= g_{2,j}
            errs.append(f"(iii) g1[{j + 1}] <= g2[{j}] fails")
    return errs


def is_bet_magog(M, ell: int = 0) -> bool:
    return not bet_magog_errors(M, ell)


def is_bet_gog(G, ell: int = 0) -> bool:
    return not bet_gog_errors(G, ell)


# ======================================================================================
# 2. Dictionary: canonical (Zeilberger, src/p06/gogmagog.py) <-> Bettinelli
# ======================================================================================

def magog_to_bet(c: Obj) -> Pair:
    """Canonical (n,2) Magog (c_1 of length n, c_2 of length n-1) -> (m1, m2) = (c_2, c_1)."""
    return (tuple(c[1]), tuple(c[0]))


def bet_to_magog(M: Pair) -> Obj:
    return (tuple(M[1]), tuple(M[0]))


def gog_to_bet(d: Obj) -> Pair:
    """Canonical (n,2) Gog (n rows d_i = (d_{i,1}, d_{i,2}), last row (d_{n,1},)) -> (g1, g2)."""
    n = len(d)
    return (tuple(d[i][0] for i in range(n)), tuple(d[i][1] for i in range(n - 1)))


def bet_to_gog(G: Pair) -> Obj:
    g1, g2 = G
    n = len(g1)
    return tuple((g1[i], g2[i]) for i in range(n - 1)) + ((g1[n - 1],),)


# ======================================================================================
# 3. Phi_n (Sec. 3) and Psi_n (Sec. 4), transcribed literally (1-based arrays)
# ======================================================================================

def bugs(M: Pair) -> List[int]:
    """Bugs of M (Sec. 3): j in {1, ..., n-2} with m_{1,j+1} > m_{2,j} + 1."""
    m1, m2 = M
    n = len(m2)
    return [j for j in range(1, n - 1) if m1[j] > m2[j - 1] + 1]


def phi_bet(M: Pair) -> Tuple[Pair, int, int]:
    """Bettinelli's Phi_n : Magog -> Gog (Sec. 3).  Returns (G, case, k): case in {1, 2, 3};
    k = the smallest bug in case 1 and n-1 in cases 2 and 3 (the k that Psi_n recomputes)."""
    m1, m2 = M
    n = len(m2)
    if n < 3 or len(m1) != n - 1:
        raise ValueError("phi_bet: need len(m2) = n >= 3 and len(m1) = n-1")
    a1 = (None,) + tuple(m1)          # a1[j] = m_{1,j}, j = 1..n-1
    a2 = (None,) + tuple(m2)          # a2[j] = m_{2,j}, j = 1..n
    g1: List[Optional[int]] = [None] * (n + 1)   # g1[j], j = 1..n
    g2: List[Optional[int]] = [None] * n         # g2[j], j = 1..n-1
    k = None
    for j in range(1, n - 1):                    # j in {1, ..., n-2}
        if a1[j + 1] > a2[j] + 1:                # j is a bug
            k = j
            break
    if k is not None:
        # First case: M has at least one bug; k is the smallest bug.
        for j in range(1, k):                    # 1 <= j <= k-1
            g2[j] = a2[j] + 1
        for j in range(k, n):                    # k <= j <= n-1
            g2[j] = a2[j + 1]
        for j in range(1, k + 1):                # 1 <= j <= k
            g1[j] = a1[j]
        g1[k + 1] = a2[k]
        for j in range(k + 2, n + 1):            # k+2 <= j <= n
            g1[j] = a1[j - 1] - 2
        case = 1
    elif a2[n - 1] < a2[n]:
        # Second case: no bug and m_{2,n-1} < m_{2,n}.
        for j in range(1, n - 1):                # 1 <= j <= n-2
            g2[j] = a2[j] + 1
        for j in range(1, n):                    # 1 <= j <= n-1
            g1[j] = a1[j]
        g2[n - 1] = a2[n]
        g1[n] = a2[n - 1]
        case, k = 2, n - 1
    elif a2[n - 1] == a2[n]:
        # Third case: no bug and m_{2,n-1} = m_{2,n}.
        for j in range(1, n):                    # 1 <= j <= n-1
            g2[j] = a2[j] + 1
        for j in range(1, n):                    # 1 <= j <= n-1
            g1[j] = a1[j]
        g1[n] = a2[n] + 1
        case, k = 3, n - 1
    else:
        raise ValueError("phi_bet: not a Magog trapezoid (m_{2,n-1} > m_{2,n})")
    return (tuple(g1[1:]), tuple(g2[1:])), case, k


def psi_k_set(G: Pair) -> List[int]:
    """The set in Bettinelli's (1): {j in {2, ..., n-1} : g_{2,j-1} <= g_{1,j+1} + 1}."""
    g1, g2 = G
    n = len(g1)
    return [j for j in range(2, n) if g2[j - 2] <= g1[j] + 1]


def psi_bet(G: Pair, k_default: Optional[int] = None) -> Tuple[Pair, int, int]:
    """Bettinelli's Psi_n : Gog -> Magog (Sec. 4), with the erratum reading of the third case.
    Returns (M, case, k).  If the set in (1) is empty (only possible for l >= 1), raise
    PsiUndefined, unless k_default is given (k_default=1 is the Sec. 6 fix, see module doc)."""
    g1, g2 = G
    n = len(g1)
    if n < 3 or len(g2) != n - 1:
        raise ValueError("psi_bet: need len(g1) = n >= 3 and len(g2) = n-1")
    b1 = (None,) + tuple(g1)          # b1[j] = g_{1,j}, j = 1..n
    b2 = (None,) + tuple(g2)          # b2[j] = g_{2,j}, j = 1..n-1
    ks = [j for j in range(2, n) if b2[j - 1] <= b1[j + 1] + 1]     # (1)
    if ks:
        k = max(ks)
    elif k_default is not None:
        k = k_default
    else:
        raise PsiUndefined("psi_bet: k := max of an empty set (Sec. 4 (1)); input has l >= 1?")
    m1: List[Optional[int]] = [None] * n         # m1[j], j = 1..n-1
    m2: List[Optional[int]] = [None] * (n + 1)   # m2[j], j = 1..n
    if k <= n - 2:
        # First case: k <= n-2.
        for j in range(1, k):                    # 1 <= j <= k-1
            m2[j] = b2[j] - 1
        m2[k] = b1[k + 1]
        for j in range(k + 1, n + 1):            # k+1 <= j <= n
            m2[j] = b2[j - 1]
        for j in range(1, k + 1):                # 1 <= j <= k
            m1[j] = b1[j]
        for j in range(k + 1, n):                # k+1 <= j <= n-1
            m1[j] = b1[j + 1] + 2
        case = 1
    elif b1[n] < b2[n - 1]:
        # Second case: k = n-1 and g_{1,n} < g_{2,n-1}.
        for j in range(1, n - 1):                # 1 <= j <= n-2
            m2[j] = b2[j] - 1
        m2[n - 1] = b1[n]
        m2[n] = b2[n - 1]
        for j in range(1, n):                    # 1 <= j <= n-1
            m1[j] = b1[j]
        case = 2
    elif b1[n] == b2[n - 1]:
        # Third case: k = n-1 and g_{1,n} = g_{2,n-1}  (printed: "m_{1,n} = m_{2,n-1}"; erratum).
        for j in range(1, n):                    # 1 <= j <= n-1
            m2[j] = b2[j] - 1
        m2[n] = b1[n] - 1
        for j in range(1, n):                    # 1 <= j <= n-1
            m1[j] = b1[j]
        case = 3
    else:
        raise ValueError("psi_bet: not a Gog trapezoid (g_{1,n} > g_{2,n-1})")
    return (tuple(m1[1:]), tuple(m2[1:])), case, k


# ======================================================================================
# 4. The maps in canonical coordinates, and certificate hooks
# ======================================================================================

def phi(n: int, c: Obj) -> Obj:
    """Phi_n in canonical coordinates: (n,2) Magog trapezoid -> (n,2) Gog trapezoid."""
    if len(c) != 2 or len(c[0]) != n:
        raise ValueError("phi: expected a canonical (n,2) Magog trapezoid")
    G, _, _ = phi_bet(magog_to_bet(c))
    return bet_to_gog(G)


def psi(n: int, d: Obj) -> Obj:
    """Psi_n in canonical coordinates: (n,2) Gog trapezoid -> (n,2) Magog trapezoid."""
    if len(d) != n:
        raise ValueError("psi: expected a canonical (n,2) Gog trapezoid")
    M, _, _ = psi_bet(gog_to_bet(d))
    return bet_to_magog(M)


def cert_forward(n: int, k: int, gog: Obj) -> Obj:
    """Certificate hook (direction gog->magog): Gog -> Magog is Psi_n."""
    if k != 2:
        raise ValueError("Bettinelli's maps are defined for k = 2 only")
    return psi(n, gog)


def cert_inverse(n: int, k: int, magog: Obj) -> Obj:
    """Certificate hook: Magog -> Gog is Phi_n."""
    if k != 2:
        raise ValueError("Bettinelli's maps are defined for k = 2 only")
    return phi(n, magog)


# ======================================================================================
# 5. Enumerators for (l,n,2) objects in Bettinelli's coordinates (DFS from the definitions)
# ======================================================================================

def iter_bet_magog(n: int, ell: int = 0, prefix: Optional[Tuple[Row, Row]] = None) -> Iterator[Pair]:
    """All (l,n,2)-Magog trapezoids (m1, m2), column by column; independent of gogmagog.
    With prefix = (a, b) (equal lengths p <= n-1): only those with m1[:p] = a and m2[:p] = b."""
    m1 = [0] * (n - 1)
    m2 = [0] * n
    p = 0
    if prefix is not None:
        a, b = prefix
        p = len(a)
        if len(b) != p or not 1 <= p <= n - 1:
            raise ValueError("prefix: need two rows of equal length p, 1 <= p <= n-1")
        m1[:p], m2[:p] = list(a), list(b)   # the prefix itself is validated with each object

    def rec(j: int):                 # choose m2[j], then m1[j] (0-based column j)
        lo2 = m2[j - 1] if j else 1
        for v2 in range(lo2, j + 1 + ell + 1):          # m_{2,j+1} <= (j+1) + ell
            m2[j] = v2
            if j == n - 1:
                yield (tuple(m1), tuple(m2))
                continue
            lo1 = m1[j - 1] if j else 1
            for v1 in range(lo1, v2 + 1):               # m_{1,j+1} <= m_{2,j+1}
                m1[j] = v1
                yield from rec(j + 1)

    yield from rec(p)


def iter_bet_gog(n: int, ell: int = 0) -> Iterator[Pair]:
    """All (l,n,2)-Gog trapezoids (g1, g2), column by column; independent of gogmagog."""
    g1 = [0] * n
    g2 = [0] * (n - 1)

    def rec(j: int):                 # choose g1[j], then g2[j] (0-based column j)
        lo1 = g1[j - 1] if j else 1
        hi1 = g2[j - 1] if j else 1 + ell               # g_{1,j+1} <= g_{2,j}; g_{1,1} < g_{2,1} <= 2+ell
        for v1 in range(lo1, hi1 + 1):
            g1[j] = v1
            if j == n - 1:
                yield (tuple(g1), tuple(g2))
                continue
            lo2 = max(g2[j - 1] if j else 1, v1 + 1)    # g_{1,j} < g_{2,j}, rows weakly increasing
            for v2 in range(lo2, j + 2 + ell + 1):      # g_{2,j+1} < (j+1) + 2 + ell
                g2[j] = v2
                yield from rec(j + 1)

    yield from rec(0)


def count_bet(family: str, n: int, ell: int = 0) -> int:
    it = iter_bet_magog(n, ell) if family == "magog" else iter_bet_gog(n, ell)
    return sum(1 for _ in it)


# ======================================================================================
# 6. Structural reformulations (checked against sections 3-4 by the tests and `structure`)
# ======================================================================================
#
# (R1) Uniform "virtual cell" form.  Append the virtual Magog cell m_{1,n} := m_{2,n} + 1 and the
#      virtual Gog cell g_{1,n+1} := g_{1,n} - 1.  For a pivot j define the box move
#        C_j(M):  g2 = (m_{2,1}+1, ..., m_{2,j-1}+1, m_{2,j+1}, ..., m_{2,n}),
#                 g1 = (m_{1,1}, ..., m_{1,j}, m_{2,j}, m_{1,j+1}-2, ..., m_{1,n-1}-2),
#        D_j(G):  m2 = (g_{2,1}-1, ..., g_{2,j-1}-1, g_{1,j+1}, g_{2,j}, ..., g_{2,n-1}),
#                 m1 = (g_{1,1}, ..., g_{1,j}, g_{1,j+2}+2, ..., g_{1,n}+2),
#      read with the virtual cells and truncated to the real shape.  Then
#        Phi_n(M) = C_kappa(M),  kappa = min({j in [1,n-1] : m_{1,j+1} > m_{2,j}+1} + {n}),
#        Psi_n(G) = D_kappa(G),  kappa = max{j in [2,n] : g_{2,j-1} <= g_{1,j+1}+1}.
#      Bettinelli's case 1 is kappa <= n-2, case 2 is kappa = n-1 (a "virtual bug" at n-1:
#      m_{1,n} = m_{2,n}+1 > m_{2,n-1}+1), case 3 is kappa = n (the crossed identity).
#      On the Gog side case 3 is simply g_{1,n} = g_{2,n-1} (the condition at j = n).
# (R2) Local moves.  X(M) := C_n(M), the crossed identity, keeping its virtual cell
#      g_{1,n+1} = m_{2,n}.  rho_j acts on three cells only:
#        (g_{1,j+1}, g_{1,j+2}, g_{2,j})  <-  (g_{2,j} - 1, g_{1,j+1} - 2, g_{1,j+2}),
#      and C_j = rho_j(C_{j+1}) for 1 <= j <= n-1.  Hence
#        Phi_n = rho_kappa o rho_{kappa+1} o ... o rho_{n-1} o X      (n - kappa local moves).
# (R3) Candidate selection.  Phi_n(M) = C_j* with j* = max{j in [1,n] : C_j(M) is a Gog trapezoid},
#      Psi_n(G) = D_j* with j* = max{j in [1,n] : D_j(G) is a Magog trapezoid}.
#      (The "min" version fails: for a case-3 Magog, C_{n-1} can also be a valid Gog.)

def _magog_ext(M: Pair) -> Tuple[tuple, tuple, int]:
    m1, m2 = M
    n = len(m2)
    A1 = (None,) + tuple(m1) + (m2[-1] + 1,)       # virtual m_{1,n} = m_{2,n} + 1
    A2 = (None,) + tuple(m2)
    return A1, A2, n


def box_move_C(M: Pair, j: int) -> Pair:
    """C_j(M), 1 <= j <= n (pivot j), with the virtual cell; truncated to the Gog shape."""
    A1, A2, n = _magog_ext(M)
    g2 = [A2[i] + 1 for i in range(1, j)] + [A2[i] for i in range(j + 1, n + 1)]
    g1 = [A1[i] for i in range(1, j + 1)] + [A2[j]] + [A1[i] - 2 for i in range(j + 1, n)]
    return (tuple(g1[:n]), tuple(g2[:n - 1]))


def box_move_D(G: Pair, j: int) -> Pair:
    """D_j(G), 1 <= j <= n, with the virtual cell g_{1,n+1} = g_{1,n} - 1; Magog shape."""
    g1, g2 = G
    n = len(g1)
    B1 = (None,) + tuple(g1) + (g1[-1] - 1,)
    B2 = (None,) + tuple(g2)
    m2 = [B2[i] - 1 for i in range(1, j)] + [B1[j + 1]] + [B2[i] for i in range(j, n)]
    m1 = [B1[i] for i in range(1, j + 1)] + [B1[i] + 2 for i in range(j + 2, n + 1)]
    return (tuple(m1[:n - 1]), tuple(m2[:n]))


def kappa_magog(M: Pair) -> int:
    """First bug with the virtual cell (n if none): 1..n-2 = case 1, n-1 = case 2, n = case 3."""
    A1, A2, n = _magog_ext(M)
    for j in range(1, n):
        if A1[j + 1] > A2[j] + 1:
            return j
    return n


def kappa_gog(G: Pair, k_default: int = 1) -> int:
    """max{j in [2,n] : g_{2,j-1} <= g_{1,j+1} + 1} with the virtual cell (k_default if empty)."""
    g1, g2 = G
    n = len(g1)
    B1 = (None,) + tuple(g1) + (g1[-1] - 1,)
    B2 = (None,) + tuple(g2)
    for j in range(n, 1, -1):
        if B2[j - 1] <= B1[j + 1] + 1:
            return j
    return k_default


def phi_uniform(M: Pair) -> Pair:
    return box_move_C(M, kappa_magog(M))


def psi_uniform(G: Pair, k_default: int = 1) -> Pair:
    return box_move_D(G, kappa_gog(G, k_default))


def crossed_identity(M: Pair) -> Tuple[List[int], List[int]]:
    """X(M) = C_n(M) with its virtual cell kept: 1-based lists g1[1..n+1], g2[1..n-1]."""
    m1, m2 = M
    n = len(m2)
    g1 = [None] + list(m1) + [m2[-1] + 1, m2[-1]]
    g2 = [None] + [v + 1 for v in m2[:n - 1]]
    return g1, g2


def rho(g1: List[int], g2: List[int], j: int) -> None:
    """The local move rho_j (in place): (g1[j+1], g1[j+2], g2[j]) <- (g2[j]-1, g1[j+1]-2, g1[j+2])."""
    p, q, r = g1[j + 1], g1[j + 2], g2[j]
    g1[j + 1], g1[j + 2], g2[j] = r - 1, p - 2, q


def phi_local_moves(M: Pair) -> Tuple[Pair, List[int]]:
    """Phi_n as X followed by rho_{n-1}, rho_{n-2}, ..., rho_kappa.  Returns (G, list of j used)."""
    n = len(M[1])
    kap = kappa_magog(M)
    g1, g2 = crossed_identity(M)
    used = []
    for j in range(n - 1, kap - 1, -1):
        rho(g1, g2, j)
        used.append(j)
    return (tuple(g1[1:n + 1]), tuple(g2[1:n])), used


def phi_by_candidates(M: Pair, ell: int = 0) -> Tuple[Optional[Pair], List[int]]:
    """(R3): the valid candidate C_j with the largest j; also returns all valid j."""
    n = len(M[1])
    valid = [j for j in range(1, n + 1) if is_bet_gog(box_move_C(M, j), ell)]
    return (box_move_C(M, max(valid)) if valid else None), valid


def psi_by_candidates(G: Pair, ell: int = 0) -> Tuple[Optional[Pair], List[int]]:
    n = len(G[0])
    valid = [j for j in range(1, n + 1) if is_bet_magog(box_move_D(G, j), ell)]
    return (box_move_D(G, max(valid)) if valid else None), valid


# ======================================================================================
# 7. Statistics (canonical coordinates unless stated; k = 2)
# ======================================================================================
# Krattenthaler / MRR Conj. 7' (research/P06_FROZEN_STATEMENT.md sec. 4.2, m = 0):
#   Gog:   s = #{i : d_{i,2} = i+1} (maxima of the last column),  t = #{i : d_{i,1} = 1}
#   Magog: s' = #{j : c_{2,j} = 1} (minima of the last row),     t' = #{j : c_{1,j} = j}
# Biane-Cheballah (sec. 4.3): beta_G = n+1-d_{n,1};  beta = 1 + sum_r (c_{r,n+1-r} - c_{r,n-r}).

def kr_gog(d: Obj, ell: int = 0) -> Tuple[int, int]:
    n = len(d)
    s = sum(1 for i in range(1, n) if d[i - 1][1] == ell + i + 1)
    t = sum(1 for i in range(1, n + 1) if d[i - 1][0] == 1)
    return s, t


def kr_magog(c: Obj, ell: int = 0) -> Tuple[int, int]:
    """(s', t') of a canonical (n,2) Magog."""
    s1 = sum(1 for v in c[1] if v == 1)
    t1 = sum(1 for j, v in enumerate(c[0], start=1) if v == ell + j)
    return s1, t1


def beta_gog(d: Obj) -> int:
    n = len(d)
    return n + 1 - d[n - 1][0]


def beta_magog(c: Obj) -> int:
    n = len(c[0])
    return 1 + sum(c[r - 1][n - r] - c[r - 1][n - r - 1] for r in range(1, min(2, n - 1) + 1))


def f1_lines_magog(c: Obj) -> Tuple[Row, Row]:
    """Frame F1 lines of a Magog: a = c_1 (length n), b = c_2 (length n-1)."""
    return tuple(c[0]), tuple(c[1])


def f1_lines_gog(d: Obj) -> Tuple[Row, Row]:
    """Frame F1 lines of a Gog: x = column 1 (length n), y = column 2 minus 1 (length n-1)."""
    n = len(d)
    return tuple(d[i][0] for i in range(n)), tuple(d[i][1] - 1 for i in range(n - 1))


def _line_stats(z: Row) -> Dict[str, int]:
    L = len(z)
    asc = [j for j in range(1, L) if z[j] > z[j - 1]]
    return {
        "last": z[-1],
        "sum": sum(z),
        "area": sum(j - v for j, v in enumerate(z, start=1)),
        "ones": sum(1 for v in z if v == 1),
        "atmax": sum(1 for j, v in enumerate(z, start=1) if v == j),
        "distinct": len(set(z)),
        "ascents": len(asc),
        "bigasc": sum(1 for j in range(1, L) if z[j] >= z[j - 1] + 2),
        "lastasc": asc[-1] if asc else 0,
        "firstasc": asc[0] if asc else 0,
        "lastrun": L - max([j for j in range(L) if j == 0 or z[j] != z[j - 1]]),
        "gap_end": L - z[-1],
    }


def magog_stat_vector(c: Obj) -> Dict[str, int]:
    """A library of natural statistics of a canonical (n,2) Magog (for the preservation search)."""
    a, b = f1_lines_magog(c)
    n = len(a)
    M = magog_to_bet(c)
    out = {}
    for name, z in (("a", a), ("b", b)):
        for key, v in _line_stats(z).items():
            out[f"{name}.{key}"] = v
    out["touch"] = sum(1 for j in range(n - 1) if a[j] == b[j])
    out["bugs"] = len(bugs(M))
    out["kappa"] = kappa_magog(M)
    out["kiss"] = sum(1 for j in range(n - 2) if b[j + 1] == a[j] + 1)
    out["sum_all"] = sum(a) + sum(b)
    s1, t1 = kr_magog(c)
    out["KR.s'"], out["KR.t'"] = s1, t1
    out["beta"] = beta_magog(c)
    return out


def gog_stat_vector(d: Obj) -> Dict[str, int]:
    x, y = f1_lines_gog(d)
    n = len(x)
    G = gog_to_bet(d)
    out = {}
    for name, z in (("x", x), ("y", y)):
        for key, v in _line_stats(z).items():
            out[f"{name}.{key}"] = v
    out["touch"] = sum(1 for j in range(n - 1) if x[j] == y[j])
    out["oscul"] = sum(1 for j in range(n - 1) if x[j + 1] == y[j] + 1)
    out["anti"] = len(psi_k_set(G))
    out["kappa"] = kappa_gog(G)
    out["sum_all"] = sum(x) + sum(y)
    s, t = kr_gog(d)
    out["KR.s"], out["KR.t"] = s, t
    out["beta_G"] = beta_gog(d)
    return out


# ======================================================================================
# 8. Exhaustive verification, digests and certificates
# ======================================================================================

FNV_OFFSET = 0xCBF29CE484222325
FNV_PRIME = 0x100000001B3
MASK64 = (1 << 64) - 1


def canonical_line(n: int, G: Pair, M: Pair) -> str:
    """The verifier's canonical line (Bettinelli convention, verifiers/P06_VERIFIERS.md):
    '{"n":N,"k":2,"gog":[[g1],[g2]],"magog":[[m1],[m2]]}\\n'.  The map digest of p06_verify is
    the SHA-256 of these lines sorted bytewise and concatenated."""
    def f(r):
        return "[" + ",".join(str(v) for v in r) + "]"
    return '{"n":%d,"k":2,"gog":[%s,%s],"magog":[%s,%s]}\n' % (n, f(G[0]), f(G[1]), f(M[0]), f(M[1]))


def fnv1a64(data: bytes) -> int:
    h = FNV_OFFSET
    for byte in data:
        h ^= byte
        h = (h * FNV_PRIME) & MASK64
    return h


class LineDigest:
    """Order-independent digest of a set of canonical lines: (count, sum and xor of FNV-1a-64)."""

    def __init__(self):
        self.count = 0
        self.sum = 0
        self.xor = 0

    def add(self, line: str) -> None:
        h = fnv1a64(line.encode())
        self.count += 1
        self.sum = (self.sum + h) & MASK64
        self.xor ^= h

    def as_dict(self) -> dict:
        return {"count": self.count, "fnv_sum": f"{self.sum:016x}", "fnv_xor": f"{self.xor:016x}"}


def verify_n(n: int, digest: bool = True, prefix: Optional[Tuple[Row, Row]] = None) -> dict:
    """Exhaustive check at (n,2), n >= 3, using the enumerators and validators of
    src/p06/gogmagog.py plus Bettinelli's own Definitions 1-2:
      Magog side: for every M, Phi_n(M) is a Gog trapezoid (both validators) and
                  Psi_n(Phi_n(M)) = M with the same case and k;
      Gog side:   for every G, Psi_n(G) is a Magog trapezoid and Phi_n(Psi_n(G)) = G;
      counts:     #Magog = #Gog = count_gog_dp = count_magog_dp (= OEIS A006947 when listed).
    `prefix` = (m1 prefix, m2 prefix) restricts the Magog side to a subtree (cross-checks with C);
    then only the Magog side runs and the counts are not compared with the DP."""
    t0 = time.time()
    rep = {"n": n, "k": 2, "ok": False, "errors": []}
    errs = rep["errors"]
    cases = Counter()
    kap = Counter()
    dig_m = LineDigest()
    nm = 0
    source = (gm.iter_magog_trapezoids(n, 2) if prefix is None
              else (bet_to_magog(X) for X in iter_bet_magog(n, prefix=prefix)))
    for c in source:
        M = magog_to_bet(c)
        if prefix is not None and gm.magog_trapezoid_errors(c, n, 2):
            errs.append(f"prefix enumeration produced an invalid Magog {c}")
            continue
        nm += 1
        try:
            G, case, k = phi_bet(M)
            d = bet_to_gog(G)
            e1 = gm.gog_trapezoid_errors(d, n, 2)
            e2 = bet_gog_errors(G)
            M2, case2, k2 = psi_bet(G)
        except Exception as e:  # noqa: BLE001 - a crash is a failed check
            errs.append(f"Magog {c}: exception {type(e).__name__}: {e}")
            continue
        if e1 or e2:
            errs.append(f"Magog {c}: Phi image {d} invalid: {(e1 + e2)[:2]}")
        if (M2, case2, k2) != (M, case, k):
            errs.append(f"Magog {c}: Psi(Phi(M)) = {M2} (case {case2}, k {k2}) != M (case {case}, k {k})")
        cases[case] += 1
        kap[kappa_magog(M)] += 1
        if digest:
            dig_m.add(canonical_line(n, G, M))
        if len(errs) >= 20:
            break
    rep["magog_count"] = nm
    rep["cases"] = {str(i): cases[i] for i in (1, 2, 3)}
    rep["kappa_distribution"] = {str(j): kap[j] for j in sorted(kap)}
    if digest:
        rep["digest_magog_side"] = dig_m.as_dict()
    rep["magog_seconds"] = round(time.time() - t0, 2)
    if prefix is not None:
        rep["prefix"] = [list(prefix[0]), list(prefix[1])]
        rep["ok"] = not errs
        return rep
    t1 = time.time()
    ng = 0
    gcases = Counter()
    dig_g = LineDigest()
    for d in gm.iter_gog_trapezoids(n, 2):
        ng += 1
        G = gog_to_bet(d)
        try:
            M, case, k = psi_bet(G)
            c = bet_to_magog(M)
            e1 = gm.magog_trapezoid_errors(c, n, 2)
            e2 = bet_magog_errors(M)
            G2, case2, k2 = phi_bet(M)
        except Exception as e:  # noqa: BLE001
            errs.append(f"Gog {d}: exception {type(e).__name__}: {e}")
            continue
        if e1 or e2:
            errs.append(f"Gog {d}: Psi image {c} invalid: {(e1 + e2)[:2]}")
        if (G2, case2, k2) != (G, case, k):
            errs.append(f"Gog {d}: Phi(Psi(G)) != G")
        gcases[case] += 1
        if digest:
            dig_g.add(canonical_line(n, G, M))
        if len(errs) >= 20:
            break
    rep["gog_count"] = ng
    rep["gog_cases"] = {str(i): gcases[i] for i in (1, 2, 3)}
    if digest:
        rep["digest_gog_side"] = dig_g.as_dict()
        if dig_g.as_dict() != dig_m.as_dict():
            errs.append("the Magog-side and Gog-side digests of the map differ")
    rep["gog_seconds"] = round(time.time() - t1, 2)
    cg, cm = gm.count_gog_dp(n, 2), gm.count_magog_dp(n, 2)
    rep["count_gog_dp"], rep["count_magog_dp"] = cg, cm
    oeis = gm.a006947_n2(n)
    rep["oeis_A006947"] = oeis
    if not (nm == ng == cg == cm):
        errs.append(f"counts differ: enumerated Magog {nm}, Gog {ng}, DP {cg}/{cm}")
    if oeis is not None and oeis != cg:
        errs.append(f"DP count {cg} != OEIS A006947 {oeis}")
    if cases != gcases:
        errs.append(f"case distributions differ: {dict(cases)} vs {dict(gcases)}")
    rep["seconds"] = round(time.time() - t0, 2)
    rep["ok"] = not errs
    return rep


def verify_ell(n: int, ell: int) -> dict:
    """(l,n,2): the Sec. 6 extension, with Bettinelli's own enumerators/validators (gogmagog has
    no l).  Reports how often the literal Psi is undefined, and checks the k := 1 repair."""
    t0 = time.time()
    rep = {"n": n, "ell": ell, "errors": []}
    errs = rep["errors"]
    nm = ng = undefined = bug1 = 0
    cases = Counter()
    for M in iter_bet_magog(n, ell):
        nm += 1
        if bet_magog_errors(M, ell):
            errs.append(f"enumerated Magog {M} invalid")
        G, case, k = phi_bet(M)
        cases[case] += 1
        bug1 += (case == 1 and k == 1)
        if bet_gog_errors(G, ell):
            errs.append(f"Phi({M}) = {G} not an (l,n,2)-Gog")
        if psi_bet(G, k_default=1)[0] != M:
            errs.append(f"Psi(Phi({M})) != M")
        if len(errs) >= 20:
            break
    first_undefined = None
    for G in iter_bet_gog(n, ell):
        ng += 1
        if bet_gog_errors(G, ell):
            errs.append(f"enumerated Gog {G} invalid")
        try:
            psi_bet(G)
        except PsiUndefined:
            undefined += 1
            if first_undefined is None:
                first_undefined = [list(G[0]), list(G[1])]
        M, _, _ = psi_bet(G, k_default=1)
        if bet_magog_errors(M, ell) or phi_bet(M)[0] != G:
            errs.append(f"repaired Psi fails at {G}")
        if len(errs) >= 20:
            break
    if nm != ng:
        errs.append(f"#Magog {nm} != #Gog {ng}")
    rep.update(magog=nm, gog=ng, cases={str(i): cases[i] for i in (1, 2, 3)}, bug_at_1=bug1,
               literal_psi_undefined=undefined, first_undefined=first_undefined,
               seconds=round(time.time() - t0, 2), ok=not errs)
    return rep


# The functions that define the maps (dictionary + Sec. 3-4 + canonical wrappers + hooks).  Their
# source hash is recorded next to the whole-file hash, so that certificates stay attributable when
# only the analysis sections of this file change later.  Both hashes are taken ONCE, when the
# module is imported (see the end of the module), so that they describe the code that is actually
# running even if the file is edited while a long job runs.
MAP_FUNCTIONS = ("magog_to_bet", "bet_to_magog", "gog_to_bet", "bet_to_gog", "phi_bet", "psi_bet",
                 "phi", "psi", "cert_forward", "cert_inverse")
_HASHES: Dict[str, str] = {}


def _compute_hashes() -> None:
    import inspect
    with open(os.path.abspath(__file__), "rb") as f:
        _HASHES["file"] = hashlib.sha256(f.read()).hexdigest()
    h = hashlib.sha256()
    for name in MAP_FUNCTIONS:
        h.update(inspect.getsource(globals()[name]).encode())
    _HASHES["map"] = h.hexdigest()


def _module_sha256() -> str:
    """SHA-256 of this file as it was when the module was imported."""
    return _HASHES["file"]


def map_source_sha256() -> str:
    """SHA-256 of the source text of MAP_FUNCTIONS, as it was when the module was imported."""
    return _HASHES["map"]


def write_certificate_stream(path: str, n: int) -> dict:
    """Write the p06-gogmagog-bijection-v1 certificate of Psi_n (direction gog->magog), streaming
    over gm.iter_gog_trapezoids(n, 2) (lexicographic order).  Byte-compatible with
    gm.write_certificate (same header dump and pair-line format); the header carries the DP count,
    and the number of lines written is checked against it."""
    count = gm.count_gog_dp(n, 2)
    header = {"format": gm.CERT_FORMAT, "n": n, "k": 2, "count": count, "direction": "gog->magog",
              "map": "Bettinelli Psi_n (Gog->Magog), arXiv:1512.03305v2 / SLC 75 B75e, "
                     "third case read as g_{1,n} = g_{2,n-1}",
              "source": "src/p06/bettinelli.py", "source_sha256": _module_sha256(),
              "map_source_sha256": map_source_sha256(), "paper_pdf_sha256": PAPER_PDF_SHA256}
    h = hashlib.sha256()
    written = 0
    t0 = time.time()
    with open(path, "w", encoding="utf-8") as f:
        line = json.dumps(header, sort_keys=True) + "\n"
        f.write(line)
        h.update(line.encode())
        for d in gm.iter_gog_trapezoids(n, 2):
            c = cert_forward(n, 2, d)
            if cert_inverse(n, 2, c) != d:
                raise AssertionError(f"Phi(Psi(G)) != G at {d}")
            line = json.dumps({"gog": gm.to_json(d), "magog": gm.to_json(c)}, separators=(",", ":")) + "\n"
            f.write(line)
            h.update(line.encode())
            written += 1
    if written != count:
        os.remove(path)
        raise AssertionError(f"wrote {written} pairs but the DP count is {count}")
    return {"n": n, "count": written, "sha256": h.hexdigest(), "bytes": os.path.getsize(path),
            "write_seconds": round(time.time() - t0, 2)}


def rust_check(path: str, extra: Sequence[str] = ()) -> dict:
    """Run verifiers/p06 on a pipeline-format certificate (--convention zeilberger)."""
    if not os.path.exists(RUST_VERIFIER):
        return {"available": False}
    cmd = [RUST_VERIFIER, "check", path, "--convention", "zeilberger", *extra]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout.strip().splitlines()
    digest = next((ln.split(":")[-1].strip() for ln in out if ln.startswith("map digest")), None)
    return {"available": True, "cmd": " ".join(cmd[1:]), "exit": r.returncode, "map_digest": digest,
            "tail": out[-4:], "stderr_tail": r.stderr.strip().splitlines()[-3:],
            "seconds": round(time.time() - t0, 2)}


def sorted_line_digest(lines_path: str) -> str:
    """SHA-256 of the file's lines sorted bytewise (LC_ALL=C sort), = the p06_verify map digest."""
    env = dict(os.environ, LC_ALL="C")
    p = subprocess.run(["sort", "-S", "25%", lines_path], stdout=subprocess.PIPE, env=env, check=True)
    return hashlib.sha256(p.stdout).hexdigest()


def write_canonical_lines(path: str, n: int) -> int:
    """All canonical lines of Phi_n (one per Magog), for the sorted map digest."""
    k = 0
    with open(path, "w") as f:
        for M in iter_bet_magog(n):
            G, _, _ = phi_bet(M)
            f.write(canonical_line(n, G, M))
            k += 1
    return k


# ======================================================================================
# 8b. Cross-implementation comparisons and streaming-log summaries
# ======================================================================================

R2_DIR = os.path.join(SRC, "p06", "synth", "r2")
STREAM_DIR = os.path.join(ROOT, "results", "P06", "bettinelli", "stream")


def compare_r2(nmin: int, nmax: int) -> dict:
    """Object-by-object comparison with synthesis agent R2's independent re-implementation of
    Bettinelli in frame F1 (src/p06/synth/r2/f1.py, imported read-only): for every canonical
    Magog c, Phi_n(c) = R2's bett_magog_to_gog(c) and the case numbers agree; for every canonical
    Gog d, Psi_n(d) = R2's bett_gog_to_magog(d)."""
    if R2_DIR not in sys.path:
        sys.path.insert(0, R2_DIR)
    import f1 as r2f1  # noqa: E402  (read-only use of another agent's module)
    with open(os.path.join(R2_DIR, "f1.py"), "rb") as f:
        r2sha = hashlib.sha256(f.read()).hexdigest()
    rows = []
    for n in range(nmin, nmax + 1):
        t0 = time.time()
        rec = {"n": n, "magog": 0, "magog_agree": 0, "case_agree": 0, "gog": 0, "gog_agree": 0,
               "first_disagreement": None}
        for c in gm.iter_magog_trapezoids(n, 2):
            rec["magog"] += 1
            G, case, _ = phi_bet(magog_to_bet(c))
            d = bet_to_gog(G)
            x, y, case_r2 = r2f1.bett_phi_f1(tuple(c[0]), tuple(c[1]))
            d2 = r2f1.f1_to_gog((x, y), n, 2)
            if d2 == d:
                rec["magog_agree"] += 1
            elif rec["first_disagreement"] is None:
                rec["first_disagreement"] = {"magog": gm.to_json(c), "ours": gm.to_json(d), "r2": gm.to_json(d2)}
            rec["case_agree"] += (case_r2 == case)
        for d in gm.iter_gog_trapezoids(n, 2):
            rec["gog"] += 1
            c = psi(n, d)
            c2 = tuple(tuple(r) for r in r2f1.bett_gog_to_magog(n, 2, d))
            if c2 == c:
                rec["gog_agree"] += 1
            elif rec["first_disagreement"] is None:
                rec["first_disagreement"] = {"gog": gm.to_json(d), "ours": gm.to_json(c), "r2": gm.to_json(c2)}
        rec["all_agree"] = (rec["magog_agree"] == rec["magog"] == rec["case_agree"]
                            and rec["gog_agree"] == rec["gog"] == rec["magog"] == gm.count_gog_dp(n, 2))
        rec["seconds"] = round(time.time() - t0, 2)
        rows.append(rec)
    return {"r2_module": "src/p06/synth/r2/f1.py", "r2_module_sha256": r2sha, "per_n": rows,
            "all_agree": all(r["all_agree"] for r in rows)}


def _read_stream_log(path: str) -> dict:
    """Parse one run_stream log: header line, program JSON lines, exit line."""
    out = {"file": os.path.relpath(path, ROOT), "sides": {}, "header": None, "exit": None}
    with open(path) as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            rec = json.loads(ln)
            if rec.get("header"):
                out["header"] = rec
            elif "side" in rec:
                out["sides"][rec["side"]] = rec
            elif "exit" in rec:
                out["exit"] = rec["exit"]
                out["wall_seconds"] = rec.get("wall_seconds")
            elif "cpu_seconds_magog" in rec:
                out["cpu"] = rec
    return out


def stream_summary(paths: Sequence[str], verify_json: Optional[str] = None) -> dict:
    """Combine streaming logs (bettinelli_stream.c and bettinelli_stream_lm.c) per (impl, n, side),
    adding split parts (counts and cases add; FNV sums add mod 2^64; xors combine by xor), and check:
    zero errors and exit 0; count = count_gog_dp = count_magog_dp (= OEIS A006947 where listed);
    per implementation, the Magog-side and Gog-side case distributions and digests agree; across
    implementations, the raw digests agree; the text digests agree with Python's verify_n digests."""
    agg: Dict[Tuple[str, int, str], dict] = {}
    problems: List[str] = []
    logs = []
    for p in sorted(paths):
        L = _read_stream_log(p)
        logs.append({"file": L["file"], "exit": L["exit"], "wall_seconds": L.get("wall_seconds"),
                     "source_sha256": (L["header"] or {}).get("source_sha256"),
                     "command": (L["header"] or {}).get("command")})
        if L["exit"] != 0:
            problems.append(f"{L['file']}: exit {L['exit']}")
        impl = (L["header"] or {}).get("impl", "?")
        for side, rec in L["sides"].items():
            key = (impl, rec["n"], side)
            a = agg.setdefault(key, {"count": 0, "errors": 0, "cases": [0, 0, 0], "kappa": Counter(),
                                     "raw_sum": 0, "raw_xor": 0, "txt_sum": 0, "txt_xor": 0,
                                     "has_text": True, "splits": [], "cpu_seconds": 0.0})
            a["count"] += rec["count"]
            a["errors"] += rec["errors"]
            a["cases"] = [u + v for u, v in zip(a["cases"], rec["cases"])]
            a["kappa"].update({int(k): v for k, v in rec["kappa"].items()})
            a["raw_sum"] = (a["raw_sum"] + int(rec["raw_fnv_sum"], 16)) & MASK64
            a["raw_xor"] ^= int(rec["raw_fnv_xor"], 16)
            if "fnv_sum" in rec:
                a["txt_sum"] = (a["txt_sum"] + int(rec["fnv_sum"], 16)) & MASK64
                a["txt_xor"] ^= int(rec["fnv_xor"], 16)
            else:
                a["has_text"] = False
            a["splits"].append(rec.get("split"))
            cpu = L.get("cpu", {})
            a["cpu_seconds"] += cpu.get(f"cpu_seconds_{side}", 0.0)
    pyd = {}
    if verify_json:
        with open(verify_json) as f:
            for r in json.load(f)["per_n"]:
                if "digest_magog_side" in r:
                    pyd[r["n"]] = r["digest_magog_side"]
    per = []
    for (impl, n, side), a in sorted(agg.items()):
        splits = sorted(set(a["splits"]))
        if len(splits) != len(a["splits"]):
            problems.append(f"{impl} n={n} {side}: a split part was counted twice {a['splits']}")
        cg, cm = gm.count_gog_dp(n, 2), gm.count_magog_dp(n, 2)
        oeis = gm.a006947_n2(n)
        rec = {"impl": impl, "n": n, "side": side, "count": a["count"], "errors": a["errors"],
               "cases": a["cases"], "kappa": {str(k): a["kappa"][k] for k in sorted(a["kappa"])},
               "raw_fnv_sum": f"{a['raw_sum']:016x}", "raw_fnv_xor": f"{a['raw_xor']:016x}",
               "count_gog_dp": cg, "count_magog_dp": cm, "oeis_A006947": oeis,
               "cpu_seconds": round(a["cpu_seconds"], 1), "parts": len(a["splits"])}
        if a["has_text"]:
            rec["text_fnv_sum"], rec["text_fnv_xor"] = f"{a['txt_sum']:016x}", f"{a['txt_xor']:016x}"
            if n in pyd:
                rec["text_digest_equals_python_verify_n"] = (
                    pyd[n] == {"count": a["count"], "fnv_sum": rec["text_fnv_sum"], "fnv_xor": rec["text_fnv_xor"]})
                if not rec["text_digest_equals_python_verify_n"]:
                    problems.append(f"{impl} n={n} {side}: text digest differs from Python verify_n")
        rec["count_ok"] = (a["count"] == cg == cm) and (oeis is None or oeis == cg)
        if not rec["count_ok"]:
            problems.append(f"{impl} n={n} {side}: count {a['count']} vs DP {cg}/{cm}, OEIS {oeis}")
        if a["errors"]:
            problems.append(f"{impl} n={n} {side}: {a['errors']} errors")
        per.append(rec)
    by_n: Dict[int, List[dict]] = defaultdict(list)
    for r in per:
        by_n[r["n"]].append(r)
    cross = []
    for n, rs in sorted(by_n.items()):
        digs = {(r["impl"], r["side"]): (r["raw_fnv_sum"], r["raw_fnv_xor"], r["count"]) for r in rs}
        cases = {(r["impl"], r["side"]): tuple(r["cases"]) for r in rs}
        agree = len(set(digs.values())) == 1 and len(set(cases.values())) == 1
        if not agree:
            problems.append(f"n={n}: digests or case distributions differ across sides/implementations: {digs}")
        cross.append({"n": n, "runs": sorted(f"{i}:{s}" for i, s in digs), "raw_digest_and_cases_agree": agree})
    return {"logs": logs, "per_impl_n_side": per, "cross_checks": cross, "problems": problems,
            "all_ok": not problems}


# ======================================================================================
# 9. Analysis drivers (EXPERIMENTAL_SIGNAL unless a proof is given in the notes)
# ======================================================================================

def examples(n: int) -> dict:
    """Every (n,2) Magog with its image: canonical rows, Bettinelli rows, case, bugs, kappa, the
    local moves used, and the Krattenthaler / BC statistics on both sides."""
    rows = []
    for c in gm.iter_magog_trapezoids(n, 2):
        M = magog_to_bet(c)
        G, case, k = phi_bet(M)
        d = bet_to_gog(G)
        _, used = phi_local_moves(M)
        rows.append({
            "magog": gm.format_obj(c), "gog": gm.format_obj(d),
            "bet_m1": list(M[0]), "bet_m2": list(M[1]), "bet_g1": list(G[0]), "bet_g2": list(G[1]),
            "case": case, "bugs": bugs(M), "kappa": kappa_magog(M), "rho_moves": used,
            "KR_magog_s't'": list(kr_magog(c)), "KR_gog_st": list(kr_gog(d)),
            "beta_magog": beta_magog(c), "beta_gog": beta_gog(d),
        })
    return {"n": n, "count": len(rows), "rows": rows}


def analysis_stats(nmin: int, nmax: int) -> dict:
    """Search a library of natural statistics for exact relations g(Phi(M)) = f(M) (+ const(n)),
    and measure agreement with the Krattenthaler and BC statistics."""
    exact = None
    shifted = None
    per_n = []
    for n in range(nmin, nmax + 1):
        mvs, gvs = [], []
        kr = Counter()
        for c in gm.iter_magog_trapezoids(n, 2):
            d = phi(n, c)
            mv, gv = magog_stat_vector(c), gog_stat_vector(d)
            mvs.append(mv)
            gvs.append(gv)
            s1, t1 = mv["KR.s'"], mv["KR.t'"]
            s, t = gv["KR.s"], gv["KR.t"]
            kr["total"] += 1
            kr["(s,t)=(s',t')"] += (s, t) == (s1, t1)
            kr["(s,t)=(t',s')"] += (s, t) == (t1, s1)
            kr["t=s'"] += t == s1
            kr["s=t'"] += s == t1
            kr["beta_G=beta"] += gv["beta_G"] == mv["beta"]
        fnames, gnames = list(mvs[0]), list(gvs[0])
        ex_n, sh_n = set(), {}
        for f in fnames:
            for g in gnames:
                diffs = {gv[g] - mv[f] for mv, gv in zip(mvs, gvs)}
                if len(diffs) == 1:
                    dlt = diffs.pop()
                    if dlt == 0:
                        ex_n.add((f, g))
                    else:
                        sh_n[(f, g)] = dlt
        exact = ex_n if exact is None else exact & ex_n
        shifted = set(sh_n) if shifted is None else shifted & set(sh_n)
        equi = sorted((f, g) for f in fnames for g in gnames
                      if Counter(mv[f] for mv in mvs) == Counter(gv[g] for gv in gvs))
        jm = Counter((mv["KR.s'"], mv["KR.t'"]) for mv in mvs)
        jg = Counter((gv["KR.s"], gv["KR.t"]) for gv in gvs)
        jg_sw = Counter((gv["KR.t"], gv["KR.s"]) for gv in gvs)
        per_n.append({
            "n": n, "count": len(mvs), "kr_agreement": dict(kr),
            "joint_(s',t')_on_Magog_equals_(s,t)_on_Gog": jm == jg,
            "joint_(s',t')_on_Magog_equals_(t,s)_on_Gog": jm == jg_sw,
            "shift_relations": {f"{f} -> {g}": dlt for (f, g), dlt in sorted(sh_n.items())},
            "equidistributed_pairs": [f"{f} ~ {g}" for f, g in equi],
        })
    return {"range": [nmin, nmax], "exact_for_all_n": sorted(f"{f} -> {g}" for f, g in exact),
            "constant_shift_for_all_n": sorted(f"{f} -> {g}" for f, g in shifted),
            "per_n": per_n}


def analysis_n1(nmin: int, nmax: int) -> dict:
    """How Phi_n interacts with the (n,1) level: embeddings iota, projections, transversality."""
    out = []
    for n in range(nmin, nmax + 1):
        rec = {"n": n}
        # iota^M(a) = (a, 1...1): the Magog objects with trivial second row
        imgs = []
        for a in gm.iter_magog_trapezoids(n, 1):
            c = (a[0], (1,) * (n - 1))
            imgs.append(gog_to_bet(phi(n, c)))
        rec["catalan"] = len(imgs)
        rec["phi_iotaM_lands_in_iotaG"] = sum(1 for G in imgs if all(G[1][j] == j + 2 for j in range(n - 1)))
        rec["phi_iotaM_first_column_1_except_last"] = sum(1 for G in imgs if all(v == 1 for v in G[0][:n - 1]))
        target = [G for G in iter_bet_gog(n) if all(v == 1 for v in G[0][:n - 1])
                  and G[1][n - 3] <= G[0][n - 1] + 1]
        rec["image_equals_{x_1..x_{n-1}=1, g2_{n-2} <= g1_n + 1}"] = set(imgs) == set(target)
        rec["size_of_{x_1..x_{n-1}=1}"] = sum(1 for G in iter_bet_gog(n) if all(v == 1 for v in G[0][:n - 1]))
        # iota^G(x) = (x, y = max): Gog objects with maximal second column d_{i,2} = i+1
        pimgs = []
        for x in gm.iter_gog_trapezoids(n, 1):
            G = (tuple(r[0] for r in x), tuple(j + 2 for j in range(n - 1)))
            pimgs.append(psi_bet(G)[0])
        rec["psi_iotaG_lands_in_iotaM"] = sum(1 for M in pimgs if all(v == 1 for v in M[0]))
        pre = Counter()
        for M in pimgs:
            m2 = M[1]
            L = next((j for j in range(n) if m2[j] != j + 1), n)
            pre[L] += 1
        rec["psi_iotaG_prefix_a_j=j_length_distribution"] = {str(k): pre[k] for k in sorted(pre)}
        # projections to (n,1): crossed identity agreement and transversality
        cross = transversal = 0
        pairs = set()
        tot = 0
        for M in iter_bet_magog(n):
            G, case, k = phi_bet(M)
            tot += 1
            if G[0][:n - 1] == M[0] and all(G[1][j] == M[1][j] + 1 for j in range(n - 2)):
                cross += 1
            pairs.add((M[1], G[0]))       # (Magog row 1 = m2, Gog column 1 = g1)
        transversal = len(pairs)
        rec["total"] = tot
        rec["crossed_identity_on_first_n-2_columns"] = cross
        rec["distinct_(Magog_row1, Gog_col1)_pairs"] = transversal
        # the other extreme fibre: Magog row 1 maximal (c_{1,j} = j, t' = n) = a copy of Magog(n-1,1)
        top = [(tuple(r[0] for r in x[:n - 1]), tuple(range(1, n + 1))) for x in gm.iter_gog_trapezoids(n - 1, 1)]
        imgs_top = [phi_bet(M) for M in top]
        rec["row1_max_fibre_size"] = len(top)
        rec["row1_max_fibre_all_case2"] = all(case == 2 for _, case, _ in imgs_top)
        rec["row1_max_fibre_image_is_{col2 max, x_n = n-1, x_{<n} = row 2}"] = all(
            G[1] == tuple(range(2, n + 1)) and G[0] == M[0] + (n - 1,) for (G, _, _), M in zip(imgs_top, top))
        out.append(rec)
    return {"per_n": out}


def size_shift_check(nmin: int, nmax: int) -> dict:
    """|Phi(M)| - |M| (sum of all entries) as a function of kappa: 3*kappa - 2n + 1 if kappa <= n-1,
    and n if kappa = n.  Each box move C_j is a coordinate permutation plus a translation, so the
    size changes by a constant on each piece."""
    rows = []
    for n in range(nmin, nmax + 1):
        bad = 0
        tot = 0
        for M in iter_bet_magog(n):
            G, _, _ = phi_bet(M)
            kap = kappa_magog(M)
            want = 3 * kap - 2 * n + 1 if kap <= n - 1 else n
            bad += (sum(G[0]) + sum(G[1]) - sum(M[0]) - sum(M[1])) != want
            tot += 1
        rows.append({"n": n, "objects": tot, "violations": bad})
    return {"formula": "|Phi(M)| = |M| + 3 kappa - 2n + 1 (kappa <= n-1), |M| + n (kappa = n)",
            "per_n": rows, "all_ok": all(r["violations"] == 0 for r in rows)}


def stat_transfer(nmin: int, nmax: int) -> dict:
    """How Phi transports Krattenthaler's statistics: cross-tabulate (s',t')(M) against (s,t)(Phi(M)),
    and measure the distance from the crossed swap (s,t)(Phi(M)) = (t',s')(M) (which the crossed
    identity would give, as the k = 1 identity does)."""
    rows = []
    for n in range(nmin, nmax + 1):
        tab = Counter()
        diff = Counter()
        swap_by_case = Counter()
        case_tot = Counter()
        for c in gm.iter_magog_trapezoids(n, 2):
            M = magog_to_bet(c)
            G, case, _ = phi_bet(M)
            d = bet_to_gog(G)
            s1, t1 = kr_magog(c)
            s, t = kr_gog(d)
            tab[(s1, t1, s, t)] += 1
            diff[(t - s1, s - t1)] += 1
            case_tot[case] += 1
            swap_by_case[case] += (s, t) == (t1, s1)
        tot = sum(tab.values())
        rows.append({"n": n, "objects": tot,
                     "swap_exact_(s,t)=(t',s')": sum(v for (s1, t1, s, t), v in tab.items() if (s, t) == (t1, s1)),
                     "swap_exact_by_case": {str(k): [swap_by_case[k], case_tot[k]] for k in sorted(case_tot)},
                     "(t - s', s - t') distribution": {f"{a},{b}": v for (a, b), v in sorted(diff.items())},
                     "t >= s' always": all(a >= 0 for (a, b) in diff),
                     "s <= t' always": all(b <= 0 for (a, b) in diff)})
    return {"per_n": rows}


# ---- k = 3 probes -------------------------------------------------------------------------

def _f1_magog3(c: Obj) -> Tuple[Row, Row, Row]:
    return tuple(c[0]), tuple(c[1]), tuple(c[2])


def _f1_gog3(d: Obj) -> Tuple[Row, Row, Row]:
    n = len(d)
    x = tuple(d[i][0] for i in range(n))
    y = tuple(d[i][1] - 1 for i in range(n - 1))
    z = tuple(d[i][2] - 2 for i in range(n - 2))
    return x, y, z


def _gog3_from_f1(x: Sequence[int], y: Sequence[int], z: Sequence[int]) -> Obj:
    n = len(x)
    rows = []
    for i in range(n):
        r = [x[i]]
        if i < n - 1:
            r.append(y[i] + 1)
        if i < n - 2:
            r.append(z[i] + 2)
        rows.append(tuple(r))
    return tuple(rows)


def pivot_pair(U: Sequence[int], V: Sequence[int]) -> Tuple[Tuple[int, ...], Tuple[int, ...], int]:
    """The uniform k = 2 box move (R1) on an arbitrary pair of F1 lines, len(U) = len(V) + 1 = L+1:
    returns (U', V', kappa) with len(U') = L, len(V') = L+1 (U' plays y, V' plays x)."""
    L = len(V)
    Vx = list(V) + [U[L] + 1]                      # virtual V_{L+1} = U_{L+1} + 1
    kap = next((j for j in range(1, L + 1) if Vx[j] > U[j - 1] + 1), L + 1)
    if kap == L + 1:
        return tuple(U[:L]), tuple(Vx), kap
    Up = list(U[:kap - 1]) + [U[i] - 1 for i in range(kap, L + 1)]
    Vp = list(V[:kap]) + [U[kap - 1]] + [V[i] - 2 for i in range(kap, L)]
    return tuple(Up), tuple(Vp), kap


def naive_iterated(c: Obj) -> Obj:
    """The literal 'apply Bettinelli's move several times' route for k = 3 (Sec. 6 remark):
    (a,b) -> move; (a', c) -> move; (b', c') -> move.  Output as a canonical Gog-shaped array."""
    a, b, cc = _f1_magog3(c)
    a1, b1, _ = pivot_pair(a, b)          # a-line loses a box (len n-1), b-line gains one (len n)
    a2, c1, _ = pivot_pair(a1, cc)        # a-line len n-2, c-line len n-1
    b2, c2, _ = pivot_pair(b1, c1)        # b-line len n-1, c-line len n
    return _gog3_from_f1(c2, b2, a2)


def endfix_census(n: int, k: int, restrictions: Dict[str, Callable]) -> dict:
    """Window test for the 'crossed identity + end fix' picture at k = 2 or 3.
    Core := the F1 cells in columns <= n-2 (for k = 2: a_{1..n-2}, b_{1..n-2}; for k = 3 also
    c_{1..n-2}); under the crossed identity (x,y[,z]) = (b,a) resp. (c,b,a) the Magog cores with no
    bug and the Gog cores coincide as sets.  For each core we count the Magog completions (window
    cells a_{n-1}, a_n, b_{n-1}) with no real bug, and the Gog completions (x_{n-1}, x_n, y_{n-1})
    satisfying each candidate restriction R.  An end-local bijection preserving the core exists iff
    the two counts agree for every core."""
    mag = Counter()
    for c in gm.iter_magog_trapezoids(n, k):
        a, b = c[0], c[1]
        if any(b[j + 1] > a[j] + 1 for j in range(n - 2)):
            continue
        if k == 3:
            cc = c[2]
            if any(cc[j + 1] > b[j] + 1 for j in range(n - 3)):
                continue
            core = (a[:n - 2], b[:n - 2], cc[:n - 2])
        else:
            core = (a[:n - 2], b[:n - 2])
        mag[core] += 1
    res = {"n": n, "k": k, "bugfree_magog": sum(mag.values()), "cores": len(mag), "restrictions": {}}
    gog = {name: Counter() for name in restrictions}
    for d in gm.iter_gog_trapezoids(n, k):
        if k == 3:
            x, y, z = _f1_gog3(d)
            core = (z, y[:n - 2], x[:n - 2])
        else:
            x, y = f1_lines_gog(d)
            z = None
            core = (y[:n - 2], x[:n - 2])
        for name, R in restrictions.items():
            if R(x, y, z, n):
                gog[name][core] += 1
    for name in restrictions:
        g = gog[name]
        keys = set(mag) | set(g)
        bad = [K for K in keys if mag.get(K, 0) != g.get(K, 0)]
        res["restrictions"][name] = {"gog_total": sum(g.values()), "cores_mismatched": len(bad),
                                     "all_cores_match": not bad,
                                     "example_mismatch": ([list(map(list, bad[0])), mag.get(bad[0], 0),
                                                           g.get(bad[0], 0)] if bad else None)}
    return res


def _endfix_restrictions(k: int) -> Dict[str, Callable]:
    """A small family of natural end conditions (F1, 1-based positions)."""
    R: Dict[str, Callable] = {"none": lambda x, y, z, n: True}
    R["y[n-2] <= x[n]"] = lambda x, y, z, n: y[n - 3] <= x[n - 1]      # k = 2: Psi-case 2/3
    if k == 3:
        conds = {
            "y[n-2]<=x[n]": lambda x, y, z, n: y[n - 3] <= x[n - 1],
            "z[n-3]<=y[n-1]": lambda x, y, z, n: z[n - 4] <= y[n - 2],
            "z[n-2]<=x[n]": lambda x, y, z, n: z[n - 3] <= x[n - 1],
            "z[n-3]<=x[n-1]": lambda x, y, z, n: z[n - 4] <= x[n - 2],
            "z[n-2]<=y[n-1]": lambda x, y, z, n: z[n - 3] <= y[n - 2],
            "y[n-1]<=x[n]": lambda x, y, z, n: y[n - 2] <= x[n - 1],
            "z[n-3]<=x[n]": lambda x, y, z, n: z[n - 4] <= x[n - 1],
            "y[n-2]<=x[n-1]": lambda x, y, z, n: y[n - 3] <= x[n - 2],
        }
        names = list(conds)
        for i, p in enumerate(names):
            R[p] = conds[p]
            for q in names[i + 1:]:
                R[f"{p} & {q}"] = (lambda P, Q: (lambda x, y, z, n: P(x, y, z, n) and Q(x, y, z, n)))(
                    conds[p], conds[q])
    return R


def analysis_k3(nmin: int, nmax: int, naive_nmax: int = 7) -> dict:
    out = {"endfix_k2_sanity": [], "endfix_k3": [], "naive_iterated": [], "bug_profile_k3": []}
    for n in range(max(nmin, 4), nmax + 1):
        out["endfix_k2_sanity"].append(endfix_census(n, 2, _endfix_restrictions(2)))
    for n in range(max(nmin, 5), nmax + 1):
        r = endfix_census(n, 3, _endfix_restrictions(3))
        r["restrictions_matching_all_cores"] = [k for k, v in r["restrictions"].items() if v["all_cores_match"]]
        r["restrictions_with_matching_total"] = [k for k, v in r["restrictions"].items()
                                                 if v["gog_total"] == r["bugfree_magog"]]
        out["endfix_k3"].append(r)
    for n in range(max(nmin, 4), min(nmax, naive_nmax) + 1):
        valid = 0
        imgs = Counter()
        tot = 0
        for c in gm.iter_magog_trapezoids(n, 3):
            tot += 1
            d = naive_iterated(c)
            if gm.is_gog_trapezoid(d, n, 3):
                valid += 1
                imgs[d] += 1
        out["naive_iterated"].append({"n": n, "magog": tot, "valid_images": valid,
                                      "distinct_valid_images": len(imgs),
                                      "max_collision": max(imgs.values()) if imgs else 0})
    for n in range(max(nmin, 4), nmax + 1):
        prof = Counter()
        tot = 0
        for c in gm.iter_magog_trapezoids(n, 3):
            a, b, cc = c
            tot += 1
            ab = any(b[j + 1] > a[j] + 1 for j in range(n - 2))
            bc = any(cc[j + 1] > b[j] + 1 for j in range(n - 3))
            prof[(ab, bc)] += 1
        out["bug_profile_k3"].append({"n": n, "total": tot,
                                      "no_bug": prof[(False, False)], "ab_bug_only": prof[(True, False)],
                                      "bc_bug_only": prof[(False, True)], "both": prof[(True, True)]})
    return out


def kr_transfer_formula(nmin: int, nmax: int) -> dict:
    """Check the closed form of how Phi moves Krattenthaler's statistics (notes sec. 5):
       (s, t)(Phi(M)) = (t' - delta, s' + eps), with (F1: a = Magog row 1, b = Magog row 2)
         kappa <= n-2:  delta = 0,                eps = [a_kappa = 1] + #{kappa < i <= n-1 : b_i = 3}
         kappa  = n-1:  delta = [a_{n-1} = n-1],   eps = [a_{n-1} = 1]
         kappa  = n:    delta = 0,                eps = 0,
       and delta * eps = 0.  Also #{delta = 1} = #Gog(n-1,2)."""
    rows = []
    for n in range(nmin, nmax + 1):
        bad = 0
        cnt = Counter()
        for c in gm.iter_magog_trapezoids(n, 2):
            M = magog_to_bet(c)
            a, b = M[1], M[0]
            G, _, _ = phi_bet(M)
            s1, t1 = kr_magog(c)
            s, t = kr_gog(bet_to_gog(G))
            kap = kappa_magog(M)
            if kap <= n - 2:
                delta, eps = 0, int(a[kap - 1] == 1) + sum(1 for i in range(kap + 1, n) if b[i - 1] == 3)
            elif kap == n - 1:
                delta, eps = int(a[n - 2] == n - 1), int(a[n - 2] == 1)
            else:
                delta, eps = 0, 0
            bad += ((s, t) != (t1 - delta, s1 + eps)) or (delta and eps)
            cnt[(delta, min(eps, 1))] += 1
        rows.append({"n": n, "violations": bad, "delta=1": cnt[(1, 0)], "eps>0": cnt[(0, 1)],
                     "exact_swap": cnt[(0, 0)], "#Gog(n-1,2)": gm.count_gog_dp(n - 1, 2)})
    return {"per_n": rows, "all_ok": all(r["violations"] == 0 and r["delta=1"] == r["#Gog(n-1,2)"] for r in rows)}


# ---- k = 3: the natural next steps, tested ------------------------------------------------

def pair_move(U: Sequence[int], V: Sequence[int], j: int) -> Tuple[Row, Row]:
    """The k = 2 box move C_j (virtual-cell form, notes sec. 4.1) on an arbitrary pair of F1 lines,
    with the pivot j GIVEN: U is the longer line (length L+1, plays Magog row 1 = a), V the shorter
    (length L, plays Magog row 2 = b), 1 <= j <= L+1.  Returns (V', U'): V' of length L+1 (plays the
    Gog column-1 line x), U' of length L (plays the Gog line y = column 2 - 1).  With j = kappa this
    is Bettinelli's Phi in F1."""
    L = len(V)
    if not 1 <= j <= L + 1 or len(U) != L + 1:
        raise ValueError("pair_move: need len(U) = len(V) + 1 and 1 <= j <= len(U)")
    if j == L + 1:
        return tuple(V) + (U[L] + 1,), tuple(U[:L])
    Up = tuple(U[:j - 1]) + tuple(U[i] - 1 for i in range(j, L + 1))
    Vp = tuple(V[:j]) + (U[j - 1],) + tuple(V[i] - 2 for i in range(j, L))
    return Vp, Up


def k3_route_candidates(c: Obj, n: int, route: str) -> Dict[Tuple[int, int, int], Obj]:
    """All valid Gog(n,3) objects reachable from the Magog c = (a, b, c3) (F1 rows) by composing
    three k = 2 box moves along a route of adjacent transpositions that reverses the order of the
    three lines (the "apply Bettinelli's move several times" idea of Bet16 sec. 6), for EVERY choice
    of the three pivots.  Route A: (a,b), then (a',c3), then (b',c3');  route B: (b,c3), then (a,c3'),
    then (a',b').  Returns {(j1, j2, j3): canonical Gog} over the pivot triples giving valid Gogs."""
    a, b, c3 = c
    out = {}
    if route == "A":
        for j1 in range(1, n + 1):
            b1, a1 = pair_move(a, b, j1)                    # b1: len n, a1: len n-1
            for j2 in range(1, n):
                c1, a2 = pair_move(a1, c3, j2)              # c1: len n-1, a2: len n-2
                for j3 in range(1, n + 1):
                    c2, b2 = pair_move(b1, c1, j3)          # c2: len n, b2: len n-1
                    d = _gog3_from_f1(c2, b2, a2)
                    if gm.is_gog_trapezoid(d, n, 3):
                        out[(j1, j2, j3)] = d
    elif route == "B":
        for j1 in range(1, n):
            c1, b1 = pair_move(b, c3, j1)                   # c1: len n-1, b1: len n-2
            for j2 in range(1, n + 1):
                c2, a1 = pair_move(a, c1, j2)               # c2: len n, a1: len n-1
                for j3 in range(1, n):
                    b2, a2 = pair_move(a1, b1, j3)          # b2: len n-1, a2: len n-2
                    d = _gog3_from_f1(c2, b2, a2)
                    if gm.is_gog_trapezoid(d, n, 3):
                        out[(j1, j2, j3)] = d
    else:
        raise ValueError("route must be 'A' or 'B'")
    return out


def _max_bipartite_matching(adj: Dict[Obj, List[Obj]]) -> int:
    """Hopcroft-Karp (iterative), left side = keys of adj."""
    INF = float("inf")
    left = list(adj)
    match_l: Dict[Obj, Optional[Obj]] = {u: None for u in left}
    match_r: Dict[Obj, Obj] = {}
    size = 0
    while True:
        dist: Dict[Obj, float] = {}
        queue = []
        for u in left:
            if match_l[u] is None:
                dist[u] = 0
                queue.append(u)
            else:
                dist[u] = INF
        found = False
        qi = 0
        while qi < len(queue):
            u = queue[qi]
            qi += 1
            for v in adj[u]:
                w = match_r.get(v)
                if w is None:
                    found = True
                elif dist[w] == INF:
                    dist[w] = dist[u] + 1
                    queue.append(w)
        if not found:
            break
        for u in left:
            if match_l[u] is not None:
                continue
            # iterative DFS along the layered graph
            stack = [(u, iter(adj[u]))]
            path = []
            while stack:
                x, it = stack[-1]
                advanced = False
                for v in it:
                    w = match_r.get(v)
                    if w is None:
                        path.append((x, v))
                        for (p, q) in path:
                            match_l[p] = q
                            match_r[q] = p
                        size += 1
                        stack = []
                        advanced = True
                        break
                    if dist.get(w) == dist[x] + 1:
                        path.append((x, v))
                        stack.append((w, iter(adj[w])))
                        advanced = True
                        break
                if not stack:
                    break
                if not advanced:
                    stack.pop()
                    dist[x] = INF
                    if path:
                        path.pop()
    return size


def analysis_k3_routes(nmin: int, nmax: int) -> dict:
    """Is ANY selection among the route-A / route-B pivot triples a bijection?  Necessary: every
    Magog has a valid candidate, every Gog is reached, and the candidate graph has a perfect
    matching.  Also records six natural selection rules (lexicographic max/min etc.)."""
    rows = []
    for route in ("A", "B", "A+B"):
        for n in range(max(nmin, 4), nmax + 1):
            t0 = time.time()
            mags = list(gm.iter_magog_trapezoids(n, 3))
            ngog = gm.count_gog_dp(n, 3)
            if route == "A+B":   # union of both routes' candidates (keys tagged 0 = A, 1 = B)
                cand = {}
                for c in mags:
                    u = {(0,) + t: d for t, d in k3_route_candidates(c, n, "A").items()}
                    u.update({(1,) + t: d for t, d in k3_route_candidates(c, n, "B").items()})
                    cand[c] = u
            else:
                cand = {c: k3_route_candidates(c, n, route) for c in mags}
            adj = {c: sorted(set(v.values())) for c, v in cand.items()}
            reached = set(d for v in adj.values() for d in v)
            rules = {}
            for name, key in (("lexmax", lambda t: t), ("lexmin", lambda t: tuple(-x for x in t)),
                              ("colexmax", lambda t: t[::-1]), ("colexmin", lambda t: tuple(-x for x in t[::-1]))):
                img = Counter(v[max(v, key=key)] for v in cand.values() if v)
                rules[name] = {"defined_on": sum(img.values()), "distinct_images": len(img),
                               "max_collision": max(img.values()) if img else 0}
            rows.append({"route": route, "n": n, "magog": len(mags), "gog": ngog,
                         "magog_without_valid_candidate": sum(1 for v in cand.values() if not v),
                         "gog_reached": len(reached),
                         "max_matching": _max_bipartite_matching(adj),
                         "valid_candidates_per_magog": {str(k): v for k, v in
                                                        sorted(Counter(len(v) for v in cand.values()).items())},
                         "selection_rules": rules, "seconds": round(time.time() - t0, 1)})
    return {"per_route_n": rows}


def analysis_k3_core(nmin: int, nmax: int) -> dict:
    """Pigeonhole test for "crossed identity on a prefix + end fix" at k = 3 (the k = 2 cases 2-3
    mechanism).  Doubly bug-free Magogs (no b_{j+1} > a_j + 1, no c_{j+1} > b_j + 1) are grouped by
    their first p columns K = (a|p, b|p, c|p); Gogs by (z|p, y|p, x|p) in F1 (crossed identity).  A map
    that is the crossed identity on the first p columns of every doubly bug-free Magog and is injective
    needs #Magog(K) <= #Gog(K) for every K.  Reported: the cores violating it, for p = 0..n-2."""
    rows = []
    for n in range(max(nmin, 4), nmax + 1):
        mags = [c for c in gm.iter_magog_trapezoids(n, 3)
                if not (any(c[1][j + 1] > c[0][j] + 1 for j in range(n - 2))
                        or any(c[2][j + 1] > c[1][j] + 1 for j in range(n - 3)))]
        gogs = [_f1_gog3(d) for d in gm.iter_gog_trapezoids(n, 3)]
        per_p = []
        for p in range(0, n - 1):
            mag = Counter((c[0][:p], c[1][:p], c[2][:p]) for c in mags)
            gog = Counter((z[:p], y[:p], x[:p]) for (x, y, z) in gogs)
            bad = [K for K in mag if mag[K] > gog.get(K, 0)]
            ex = max(bad, key=lambda K: mag[K] - gog.get(K, 0)) if bad else None
            per_p.append({"p": p, "cores": len(mag), "violating_cores": len(bad),
                          "total_excess": sum(mag[K] - gog.get(K, 0) for K in bad),
                          "worst": ([list(map(list, ex)), mag[ex], gog.get(ex, 0)] if ex else None)})
        rows.append({"n": n, "doubly_bugfree_magog": len(mags), "gog": len(gogs), "per_p": per_p,
                     "largest_unobstructed_p": max(r["p"] for r in per_p if r["violating_cores"] == 0)})
    return {"per_n": rows}


def check_structure(nmax: int, ellmax: int = 2) -> dict:
    """Exhaustive check of the reformulations (R1)-(R3) against the literal Sec. 3-4 maps."""
    out = []
    for ell in range(ellmax + 1):
        for n in range(3, (nmax if ell == 0 else max(3, nmax - 2)) + 1):
            bad = Counter()
            dbl = Counter()
            nm = ng = 0
            for M in iter_bet_magog(n, ell):
                nm += 1
                G, case, k = phi_bet(M)
                bad["R1_phi"] += phi_uniform(M) != G
                bad["R2_local_moves"] += phi_local_moves(M)[0] != G
                Gc, valid = phi_by_candidates(M, ell)
                bad["R3_phi"] += Gc != G
                kap = kappa_magog(M)
                bad["kappa_vs_case"] += kap != (k if case == 1 else (n - 1 if case == 2 else n))
                if len(valid) > 1:
                    dbl[("magog", case, tuple(j - n for j in valid))] += 1
            for G in iter_bet_gog(n, ell):
                ng += 1
                M, case, k = psi_bet(G, k_default=1)
                bad["R1_psi"] += psi_uniform(G) != M
                Mc, valid = psi_by_candidates(G, ell)
                bad["R3_psi"] += Mc != M
                bad["gog_case3_iff_g1n=g2n-1"] += (case == 3) != (G[0][-1] == G[1][-1])
                if len(valid) > 1:
                    dbl[("gog", case, tuple(j - n for j in valid))] += 1
            out.append({"ell": ell, "n": n, "magog": nm, "gog": ng,
                        "mismatches": {k: v for k, v in bad.items()},
                        "all_ok": not any(bad.values()),
                        "multiple_valid_candidates": {f"{s}, case {c}, pivots n{'+'.join(map(str, p))}": v
                                                      for (s, c, p), v in sorted(dbl.items())}})
    return {"per_n": out, "all_ok": all(r["all_ok"] for r in out)}


# ======================================================================================
# 10. CLI
# ======================================================================================

def _dump(obj, path: Optional[str]) -> None:
    s = json.dumps(obj, indent=1, sort_keys=False)
    if path:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w") as f:
            f.write(s + "\n")
    else:
        print(s)


def _meta(argv) -> dict:
    head = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"command": "python3 src/p06/bettinelli.py " + " ".join(argv), "git_head": head,
            "source_sha256": _module_sha256(), "map_source_sha256": map_source_sha256(),
            "gogmagog_sha256": hashlib.sha256(
                open(os.path.join(HERE, "gogmagog.py"), "rb").read()).hexdigest(),
            "python": sys.version.split()[0], "date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def _cmd_certs(args, argv) -> int:
    """Certificates for n in [nmin, nmax], both checkers, and map-digest comparisons."""
    os.makedirs(args.outdir, exist_ok=True)
    rows = []
    ok_all = True
    for n in range(args.nmin, args.nmax + 1):
        path = os.path.join(args.outdir, f"bettinelli_n{n}_k2.jsonl")
        info = write_certificate_stream(path, n)
        t0 = time.time()
        rep = gm.check_certificate(path, forward=cert_forward, inverse=cert_inverse,
                                   enumerate_sets=not args.no_enumerate)
        info["python_checker"] = {k: rep.get(k) for k in ("ok", "errors", "count_gog_dp", "count_magog_dp",
                                                          "distinct_gog", "distinct_magog", "enumerated",
                                                          "forward_checked", "inverse_checked",
                                                          "hooks_rechecked_in_reverse_order", "sha256")}
        info["python_checker"]["seconds"] = round(time.time() - t0, 2)
        info["rust_plain"] = rust_check(path, ["--no-digest"] if args.rust_no_digest else [])
        info["rust_reference_bettinelli"] = rust_check(path, ["--reference", "bettinelli", "--no-digest"])
        lines = os.path.join(args.outdir, f".lines_n{n}.txt")
        write_canonical_lines(lines, n)
        info["python_sorted_map_digest"] = sorted_line_digest(lines)
        os.remove(lines)
        rd = info["rust_plain"].get("map_digest")
        info["map_digest_agrees_with_rust"] = (rd == info["python_sorted_map_digest"]) if rd else None
        ok = (info["python_checker"]["ok"] and info["rust_plain"].get("exit") in (0, None)
              and info["rust_reference_bettinelli"].get("exit") in (0, None)
              and info["map_digest_agrees_with_rust"] in (True, None))
        info["ok"] = bool(ok)
        ok_all &= bool(ok)
        rows.append(info)
        print(json.dumps({k: info[k] for k in ("n", "count", "sha256", "ok")}), flush=True)
        if not args.keep and n > args.keep_nmax:
            os.remove(path)
            info["certificate_kept"] = False
        else:
            info["certificate_kept"] = True
    _dump({"meta": _meta(argv), "certificates": rows, "all_ok": ok_all}, args.json)
    return 0 if ok_all else 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    p = argparse.ArgumentParser(prog="bettinelli.py", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("verify", help="exhaustive Phi/Psi check with gogmagog enumerators/validators")
    s.add_argument("--nmin", type=int, default=3)
    s.add_argument("--nmax", type=int, default=8)
    s.add_argument("--no-digest", action="store_true")
    s.add_argument("--out")
    s = sub.add_parser("ell", help="the Sec. 6 (l,n,2) extension and the k := 1 repair")
    s.add_argument("--ellmax", type=int, default=3)
    s.add_argument("--nmax", type=int, default=7)
    s.add_argument("--out")
    s = sub.add_parser("structure", help="check the reformulations R1-R3 exhaustively")
    s.add_argument("--nmax", type=int, default=8)
    s.add_argument("--ellmax", type=int, default=2)
    s.add_argument("--out")
    s = sub.add_parser("certs", help="write certificates and check them with both checkers")
    s.add_argument("--nmin", type=int, default=3)
    s.add_argument("--nmax", type=int, default=9)
    s.add_argument("--outdir", required=True)
    s.add_argument("--json", required=True)
    s.add_argument("--keep", action="store_true", help="keep every certificate file")
    s.add_argument("--keep-nmax", type=int, default=7, help="keep certificates with n <= this")
    s.add_argument("--no-enumerate", action="store_true")
    s.add_argument("--rust-no-digest", action="store_true")
    s = sub.add_parser("examples", help="all (n,2) pairs with cases and statistics")
    s.add_argument("--n", type=int, default=4)
    s.add_argument("--out")
    s = sub.add_parser("stats", help="statistics preserved / equidistributed under Phi")
    s.add_argument("--nmin", type=int, default=4)
    s.add_argument("--nmax", type=int, default=8)
    s.add_argument("--out")
    s = sub.add_parser("n1", help="interaction with the (n,1) level")
    s.add_argument("--nmin", type=int, default=3)
    s.add_argument("--nmax", type=int, default=9)
    s.add_argument("--out")
    s = sub.add_parser("transfer", help="how Phi moves Krattenthaler's (s,t); size shift by kappa")
    s.add_argument("--nmin", type=int, default=3)
    s.add_argument("--nmax", type=int, default=8)
    s.add_argument("--out")
    s = sub.add_parser("k3-routes", help="k = 3: compositions of k = 2 box moves, all pivots, matching test")
    s.add_argument("--nmin", type=int, default=4)
    s.add_argument("--nmax", type=int, default=6)
    s.add_argument("--out")
    s = sub.add_parser("k3-core", help="k = 3: pigeonhole test for crossed identity on a prefix")
    s.add_argument("--nmin", type=int, default=4)
    s.add_argument("--nmax", type=int, default=7)
    s.add_argument("--out")
    s = sub.add_parser("compare-r2", help="object-by-object comparison with R2's F1 re-implementation")
    s.add_argument("--nmin", type=int, default=3)
    s.add_argument("--nmax", type=int, default=8)
    s.add_argument("--out")
    s = sub.add_parser("stream-summary", help="combine and check the C streaming-verifier logs")
    s.add_argument("--logs", nargs="*", help="log files (default: results/P06/bettinelli/stream/*.jsonl)")
    s.add_argument("--verify-json", help="output of `verify` (Python text digests, n <= 10)")
    s.add_argument("--out")
    s = sub.add_parser("k3", help="probes of the natural next step for k = 3")
    s.add_argument("--nmin", type=int, default=4)
    s.add_argument("--nmax", type=int, default=7)
    s.add_argument("--naive-nmax", type=int, default=7)
    s.add_argument("--out")
    args = p.parse_args(argv)
    if args.cmd == "verify":
        rows = []
        for n in range(args.nmin, args.nmax + 1):
            r = verify_n(n, digest=not args.no_digest)
            rows.append(r)
            print(json.dumps({k: r[k] for k in ("n", "ok", "magog_count", "gog_count", "cases", "seconds")}),
                  flush=True)
        _dump({"meta": _meta(argv), "per_n": rows, "all_ok": all(r["ok"] for r in rows)}, args.out)
        return 0 if all(r["ok"] for r in rows) else 1
    if args.cmd == "ell":
        rows = []
        for ell in range(args.ellmax + 1):
            for n in range(3, args.nmax + 1):
                r = verify_ell(n, ell)
                rows.append(r)
                print(json.dumps({k: r[k] for k in ("ell", "n", "ok", "magog", "literal_psi_undefined")}),
                      flush=True)
        _dump({"meta": _meta(argv), "per_n": rows, "all_ok": all(r["ok"] for r in rows)}, args.out)
        return 0 if all(r["ok"] for r in rows) else 1
    if args.cmd == "structure":
        r = check_structure(args.nmax, args.ellmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0 if r["all_ok"] else 1
    if args.cmd == "certs":
        return _cmd_certs(args, argv)
    if args.cmd == "examples":
        r = examples(args.n)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "stats":
        r = analysis_stats(args.nmin, args.nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "n1":
        r = analysis_n1(args.nmin, args.nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "k3":
        r = analysis_k3(args.nmin, args.nmax, args.naive_nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "transfer":
        r = {"kr_transfer_formula": kr_transfer_formula(args.nmin, args.nmax),
             "stat_transfer": stat_transfer(args.nmin, args.nmax),
             "size_shift": size_shift_check(args.nmin, args.nmax)}
        r["all_ok"] = r["kr_transfer_formula"]["all_ok"] and r["size_shift"]["all_ok"]
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0 if r["all_ok"] else 1
    if args.cmd == "k3-routes":
        r = analysis_k3_routes(args.nmin, args.nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "k3-core":
        r = analysis_k3_core(args.nmin, args.nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0
    if args.cmd == "compare-r2":
        r = compare_r2(args.nmin, args.nmax)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0 if r["all_agree"] else 1
    if args.cmd == "stream-summary":
        import glob
        logs = args.logs or sorted(glob.glob(os.path.join(STREAM_DIR, "*.jsonl")))
        r = stream_summary(logs, args.verify_json)
        r["meta"] = _meta(argv)
        _dump(r, args.out)
        return 0 if r["all_ok"] else 1
    return 2


_compute_hashes()

if __name__ == "__main__":
    sys.exit(main())
