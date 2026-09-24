#!/usr/bin/env python3
"""A3 fresh checker for P05 certificates (written for the A3 clean-clone audit, 2026-09-24).

Written from the problem definition only. It imports nothing from the repository.

Definition. A cover of length n is a finite set of congruences x = a_i (mod m_i) with pairwise
distinct moduli m_i >= 2 such that every x in [1, n] satisfies exactly one congruence and every
congruence is satisfied by at least two integers of [1, n].
Family predicates (checked on every modulus):
    P : m >= 3            N3 : m % 3 != 0            M3 : m % 3 == 0
The finite hypothesis (H) of research/P05_PROOF.md section 5 is the 351 certificates
    N3 a = 41..81,  M3 n = 109..326,  P n = 17..108.

Structural checks: strict JSON (duplicate keys, NaN/Infinity and floats are rejected); the
top-level object has integer n (not bool), a non-empty list "classes" of 2-element integer
pairs, and "family" in {P, N3, M3}; n and family equal the expected (H) values (from the file
name nNNNN.json and parent directory, or from the JSONL line's position in the (H) list);
"min_hits", if present, equals 2; every m >= 2; the moduli are pairwise distinct; the family
predicate holds; every residue is normalised (1 <= a <= m).

Coverage is decided by three algorithms, which must agree on the verdict and on every hit count:
  A  big-integer bitmask: one Python int per class with bit x set for each hit x in [1, n];
     disjointness by AND against the running union, coverage by union == bits 1..n, hits by
     popcount (and cross-checked against the arithmetic count floor((n - a0)/m) + 1);
  B  pairwise arithmetic: sum of hit counts == n and no two classes share a point of [1, n].
     Two classes meet in Z iff gcd(m1, m2) | (a1 - a2); their least common positive point is
     found by CRT and must exceed n;
  C  literal: for each x in [1, n], count the classes with x % m == a % m.

Usage:
  fresh_check.py --h-dir DIR          check DIR/{N3,M3,P}/nNNNN.json for all 351 (H) entries
  fresh_check.py --h-jsonl FILE       check a JSONL file that must hold exactly the 351 (H)
                                      certificates (each (family, n) once, any order)
  fresh_check.py --selftest DIR       negative controls: 4 mutants of every (H) file in DIR
                                      must all be rejected; the task's n = 17 example must pass
Exit status 0 iff every certificate is accepted (or, with --selftest, every control behaves).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from typing import Dict, List, Optional, Tuple

H_LIST: List[Tuple[str, int]] = ([("N3", a) for a in range(41, 82)]
                                 + [("M3", n) for n in range(109, 327)]
                                 + [("P", n) for n in range(17, 109)])
assert len(H_LIST) == 351

PRED = {
    "P": lambda m: m >= 3,
    "N3": lambda m: m % 3 != 0,
    "M3": lambda m: m % 3 == 0,
}


class Malformed(Exception):
    pass


def _no_dupes(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise Malformed(f"duplicate JSON key {k!r}")
        d[k] = v
    return d


def _bad_const(tok):
    raise Malformed(f"non-JSON constant {tok}")


def _bad_float(tok):
    raise Malformed(f"non-integer number {tok}")


def parse(raw: bytes) -> dict:
    try:
        txt = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Malformed(f"not UTF-8: {e}")
    try:
        obj = json.loads(txt, object_pairs_hook=_no_dupes, parse_constant=_bad_const,
                         parse_float=_bad_float)
    except Malformed:
        raise
    except ValueError as e:
        raise Malformed(f"bad JSON: {e}")
    if not isinstance(obj, dict):
        raise Malformed("top level is not an object")
    return obj


def is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def hits_formula(n: int, a: int, m: int) -> int:
    a0 = (a - 1) % m + 1  # least positive element of the residue class a mod m
    return 0 if a0 > n else (n - a0) // m + 1


def crt_least_positive(a1: int, m1: int, a2: int, m2: int) -> Optional[int]:
    """Least x >= 1 with x = a1 (mod m1) and x = a2 (mod m2), or None if there is none."""
    g = math.gcd(m1, m2)
    if (a2 - a1) % g:
        return None
    L = m1 // g * m2
    mg, m2g = m1 // g, m2 // g
    t = ((a2 - a1) // g) * pow(mg, -1, m2g) % m2g if m2g > 1 else 0
    x = (a1 + m1 * t) % L
    if x == 0:
        x = L
    # self-check of the CRT solution
    assert (x - a1) % m1 == 0 and (x - a2) % m2 == 0 and 1 <= x <= L
    return x


def coverage_A(n: int, cls: List[Tuple[int, int]]):
    full = (1 << (n + 1)) - 2  # bits 1..n
    union = 0
    overlap = False
    hits = []
    for a, m in cls:
        a0 = (a - 1) % m + 1
        mask = 0
        for x in range(a0, n + 1, m):
            mask |= 1 << x
        if union & mask:
            overlap = True
        union |= mask
        hits.append(mask.bit_count())
    exact = (not overlap) and union == full
    return exact, hits


def coverage_B(n: int, cls: List[Tuple[int, int]]):
    hits = [hits_formula(n, a, m) for a, m in cls]
    meet = False
    for i in range(len(cls)):
        a1, m1 = cls[i]
        for j in range(i + 1, len(cls)):
            a2, m2 = cls[j]
            x = crt_least_positive(a1, m1, a2, m2)
            if x is not None and x <= n:
                meet = True
    exact = (not meet) and sum(hits) == n
    return exact, hits


def coverage_C(n: int, cls: List[Tuple[int, int]]):
    hits = [0] * len(cls)
    exact = True
    for x in range(1, n + 1):
        c = 0
        for i, (a, m) in enumerate(cls):
            if x % m == a % m:
                c += 1
                hits[i] += 1
        if c != 1:
            exact = False
    return exact, hits


def check_cert(raw: bytes, exp_family: Optional[str], exp_n: Optional[int]) -> Tuple[bool, List[str], dict]:
    """Return (accepted, reasons, info)."""
    reasons: List[str] = []
    info = {"sha256": hashlib.sha256(raw).hexdigest()}
    try:
        obj = parse(raw)
    except Malformed as e:
        return False, [f"MALFORMED: {e}"], info
    n = obj.get("n")
    fam = obj.get("family")
    classes = obj.get("classes")
    if not is_int(n) or n < 1:
        return False, ["n is not a positive integer"], info
    if fam not in PRED:
        return False, [f"family {fam!r} not in P/N3/M3"], info
    if exp_family is not None and fam != exp_family:
        reasons.append(f"family {fam} != expected {exp_family}")
    if exp_n is not None and n != exp_n:
        reasons.append(f"n {n} != expected {exp_n}")
    if "min_hits" in obj and obj["min_hits"] != 2:
        reasons.append(f"min_hits field {obj['min_hits']!r} != 2")
    if not isinstance(classes, list) or not classes:
        return False, reasons + ["classes missing or empty"], info
    cls: List[Tuple[int, int]] = []
    for idx, c in enumerate(classes):
        if not isinstance(c, list) or len(c) != 2 or not is_int(c[0]) or not is_int(c[1]):
            return False, reasons + [f"class {idx} is not an integer pair"], info
        a, m = c
        if m < 2:
            return False, reasons + [f"class {idx}: modulus {m} < 2"], info
        cls.append((a, m))
    mods = [m for _, m in cls]
    if len(set(mods)) != len(mods):
        reasons.append("repeated modulus")
    bad_pred = [m for m in mods if not PRED[fam](m)]
    if bad_pred:
        reasons.append(f"family {fam} predicate fails for moduli {bad_pred[:10]}")
    not_norm = [(a, m) for a, m in cls if not (1 <= a <= m)]
    if not_norm:
        reasons.append(f"residues not normalised: {not_norm[:5]}")
    exA, hA = coverage_A(n, cls)
    exB, hB = coverage_B(n, cls)
    exC, hC = coverage_C(n, cls)
    if not (exA == exB == exC):
        reasons.append(f"INTERNAL DISAGREEMENT exact A={exA} B={exB} C={exC}")
    if not (hA == hB == hC):
        reasons.append("INTERNAL DISAGREEMENT on hit counts")
    if not exA:
        reasons.append("not an exact cover of [1, n] (A)")
    if not exB:
        reasons.append("not an exact cover of [1, n] (B)")
    if not exC:
        reasons.append("not an exact cover of [1, n] (C)")
    low = [(cls[i], hA[i]) for i in range(len(cls)) if hA[i] < 2]
    if low:
        reasons.append(f"classes with < 2 hits: {low[:5]}")
    info.update({"n": n, "family": fam, "k": len(cls), "min_mod": min(mods), "max_mod": max(mods),
                 "min_hits": min(hA), "max_hits": max(hA)})
    return (not reasons), reasons, info


def run_h_dir(d: str) -> int:
    bad = 0
    for fam, n in H_LIST:
        p = os.path.join(d, fam, f"n{n:04d}.json")
        if not os.path.exists(p):
            print(f"FAIL {fam} {n} missing file {p}")
            bad += 1
            continue
        raw = open(p, "rb").read()
        ok, reasons, info = check_cert(raw, fam, n)
        if ok:
            print(f"OK {fam} n={n} k={info['k']} min_mod={info['min_mod']} min_hits={info['min_hits']} sha256={info['sha256']}")
        else:
            bad += 1
            print(f"FAIL {fam} n={n} {reasons}")
    print(f"SUMMARY h-dir {d}: {len(H_LIST) - bad}/{len(H_LIST)} accepted, {bad} failed")
    return 0 if bad == 0 else 1


def run_h_jsonl(path: str) -> int:
    seen: Dict[Tuple[str, int], int] = {}
    bad = 0
    lines = open(path, "rb").read().split(b"\n")
    if lines and lines[-1] == b"":
        lines = lines[:-1]
    for ln, raw in enumerate(lines, 1):
        if not raw.strip():
            print(f"FAIL line {ln}: blank line")
            bad += 1
            continue
        try:
            obj = parse(raw)
            key = (obj.get("family"), obj.get("n"))
        except Malformed as e:
            print(f"FAIL line {ln}: MALFORMED {e}")
            bad += 1
            continue
        if key not in set(H_LIST):
            print(f"FAIL line {ln}: {key} is not an (H) entry")
            bad += 1
            continue
        if key in seen:
            print(f"FAIL line {ln}: {key} repeated (first on line {seen[key]})")
            bad += 1
            continue
        seen[key] = ln
        ok, reasons, info = check_cert(raw, key[0], key[1])
        if ok:
            print(f"OK line {ln} {key[0]} n={key[1]} k={info['k']} min_mod={info['min_mod']} sha256={info['sha256']}")
        else:
            bad += 1
            print(f"FAIL line {ln} {key} {reasons}")
    missing = [k for k in H_LIST if k not in seen]
    if missing:
        bad += len(missing)
        print(f"FAIL missing (H) entries: {missing[:20]} ... ({len(missing)} total)")
    print(f"SUMMARY h-jsonl {path}: {len(lines)} lines, {len(seen)} distinct (H) entries, {bad} failures")
    return 0 if bad == 0 else 1


def run_selftest(d: str) -> int:
    fails = 0
    # the task's n = 17 example (P05 statement)
    ex = json.dumps({"n": 17, "family": "P",
                     "classes": [[3, 4], [4, 5], [6, 7], [8, 8], [1, 9], [2, 10], [5, 12]]}).encode()
    ok, r, _ = check_cert(ex, "P", 17)
    print("control n=17 example accepted:", ok, r)
    fails += 0 if ok else 1
    other = {"P": "N3", "N3": "M3", "M3": "N3"}
    total = rejected = 0
    for fam, n in H_LIST:
        p = os.path.join(d, fam, f"n{n:04d}.json")
        obj = json.loads(open(p).read())
        cl = obj["classes"]
        muts = []
        # 1. drop the last class (its >= 2 points become uncovered)
        muts.append(("drop", dict(obj, classes=cl[:-1]), fam))
        # 2. shift the first class's residue by 1 inside [1, m] (its old points become uncovered)
        a, m = cl[0]
        muts.append(("shift", dict(obj, classes=[[a % m + 1, m]] + cl[1:]), fam))
        # 3. duplicate modulus: give the second class the first class's modulus
        a2, _ = cl[1]
        muts.append(("dupmod", dict(obj, classes=[cl[0], [((a2 - 1) % cl[0][1]) + 1, cl[0][1]]] + cl[2:]), fam))
        # 4. family relabel: the same classes claimed for another family
        new = other[fam]
        if all(PRED[new](mm) for _, mm in cl):
            new = None  # the relabel would be legitimate; skip
        if new is not None:
            muts.append(("relabel", dict(obj, family=new), new))
        for name, mo, ef in muts:
            total += 1
            okm, _, _ = check_cert(json.dumps(mo).encode(), ef, n)
            if okm:
                fails += 1
                print(f"CONTROL FAILURE: mutant {name} of {fam}/{n} accepted")
            else:
                rejected += 1
    print(f"SELFTEST: {rejected}/{total} mutants rejected; failures {fails}")
    return 0 if fails == 0 else 1


def main(argv: List[str]) -> int:
    if len(argv) == 2 and argv[0] == "--h-dir":
        return run_h_dir(argv[1])
    if len(argv) == 2 and argv[0] == "--h-jsonl":
        return run_h_jsonl(argv[1])
    if len(argv) == 2 and argv[0] == "--selftest":
        return run_selftest(argv[1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
