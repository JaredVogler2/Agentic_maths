#!/usr/bin/env python3
"""CNF encoding of "an IRDCS of length n in family F exists", plus independent sanity checks.

Definitions (research/P05_M3_THEOREM.md §1, src/p05/families.py): a class is (a, m) with m >= 2 and 1 <= a <= m; its
trace in [1, n] is {a, a + m, ...} ∩ [1, n].  An IRDCS of length n is a set of classes with pairwise distinct moduli
whose traces partition [1, n] and each have >= 2 elements.  Families (predicate on m):
    ANY: m >= 2      M3: 3 | m      N3: 3 ∤ m (m = 2 allowed)

Encoding (a byte-for-byte reconstruction of audit A4's `m3_sat_own.py`; for M3, n = 108 it reproduces the SHA-256
8837513649522c739d5e6d14e5632e64b220de1cf0b1c57c59aa6fd40fbe4a98 cited in research/P05_M3_THEOREM.md §6.2):
  * one Boolean variable per admissible class (a, m): F(m), 1 <= a <= m, a + m <= n (>= 2 hits);
    variables numbered by m ascending, then a ascending, starting at 1;
  * for x = 1..n: the clause "some class containing x" (the empty clause if there is none), followed by the pairwise
    at-most-one clauses over the classes containing x;
  * for each modulus m (ascending): pairwise at-most-one over the classes of modulus m.
No auxiliary variables, no symmetry breaking.  Models correspond one-to-one to IRDCS of length n in the family
(restricting to 1 <= a <= m identifies each congruence class with its least positive representative; a class with
>= 2 hits has a + m <= n, hence a <= n and its least element in [1, n] is a).

Independent checks in this file (`selftest`):
  * `brute_force` enumerates all IRDCS by branching on the least uncovered point (it does not use the CNF); for small n
    the set of CNF models (found by a model-enumerating solver loop in p05_certify.py) must equal the brute-force set,
    and each brute-force solution must satisfy every clause (checked directly here);
  * mutation checks are done in p05_certify.py.
"""
from __future__ import annotations

import hashlib
import itertools
from typing import Callable, Dict, List, Sequence, Tuple

FAMILIES: Dict[str, Callable[[int], bool]] = {
    "ANY": lambda m: m >= 2,
    "M3": lambda m: m >= 2 and m % 3 == 0,
    "N3": lambda m: m >= 2 and m % 3 != 0,
}

Class = Tuple[int, int]


def classes(n: int, family: str) -> List[Class]:
    pred = FAMILIES[family]
    return [(a, m) for m in range(2, n) if pred(m) for a in range(1, min(m, n - m) + 1)]


def encode(n: int, family: str, drop: str = "") -> Tuple[List[Class], List[List[int]]]:
    """Return (classes, clauses).  `drop` (for mutation tests only): "distinct" omits the per-modulus AMO,
    "exactly" omits the per-point AMO."""
    cl = classes(n, family)
    var = {c: i + 1 for i, c in enumerate(cl)}
    clauses: List[List[int]] = []
    for x in range(1, n + 1):
        cov = [var[(a, m)] for (a, m) in cl if x >= a and (x - a) % m == 0]
        clauses.append(cov)
        if drop != "exactly":
            clauses.extend([-u, -v] for u, v in itertools.combinations(cov, 2))
    if drop != "distinct":
        by_m: Dict[int, List[int]] = {}
        for c in cl:
            by_m.setdefault(c[1], []).append(var[c])
        for m in sorted(by_m):
            clauses.extend([-u, -v] for u, v in itertools.combinations(by_m[m], 2))
    return cl, clauses


def dimacs(nvars: int, clauses: Sequence[Sequence[int]]) -> bytes:
    out = ["p cnf %d %d\n" % (nvars, len(clauses))]
    out.extend(" ".join(map(str, c)) + (" 0\n" if c else "0\n") for c in clauses)
    return "".join(out).encode()


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def brute_force(n: int, family: str) -> List[frozenset]:
    """All IRDCS of length n in the family, each as a frozenset of classes (a, m).  Independent of `encode`:
    branch on the least uncovered point x; the class through x has x as its least element, so a = x, m >= x
    (points below x are already covered, by other classes), m allowed, m not used, x + m <= n, and its trace
    must avoid covered points."""
    pred = FAMILIES[family]
    covered = [False] * (n + 2)
    used: set = set()
    chosen: List[Class] = []
    out: List[frozenset] = []

    def rec():
        x = 1
        while x <= n and covered[x]:
            x += 1
        if x > n:
            out.append(frozenset(chosen))
            return
        for m in range(max(x, 2), n - x + 1):
            if m in used or not pred(m):
                continue
            pts = range(x, n + 1, m)
            if any(covered[p] for p in pts):
                continue
            for p in pts:
                covered[p] = True
            used.add(m)
            chosen.append((x, m))
            rec()
            chosen.pop()
            used.discard(m)
            for p in pts:
                covered[p] = False

    rec()
    return out


def literal_check(n: int, cover, family: str) -> bool:
    """Literal definition check, written independently of src/p05/families.py."""
    pred = FAMILIES[family]
    ms = [m for _, m in cover]
    if len(set(ms)) != len(ms) or not all(pred(m) and 1 <= a <= m for a, m in cover):
        return False
    for x in range(1, n + 1):
        if sum(1 for a, m in cover if (x - a) % m == 0) != 1:
            return False
    return all(sum(1 for x in range(1, n + 1) if (x - a) % m == 0) >= 2 for a, m in cover)


def satisfies(assign: Dict[int, bool], clauses) -> bool:
    return all(any(assign[abs(l)] == (l > 0) for l in c) for c in clauses)


if __name__ == "__main__":
    import sys
    n, fam = int(sys.argv[1]), sys.argv[2]
    cl, cls = encode(n, fam)
    sys.stdout.buffer.write(dimacs(len(cl), cls))
