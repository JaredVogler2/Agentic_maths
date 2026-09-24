#!/usr/bin/env python3
"""Audit A5 of research/P05_PROOF.md: hidden assumptions (falsification mindset).
Findings: research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md.

Independence.  Nothing under src/p05 or verifiers/ is imported or read, and none of the
proof writer's or earlier reviewers' scripts is reused.  The construction below was
written from the text of sections 2, 4 and 6-9 of the proof: lane lengths
ell_r(n, q) = floor((n - r)/q) + 1, lift_{q,r}(C) = {(r + q(c - 1), q d)}, Proposition 4.1
with r = 2, r_s = 1 (Theorem A), Proposition 4.2 with r_v = 1, r_i = 2, r_s = 3
(Theorem B), bases N3 41..81, M3 109..326, P 17..108 (section 5).  The only data read are
the certificate files results/P05/base/{N3,M3,P}/nNNNN.json, parsed strictly, and (for the
sanity check 2e of this file's own parser and checker) tests/p05/data/.

Parts (numbered as in the audit request):
  (1) 'incongruent': distinct moduli imply distinct residue classes of Z (brute force of the
      lemma); no Z-containment and distinct normalised residues in every cover (automatic);
      complete enumeration of all covers of length <= NENUM under three readings of the
      definition (distinct moduli / pairwise disjoint in Z / moduli may repeat), compared
      with the OEIS A123298 values quoted from a search snippet; counts of covers with
      minimum modulus >= 3, of N3 covers and of M3 covers; the OEIS length-11 example;
      Z-disjointness of the certificate files.
  (2) Degenerate cases: strict parsing, headers, normalisation and modulus <= n - 1 of every
      certificate file; normalisation commuting with lifting; non-normalised base residues
      fed through the construction; lane sizes counted point by point; lanes of length 0/1;
      sanity of this file's parser and checker on tests/p05/data/manifest.json.
  (3) Adversarial construction check: 60 random n in [17, 10**6] (seed 20260924) and a
      boundary list; every cover is built by three separate code paths (A: recursion with
      explicit lifts; B: lane-by-lane owner map via the inverse lane maps, lane sizes counted;
      C: the unrolled closed forms of section 9) and checked against the definition
      literally: O(n r) pure Python for n <= 5000, the same predicate (x - a) mod m == 0
      vectorised in buckets of 2**16 points otherwise.  Also every n in [17, NALL].
  (4) Counterexample hunt: literal validity and manifest hash of the 351 (H) files (and, in
      full mode, of every file on disk); which certificate files the case split requests for
      every n in [17, X] (vectorised) and for random huge n up to 10**100, and the smallest
      lane / recursion lengths reached; a lowered step threshold; mutation tests (G1-G9 must
      be rejected; the deviations D1-D6 are only recorded, because many of them happen to
      give valid covers); the numerical side claims of sections 9 and 11.3.

Usage:
  python3 tests/p05/audit_hidden.py                  # full audit (about 100 s, 1 core)
  python3 tests/p05/audit_hidden.py --quick          # reduced limits (about 20 s)
  python3 tests/p05/audit_hidden.py --json OUT.json  # also write the JSON summary
  python3 -m unittest discover -s tests/p05 -p audit_hidden.py   # quick limits
Exit status 0 iff every asserted check passes.
"""
import argparse
import hashlib
import json
import math
import random
import sys
import time
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

