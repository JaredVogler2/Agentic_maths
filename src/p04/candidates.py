"""Candidate classes for the P04 exact-cover model.

A *class* is a pair (a, m) with m >= 2 and 1 <= a <= m.  It stands for the
congruence x == a (mod m) and covers

    S(a, m) = {a, a + m, a + 2m, ...} intersected with [1, n].

Normalising the residue to 1 <= a <= m makes ``a`` the least element of the
class in [1, n] (if a > m then a - m >= 1 would also be in the class), so every
congruence x == r (mod m) whose class meets [1, n] corresponds to exactly one
pair (a, m).  Congruences that miss [1, n] entirely (possible only if m > n)
can never be part of a cover, because each congruence must be hit >= H >= 1
times.

The class has ``hits(a, m, n) = floor((n - a) / m) + 1`` elements, and it is a
candidate for min-hits H iff a + (H - 1) m <= n.  For H >= 2 this bounds the
modulus: m <= (n - 1) / (H - 1).
"""
from __future__ import annotations

from typing import Iterable, List, NamedTuple, Optional, Sequence, Tuple


class Candidate(NamedTuple):
    a: int                 # least element of the class in [1, n]; 1 <= a <= m
    m: int                 # modulus, >= 2
    elems: Tuple[int, ...]  # sorted tuple S(a, m) = {a, a+m, ...} within [1, n]

    @property
    def hits(self) -> int:
        return len(self.elems)

    @property
    def end(self) -> int:
        return self.elems[-1]


def hits(a: int, m: int, n: int) -> int:
    """Number of x in [1, n] with x == a (mod m), for 1 <= a (a is the first element)."""
    if a < 1 or m < 1:
        raise ValueError("need a >= 1 and m >= 1")
    if a > n:
        return 0
    return (n - a) // m + 1


def class_elements(a: int, m: int, n: int) -> Tuple[int, ...]:
    """Sorted tuple of the elements of S(a, m) in [1, n]."""
    if a < 1 or m < 1:
        raise ValueError("need a >= 1 and m >= 1")
    return tuple(range(a, n + 1, m))


def max_modulus_for(n: int, min_hits: int) -> int:
    """Largest modulus m that can carry >= min_hits hits in [1, n] (with a >= 1)."""
    if min_hits < 2:
        raise ValueError("min_hits must be >= 2 for a finite modulus bound")
    return (n - 1) // (min_hits - 1)


def generate_candidates(
    n: int,
    min_hits: int = 3,
    min_modulus: int = 2,
    max_modulus: Optional[int] = None,
    allowed_moduli: Optional[Iterable[int]] = None,
    forbidden_moduli: Optional[Iterable[int]] = None,
) -> List[Candidate]:
    """All classes (a, m) with 1 <= a <= m, m in the modulus filter, and >= min_hits hits in [1, n].

    Returned sorted by (m, a).  ``min_modulus`` is clamped to >= 2 (modulus 1 is
    excluded by the problem statement).  ``allowed_moduli`` (if given) is
    intersected with [min_modulus, max_modulus]; ``forbidden_moduli`` is removed.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    if min_hits < 1:
        raise ValueError("min_hits must be >= 1")
    lo = max(2, min_modulus)
    if min_hits >= 2:
        hi = max_modulus_for(n, min_hits)
        if max_modulus is not None:
            hi = min(hi, max_modulus)
    else:
        if max_modulus is None:
            raise ValueError("min_hits = 1 needs an explicit max_modulus (infinitely many classes)")
        hi = max_modulus
    moduli = range(lo, hi + 1)
    if allowed_moduli is not None:
        allowed = set(allowed_moduli)
        moduli = [m for m in moduli if m in allowed]
    if forbidden_moduli is not None:
        forb = set(forbidden_moduli)
        moduli = [m for m in moduli if m not in forb]
    out: List[Candidate] = []
    for m in moduli:
        for a in range(1, min(m, n) + 1):
            if a + (min_hits - 1) * m > n:
                break  # larger a only lowers the hit count
            out.append(Candidate(a, m, class_elements(a, m, n)))
    return out


def cover_index(n: int, cands: Sequence[Candidate]) -> List[List[int]]:
    """cover[x] = indices of candidates containing x (index 0 unused)."""
    cover: List[List[int]] = [[] for _ in range(n + 1)]
    for i, c in enumerate(cands):
        for x in c.elems:
            cover[x].append(i)
    return cover


def moduli_groups(cands: Sequence[Candidate]) -> dict:
    """modulus -> list of candidate indices with that modulus."""
    groups: dict = {}
    for i, c in enumerate(cands):
        groups.setdefault(c.m, []).append(i)
    return groups


def reflect(c: Candidate, n: int) -> Candidate:
    """Image of a class under x -> n + 1 - x (a class with the same modulus and hit count)."""
    start = n + 1 - c.end
    return Candidate(start, c.m, class_elements(start, c.m, n))
