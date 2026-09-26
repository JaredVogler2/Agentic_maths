#!/usr/bin/env python3
"""T2-N01 exact certificate checker (written from the definition; imports nothing from src/ or verifiers/).

Definition (Myerson-Poon-Simpson 2009).  An IRDCS of length n is a finite set of classes (a, m), m >= 2, with pairwise
distinct moduli, such that every x in [1, n] satisfies exactly one congruence x = a (mod m) and every congruence is
satisfied by at least two x in [1, n].

Certificate: JSON {"n": n, "classes": [[a, m], ...], ...}.  Repository convention 1 <= a <= m is REQUIRED here
(--allow-unnormalized relaxes it; the class is then read as the congruence a mod m).

Family predicates (--family, may be repeated; all must hold for every modulus):
    odd          m odd
    div:K        K | m
    ndiv:K       K does not divide m
    v2:J         2-adic valuation of m equals J
    v:P:J        P-adic valuation of m equals J          (P prime)
    vge:P:J      P-adic valuation of m >= J
    minmod:M     m >= M
Exit code 0 iff every certificate given is accepted.

Two independent coverage algorithms are run and must agree:
  (A) definition: for every x in 1..n count the classes with (x - a) % m == 0;
  (B) stepping:  for every class walk a, a+m, ... <= n and accumulate a count array.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List, Sequence, Tuple


def vp(m: int, p: int) -> int:
    v = 0
    while m % p == 0:
        m //= p
        v += 1
    return v


def family_ok(m: int, fam: str) -> bool:
    if fam == "odd":
        return m % 2 == 1
    parts = fam.split(":")
    if parts[0] == "div":
        return m % int(parts[1]) == 0
    if parts[0] == "ndiv":
        return m % int(parts[1]) != 0
    if parts[0] == "v2":
        return vp(m, 2) == int(parts[1])
    if parts[0] == "v":
        return vp(m, int(parts[1])) == int(parts[2])
    if parts[0] == "vge":
        return vp(m, int(parts[1])) >= int(parts[2])
    if parts[0] == "minmod":
        return m >= int(parts[1])
    raise ValueError(f"unknown family predicate {fam!r}")


def check(n: int, classes: Sequence[Sequence[int]], families: Sequence[str] = (),
          allow_unnormalized: bool = False, min_hits: int = 2) -> Tuple[bool, str]:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False, "n must be an integer >= 1"
    if len(classes) == 0:
        return False, "empty class list"
    mods = []
    for c in classes:
        if len(c) != 2 or not all(isinstance(t, int) and not isinstance(t, bool) for t in c):
            return False, f"malformed class {c!r}"
        a, m = c
        if m < 2:
            return False, f"modulus {m} < 2"
        if not allow_unnormalized and not (1 <= a <= m):
            return False, f"class {c} not normalised (need 1 <= a <= m)"
        for fam in families:
            if not family_ok(m, fam):
                return False, f"modulus {m} violates family predicate {fam}"
        mods.append(m)
    if len(set(mods)) != len(mods):
        return False, "repeated modulus"
    # (A) definition check
    hitsA = [0] * len(classes)
    for x in range(1, n + 1):
        cnt = 0
        for i, (a, m) in enumerate(classes):
            if (x - a) % m == 0:
                cnt += 1
                hitsA[i] += 1
        if cnt != 1:
            return False, f"x = {x} is covered {cnt} times"
    # (B) stepping check
    cover = [0] * (n + 1)
    hitsB = []
    for a, m in classes:
        t = a % m
        if t == 0:
            t = m
        h = 0
        for x in range(t, n + 1, m):
            cover[x] += 1
            h += 1
        hitsB.append(h)
    if any(cover[x] != 1 for x in range(1, n + 1)):
        return False, "stepping check disagrees (coverage)"
    if hitsA != hitsB:
        return False, "stepping check disagrees (hit counts)"
    for (a, m), h in zip(classes, hitsA):
        if h < min_hits:
            return False, f"class ({a},{m}) has only {h} hits"
    return True, f"ACCEPT n={n} classes={len(classes)} minmod={min(mods)}"


def decode_compact(n: int, compact: Sequence[int]) -> List[List[int]]:
    """MPS compact notation: for each modulus in order, use the least integer of [1, n] not yet covered."""
    covered = [False] * (n + 2)
    classes = []
    for m in compact:
        x = next((y for y in range(1, n + 1) if not covered[y]), None)
        if x is None:
            raise ValueError("compact notation has more moduli than needed")
        for y in range(x, n + 1, m):
            if covered[y]:
                raise ValueError(f"modulus {m} from {x} hits covered point {y}")
            covered[y] = True
        a = x % m or m
        classes.append([a, m])
    if not all(covered[1:n + 1]):
        raise ValueError("compact notation leaves points uncovered")
    return classes


def decode_alternate(alt: Sequence[int]) -> List[List[int]]:
    """Alternate notation: the modulus covering each x = 1..n."""
    n = len(alt)
    first = {}
    for x, m in enumerate(alt, start=1):
        first.setdefault(m, x)
    return [[(first[m] % m) or m, m] for m in first]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("certs", nargs="+")
    ap.add_argument("--family", action="append", default=[])
    ap.add_argument("--allow-unnormalized", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    bad = 0
    for path in args.certs:
        with open(path) as f:
            d = json.load(f)
        ok, msg = check(d["n"], d["classes"], args.family, args.allow_unnormalized)
        if not ok:
            bad += 1
        if not args.quiet or not ok:
            print(f"{'ACCEPT' if ok else 'REJECT'} {path}: {msg}")
    print(f"SUMMARY accepted={len(args.certs) - bad} rejected={bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
