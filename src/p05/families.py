"""Families of covers used by P05, and two cover checkers.

Definitions (see src/p05/README.md):

* A *class* is a pair (a, m) with m >= 2 and 1 <= a <= m.  It stands for the
  congruence x == a (mod m); inside [1, n] it is S(a, m) = {a, a+m, a+2m, ...} ∩ [1, n],
  and a is its least element.
* A *cover of length n* is a list of classes with pairwise distinct moduli such that every
  x in [1, n] lies in exactly one class and every class has at least ``min_hits`` (= 2)
  elements in [1, n].

Families (all require m >= 2; the predicate says which moduli may be used):

    ANY : every m >= 2                       (ordinary IRDCS of [1, n])
    P   : m >= 3                             (the P05 target)
    N3  : m % 3 != 0  (m = 2 allowed)        ("no multiple of 3")
    M3  : m % 3 == 0                         ("every modulus a multiple of 3"; M3 ⊂ P)

Checkers:

* :func:`definition_check` -- literal definition: for every x in [1, n] and every class it
  evaluates (x - a) % m == 0.  O(n * #classes).  Used before any certificate is written.
* :func:`fast_check` -- walks each class through a byte array and stops at the first
  overlap, so it does O(n + #classes) work (slice operations run in C).  Used for the
  large construction sweeps.

Both return ``(ok, reasons)``; ``reasons`` lists human-readable failures (empty iff ok).
"""
from __future__ import annotations

from typing import Callable, Dict, Iterable, List, Sequence, Tuple

Class = Tuple[int, int]

FAMILIES: Dict[str, Callable[[int], bool]] = {
    "ANY": lambda m: m >= 2,
    "P": lambda m: m >= 3,
    "N3": lambda m: m >= 2 and m % 3 != 0,
    "M3": lambda m: m >= 2 and m % 3 == 0,
}

FAMILY_DESCRIPTIONS: Dict[str, str] = {
    "ANY": "every modulus >= 2",
    "P": "every modulus >= 3",
    "N3": "no modulus divisible by 3 (modulus 2 allowed)",
    "M3": "every modulus divisible by 3",
}

# smallest modulus a family can use (for the p04 verifier's min_modulus argument)
FAMILY_MIN_MODULUS: Dict[str, int] = {"ANY": 2, "P": 3, "N3": 2, "M3": 3}


def allowed(family: str) -> Callable[[int], bool]:
    """The allowed-modulus predicate of ``family``."""
    try:
        return FAMILIES[family]
    except KeyError:
        raise ValueError(f"unknown family {family!r}; choose from {sorted(FAMILIES)}") from None


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _parse(n, classes, family: str, require_normalized: bool) -> Tuple[List[Class], List[str]]:
    """Shared well-formedness checks (types, m >= 2, family, normalization, distinct moduli)."""
    reasons: List[str] = []
    pred = allowed(family)
    if not _is_int(n) or n < 1:
        return [], ["n must be a positive integer"]
    if not classes:
        return [], ["no classes"]
    out: List[Class] = []
    seen: Dict[int, int] = {}
    for idx, pair in enumerate(classes):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            reasons.append(f"class {idx} is not a pair")
            continue
        a, m = pair
        if not (_is_int(a) and _is_int(m)):
            reasons.append(f"class {idx} has non-integer entries")
            continue
        if m < 2:
            reasons.append(f"class {idx}: modulus {m} < 2")
            continue
        if not pred(m):
            reasons.append(f"class {idx}: modulus {m} not allowed in family {family}")
        if require_normalized and not (1 <= a <= m):
            reasons.append(f"class {idx}: residue {a} not normalized to 1..{m}")
        if m in seen:
            reasons.append(f"repeated modulus {m} (classes {seen[m]} and {idx})")
        seen[m] = idx
        out.append((a, m))
    return out, reasons


def definition_check(n: int, classes: Sequence[Sequence[int]], family: str = "ANY",
                     min_hits: int = 2, require_normalized: bool = True) -> Tuple[bool, List[str]]:
    """Literal check of the definition (O(n * #classes)); see module docstring."""
    norm, reasons = _parse(n, classes, family, require_normalized)
    if reasons or not norm:
        return False, reasons or ["no valid classes"]
    hits = [0] * len(norm)
    for x in range(1, n + 1):
        sat = [i for i, (a, m) in enumerate(norm) if (x - a) % m == 0]
        if len(sat) != 1:
            reasons.append(f"x={x} satisfies {len(sat)} congruences")
            if len(reasons) > 50:
                return False, reasons
        for i in sat:
            hits[i] += 1
    for i, h in enumerate(hits):
        if h < min_hits:
            a, m = norm[i]
            reasons.append(f"class ({a}, {m}) has {h} < {min_hits} hits")
    return (not reasons), reasons


def fast_check(n: int, classes: Iterable[Sequence[int]], family: str = "ANY",
               min_hits: int = 2, require_normalized: bool = True) -> Tuple[bool, List[str]]:
    """O(n + #classes) cover check (byte-array walk, stops at the first overlap)."""
    classes = list(classes)
    norm, reasons = _parse(n, classes, family, require_normalized)
    if reasons or not norm:
        return False, reasons or ["no valid classes"]
    cov = bytearray(n + 1)
    cov[0] = 1  # index 0 is not a point
    for a, m in norm:
        a0 = (a - 1) % m + 1          # least positive representative (== a if normalized)
        if a0 > n:
            return False, [f"class ({a}, {m}) has 0 < {min_hits} hits"]
        sl = cov[a0::m]               # the points a0, a0+m, ... <= n
        h = len(sl)
        if h < min_hits:
            return False, [f"class ({a}, {m}) has {h} < {min_hits} hits"]
        if sl.count(0) != h:
            return False, [f"class ({a}, {m}) overlaps an earlier class"]
        cov[a0::m] = b"\x01" * h
    missing = cov.count(0)
    if missing:
        first = cov.index(0)
        return False, [f"{missing} points uncovered (first: x={first})"]
    return True, []