sys.setrecursionlimit(10000)
REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "results" / "P05" / "base"
FAMS = ("N3", "M3", "P")
H_RANGES = {"N3": (41, 81), "M3": (109, 326), "P": (17, 108)}
H_SPEC = ([("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)]
          + [("P", n) for n in range(17, 109)])
MANIFEST_SHA256 = "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b"
SEED = 20260924
PURE_LIMIT = 5000          # literal O(n r) pure-Python check up to this length
BUCKET = 1 << 16           # bucket size of the vectorised literal check
PREDICATE = {"P": lambda m: m >= 3, "M3": lambda m: m % 3 == 0, "N3": lambda m: m % 3 != 0}
# OEIS A123298 values as quoted from a search snippet in research/P05_M3_THEOREM.md
# ("first nonzero values 2, 4, 6, 18, 14, 26, 84"), placed at n = 11, 17..22.
OEIS_A123298 = {11: 2, 17: 4, 18: 6, 19: 18, 20: 14, 21: 26, 22: 84}
OEIS_EXAMPLE_11 = [6, 9, 3, 4, 5, 3, 6, 4, 3, 5, 9]   # modulus of the class containing x = 1..11
# Section 9 / 11.3 numerical claims of the proof.
SEC9_CLASS_COUNTS = {10 ** 3: 61, 10 ** 4: 122, 10 ** 5: 184, 10 ** 6: 255, 10 ** 9: 495,
                     10 ** 18: 1599, 10 ** 100: 37722, 3 ** 13: 264, 10 ** 7: 328}


# ---------------------------------------------------------------------------------------
class Audit:
    def __init__(self):
        self.checks = []

    def check(self, name, ok, detail=None):
        self.checks.append({"check": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    def failures(self):
        return [c for c in self.checks if not c["ok"]]


# ---------------------------------------------------------------------------------------
# Strict certificate parsing
class CertError(ValueError):
    pass


def _pairs_no_dup(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise CertError(f"duplicate key {k!r}")
        out[k] = v
    return out


def _reject_constant(s):
    raise CertError(f"non-finite constant {s}")


def is_int(v):
    return type(v) is int          # rejects bool, float, str


def parse_cert(raw, require_family=True):
    text = raw.decode("utf-8")      # strict UTF-8
    # floats are allowed in metadata; n and every residue/modulus must be JSON integers (is_int)
    obj = json.loads(text, object_pairs_hook=_pairs_no_dup, parse_constant=_reject_constant)
    if not isinstance(obj, dict):
        raise CertError("top level is not an object")
    for key in ("n", "family", "classes") if require_family else ("n", "classes"):
        if key not in obj:
            raise CertError(f"missing key {key}")
    n, fam, cl = obj["n"], obj.get("family"), obj["classes"]
    if not is_int(n):
        raise CertError("n is not an integer")
    if require_family and not isinstance(fam, str):
        raise CertError("family is not a string")
    if not isinstance(cl, list):
        raise CertError("classes is not a list")
    classes = []
    for c in cl:
        if not (isinstance(c, list) and len(c) == 2 and is_int(c[0]) and is_int(c[1])):
            raise CertError(f"malformed class {c!r}")
        classes.append((c[0], c[1]))
    return n, fam, classes


def scan_disk():
    """All certificate files on disk: {(fam, n): (raw bytes, parsed or CertError text)}."""
    out = {}
    for fam in FAMS:
        for p in sorted((BASE / fam).glob("n*.json")):
            n = int(p.stem[1:])
            raw = p.read_bytes()
            try:
                out[(fam, n)] = (raw, parse_cert(raw))
            except (CertError, ValueError, UnicodeDecodeError) as e:
                out[(fam, n)] = (raw, f"parse error: {e}")
    return out


# ---------------------------------------------------------------------------------------
# The definition, literally
def header_problems(n, classes, family=None, normalised=False):
    probs = []
    if not is_int(n) or n < 1:
        return [f"length {n!r} is not a positive integer"]
    for a, m in classes:
        if not (is_int(a) and is_int(m)):
            probs.append(f"non-integer class {(a, m)}")
        elif m < 2:
            probs.append(f"modulus {m} < 2")
    if probs:
        return probs
    cnt = Counter(m for _, m in classes)
    dup = sorted(m for m, k in cnt.items() if k > 1)
    if dup:
        probs.append(f"repeated moduli {dup[:5]}")
    if family is not None:
        bad = [m for _, m in classes if not PREDICATE[family](m)]
        if bad:
            probs.append(f"family {family} violated by moduli {bad[:5]}")
    if normalised:
        bad = [(a, m) for a, m in classes if not 1 <= a <= m]
        if bad:
            probs.append(f"non-normalised classes {bad[:5]}")
    return probs


def literal_pure(n, classes):
    """For every x in [n] and every class: test (x - a) mod m == 0.  O(n r)."""
    hits = [0] * len(classes)
    owner = [0] * (n + 1)           # Python ints: residues/moduli may exceed 64 bits
    bad_x = []
    for x in range(1, n + 1):
        k = 0
        for i, (a, m) in enumerate(classes):
            if (x - a) % m == 0:
                k += 1
                hits[i] += 1
                owner[x] = m
        if k != 1:
            bad_x.append((x, k))
    return hits, owner, bad_x


def literal_bucketed(n, classes, bucket=BUCKET):
    """The same predicate (x - a) mod m == 0 for every x and every class, evaluated with
    numpy on buckets of consecutive x (floor mod, as in Python).  64-bit values only."""
    if any(abs(a) >= 2 ** 62 or m >= 2 ** 62 for a, m in classes) or n >= 2 ** 62:
        raise OverflowError("value outside the 64-bit range of the bucketed check")
    hits = [0] * len(classes)
    owner = np.zeros(n + 1, dtype=np.int64)
    bad_x = []
    for lo in range(1, n + 1, bucket):
        hi = min(n, lo + bucket - 1)
        xs = np.arange(lo, hi + 1, dtype=np.int64)
        cnt = np.zeros(xs.size, dtype=np.int32)
        own = np.zeros(xs.size, dtype=np.int64)
        for i, (a, m) in enumerate(classes):
            hit = np.remainder(xs - a, m) == 0
            h = int(np.count_nonzero(hit))
            if h:
                hits[i] += h
                cnt += hit
                own[hit] = m
        for j in np.nonzero(cnt != 1)[0][:5]:
            bad_x.append((lo + int(j), int(cnt[j])))
        owner[lo:hi + 1] = own
    return hits, owner, bad_x


def literal_check(n, classes, family=None, normalised=False):
    """Returns (problems, info).  Empty problems <=> the class list is a cover of length n
    (pairwise distinct moduli >= 2, every x in [n] in exactly one class, every class with
    >= 2 hits), plus the family predicate and normalisation if requested."""
    probs = header_problems(n, classes, family, normalised)
    if any(p.startswith(("length", "non-integer", "modulus")) for p in probs):
        return probs, {}
    method = "pure" if n <= PURE_LIMIT else "bucketed"
    hits, owner, bad_x = (literal_pure if method == "pure" else literal_bucketed)(n, classes)
    if bad_x:
        probs.append(f"points not covered exactly once (x, count): {bad_x[:5]}")
    low = [(classes[i], h) for i, h in enumerate(hits) if h < 2]
    if low:
        probs.append(f"classes with < 2 hits: {low[:5]}")
    return probs, {"hits": hits, "owner": owner, "method": method}


# ---------------------------------------------------------------------------------------
# The construction of sections 6-8 (path A)
def lane_len(n, q, r):
    """ell_r(n, q) = floor((n - r)/q) + 1 (section 2)."""
    return (n - r) // q + 1


def lift(C, q, r):
    """lift_{q,r}(C) = {(r + q(c - 1), q d) : (c, d) in C} (after Lemma 2.3)."""
    return [(r + q * (c - 1), q * d) for c, d in C]


class RecursionGap(Exception):
    pass


class ProofConstruction:
    """Theorem A: N3(a) = base for 41 <= a <= 81, else {(1,2)} + lift_{2,2}(N3(ell_2(a,2))).
    Theorem B: M3(n) = base for 109 <= n <= 326, else
               {(3,3)} + lift_{3,2}(N3(ell_2(n,3))) + lift_{3,1}(M3(ell_1(n,3))).
    Main Theorem: P(n) = base for 17 <= n <= 108, else M3(n).
    Every hypothesis used by Propositions 4.1/4.2 is asserted at the point of use."""

    def __init__(self, certs, n3_step_from=82, m3_step_from=327):
        self.certs = certs
        self.n3_from, self.m3_from = n3_step_from, m3_step_from
        self.requests = Counter()
        self.min_single = {"N3": math.inf, "M3": math.inf}   # single-class lane lengths
        self.min_rec = {"N3": math.inf, "M3": math.inf}      # lengths passed to a recursion
        self._memo = {}

    def base(self, fam, L):
        lo, hi = H_RANGES[fam]
        if not lo <= L <= hi:
            raise RecursionGap(f"{fam} base requested at length {L}, outside the (H) range [{lo},{hi}]")
        if (fam, L) not in self.certs:
            raise RecursionGap(f"(H) file {fam}/n{L:04d}.json is not available")
        self.requests[(fam, L)] += 1
        return list(self.certs[(fam, L)])

    def N3(self, a):
        key = ("N3", a)
        if key in self._memo:
            return self._memo[key]
        if a < 41:
            raise RecursionGap(f"N3 requested at a = {a} < 41")
        if a < self.n3_from:
            out = self.base("N3", a)
        else:
            l1, l2 = lane_len(a, 2, 1), lane_len(a, 2, 2)
            if l1 < 2 or not l2 < a:
                raise RecursionGap(f"Proposition 4.1 hypotheses fail at a = {a}")
            self.min_single["N3"] = min(self.min_single["N3"], l1)
            self.min_rec["N3"] = min(self.min_rec["N3"], l2)
            out = [(1, 2)] + lift(self.N3(l2), 2, 2)
        self._memo[key] = out
        return out

    def M3(self, n):
        key = ("M3", n)
        if key in self._memo:
            return self._memo[key]
        if n < 109:
            raise RecursionGap(f"M3 requested at n = {n} < 109")
        if n < self.m3_from:
            out = self.base("M3", n)
        else:
            l1, l2, l3 = lane_len(n, 3, 1), lane_len(n, 3, 2), lane_len(n, 3, 3)
            if l3 < 2 or not l1 < n or l2 < 41:
                raise RecursionGap(f"Proposition 4.2 hypotheses fail at n = {n}")
            self.min_single["M3"] = min(self.min_single["M3"], l3)
            self.min_rec["M3"] = min(self.min_rec["M3"], l1)
            self.min_rec["N3"] = min(self.min_rec["N3"], l2)
            out = [(3, 3)] + lift(self.N3(l2), 3, 2) + lift(self.M3(l1), 3, 1)
        self._memo[key] = out
        return out

    def P(self, n):
        if n < 17:
            raise RecursionGap(f"P requested at n = {n} < 17")
        if n <= 108:
            return self.base("P", n)
        return self.M3(n)

    def family_of(self, n):
        return "M3" if n >= 109 else "P"


# ---------------------------------------------------------------------------------------
# Path C: the unrolled closed forms of section 9 (different arithmetic, same bases)
def closed_form_N3(a, certs):
    if a <= 81:
        return set(certs[("N3", a)])
    j = 1
    while a >> j > 81:          # least j >= 1 with floor(a / 2^j) <= 81
        j += 1
    return ({(2 ** (i - 1), 2 ** i) for i in range(1, j + 1)}
            | {(2 ** j * c, 2 ** j * d) for c, d in certs[("N3", a >> j)]})


def closed_form_M3(n, certs):
    """n_i = ceil(n / 3^i); lift_{3,1}^i(A, M) = (3^i (A - 1) + 1, 3^i M)."""
    out, i = set(), 0
    while True:
        p = 3 ** i
        ni = -(-n // p)
        if ni <= 326:
            break
        out.add((2 * p + 1, 3 * p))                              # lift^i of (3, 3)
        for c, d in closed_form_N3((ni + 1) // 3, certs):        # ell_2(n_i, 3) = floor((n_i+1)/3)
            out.add((p * (3 * c - 2) + 1, 3 * p * d))            # lift^i of (3c - 1, 3d)
        i += 1
    return out | {(p * (c - 1) + 1, p * d) for c, d in certs[("M3", ni)]}


def closed_form_P(n, certs):
    return set(certs[("P", n)]) if n <= 108 else closed_form_M3(n, certs)


# ---------------------------------------------------------------------------------------
# Path B: owner map built lane by lane through the inverse lane maps (Lemma 2.6's proof)
class OwnerMap:
    def __init__(self, certs):
        self.certs = certs
        self._tables = {}

    def table(self, fam, L):
        key = (fam, L)
        if key not in self._tables:
            t = np.arange(L + 1, dtype=np.int64)
            own = np.zeros(L + 1, dtype=np.int64)
            cnt = np.zeros(L + 1, dtype=np.int64)
            for c, d in self.certs[key]:
                hit = np.remainder(t - c, d) == 0
                hit[0] = False
                own[hit] = d
                cnt += hit
            if not (cnt[1:] == 1).all():
                raise AssertionError(f"base {key} is not a partition")
            self._tables[key] = own
        return self._tables[key]

    @staticmethod
    def lane_size(L, q, r):
        # counted point by point, deliberately not via the closed formula
        return int(np.count_nonzero(np.remainder(np.arange(1, L + 1) - r, q) == 0))

    def N3(self, a, t):
        if a <= 81:
            return self.table("N3", a)[t]
        out = np.empty_like(t)
        lane1 = np.remainder(t, 2) == 1
        out[lane1] = 2                                              # class (1, 2) = lane 1
        ev = ~lane1
        out[ev] = 2 * self.N3(self.lane_size(a, 2, 2), (t[ev] - 2) // 2 + 1)
        return out

    def M3(self, n, t):
        if n <= 326:
            return self.table("M3", n)[t]
        out = np.empty_like(t)
        res = np.remainder(t, 3)
        out[res == 0] = 3                                           # class (3, 3) = lane 3
        k = res == 2
        out[k] = 3 * self.N3(self.lane_size(n, 3, 2), (t[k] - 2) // 3 + 1)
        k = res == 1
        out[k] = 3 * self.M3(self.lane_size(n, 3, 1), (t[k] - 1) // 3 + 1)
        return out

    def P(self, n):
        t = np.arange(1, n + 1, dtype=np.int64)
        return self.table("P", n)[t] if n <= 108 else self.M3(n, t)


# ---------------------------------------------------------------------------------------
# Part 1: 'incongruent'
def enumerate_covers(n, reading="distinct"):
    """All covers of [n] by classes with >= 2 hits, as sets of normalised classes.
    reading = 'distinct'  : pairwise distinct moduli (the proof's definition, section 1);
              'zdisjoint' : distinct moduli and classes pairwise disjoint as subsets of Z;
              'repeat'    : moduli may repeat (classes distinct).
    Search on the least uncovered point x: its class has least member x in [n] (every
    smaller point is covered already), so x <= m <= n - x, and the class is
    {x, x + m, ...} cut to [n]."""
    full = (1 << n) - 1
    out = []

    def rec(cov, used, cls):
        if cov == full:
            out.append(tuple(cls))
            return
        x = 1
        while cov >> (x - 1) & 1:
            x += 1
        for m in range(max(2, x), n - x + 1):
            if reading != "repeat" and m in used:
                continue
            mask, y, ok = 0, x, True
            while y <= n:
                if cov >> (y - 1) & 1:
                    ok = False
                    break
                mask |= 1 << (y - 1)
                y += m
            if not ok:
                continue
            if reading == "zdisjoint" and any((x - b) % math.gcd(m, mm) == 0 for b, mm in cls):
                continue
            used[m] = used.get(m, 0) + 1
            cls.append((x, m))
            rec(cov | mask, used, cls)
            cls.pop()
            used[m] -= 1
            if not used[m]:
                del used[m]

    rec(0, {}, [])
    return out


def classes_equal_in_Z(a, m, b, k):
    """a + mZ == b + kZ, decided on one full period window [0, m k)."""
    return all(((x - a) % m == 0) == ((x - b) % k == 0) for x in range(m * k))


def z_meet(a, m, b, k):
    return (a - b) % math.gcd(m, k) == 0


def z_contains(a, m, b, k):
    """b + kZ is a subset of a + mZ."""
    return k % m == 0 and (b - a) % m == 0


def automatic_facts(classes):
    """Facts that hold in every cover: returns counts of violations."""
    viol_contain = sum(1 for i, (a, m) in enumerate(classes) for j, (b, k) in enumerate(classes)
                       if i != j and z_contains(a, m, b, k))
    res = [a for a, _ in classes]
    return {"z_containments": viol_contain, "repeated_normalised_residues": len(res) - len(set(res))}


def part1(audit, certs_all, nenum):
    out = {}
    # (1a) the lemma behind 'distinct moduli => distinct classes of Z', brute force
    bad, tested = 0, 0
    for m in range(1, 13):
        for k in range(1, 13):
            for a in range(m):
                for b in range(k):
                    tested += 1
                    if classes_equal_in_Z(a, m, b, k) != (m == k and a == b):
                        bad += 1
    audit.check("1a: a+mZ == b+kZ iff (m, a mod m) == (k, b mod k), all m, k <= 12", bad == 0,
                {"pairs": tested, "counterexamples": bad})
    out["1a"] = {"pairs": tested, "counterexamples": bad}

    # (1b) enumeration under three readings
    counts = {"distinct": {}, "distinct_min_modulus_ge_3": {}, "family_N3": {}, "family_M3": {},
              "zdisjoint": {}, "repeat": {}}
    auto_bad = 0
    for n in range(1, nenum + 1):
        covers = enumerate_covers(n, "distinct")
        counts["distinct"][n] = len(covers)
        counts["distinct_min_modulus_ge_3"][n] = sum(1 for C in covers if min(m for _, m in C) >= 3)
        counts["family_N3"][n] = sum(1 for C in covers if all(m % 3 for _, m in C))
        counts["family_M3"][n] = sum(1 for C in covers if all(m % 3 == 0 for _, m in C))
        for C in covers:
            f = automatic_facts(C)
            auto_bad += f["z_containments"] + f["repeated_normalised_residues"]
            if header_problems(n, list(C), normalised=True) or literal_check(n, list(C))[0]:
                auto_bad += 1
        counts["zdisjoint"][n] = len(enumerate_covers(n, "zdisjoint"))
        if n <= 16:
            counts["repeat"][n] = len(enumerate_covers(n, "repeat"))
    out["1b_counts"] = counts
    exist = sorted(n for n, c in counts["distinct"].items() if c)
    audit.check("1b: distinct-moduli reading reproduces OEIS A123298 at n = 11, 17..22",
                all(counts["distinct"][n] == v for n, v in OEIS_A123298.items() if n <= nenum),
                {n: counts["distinct"].get(n) for n in OEIS_A123298})
    audit.check("1b: distinct-moduli reading: covers exist exactly at n = 11 and n >= 17 (n <= NENUM)",
                exist == [11] + list(range(17, nenum + 1)), exist)
    p_exist = sorted(n for n, c in counts["distinct_min_modulus_ge_3"].items() if c)
    audit.check("1b: covers with minimum modulus >= 3 exist exactly at n = 11 and 17 <= n <= NENUM "
                "(finite part of Corollary 8.1, third enumeration)", p_exist == [11] + list(range(17, nenum + 1)),
                counts["distinct_min_modulus_ge_3"])
    audit.check("1b: no N3 cover and no M3 cover of any length n <= NENUM (consistent with R2's "
                "N3 = {} for 3..33 and M3 = {} for 3..97; not used by the proof)",
                not any(counts["family_N3"].values()) and not any(counts["family_M3"].values()), None)
    audit.check("1b: every enumerated cover is literally valid, normalised, with no Z-containment "
                "and pairwise distinct residues", auto_bad == 0, auto_bad)
    audit.check("1b: Z-disjoint reading gives no system of length 11 (so it contradicts MPS 'length 11')",
                counts["zdisjoint"][11] == 0, counts["zdisjoint"])
    audit.check("1b: repeated-moduli reading gives systems at n = 4 and 20 at n = 11 (contradicts OEIS)",
                counts["repeat"][4] > 0 and counts["repeat"][11] != 2, counts["repeat"])

    # (1c) the OEIS example of length 11
    groups = {}
    for x, m in enumerate(OEIS_EXAMPLE_11, start=1):
        groups.setdefault(m, []).append(x)
    ex = []
    one_class = True
    for m, xs in sorted(groups.items()):
        one_class &= all((x - xs[0]) % m == 0 for x in xs) and len(xs) == len(range(xs[0], 12, m))
        ex.append((xs[0], m))
    probs, _ = literal_check(11, ex, normalised=True)
    meet = [(p, q) for i, p in enumerate(ex) for q in ex[i + 1:] if z_meet(*p, *q)]
    audit.check("1c: OEIS example of length 11 is a cover under the section 1 definition, and is "
                "one of the two enumerated covers", one_class and not probs
                and tuple(sorted(ex, key=lambda c: c[0])) in {tuple(sorted(C)) for C in enumerate_covers(11)},
                {"classes": ex, "problems": probs})
    audit.check("1c: OEIS example of length 11 is NOT pairwise disjoint in Z", len(meet) > 0,
                {"meeting pairs": meet})
    out["1c"] = {"classes": ex, "meeting_pairs_in_Z": meet}

    # (1d) the certificate files: automatic facts, and Z-disjointness (not required)
    zdis, auto = 0, 0
    min_meet = math.inf
    for key, (raw, parsed) in certs_all.items():
        if isinstance(parsed, str):
            continue
        _, _, C = parsed
        f = automatic_facts(C)
        auto += f["z_containments"] + f["repeated_normalised_residues"]
        mt = sum(1 for i in range(len(C)) for j in range(i) if z_meet(*C[i], *C[j]))
        min_meet = min(min_meet, mt)
        zdis += mt == 0
    audit.check("1d: no certificate file has a Z-containment or a repeated normalised residue", auto == 0, auto)
    out["1d"] = {"files": len(certs_all), "pairwise_Z_disjoint_files": zdis,
                 "min_meeting_pairs_per_file": min_meet}
    return out


# ---------------------------------------------------------------------------------------
# Part 2: degenerate cases
def part2(audit, certs_all, H_certs, cons_factory, rng):
    out = {}
    parse_err = {f"{k[0]}/{k[1]}": v for k, (_, v) in certs_all.items() if isinstance(v, str)}
    hdr_bad, nonnorm, big_mod = [], [], []
    for (fam, n), (raw, parsed) in certs_all.items():
        if isinstance(parsed, str):
            continue
        fn, ff, C = parsed
        if fn != n or ff != fam:
            hdr_bad.append((fam, n, fn, ff))
        if any(not 1 <= a <= m for a, m in C):
            nonnorm.append((fam, n))
        if any(m > n - 1 for _, m in C):
            big_mod.append((fam, n))
    audit.check("2a: every certificate file parses strictly (no duplicate keys, no NaN/Infinity; n, residues "
                "and moduli are JSON integers, not floats/bools)",
                not parse_err, parse_err)
    audit.check("2a: header n / family match the file name and directory", not hdr_bad, hdr_bad)
    audit.check("2a: every residue of every certificate file is normalised (1 <= a <= m)", not nonnorm, nonnorm)
    audit.check("2a: every modulus of every certificate file is <= n - 1", not big_mod, big_mod)
    out["2a"] = {"files": len(certs_all), "parse_errors": len(parse_err), "non_normalised_files": len(nonnorm)}

    # (2b) normalisation commutes with lifting: norm(lift(c + kd, d)) == lift(c, d)
    bad = 0
    for _ in range(20000):
        q = rng.choice((2, 3))
        r = rng.randint(1, q)
        d = rng.randint(2, 200)
        c = rng.randint(1, d)
        k = rng.randint(-5, 5)
        A, M = lift([(c + k * d, d)], q, r)[0]
        A0, M0 = lift([(c, d)], q, r)[0]
        bad += not (M == M0 and (A - 1) % M + 1 == A0 and 1 <= A0 <= M0)
    audit.check("2b: normalising after lifting equals lifting the normalised class (20000 random cases)", bad == 0, bad)

    # (2c) non-normalised base residues fed through the construction
    shifted = {}
    for key, C in H_certs.items():
        shifted[key] = [(c + rng.randint(-4, 4) * d, d) for c, d in C]
    cons_s, cons = cons_factory(shifted), cons_factory(H_certs)
    rows = []
    for n in (17, 108, 109, 326, 327, 1000, 4321, 12345, 99999):
        Cs, C = cons_s.P(n), cons.P(n)
        probs, _ = literal_check(n, Cs, cons.family_of(n))
        norm_s = sorted(((a - 1) % m + 1, m) for a, m in Cs)
        rows.append({"n": n, "accepted_as_congruences": not probs,
                     "non_normalised_pairs": sum(1 for a, m in Cs if not 1 <= a <= m),
                     "normalises_to_proof_cover": norm_s == sorted(C)})
    audit.check("2c: with shifted base residues the output is still a valid system of congruences and "
                "normalises to the proof's cover", all(r["accepted_as_congruences"] and r["normalises_to_proof_cover"]
                                                       for r in rows), rows)
    audit.check("2c: ... but it then contains non-normalised pairs, i.e. it is not a set of 'classes' in "
                "the strict sense of section 1 (why the normalisation sentence matters)",
                all(r["non_normalised_pairs"] > 0 for r in rows), None)
    out["2c"] = rows

    # (2d) lane-length spread: any two lanes differ by at most one point (q = 2, 3)
    spread_bad = [(n, q) for q in (2, 3) for n in range(q, 5001)
                  if max(lane_len(n, q, r) for r in range(1, q + 1))
                  - min(lane_len(n, q, r) for r in range(1, q + 1)) > 1]
    zero_lanes = [(n, q, r) for q in (2, 3) for n in range(0, q) for r in range(1, q + 1)
                  if lane_len(n, q, r) not in (0, 1)]
    count_bad = [(n, q, r) for q in (2, 3) for n in range(0, 5001) for r in range(1, q + 1)
                 if lane_len(n, q, r) != sum(1 for x in range(1, n + 1) if (x - r) % q == 0)]
    audit.check("2d: ell_r(n, q) = floor((n - r)/q) + 1 equals the counted lane size, q in {2, 3}, "
                "0 <= n <= 5000 (output-level checks cannot see this, see 4e)", not count_bad, count_bad[:5])
    audit.check("2d: lanes mod 2 and mod 3 differ in length by at most 1 (n <= 5000)", not spread_bad, spread_bad[:5])
    audit.check("2d: for n < q the lane lengths are 0 or 1 (the only way lanes of length 0/1 arise)",
                not zero_lanes, zero_lanes)

    # (2f) length <= 0: [n] is empty, so (C1)-(C3) hold vacuously for the empty class set.
    #      (literal_check above deliberately refuses n < 1; here the conditions are evaluated as
    #      written in section 1, with no such guard.)
    def satisfies_C1_C3(n, C):
        pts = range(1, n + 1)
        c1 = len({m for _, m in C}) == len(C)
        c2 = all(sum(1 for a, m in C if (x - a) % m == 0) == 1 for x in pts)
        c3 = all(sum(1 for x in pts if (x - a) % m == 0) >= 2 for a, m in C)
        return c1 and c2 and c3
    empty_ok = [n for n in range(-5, 31) if satisfies_C1_C3(n, [])]
    audit.check("2f: the empty class set satisfies (C1)-(C3) exactly for n <= 0, so P(n), N3(n), M3(n) are "
                "non-empty for n <= 0 (section 8 'for n <= 2 no cover exists' and Corollary 8.1 need n >= 1)",
                empty_ok == list(range(-5, 1)), empty_ok)
    out["2f_empty_cover_lengths"] = empty_ok

    # (2e) sanity of this file's parser and checker on the repository's verifier fixtures
    out["2e"] = fixture_sanity(audit)
    return out


# Container-format rules of the repository's verifier contract that this audit's parser does
# not implement (they concern metadata, not the mathematics): a nesting-depth limit of 128.
FIXTURE_CONTRACT_ONLY = {"bad_depth129.json", "bad_depth_huge.json"}


def fixture_sanity(audit):
    data = REPO / "tests" / "p05" / "data"
    manifest = json.loads((data / "manifest.json").read_text())["files"]
    agree, differ = 0, []
    for fname, info in sorted(manifest.items()):
        if info["expect"] is None:
            continue
        raw = (data / fname).read_bytes()
        for pset, fam in (("default", "P"), ("M2", None)):   # min modulus 3 / 2, min hits 2
            exp = info["expect"][pset]
            try:
                n, _, C = parse_cert(raw, require_family=False)
            except (CertError, ValueError, UnicodeDecodeError, RecursionError):
                got = "MALFORMED"
            else:
                if header_problems(n, C, fam):
                    got = "REJECT"
                elif n > 10 ** 7:
                    got = "CANNOT_VERIFY"
                else:
                    got = "REJECT" if literal_check(n, C, fam)[0] else "ACCEPT"
            if got == exp:
                agree += 1
            else:
                differ.append((fname, pset, exp, got))
    unexpected = [d for d in differ if d[0] not in FIXTURE_CONTRACT_ONLY]
    audit.check("2e: parser + literal checker agree with every expectation of tests/p05/data/manifest.json "
                "(min modulus 3 and 2, min hits 2), except the metadata depth limit", not unexpected,
                {"agree": agree, "differ": differ})
    return {"agree": agree, "differ_contract_only": [d for d in differ if d[0] in FIXTURE_CONTRACT_ONLY]}


# ---------------------------------------------------------------------------------------
# Part 3: adversarial construction check
def boundary_values(limit):
    vals = {17, 97, 98, 107, 108, 109, 110, 324, 325, 326, 327, 328, 329}
    k = 0
    while 3 ** k <= limit + 1:
        for v in (3 ** k, 2 * 3 ** k, 3 ** k - 1, 3 ** k + 1):
            vals.add(v)
        k += 1
    k = 0
    while 2 ** k <= limit + 1:
        vals.update((2 ** k - 1, 2 ** k + 1))
        k += 1
    # lengths at which some level of the M3 recursion lands on 326 / 327, and at which
    # the N3 lane of the first step lands on 81/82 or 163/164 (only reachable as sublanes)
    for i in range(1, 12):
        for base in (325, 326, 327):
            vals.update((3 ** i * base, 3 ** i * base + 1))
    for a in (109, 163, 164, 327, 328, 655, 656):
        vals.update((3 * a - 1, 3 * a, 3 * a + 1))
    return sorted(v for v in vals if 17 <= v <= limit)


def check_one(n, cons, owner, certs, audit_rows):
    t0 = time.time()
    fam = cons.family_of(n)
    C = cons.P(n)
    probs, info = literal_check(n, C, fam, normalised=True)
    row = {"n": n, "classes": len(C), "family": fam, "method": info.get("method"),
           "literal_ok": not probs}
    if probs:
        row["problems"] = probs[:3]
    # path C: closed forms
    row["closed_form_equal"] = closed_form_P(n, certs) == set(C) and len(set(C)) == len(C)
    # path B: owner map by lanes
    if info:
        ob = owner.P(n)
        row["owner_map_equal"] = bool(np.array_equal(ob, np.asarray(info["owner"][1:], dtype=np.int64)))
        hits = info["hits"]
        row["min_hits"] = min(hits)
        row["two_hit_classes"] = sum(1 for h in hits if h == 2)
        row["two_hit_classes_ending_in_last_row"] = sum(
            1 for (a, m), h in zip(C, hits) if h == 2 and a + m > n - 3)
        row["max_modulus_over_n"] = round(max(m for _, m in C) / n, 4)
        row["max_modulus_le_n_minus_1"] = max(m for _, m in C) <= n - 1
    row["seconds"] = round(time.time() - t0, 2)
    ok = (row["literal_ok"] and row["closed_form_equal"] and row.get("owner_map_equal", False)
          and row.get("max_modulus_le_n_minus_1", False))
    audit_rows.append(row)
    return ok


def part3(audit, H_certs, cons_factory, nrand, limit, nall):
    rng = random.Random(SEED)
    rand = set()
    while len(rand) < nrand:
        rand.add(rng.randint(17, limit))
    rand = sorted(rand)
    bnd = boundary_values(limit)
    cons, owner = cons_factory(H_certs), OwnerMap(H_certs)
    rows_r, rows_b = [], []
    fails = [n for n in rand if not check_one(n, cons, owner, H_certs, rows_r)]
    audit.check(f"3a: {nrand} random n in [17, {limit}] (seed {SEED}): literal check, closed form and "
                "lane owner map all agree", not fails, fails)
    fails_b = [n for n in bnd if not check_one(n, cons, owner, H_certs, rows_b)]
    audit.check(f"3b: {len(bnd)} boundary n in [17, {limit}]: literal check, closed form and owner map agree",
                not fails_b, fails_b)
    # every n in [17, nall], pure literal check (small n: every base/step transition)
    fails_all = []
    for n in range(17, nall + 1):
        C = cons.P(n)
        probs, info = literal_check(n, C, cons.family_of(n), normalised=True)
        if probs or not np.array_equal(owner.P(n), np.asarray(info["owner"][1:], dtype=np.int64)) \
                or closed_form_P(n, H_certs) != set(C):
            fails_all.append(n)
    audit.check(f"3c: every n in [17, {nall}]: literal check, closed form and owner map agree",
                not fails_all, fails_all[:10])
    two_hit = sum(r.get("two_hit_classes", 0) for r in rows_r + rows_b)
    audit.check("3d: the degenerate 'exactly two hits' situation occurs in the constructed covers "
                "and is handled (these classes are counted above)", two_hit > 0, two_hit)
    return {"random_n": rand, "boundary_n": bnd, "random_rows": rows_r, "boundary_rows": rows_b,
            "all_n_range": [17, nall], "all_n_failures": fails_all,
            "min_single_lane": cons.min_single, "min_recursive_length": cons.min_rec,
            "base_files_requested": len(cons.requests)}


# ---------------------------------------------------------------------------------------
# Part 4: counterexample hunt
def closure(X):
    """Every base certificate the case split requests for some n in [17, X], and the smallest
    lengths reached, computed level by level on numpy arrays of lengths."""
    req = {"P": set(), "M3": set(), "N3": set()}
    mins = {"M3_rec": math.inf, "N3_rec": math.inf, "M3_single": math.inf, "N3_single": math.inf}
    below = []
    n = np.arange(17, X + 1, dtype=np.int64)
    req["P"] = set(int(v) for v in n[n <= 108])
    cur = n[n >= 109]
    n3_entry = []
    while cur.size:
        if cur.min() < 109:
            below.append(("M3", int(cur.min())))
        req["M3"].update(int(v) for v in np.unique(cur[cur <= 326]))
        st = cur[cur >= 327]
        if not st.size:
            break
        l1, l2, l3 = (st - 1) // 3 + 1, (st - 2) // 3 + 1, (st - 3) // 3 + 1
        mins["M3_single"] = min(mins["M3_single"], int(l3.min()))
        mins["M3_rec"] = min(mins["M3_rec"], int(l1.min()))
        mins["N3_rec"] = min(mins["N3_rec"], int(l2.min()))
        n3_entry.append(np.unique(l2))
        cur = np.unique(l1)
    a = np.unique(np.concatenate(n3_entry)) if n3_entry else np.zeros(0, dtype=np.int64)
    while a.size:
        if a.min() < 41:
            below.append(("N3", int(a.min())))
        req["N3"].update(int(v) for v in np.unique(a[a <= 81]))
        st = a[a >= 82]
        if not st.size:
            break
        l1, l2 = (st - 1) // 2 + 1, (st - 2) // 2 + 1
        mins["N3_single"] = min(mins["N3_single"], int(l1.min()))
        mins["N3_rec"] = min(mins["N3_rec"], int(l2.min()))
        a = np.unique(l2)
    return req, mins, below


def requested_lengths(n):
    """Exact (Python int) length recursion for one n: the base files requested."""
    out = set()
    if n <= 108:
        return {("P", n)}
    while n >= 327:
        a = (n + 1) // 3
        while a >= 82:
            a //= 2
        out.add(("N3", a))
        n = -(-n // 3)
    out.add(("M3", n))
    return out


def fast_check(n, classes):
    """A second, differently written checker (progression slicing), used only to sweep the
    deviations of 4e over a range of n.  True iff the list is a cover of length n."""
    ms = [m for _, m in classes]
    if any(m < 2 for m in ms) or len(set(ms)) != len(ms):
        return False
    cnt = np.zeros(n + 1, dtype=np.int32)
    for a, m in classes:
        a0 = (a - 1) % m + 1
        if len(range(a0, n + 1, m)) < 2:
            return False
        cnt[a0::m] += 1
    return bool((cnt[1:] == 1).all())


def invalid_mutants(cons, n):
    """Variants of one M3 step that are wrong for a reason that does not depend on the data
    (the reason is given with each; sub-covers come from the correct construction)."""
    l1, l2 = lane_len(n, 3, 1), lane_len(n, 3, 2)
    N, M = cons.N3(l2), cons.M3(l1)
    out = {
        "G1 single class (1,3) instead of (3,3) [x = 3 lies in lane 3 and in no class]":
            [(1, 3)] + lift(N, 3, 2) + lift(M, 3, 1),
        "G2 single class dropped [x = 3 uncovered]": lift(N, 3, 2) + lift(M, 3, 1),
        "G3 single class (3,6) instead of (3,3) [x = 6 uncovered; 6 = 3*2 also repeats]": [(3, 6)] + lift(N, 3, 2) + lift(M, 3, 1),
        "G4 one lifted N3 class dropped [its >= 2 points uncovered]": [(3, 3)] + lift(N[1:], 3, 2) + lift(M, 3, 1),
        "G5 M3 cover lifted onto lane 2 as well [x = 1 uncovered]": [(3, 3)] + lift(N, 3, 2) + lift(M, 3, 2),
    }
    if l1 == l2:   # n not congruent to 1 mod 3: both recursive lanes have the same length
        out["G6 M3 cover on both recursive lanes (N3 not used) [identical modulus sets]"] = \
            [(3, 3)] + lift(M, 3, 2) + lift(M, 3, 1)
        out["G7 naive lift of the P cover on both lanes, section 10.4 [identical modulus sets]"] = \
            [(3, 3)] + lift(cons.P(l2), 3, 2) + lift(cons.P(l1), 3, 1)
    return out


def invalid_n3_mutants(cons, a):
    l2 = lane_len(a, 2, 2)
    N = cons.N3(l2)
    return {
        "G8 N3 step without (1,2) [odd points uncovered]": lift(N, 2, 2),
        "G9 N3 step with (2,2) instead of (1,2) [x = 1 uncovered]": [(2, 2)] + lift(N, 2, 2),
    }


def deviations(cons, n):
    """Plausible implementation slips whose output may or may not be a cover (recorded only)."""
    l1, l2 = lane_len(n, 3, 1), lane_len(n, 3, 2)
    N, M = cons.N3(l2), cons.M3(l1)
    return {
        "D1 M3 lane one point short (ell_1 - 1)": [(3, 3)] + lift(N, 3, 2) + lift(cons.M3(l1 - 1), 3, 1),
        "D2 M3 lane one point long (ell_1 + 1)": [(3, 3)] + lift(N, 3, 2) + lift(cons.M3(l1 + 1), 3, 1),
        "D3 N3 lane one point short (ell_2 - 1)": [(3, 3)] + lift(cons.N3(l2 - 1), 3, 2) + lift(M, 3, 1),
        "D4 N3 lane one point long (ell_2 + 1)": [(3, 3)] + lift(cons.N3(l2 + 1), 3, 2) + lift(M, 3, 1),
        "D5 recursive lanes swapped, lengths not swapped": [(3, 3)] + lift(N, 3, 1) + lift(M, 3, 2),
        "D6 lift off by one, A = r + q c": [(3, 3)] + [(2 + 3 * c, 3 * d) for c, d in N]
                                           + [(1 + 3 * c, 3 * d) for c, d in M],
    }


def part4(audit, disk, H_certs, cons_factory, X, nhuge, rng, all_files=True):
    out = {}
    # (4a) (H) itself: presence, strict parse, literal validity, manifest
    man = hashlib.sha256()
    missing, invalid = [], []
    for fam, n in H_SPEC:
        if (fam, n) not in disk:
            missing.append((fam, n))
            continue
        raw, parsed = disk[(fam, n)]
        man.update(f"{fam}/n{n:04d}.json:{hashlib.sha256(raw).hexdigest()}\n".encode())
        if isinstance(parsed, str):
            invalid.append((fam, n, parsed))
            continue
        fn, ff, C = parsed
        probs, _ = literal_check(n, C, fam, normalised=True)
        if fn != n or ff != fam or probs:
            invalid.append((fam, n, probs[:2]))
    audit.check("4a: all 351 (H) files exist", not missing and len(H_SPEC) == 351, missing)
    audit.check("4a: all 351 (H) files are valid (strict parse + literal check + family + normalised)",
                not invalid, invalid[:5])
    audit.check("4a: manifest SHA-256 of the (H) files equals section 11.2", man.hexdigest() == MANIFEST_SHA256,
                man.hexdigest())
    if all_files:
        bad_all = []
        for (fam, n), (raw, parsed) in sorted(disk.items()):
            if isinstance(parsed, str):
                bad_all.append((fam, n, parsed))
                continue
            probs, _ = literal_check(n, parsed[2], fam, normalised=True)
            if probs or parsed[0] != n or parsed[1] != fam:
                bad_all.append((fam, n, probs[:2]))
        audit.check(f"4a: all {len(disk)} certificate files on disk are valid for their family "
                    "(includes M3 98..107 of section 10.1)", not bad_all, bad_all[:5])
    out["4a_manifest"] = man.hexdigest()

    # (4b) case-split closure over [17, X]
    t = time.time()
    req, mins, below = closure(X)
    allreq = {(f, v) for f in req for v in req[f]}
    outside = sorted(k for k in allreq if k not in set(H_SPEC))
    absent = sorted(k for k in allreq if k not in disk)
    audit.check(f"4b: for every n in [17, {X}] the case split requests only (H) files", not outside, outside[:10])
    audit.check(f"4b: every file requested for n in [17, {X}] exists on disk", not absent, absent[:10])
    audit.check("4b: the recursion never reaches a length below 41 (N3) or 109 (M3)", not below, below)
    audit.check("4b: smallest single-class lane lengths are 41 (N3 step) and 109 (M3 step), never 0/1/2",
                mins["N3_single"] >= 41 and mins["M3_single"] >= 109, mins)
    unused = sorted(k for k in H_SPEC if k not in allreq)
    out["4b"] = {"X": X, "requested": {f: len(v) for f, v in req.items()}, "mins": mins,
                 "H_files_never_requested": [f"{f}/{v}" for f, v in unused], "seconds": round(time.time() - t, 1)}

    # cross-check the vectorised closure against the exact per-n recursion on a sample
    cons = cons_factory(H_certs)
    samp = [rng.randint(17, X) for _ in range(2000)] + list(range(17, 3000))
    mism = [n for n in samp if not requested_lengths(n) <= allreq]
    exact_vs_builder = []
    for n in samp[:300] + list(range(17, 1200)):
        c2 = cons_factory(H_certs)
        c2.P(n)
        if set(c2.requests) != requested_lengths(n):
            exact_vs_builder.append(n)
    audit.check("4b: exact per-n recursion requests agree with the builder and lie in the closure",
                not mism and not exact_vs_builder, (mism[:5], exact_vs_builder[:5]))

    # (4c) huge n up to 10^100
    huge_bad = []
    for _ in range(nhuge):
        n = rng.randint(10 ** 6, 10 ** rng.randint(7, 100))
        r = requested_lengths(n)
        if any(not H_RANGES[f][0] <= v <= H_RANGES[f][1] or (f, v) not in disk for f, v in r):
            huge_bad.append(n)
    audit.check(f"4c: {nhuge} random n up to 10**100 request only (H) files that exist", not huge_bad, huge_bad[:3])

    # (4d) a lowered step threshold would request a missing certificate (the thresholds matter)
    low = cons_factory(H_certs, n3_step_from=81)
    try:
        low.N3(81)
        low_msg = None
    except RecursionGap as e:
        low_msg = str(e)
    audit.check("4d: applying the N3 step already at a = 81 requests N3(40), which neither (H) nor the "
                "disk supplies", low_msg is not None and "40" in low_msg and ("N3", 40) not in disk, low_msg)
    out["4d"] = low_msg

    # (4e) mutation tests.  G*: wrong for a data-independent reason, so the checker MUST reject.
    #      D*: plausible slips; recorded only, because some of them happen to give valid covers.
    mut_rows, not_rejected = {}, []
    sample_n = [1000, 1001, 1002, 4321, 12346, 99998]   # residues 1, 2, 0 mod 3 all present
    for n in sample_n:
        for name, C in invalid_mutants(cons, n).items():
            probs, _ = literal_check(n, C, "M3")
            mut_rows.setdefault(name, {})[n] = probs[0][:70] if probs else "ACCEPTED"
            if not probs:
                not_rejected.append((name, n))
    for a in (82, 83, 163, 164, 1000, 77777):
        for name, C in invalid_n3_mutants(cons, a).items():
            probs, _ = literal_check(a, C, "N3")
            mut_rows.setdefault(name, {})[a] = probs[0][:70] if probs else "ACCEPTED"
            if not probs:
                not_rejected.append((name, a))
    audit.check("4e: every data-independently wrong variant (G1-G9) is rejected by the literal checker",
                not not_rejected, not_rejected)
    dev_rows = {}
    for n in sample_n:
        for name, C in deviations(cons, n).items():
            probs, _ = literal_check(n, C, "M3")
            dev_rows.setdefault(name, {})[n] = probs[0][:70] if probs else "ACCEPTED (valid cover)"
            if fast_check(n, C) != (not probs):
                not_rejected.append(("fast_check disagrees with literal_check", name, n))
    sweep = {}
    for n in range(330, 3001):      # ell_1 - 1 >= 109 needs n >= 330
        for name, C in deviations(cons, n).items():
            sweep.setdefault(name, 0)
            sweep[name] += fast_check(n, C)
    audit.check("4e: the second checker (progression slicing) agrees with the literal checker on every "
                "deviation at the sample lengths", not any(x[0].startswith("fast") for x in not_rejected), None)
    naive_dup = sum(1 for n in range(327, 3001)
                    if len({m for _, m in lift(cons.P(lane_len(n, 3, 2)), 3, 2)}
                           & {m for _, m in lift(cons.P(lane_len(n, 3, 1)), 3, 1)}) > 0)
    same_n3 = sum(1 for k in range(41, 5001) if sorted(cons.N3(2 * k)) == sorted(cons.N3(2 * k + 1)))
    audit.check("4e: N3(2k) and N3(2k+1) are the same class set for every 41 <= k <= 5000 (why D3 can pass)",
                same_n3 == 5000 - 40, same_n3)
    out["4e"] = {"invalid_verdicts": mut_rows, "deviation_verdicts": dev_rows,
                 "deviation_valid_counts_n_330_3000_of_2671": sweep,
                 "naive_P_lift_collisions_n_327_3000_of_2674": naive_dup}

    # (4f) section 9 numerical side claims
    cons = cons_factory(H_certs)
    got = {}
    for n, want in SEC9_CLASS_COUNTS.items():
        got[str(n) if n < 10 ** 12 else f"10^{len(str(n)) - 1}"] = (len(cons.P(n)), want)
    audit.check("4f: class counts of section 9 / 11.3 (61, 122, 184, 255, 495, 1599, 37722; 264, 328)",
                all(g == w for g, w in got.values()), got)
    cnt = {}

    def cN(a):
        if a <= 81:
            return len(H_certs[("N3", a)])
        if a not in cnt:
            cnt[a] = 1 + cN(a // 2)
        return cnt[a]

    cM = {}
    for n in range(109, 100001):
        cM[n] = len(H_certs[("M3", n)]) if n <= 326 else 1 + cN((n + 1) // 3) + cM[-(-n // 3)]
    best = max((len(H_certs[("P", n)]) if n <= 108 else cM[n], n) for n in range(17, 100001))
    bN = max((len(H_certs[("N3", a)]), a) for a in range(41, 82))
    bM = max((len(H_certs[("M3", n)]), n) for n in range(109, 327))
    bP = max((len(H_certs[("P", n)]), n) for n in range(17, 109))
    audit.check("4f: largest constructed P cover for 17 <= n <= 10^5 has 193 classes at n = 75816",
                best == (193, 75816), best)
    audit.check("4f: beta_N = 29 (a = 78), beta_M = 58 (n = 322), direct P certificates <= 42 classes (n = 105)",
                bN == (29, 78) and bM == (58, 322) and bP == (42, 105), {"N3": bN, "M3": bM, "P": bP})
    out["4f"] = {"class_counts": got, "max_P_17_1e5": best, "beta": {"N3": bN, "M3": bM, "P": bP}}
    return out


# ---------------------------------------------------------------------------------------
def run_audit(quick=False):
    audit = Audit()
    rng = random.Random(SEED + 1)
    t0 = time.time()
    disk = scan_disk()
    H_certs = {}
    for key in H_SPEC:
        if key in disk and not isinstance(disk[key][1], str):
            H_certs[key] = tuple(disk[key][1][2])

    def cons_factory(certs, **kw):
        return ProofConstruction(certs, **kw)

    lim = dict(nenum=22, nrand=12, limit=10 ** 5, nall=400, X=10 ** 6, nhuge=200) if quick else \
        dict(nenum=24, nrand=60, limit=10 ** 6, nall=1000, X=10 ** 7, nhuge=2000)
    summary = {"repo": str(REPO), "quick": quick, "limits": lim, "files_on_disk": len(disk)}
    t = time.time()
    summary["part1"] = part1(audit, disk if not quick else {k: disk[k] for k in H_SPEC if k in disk}, lim["nenum"])
    summary["part1"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part2"] = part2(audit, disk, H_certs, cons_factory, rng)
    summary["part2"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part3"] = part3(audit, H_certs, cons_factory, lim["nrand"], lim["limit"], lim["nall"])
    summary["part3"]["seconds"] = round(time.time() - t, 1)
    t = time.time()
    summary["part4"] = part4(audit, disk, H_certs, cons_factory, lim["X"], lim["nhuge"], rng, all_files=not quick)
    summary["part4"]["seconds"] = round(time.time() - t, 1)
    summary["checks"] = len(audit.checks)
    summary["failed"] = audit.failures()
    summary["all_checks"] = [("PASS " if c["ok"] else "FAIL ") + c["check"] for c in audit.checks]
    summary["seconds"] = round(time.time() - t0, 1)
    return summary, audit


class AuditHiddenTest(unittest.TestCase):
    def test_quick_audit(self):
        summary, audit = run_audit(quick=True)
        self.assertEqual(audit.failures(), [])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true", help="reduced limits")
    ap.add_argument("--json", default=None, help="write the JSON summary to this file")
    args = ap.parse_args()
    summary, audit = run_audit(quick=args.quick)
    text = json.dumps(summary, indent=1, default=str)
    if args.json:
        Path(args.json).write_text(text + "\n")
    print(json.dumps({k: summary[k] for k in ("quick", "limits", "checks", "seconds")}, default=str))
    for line in summary["all_checks"]:
        print(line)
    print(f"{len(audit.checks)} checks, {len(audit.failures())} failed", file=sys.stderr)
    sys.exit(0 if not audit.failures() else 1)


if __name__ == "__main__":
    main()
