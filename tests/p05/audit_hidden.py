#!/usr/bin/env python3
"""Audit A5 of research/P05_PROOF.md (second run): hidden assumptions, falsification mindset.

Companion of research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md.  The subject is the candidate theorem P05
(MathOverflow Q2): for every n >= 17 there is an IRDCS of length n whose moduli are all >= 3, and for
every n >= 109 there is one whose moduli are all divisible by 3.  The proof draft is conditional on the
finite hypothesis (H) (351 certificate files).  Nothing here is 'SOLVED'.

Independence.  Everything below was written from the text of research/P05_PROOF.md (sections 1, 2, 4,
5, 6-9) and the certificate files alone.  Nothing under src/p05 or verifiers/ is imported or read, and no
scratch script of the proof writer, R2, R3, A1-A4 or of the first A5 run is reused.  The only other data
read are the fixture files tests/p05/data/* with their manifest (check 4f, a sanity test of this script's
own parser and checker).  The construction paths are given ONLY the 351 files of (H).

Parts (numbered as in the audit request):
  (1) 'incongruent': a residue class of Z determines its modulus (so distinct moduli give distinct
      classes of Z), and two classes are congruent under an isometry x -> +-x + t of Z iff their moduli
      are equal; complete enumeration of all covers of length n <= 24 evaluated under the readings of
      the report (distinct moduli; pairwise disjoint in Z; distinct residues in [0, m-1]; moduli allowed
      to repeat; and the readings that are automatic); a pruned exhaustive search for covers pairwise
      disjoint in Z (n <= 44); the OEIS/MPS length-11 example; every certificate file and every
      constructed cover evaluated under each reading.
  (2) degenerate cases: certificate hygiene (types, normalisation, a + m <= n), lane lengths for
      0 <= n <= 3000 including lanes of length 0/1, lifting non-normalised residues, construction from
      shifted base residues, the smallest lanes the fixed rule ever uses, the empty cover (n <= 0),
      2-hit classes, moduli versus n.
  (3) adversarial construction check: 60 random n in [17, 10^6] (seed SEED) plus 178 boundary n, built
      by three independent paths of the proof's fixed rule
        A  recursion with explicit lifts (r + q(c-1), qd), hypotheses asserted at the point of use;
        B  owner map x -> modulus assembled with numpy lane slices (lane lengths counted, not computed);
        C  the unrolled closed forms of section 9;
      and checked by a literal checker: (x - a) mod m for every x in [n] and every class, pure Python
      O(n r) for n <= 5000, the same predicate on buckets of x (numpy) otherwise; cross-checked by a
      progression-slicing checker.  Full sweeps: literal for every n in [17, 1000], paths A/B and
      slicing for every n in [17, 20000].
  (4) counterexample hunt: (H) itself (strict parse, headers, manifest SHA-256, literal check with the
      family predicate); all 622 certificate files; the base files requested by the case split for
      every n in [17, 10^7] (vectorised closure, cross-checked per n) and for random n up to 10^100;
      negative controls (mutants that must be rejected); agreement with the verifier fixtures; 'slips'
      of the rule that still give valid covers; the side claims of section 9 (class counts, Prop. 9.1).

Usage:
  python3 tests/p05/audit_hidden.py                  # full audit (about 2 minutes, one core)
  python3 tests/p05/audit_hidden.py --quick          # reduced limits (about 6 seconds)
  python3 tests/p05/audit_hidden.py --json OUT.json  # also write the JSON summary
  python3 -m unittest discover -s tests/p05 -p audit_hidden.py   # runs --quick as one unittest
Exit status 0 iff every check passes.
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
import unittest
from math import gcd

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("P05_REPO") or os.path.normpath(os.path.join(HERE, "..", ".."))
BASE_DIR = os.path.join(REPO, "results", "P05", "base")

N3_LO, N3_HI = 41, 81        # (H): N3 bases 41..81   (Theorem A, step a >= 82)
M3_LO, M3_HI = 109, 326      # (H): M3 bases 109..326 (Theorem B, step n >= 327)
P_LO, P_HI = 17, 108         # (H): P bases 17..108   (Main Theorem)
H_LIST = ([("N3", a) for a in range(N3_LO, N3_HI + 1)] + [("M3", n) for n in range(M3_LO, M3_HI + 1)]
          + [("P", n) for n in range(P_LO, P_HI + 1)])
MANIFEST_SHA256 = "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b"   # proof, section 11.2
SEED = 520260924
PY_LITERAL_MAX = 5000        # literal checker: pure Python O(n r) up to here, numpy buckets above

# Cover counts under the proof's definition (distinct moduli), n <= 24:
# verifiers/P05_VERIFIERS.md, row M = 2, and row M = 3 (every modulus >= 3).
EXPECTED_COUNTS = {11: (2, 2), 17: (4, 4), 18: (6, 6), 19: (18, 18), 20: (14, 14), 21: (26, 24),
                   22: (84, 80), 23: (88, 86), 24: (46, 46)}
# OEIS A123298 example of length 11 (moduli by position), quoted in research/P05_M3_THEOREM.md.
OEIS_11 = [6, 9, 3, 4, 5, 3, 6, 4, 3, 5, 9]


# ------------------------------------------------------------------------------------------------
# bookkeeping
# ------------------------------------------------------------------------------------------------
class Report:
    def __init__(self, verbose=True):
        self.checks = []
        self.facts = {}
        self.verbose = verbose
        self.t0 = time.time()

    def check(self, cid, ok, **detail):
        ok = bool(ok)
        self.checks.append({"id": cid, "ok": ok, **detail})
        if self.verbose:
            d = json.dumps(detail, default=str)
            print(f"[{'PASS' if ok else 'FAIL'}] {cid} ({time.time() - self.t0:.1f}s) {d[:400]}", flush=True)
        return ok

    def fact(self, key, value):
        self.facts[key] = value
        if self.verbose:
            print(f"   fact {key}: {json.dumps(value, default=str)[:400]}", flush=True)

    def failed(self):
        return [c["id"] for c in self.checks if not c["ok"]]


def is_int(v):
    return type(v) is int          # rejects bool (a subclass of int) and float


# ------------------------------------------------------------------------------------------------
# strict certificate loading
# ------------------------------------------------------------------------------------------------
class CertError(ValueError):
    pass


def _pairs_no_dup(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise CertError(f"duplicate key {k!r}")
        d[k] = v
    return d


def _reject_constant(tok):
    raise CertError(f"non-finite constant {tok}")


class FloatToken(str):
    """A JSON number with a fraction or exponent.  Allowed in free-form metadata, but it is not an
    integer, so it is rejected wherever n, a residue or a modulus is expected."""


def _float_token(tok):
    return FloatToken(tok)


def parse_cert_bytes(raw, require_family=True):
    """Strict parse: UTF-8 without BOM, no duplicate keys (at any depth), no NaN/Infinity; n, residues
    and moduli must be JSON integers written without fraction or exponent (not true/false, not 17e0 or
    17.0).  Every failure raises CertError."""
    if raw.startswith(b"\xef\xbb\xbf"):
        raise CertError("byte order mark")
    try:
        d = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs_no_dup,
                       parse_constant=_reject_constant, parse_float=_float_token)
    except CertError:
        raise
    except (ValueError, UnicodeDecodeError, RecursionError) as e:
        raise CertError(f"{type(e).__name__}: {e}")
    if not isinstance(d, dict):
        raise CertError("top level is not an object")
    for k in ("n", "classes") + (("family",) if require_family else ()):
        if k not in d:
            raise CertError(f"missing key {k}")
    if not is_int(d["n"]):
        raise CertError("n is not an integer")
    if require_family and d["family"] not in ("P", "N3", "M3"):
        raise CertError("unknown family")
    if not isinstance(d["classes"], list):
        raise CertError("classes is not a list")
    cls = []
    for c in d["classes"]:
        if not (isinstance(c, list) and len(c) == 2 and is_int(c[0]) and is_int(c[1])):
            raise CertError(f"bad class {c!r}")
        cls.append((c[0], c[1]))
    return {"n": d["n"], "family": d.get("family"), "classes": tuple(cls), "min_hits": d.get("min_hits")}


def load_all_certs():
    """Every results/P05/base/{N3,M3,P}/nNNNN.json.  Returns (certs, raw_bytes, problems)."""
    certs, raws, probs = {}, {}, []
    for fam in ("N3", "M3", "P"):
        d = os.path.join(BASE_DIR, fam)
        for name in sorted(os.listdir(d)):
            if not name.endswith(".json"):
                continue
            path = os.path.join(d, name)
            raw = open(path, "rb").read()
            try:
                c = parse_cert_bytes(raw)
            except CertError as e:
                probs.append((fam, name, f"parse: {e}"))
                continue
            if name != f"n{c['n']:04d}.json":
                probs.append((fam, name, "file name does not match n"))
            if c["family"] != fam:
                probs.append((fam, name, "family field does not match directory"))
            certs[(fam, c["n"])] = c
            raws[(fam, c["n"])] = raw
    return certs, raws, probs


def manifest_sha256(raws):
    h = hashlib.sha256()
    for fam, n in H_LIST:
        h.update(f"{fam}/n{n:04d}.json:{hashlib.sha256(raws[(fam, n)]).hexdigest()}\n".encode())
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------
# checkers
# ------------------------------------------------------------------------------------------------
def fam_pred(fam, m):
    if fam == "P":
        return m >= 3
    if fam == "N3":
        return m % 3 != 0
    if fam == "M3":
        return m % 3 == 0
    raise KeyError(fam)


def structure_problems(C, fam=None, normalised=True):
    """(C1), m >= 2, integer types, normalisation 1 <= a <= m, family predicate."""
    probs = []
    for a, m in C:
        if not (is_int(a) and is_int(m)):
            probs.append(f"non-integer class {(a, m)!r}")
            continue
        if m < 2:
            probs.append(f"modulus < 2 in {(a, m)}")
            continue
        if normalised and not 1 <= a <= m:
            probs.append(f"class {(a, m)} not normalised")
        if fam is not None and not fam_pred(fam, m):
            probs.append(f"family {fam} violated by modulus {m}")
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms):
        probs.append("repeated modulus")
    return probs


def literal_py(n, C):
    """(C2) and (C3) by the definition, pure Python, O(n r): for every x in [n] and every class,
    test (x - a) mod m == 0.  Residues need not be normalised.  Returns (problems, hits)."""
    if any((not is_int(m)) or m < 2 for _, m in C):
        return ["modulus < 2 (literal check not evaluated)"], None
    hits = [0] * len(C)
    bad = []
    CC = list(enumerate(C))
    for x in range(1, n + 1):
        k = 0
        for i, (a, m) in CC:
            if (x - a) % m == 0:
                k += 1
                hits[i] += 1
        if k != 1:
            bad.append((x, k))
    probs = []
    if bad:
        probs.append(f"{len(bad)} points of [n] not covered exactly once, first {bad[:3]}")
    low = [(C[i], h) for i, h in enumerate(hits) if h < 2]
    if low:
        probs.append(f"{len(low)} classes with fewer than 2 hits, first {low[:3]}")
    return probs, hits


def literal_np(n, C, cells=1 << 21):
    """The same predicate as literal_py, evaluated for every (x, class) pair on buckets of consecutive
    x with numpy: a bucket is an r x B matrix of (x - a) mod m == 0."""
    if any((not is_int(m)) or m < 2 for _, m in C):
        return ["modulus < 2 (literal check not evaluated)"], None
    if any(m > n for _, m in C):                  # at most one point of [n] in such a class
        return [f"class with modulus > n has fewer than 2 hits: {[c for c in C if c[1] > n][:3]}"], None
    r = len(C)
    # (x - a) mod m == 0 iff (x - a0) mod m == 0 for a0 = a mod m (exact, Python ints), so int64 is safe
    A = np.array([a % m for a, m in C], dtype=np.int64)[:, None]
    M = np.array([m for _, m in C], dtype=np.int64)[:, None]
    B = max(1024, cells // max(r, 1))
    hits = np.zeros(r, dtype=np.int64)
    nbad, first = 0, []
    for lo in range(1, n + 1, B):
        xs = np.arange(lo, min(n, lo + B - 1) + 1, dtype=np.int64)[None, :]
        H = (xs - A) % M == 0
        cnt = H.sum(axis=0)
        hits += H.sum(axis=1)
        badidx = np.flatnonzero(cnt != 1)
        if badidx.size:
            nbad += int(badidx.size)
            if len(first) < 3:
                first += [(int(xs[0, i]), int(cnt[i])) for i in badidx[:3 - len(first)]]
    probs = []
    if nbad:
        probs.append(f"{nbad} points of [n] not covered exactly once, first {first}")
    low = np.flatnonzero(hits < 2)
    if low.size:
        probs.append(f"{low.size} classes with fewer than 2 hits, first {[C[i] for i in low[:3]]}")
    return probs, [int(h) for h in hits]


def literal_check(n, C, fam=None, normalised=True):
    """Full literal check of the section 1 definition (plus family predicate / normalisation)."""
    probs = structure_problems(C, fam, normalised)
    if any("modulus < 2" in p or "non-integer" in p for p in probs):
        return probs, None, "none"
    if n <= PY_LITERAL_MAX:
        p2, hits = literal_py(n, C)
        how = "python"
    else:
        p2, hits = literal_np(n, C)
        how = "numpy-buckets"
    return probs + p2, hits, how


def slice_check(n, C):
    """A differently written checker: normalise each residue into [1, m], then add 1 along the
    progression a, a + m, ... with a numpy slice.  Returns a list of problems."""
    probs = []
    if any(m < 2 for _, m in C):
        return ["modulus < 2"]
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms):
        probs.append("repeated modulus")
    cnt = np.zeros(n + 1, dtype=np.int32)
    for a, m in C:
        a0 = (a - 1) % m + 1
        cnt[a0::m] += 1
        if len(range(a0, n + 1, m)) < 2:
            probs.append(f"class {(a, m)} has < 2 hits")
    if not (cnt[1:] == 1).all():
        probs.append("not an exact cover")
    return probs


def definition_holds(n, C, fam=None):
    """The section 1 definition evaluated literally for ANY integer n ([n] = {1..n}, empty if n <= 0):
    (C1) distinct moduli, (C2) every x in [n] in exactly one class, (C3) every class >= 2 hits in [n],
    plus m >= 2 and the family predicate for every class."""
    if any(m < 2 or (fam is not None and not fam_pred(fam, m)) for _, m in C):
        return False
    c1 = len({m for _, m in C}) == len(C)
    c2 = all(sum(1 for a, m in C if (x - a) % m == 0) == 1 for x in range(1, n + 1))
    c3 = all(sum(1 for x in range(1, n + 1) if (x - a) % m == 0) >= 2 for a, m in C)
    return c1 and c2 and c3


def normalise(C):
    return tuple(((a - 1) % m + 1, m) for a, m in C)


# ------------------------------------------------------------------------------------------------
# path A: the fixed rule of sections 6-8, with explicit lifts
# ------------------------------------------------------------------------------------------------
def ell(n, q, r):
    """Section 2: lane length l_r(n, q) = floor((n - r)/q) + 1."""
    return (n - r) // q + 1


def lift(C, q, r):
    """Section 2: lift_{q,r}(C) = {(r + q(c - 1), q d)}."""
    return tuple((r + q * (c - 1), q * d) for c, d in C)


class MissingBase(KeyError):
    pass


class BelowThreshold(ValueError):
    pass


class PathA:
    """Theorem A (Prop. 4.1 with r = 2, r_s = 1; bases 41..81), Theorem B (Prop. 4.2 with r_v = 1,
    r_i = 2, r_s = 3; bases 109..326), Main Theorem (P bases 17..108, M3 for n >= 109).
    Records the base files requested and the smallest lane lengths used by any step."""

    def __init__(self, certs, memo_len_max=400000):
        self.certs = certs
        self.requested = set()
        self.min_lane = {"N3.single": math.inf, "N3.rec": math.inf,
                         "M3.single": math.inf, "M3.N3lane": math.inf, "M3.M3lane": math.inf}
        self.memo_len_max = memo_len_max
        self._n3, self._m3 = {}, {}

    def base(self, fam, n):
        self.requested.add((fam, n))
        c = self.certs.get((fam, n))
        if c is None:
            raise MissingBase((fam, n))
        return c["classes"]

    def N3(self, a):
        if a in self._n3:
            return self._n3[a]
        if a < N3_LO:
            raise BelowThreshold(("N3", a))
        if a <= N3_HI:
            C = self.base("N3", a)
        else:
            l1, l2 = ell(a, 2, 1), ell(a, 2, 2)
            assert l1 >= 2 and N3_LO <= l2 < a, ("Theorem A step hypotheses", a, l1, l2)
            self.min_lane["N3.single"] = min(self.min_lane["N3.single"], l1)
            self.min_lane["N3.rec"] = min(self.min_lane["N3.rec"], l2)
            C = ((1, 2),) + lift(self.N3(l2), 2, 2)
        if a <= self.memo_len_max:
            self._n3[a] = C
        return C

    def M3(self, n):
        if n in self._m3:
            return self._m3[n]
        if n < M3_LO:
            raise BelowThreshold(("M3", n))
        if n <= M3_HI:
            C = self.base("M3", n)
        else:
            l1, l2, l3 = ell(n, 3, 1), ell(n, 3, 2), ell(n, 3, 3)
            assert l3 >= 2 and l2 >= N3_LO and M3_LO <= l1 < n, ("Theorem B step hypotheses", n, l1, l2, l3)
            self.min_lane["M3.single"] = min(self.min_lane["M3.single"], l3)
            self.min_lane["M3.N3lane"] = min(self.min_lane["M3.N3lane"], l2)
            self.min_lane["M3.M3lane"] = min(self.min_lane["M3.M3lane"], l1)
            C = ((3, 3),) + lift(self.N3(l2), 3, 2) + lift(self.M3(l1), 3, 1)
        if n <= self.memo_len_max:
            self._m3[n] = C
        return C

    def P(self, n):
        if n < P_LO:
            raise BelowThreshold(("P", n))
        if n <= P_HI:
            return self.base("P", n)
        return self.M3(n)


def expected_family(n):
    return "P" if n <= P_HI else "M3"


# ------------------------------------------------------------------------------------------------
# path B: owner map x -> modulus, assembled lane by lane (numpy slices, counted lane lengths)
# ------------------------------------------------------------------------------------------------
class PathB:
    def __init__(self, certs):
        self.certs = certs
        self._base = {}

    def base_owner(self, fam, n):
        key = (fam, n)
        if key not in self._base:
            C = self.certs[key]["classes"]
            xs = np.arange(1, n + 1, dtype=np.int64)
            own = np.zeros(n, dtype=np.int64)
            cnt = np.zeros(n, dtype=np.int64)
            for a, m in C:
                h = (xs - a) % m == 0
                own[h] = m
                cnt += h
            if not (cnt == 1).all():
                raise AssertionError(("base certificate is not exact", key))
            own.setflags(write=False)
            self._base[key] = own
        return self._base[key]

    def N3(self, a):
        if a <= N3_HI:
            return self.base_owner("N3", a)
        own = np.empty(a, dtype=np.int64)
        own[0::2] = 2                                  # x = 1, 3, 5, ...: the class (1, 2)
        own[1::2] = 2 * self.N3(own[1::2].size)        # x = 2, 4, ...: doubled N3 cover of the lane
        return own

    def M3(self, n):
        if n <= M3_HI:
            return self.base_owner("M3", n)
        own = np.empty(n, dtype=np.int64)
        own[2::3] = 3                                  # x = 3, 6, 9, ...: the class (3, 3)
        own[1::3] = 3 * self.N3(own[1::3].size)        # x = 2, 5, 8, ...: N3 lane
        own[0::3] = 3 * self.M3(own[0::3].size)        # x = 1, 4, 7, ...: M3 lane
        return own

    def P(self, n):
        return self.base_owner("P", n) if n <= P_HI else self.M3(n)


def classes_from_owner(own):
    """Read the classes off an owner map: for each modulus m, its positions must be exactly the
    progression a, a + m, ... <= n with a = least position <= m, and there must be >= 2 of them."""
    n = own.size
    order = np.argsort(own, kind="stable")
    vals = own[order]
    cuts = np.flatnonzero(np.diff(vals)) + 1
    starts = np.r_[0, cuts]
    groups = np.split(order + 1, cuts)
    classes, probs = [], []
    for s, pos in zip(starts, groups):
        m = int(vals[s])
        a = int(pos[0])
        if m < 2:
            probs.append(f"modulus {m}")
            continue
        exp = np.arange(a, n + 1, m)
        if not (a <= m and pos.size == exp.size and (pos == exp).all()):
            probs.append(f"positions of modulus {m} are not one full class")
        if pos.size < 2:
            probs.append(f"modulus {m} has < 2 points")
        classes.append((a, m))
    return classes, probs


# ------------------------------------------------------------------------------------------------
# path C: the closed forms of section 9
# ------------------------------------------------------------------------------------------------
def n3_closed(certs, a):
    if a <= N3_HI:
        return set(certs[("N3", a)]["classes"])
    j = 1
    while (a >> j) > N3_HI:          # least j >= 1 with floor(a / 2^j) <= 81
        j += 1
    out = {(2 ** (i - 1), 2 ** i) for i in range(1, j + 1)}
    out |= {(2 ** j * c, 2 ** j * d) for c, d in certs[("N3", a >> j)]["classes"]}
    return out


def m3_closed(certs, n):
    def ceil_div(u, v):
        return -(-u // v)
    J = 0
    while ceil_div(n, 3 ** J) > M3_HI:           # n_J = ceil(n / 3^J) <= 326
        J += 1
    out = set()
    for i in range(J):
        ni = ceil_div(n, 3 ** i)
        level = {(3, 3)} | {(3 * c - 1, 3 * d) for c, d in n3_closed(certs, (ni + 1) // 3)}
        out |= {(3 ** i * (A - 1) + 1, 3 ** i * M) for A, M in level}
    nJ = ceil_div(n, 3 ** J)
    out |= {(3 ** J * (A - 1) + 1, 3 ** J * M) for A, M in certs[("M3", nJ)]["classes"]}
    return out


def p_closed(certs, n):
    return set(certs[("P", n)]["classes"]) if n <= P_HI else m3_closed(certs, n)


# ------------------------------------------------------------------------------------------------
# class counts without materialising covers (exact integers, any size)
# ------------------------------------------------------------------------------------------------
class Counts:
    def __init__(self, certs):
        self.bN = {a: len(certs[("N3", a)]["classes"]) for a in range(N3_LO, N3_HI + 1)}
        self.bM = {n: len(certs[("M3", n)]["classes"]) for n in range(M3_LO, M3_HI + 1)}
        self.bP = {n: len(certs[("P", n)]["classes"]) for n in range(P_LO, P_HI + 1)}

    @staticmethod
    def n3_chain(a):
        """(j, a_j): number of doubling steps and the N3 base length reached."""
        j = 0
        while a > N3_HI:
            a >>= 1
            j += 1
        return j, a

    def cN(self, a):
        j, b = self.n3_chain(a)
        return j + self.bN[b]

    def m3_walk(self, n):
        """Exact recursion of Theorem B: (class count, requested bases, lane minima)."""
        total, req = 0, set()
        mins = [math.inf] * 5
        while n > M3_HI:
            l1, l2, l3 = -(-n // 3), (n + 1) // 3, n // 3
            mins[0], mins[1], mins[2] = min(mins[0], l3), min(mins[1], l2), min(mins[2], l1)
            j, b = self.n3_chain(l2)
            if j:
                # N3 steps performed at lengths l2, l2>>1, ..., each with lanes ceil(a/2), floor(a/2)
                last = l2 >> (j - 1)
                mins[3] = min(mins[3], (last + 1) // 2)
                mins[4] = min(mins[4], last // 2)
            req.add(("N3", b))
            total += 1 + j + self.bN[b]
            n = l1
        req.add(("M3", n))
        return total + self.bM[n], req, mins

    def cM(self, n):
        return self.m3_walk(n)[0]

    def cP(self, n):
        return self.bP[n] if n <= P_HI else self.cM(n)


# ------------------------------------------------------------------------------------------------
# part 1: 'incongruent'
# ------------------------------------------------------------------------------------------------
def enumerate_covers(n, distinct=True, zdisjoint=False):
    """All covers of [1, n] by normalised classes (m >= 2, exact, >= 2 hits).  Branch on the least
    uncovered x: every smaller point is already covered by another class, so x is the least element
    of its class in [n]; hence x <= m (else x - m >= 1 would be in the class) and x + m <= n (two
    hits).  distinct=False drops (C1); zdisjoint=True also requires pairwise disjointness in Z
    (checked for every new class against every chosen class, which is exactly pairwise disjointness)."""
    full = (1 << n) - 1
    masks = {}
    for x in range(1, n + 1):
        for m in range(max(2, x), n - x + 1):
            b = 0
            for y in range(x, n + 1, m):
                b |= 1 << (y - 1)
            masks[(x, m)] = b
    out, chosen = [], []

    def rec(cov, used):
        if cov == full:
            out.append(tuple(chosen))
            return
        x = ((~cov) & (cov + 1)).bit_length()
        for m in range(max(2, x), n - x + 1):
            if distinct and (used >> m) & 1:
                continue
            b = masks[(x, m)]
            if b & cov:
                continue
            if zdisjoint and any((x - a) % gcd(m, k) == 0 for a, k in chosen):
                continue
            chosen.append((x, m))
            rec(cov | b, used | (1 << m))
            chosen.pop()

    if n >= 1:
        rec(0, 0)
    return out


def meet_in_Z(c1, c2):
    (a, m), (b, k) = c1, c2
    return (a - b) % gcd(m, k) == 0          # CRT: a + mZ and b + kZ intersect iff gcd | a - b


def contained_in_Z(c1, c2):
    (a, m), (b, k) = c1, c2
    return m % k == 0 and (a - b) % k == 0    # a + mZ subset of b + kZ iff k | m and a = b mod k


def readings_profile(C):
    """Evaluate one class set under the readings of 'incongruent' (section 2 of the report)."""
    C = list(C)
    pairs = [(C[i], C[j]) for i in range(len(C)) for j in range(i + 1, len(C))]
    ms = [m for _, m in C]
    norm = [(a - 1) % m + 1 for a, m in C]
    lnr = [a % m for a, m in C]
    return {
        "distinct_moduli": len(set(ms)) == len(ms),
        "z_meeting_pairs": sum(1 for p, q in pairs if meet_in_Z(p, q)),
        "z_containments": sum(1 for p, q in pairs if contained_in_Z(p, q) or contained_in_Z(q, p)),
        "equal_classes": sum(1 for (a, m), (b, k) in pairs if m == k and (a - b) % m == 0),
        "repeated_normalised_residues": len(norm) - len(set(norm)),
        "residue0_classes": sum(1 for v in lnr if v == 0),
        "repeated_lnr": len(lnr) - len(set(lnr)),
    }


def part1(R, certs, cfg, sample_covers):
    # 1a: a residue class of Z determines its modulus (Lemma I.1), brute force on a full period
    M0 = cfg["lemma_m"]
    npairs, bad = 0, []
    for m in range(1, M0 + 1):
        for k in range(1, M0 + 1):
            L = m * k // gcd(m, k)
            for a in range(m):
                S = frozenset(x for x in range(L) if x % m == a)
                for b in range(k):
                    T = frozenset(x for x in range(L) if x % k == b)
                    npairs += 1
                    if (S == T) != (m == k and a == b):
                        bad.append((a, m, b, k))
    R.check("1a.class_determines_modulus", not bad, pairs=npairs, m_max=M0, bad=bad[:3])

    # 1b: isometries x -> s x + t of Z map a + mZ onto a class of the same modulus, and any two
    #     classes of equal modulus are translates.  So 'congruent' residue classes = equal moduli.
    bad = []
    tests = 0
    for m in range(1, 13):
        for a in range(m):
            for s in (1, -1):
                for t in range(-13, 14):
                    img = sorted({s * x + t for x in range(a - 5 * m, a + 6 * m, m)})
                    diffs = {v - u for u, v in zip(img, img[1:])}
                    tests += 1
                    if diffs != {m} or any((y - (s * a + t)) % m for y in img):
                        bad.append((a, m, s, t))
            for b in range(m):
                if any(((x + (b - a)) - b) % m for x in range(a, a + 5 * m, m)):
                    bad.append(("translate", a, b, m))
    R.check("1b.isometry_classes_equal_moduli", not bad, tests=tests, bad=bad[:3])

    # 1c: complete enumeration under the readings
    NE = cfg["enum_max"]
    rows = {}
    t0 = time.time()
    all11 = None
    for n in range(1, NE + 1):
        covs = enumerate_covers(n)
        if n == 11:
            all11 = covs
        prof = [readings_profile(C) for C in covs]
        row = {
            "Ia_distinct_moduli": len(covs),
            "min_mod_ge3": sum(1 for C in covs if min(m for _, m in C) >= 3),
            "N3": sum(1 for C in covs if all(m % 3 for _, m in C)),
            "M3": sum(1 for C in covs if all(m % 3 == 0 for _, m in C)),
            "Ie_z_disjoint": sum(1 for p in prof if p["z_meeting_pairs"] == 0),
            "Id0_distinct_residues_0_to_m-1": sum(1 for p in prof if p["repeated_lnr"] == 0),
            "automatic_readings_fail": sum(1 for p in prof if p["z_containments"] or p["equal_classes"]
                                           or p["repeated_normalised_residues"]),
        }
        if n <= cfg["enum_repeat_max"]:
            row["If_moduli_may_repeat"] = len(enumerate_covers(n, distinct=False))
        rows[n] = row
    R.fact("1c.enumeration_rows", rows)
    R.fact("1c.enumeration_seconds", round(time.time() - t0, 1))
    exp_ok = all((rows[n]["Ia_distinct_moduli"], rows[n]["min_mod_ge3"]) == EXPECTED_COUNTS.get(n, (0, 0))
                 for n in rows)
    R.check("1c.counts_match_VERIFIED_table_n<=%d" % NE, exp_ok)
    exist = [n for n in rows if rows[n]["Ia_distinct_moduli"]]
    R.check("1c.Ia_exists_exactly_at_11_and_17..", exist == [11] + list(range(17, NE + 1)), exist=exist)
    R.check("1c.P_exists_exactly_at_11_and_17..(Cor8.1 finite part)",
            [n for n in rows if rows[n]["min_mod_ge3"]] == [11] + list(range(17, NE + 1)))
    R.check("1c.N3_M3_none_for_n<=%d" % NE, all(rows[n]["N3"] == 0 and rows[n]["M3"] == 0 for n in rows))
    R.check("1c.automatic_readings_hold_in_every_cover", all(rows[n]["automatic_readings_fail"] == 0 for n in rows))
    R.check("1c.Ie_z_disjoint_none", all(rows[n]["Ie_z_disjoint"] == 0 for n in rows))
    R.check("1c.Id0_none_at_n=11", rows[11]["Id0_distinct_residues_0_to_m-1"] == 0 if NE >= 11 else True,
            Id0_row={n: rows[n]["Id0_distinct_residues_0_to_m-1"] for n in rows if rows[n]["Ia_distinct_moduli"]})
    rep = {n: rows[n]["If_moduli_may_repeat"] for n in rows if "If_moduli_may_repeat" in rows[n]}
    R.check("1c.If_exists_below_11", any(rep.get(n, 0) for n in range(1, 11)), If_row=rep)

    # 1d: pruned exhaustive search for Z-disjoint covers (reading I-e) further out
    NZ = cfg["zdisj_max"]
    t0 = time.time()
    found = {n: len(enumerate_covers(n, zdisjoint=True)) for n in range(1, NZ + 1)}
    R.check("1d.no_z_disjoint_cover_n<=%d" % NZ, not any(found.values()),
            seconds=round(time.time() - t0, 1), found={n: v for n, v in found.items() if v})
    # consistency of the pruned search with the post-filter of 1c
    R.check("1d.pruned_equals_filtered_n<=%d" % NE,
            all(found[n] == rows[n]["Ie_z_disjoint"] for n in range(1, min(NE, NZ) + 1)))

    # 1e: the OEIS / MPS example of length 11
    cls = {}
    for x, m in enumerate(OEIS_11, start=1):
        cls.setdefault(m, []).append(x)
    C11 = sorted((min(xs), m) for m, xs in cls.items())
    probs, _, _ = literal_check(11, C11)
    prof = readings_profile(C11)
    in_enum = all11 is not None and tuple(sorted(C11)) in {tuple(sorted(c)) for c in all11}
    R.check("1e.oeis_length11_example", not probs and in_enum and prof["z_meeting_pairs"] > 0
            and prof["repeated_lnr"] > 0, classes=C11, profile=prof,
            meeting_pairs=[(p, q) for i, p in enumerate(C11) for q in C11[i + 1:] if meet_in_Z(p, q)])
    if all11 is not None:
        R.fact("1e.both_length11_covers", [(list(c), readings_profile(c)) for c in all11])

    # 1f: every certificate file under each reading
    stats = {"files": 0, "z_disjoint_files": 0, "files_with_containment": 0, "files_with_equal_classes": 0,
             "files_repeated_normalised_residue": 0, "files_with_2+_residue0_classes": 0,
             "min_meeting_pairs": math.inf}
    viol_Id0 = {"N3": [], "M3": [], "P": []}
    for (fam, n), c in sorted(certs.items()):
        p = readings_profile(c["classes"])
        stats["files"] += 1
        stats["z_disjoint_files"] += p["z_meeting_pairs"] == 0
        stats["files_with_containment"] += p["z_containments"] > 0
        stats["files_with_equal_classes"] += p["equal_classes"] > 0
        stats["files_repeated_normalised_residue"] += p["repeated_normalised_residues"] > 0
        stats["min_meeting_pairs"] = min(stats["min_meeting_pairs"], p["z_meeting_pairs"])
        if p["repeated_lnr"]:
            stats["files_with_2+_residue0_classes"] += 1
            viol_Id0[fam].append(n)
    Hset = set(H_LIST)
    stats["H_files_violating_Id0"] = sum(1 for fam in viol_Id0 for n in viol_Id0[fam] if (fam, n) in Hset)
    stats["H_files_violating_Id0_by_family"] = {fam: sum(1 for n in viol_Id0[fam] if (fam, n) in Hset)
                                                for fam in viol_Id0}
    R.fact("1f.certificate_readings", stats)
    R.check("1f.certificates_automatic_readings", stats["files_with_containment"] == 0
            and stats["files_with_equal_classes"] == 0 and stats["files_repeated_normalised_residue"] == 0)
    R.check("1f.no_certificate_is_z_disjoint", stats["z_disjoint_files"] == 0)

    # 1g: constructed covers under each reading; for n >= 327 exactly one class has a = m, namely (3,3)
    bad, zdis, r0 = [], 0, {}
    for n, C in sample_covers.items():
        p = readings_profile(C)
        zdis += p["z_meeting_pairs"] == 0
        if p["z_containments"] or p["equal_classes"] or p["repeated_normalised_residues"]:
            bad.append(n)
        if n > M3_HI:
            r0[n] = [c for c in C if c[0] == c[1]]
    one_r0 = all(v == [(3, 3)] for v in r0.values())
    R.check("1g.constructed_covers_readings", not bad and zdis == 0 and one_r0,
            covers=len(sample_covers), n_ge_327=len(r0), bad=bad[:5],
            residue0_not_only_33=[n for n, v in r0.items() if v != [(3, 3)]][:5])


# ------------------------------------------------------------------------------------------------
# part 2: degenerate cases
# ------------------------------------------------------------------------------------------------
def part2(R, certs, certs_H, cfg, sample_covers):
    # 2a: hygiene of every certificate file
    problems = []
    max_ratio = (0, None)
    for (fam, n), c in sorted(certs.items()):
        C = c["classes"]
        p = structure_problems(C, fam)
        for a, m in C:
            if not a + m <= n:                       # >= 2 hits for a normalised class
                p.append(f"a + m > n for {(a, m)}")
            if m / (n - 1) > max_ratio[0]:
                max_ratio = (m / (n - 1), (fam, n, (a, m)))
        if c["min_hits"] not in (None, 2):
            p.append(f"min_hits field {c['min_hits']}")
        if p:
            problems.append((fam, n, p[:3]))
    R.check("2a.certificate_hygiene_all_files", not problems, files=len(certs), problems=problems[:5],
            max_m_over_n_minus_1=[round(max_ratio[0], 4), max_ratio[1]])

    # 2b: lane lengths versus counted lanes, including lanes of length 0 and 1 (n < q)
    bad, short = [], {}
    for q in (2, 3):
        for n in range(0, cfg["lane_max"] + 1):
            L = [ell(n, q, r) for r in range(1, q + 1)]
            cnt = [sum(1 for x in range(1, n + 1) if x % q == r % q) for r in range(1, q + 1)]
            if L != cnt:
                bad.append((q, n, L, cnt))
            if n >= q and (min(L) < 1 or max(L) - min(L) > 1):
                bad.append(("spread", q, n, L))
            if n < q:
                short[(q, n)] = L
            if q == 2 and L != [(n + 1) // 2, n // 2]:
                bad.append(("closed q=2", n))
            if q == 3 and L != [-(-n // 3), (n + 1) // 3, n // 3]:
                bad.append(("closed q=3", n))
    R.check("2b.lane_lengths_0<=n<=%d" % cfg["lane_max"], not bad, bad=bad[:3],
            lanes_when_n_lt_q={f"q={q},n={n}": v for (q, n), v in short.items()})

    # 2c: lifting non-normalised residues: lift is well defined on classes and commutes with
    #     normalisation; hits are unchanged (on [l] versus [n])
    rng = random.Random(SEED + 1)
    bad = []
    for _ in range(cfg["lift_trials"]):
        q = rng.choice((2, 3))
        r = rng.randint(1, q)
        d = rng.randint(2, 60)
        c = rng.randint(1, d)
        k = rng.randint(-5, 5)
        (A0, M0), = lift(((c, d),), q, r)
        (A1, M1), = lift(((c + k * d, d),), q, r)
        if M0 != M1 or (A1 - A0) % M0 or normalise(((A1, M1),))[0] != (A0, M0) or not 1 <= A0 <= M0:
            bad.append((q, r, c, d, k))
        n = rng.randint(r, 400)
        l = ell(n, q, r)
        h_lane = sum(1 for t in range(1, l + 1) if (t - (c + k * d)) % d == 0)
        h_big = sum(1 for x in range(1, n + 1) if (x - A1) % M1 == 0)
        if h_lane != h_big:
            bad.append(("hits", q, r, c, d, k, n))
    R.check("2c.lift_of_nonnormalised_residues", not bad, trials=cfg["lift_trials"], bad=bad[:3])

    # 2c': the whole construction fed with shifted base residues a + k m (k random, often != 0)
    shifted = {}
    rng = random.Random(SEED + 2)
    for key, c in certs_H.items():
        shifted[key] = dict(c, classes=tuple((a + rng.randint(-3, 3) * m, m) for a, m in c["classes"]))
    nonnorm_base = sum(1 for c in shifted.values() for a, m in c["classes"] if not 1 <= a <= m)
    A_true, A_shift = PathA(certs_H), PathA(shifted)
    res = {}
    ok = True
    for n in cfg["shift_ns"]:
        Ct, Cs = A_true.P(n), A_shift.P(n)
        p_sys, _, _ = literal_check(n, Cs, expected_family(n), normalised=False)
        same = set(normalise(Cs)) == set(Ct)
        nn = sum(1 for a, m in Cs if not 1 <= a <= m)
        res[n] = {"valid_as_congruences": not p_sys, "normalises_to_proof_cover": same, "non_normalised_pairs": nn}
        ok &= (not p_sys) and same
    R.check("2c.construction_from_shifted_residues", ok, shifted_residues_in_H=nonnorm_base, per_n=res)

    # 2d: smallest lanes and lengths ever used by the fixed rule (per-n recursion over a range)
    cnt = Counts(certs_H)
    mins = [math.inf] * 5
    reqs = set()
    for n in range(M3_HI + 1, cfg["walk_max"] + 1):
        _, req, mm = cnt.m3_walk(n)
        mins = [min(u, v) for u, v in zip(mins, mm)]
        reqs |= req
    names = ["M3.single(3,3)", "M3.N3lane", "M3.M3lane", "N3.single(1,2)", "N3.rec"]
    R.check("2d.smallest_lanes_used_n<=%d" % cfg["walk_max"],
            mins == [109, 109, 109, 41, 41] and all(N3_LO <= b <= N3_HI if f == "N3" else M3_LO <= b <= M3_HI
                                                    for f, b in reqs),
            minima=dict(zip(names, mins)), lengths_walked=cfg["walk_max"] - M3_HI)

    # 2e: the empty class set and n <= 0 (the definition of section 1 evaluated literally)
    ok_n = [n for n in range(-5, 31) if definition_holds(n, (), "P")]
    R.check("2e.empty_cover_exactly_for_n<=0", ok_n == list(range(-5, 1)), empty_cover_valid_for=ok_n)
    # and a nonempty class set is never a cover of an empty interval (C3 fails)
    R.check("2e.nonempty_never_covers_n<=0", not any(definition_holds(n, ((3, 3),)) for n in range(-5, 1)))

    # 2f: classes with exactly two hits in constructed covers; moduli versus n
    two, total, tail, maxratio = 0, 0, 0, (0.0, None)
    for n, C in sample_covers.items():
        for a, m in C:
            h = len(range(a, n + 1, m))
            total += 1
            if h == 2:
                two += 1
                if a + m > n - 3:
                    tail += 1
            if m / (n - 1) > maxratio[0]:
                maxratio = (m / (n - 1), (n, (a, m)))
            if m > n - 1 or a + m > n:
                maxratio = (math.inf, (n, (a, m)))
    R.check("2f.two_hit_classes_and_moduli_le_n-1", maxratio[0] <= 1, covers=len(sample_covers),
            classes=total, two_hit=two, two_hit_ending_in_last_3_points=tail,
            max_m_over_n_minus_1=[round(maxratio[0], 4), maxratio[1]])


# ------------------------------------------------------------------------------------------------
# part 3: adversarial construction check
# ------------------------------------------------------------------------------------------------
def boundary_ns(limit=10 ** 6):
    s = {17, 97, 98, 107, 108, 109, 110, 324, 325, 326, 327, 328, 329, limit - 1, limit}
    k = 1
    while 3 ** k <= limit + 1:
        for v in (3 ** k, 2 * 3 ** k, 3 ** k - 1, 3 ** k + 1):
            s.add(v)
        k += 1
    k = 1
    while 2 ** k <= limit + 1:
        s.update((2 ** k - 1, 2 ** k + 1))
        k += 1
    # the M3 chain meets the base/step boundary 326/327 at depth i: ceil(n/3^i) in {326, 327}
    for i in range(1, 12):
        for v in (3 ** i * 325 + 1, 3 ** i * 326, 3 ** i * 326 + 1, 3 ** i * 327):
            s.add(v)
    # the first N3 lane's doubling chain meets 81/82 at its last step: floor((n+1)/3) = 2^j*82 - 1 or 2^j*82
    for j in range(1, 20):
        for l2 in (2 ** j * 82 - 1, 2 ** j * 82):
            for v in (3 * l2 - 1, 3 * l2, 3 * l2 + 1):
                if (v + 1) // 3 == l2 and l2 >= M3_LO:
                    s.add(v)
    return sorted(v for v in s if 17 <= v <= limit)


def random_ns(count, lo=17, hi=10 ** 6):
    rng = random.Random(SEED)
    return sorted(rng.randint(lo, hi) for _ in range(count))


def check_one(n, A, B, certs, full_checks=True):
    """Build P(n) by paths A, B, C and check it.  Returns a dict of results."""
    C = A.P(n)
    fam = expected_family(n)
    probs, hits, how = literal_check(n, C, fam)
    out = {"n": n, "classes": len(C), "literal": how, "ok_literal": not probs, "problems": probs[:3]}
    out["ok_slice"] = not slice_check(n, C)
    if full_checks:
        own = B.P(n)
        cb, pb = classes_from_owner(own)
        out["ok_pathB"] = (not pb) and set(cb) == set(C)
        out["ok_pathC"] = p_closed(certs, n) == set(C)
    return out, C


def part3(R, certs, cfg):
    A, B = PathA(certs), PathB(certs)
    rnd = random_ns(cfg["n_random"], hi=cfg["random_hi"])
    bnd = [n for n in boundary_ns(cfg["random_hi"])]
    R.fact("3.random_ns", rnd)
    R.fact("3.boundary_ns", bnd)
    sample = {}
    rows = []
    t0 = time.time()
    for n in sorted(set(rnd) | set(bnd)):
        r, C = check_one(n, A, B, certs)
        rows.append(r)
        sample[n] = C
    fails = [r for r in rows if not (r["ok_literal"] and r["ok_slice"] and r["ok_pathB"] and r["ok_pathC"])]
    R.check("3a.random_and_boundary_literal_and_paths", not fails, lengths=len(rows),
            random=len(rnd), boundary=len(bnd), python=sum(r["literal"] == "python" for r in rows),
            numpy_buckets=sum(r["literal"] == "numpy-buckets" for r in rows),
            largest_n=max(r["n"] for r in rows), most_classes=max((r["classes"], r["n"]) for r in rows),
            seconds=round(time.time() - t0, 1), fails=fails[:3])
    R.fact("3a.min_lanes_seen_by_path_A", A.min_lane)
    R.fact("3a.requested_bases", len(A.requested))

    # 3b: full sweeps
    t0 = time.time()
    bad = []
    A2 = PathA(certs, memo_len_max=cfg['sweep_lit'] // 3 + 1)
    for n in range(P_LO, cfg["sweep_lit"] + 1):
        C = A2.P(n)
        probs, _, _ = literal_check(n, C, expected_family(n))
        if probs:
            bad.append((n, probs[:2]))
    R.check("3b.literal_every_n_17..%d" % cfg["sweep_lit"], not bad, seconds=round(time.time() - t0, 1),
            bad=bad[:3])
    t0 = time.time()
    bad = []
    A3, B3 = PathA(certs, memo_len_max=cfg['sweep_ab'] // 3 + 1), PathB(certs)
    for n in range(P_LO, cfg["sweep_ab"] + 1):
        C = A3.P(n)
        cb, pb = classes_from_owner(B3.P(n))
        ps = slice_check(n, C) + structure_problems(C, expected_family(n))
        if pb or ps or set(cb) != set(C):
            bad.append((n, (pb + ps)[:2]))
    R.check("3b.paths_A_B_and_slices_every_n_17..%d" % cfg["sweep_ab"], not bad,
            seconds=round(time.time() - t0, 1), bad=bad[:3])
    return sample


# ------------------------------------------------------------------------------------------------
# part 4: counterexample hunt
# ------------------------------------------------------------------------------------------------
def closure(X, certs):
    """Vectorised: for the fixed rule applied to every n in [17, X], the set of N3 lengths ever
    requested, the base files requested, and the smallest lane lengths of every step performed."""
    ns = np.arange(M3_HI + 1, X + 1, dtype=np.int64)          # M3 steps: every n >= 327 is a query
    l1, l2, l3 = -(-ns // 3), (ns + 1) // 3, ns // 3
    reachN = np.zeros(X + 1, dtype=bool)
    reachN[l2] = True
    while True:
        steps = np.flatnonzero(reachN[N3_HI + 1:]) + N3_HI + 1
        child = steps // 2
        new = child[~reachN[child]]
        if new.size == 0:
            break
        reachN[new] = True
    stepsN = np.flatnonzero(reachN[N3_HI + 1:]) + N3_HI + 1
    reqN = set(int(a) for a in np.flatnonzero(reachN[:N3_HI + 1]))
    reqM = set(int(v) for v in np.unique(l1) if v <= M3_HI) | set(range(M3_LO, min(M3_HI, X) + 1))
    req = {("N3", a) for a in reqN} | {("M3", v) for v in reqM} | {("P", v) for v in range(P_LO, P_HI + 1)}
    return {
        "requested": req,
        "below_threshold": sorted(a for a in reqN if a < N3_LO) + sorted(v for v in reqM if v < M3_LO),
        "min_M3_step_lanes": (int(l1.min()), int(l2.min()), int(l3.min())) if ns.size else None,
        "min_N3_step_lanes": (int(((stepsN + 1) // 2).min()), int((stepsN // 2).min())) if stepsN.size else None,
        "max_M3_child_over_n": float((l1 / ns).max()) if ns.size else None,
    }


def mutants(C, n, rng):
    """Negative controls: each mutant must be rejected by the literal checker."""
    C = list(C)
    out = {}
    i = rng.randrange(len(C))
    out["drop_a_class"] = C[:i] + C[i + 1:]
    a, m = C[i]
    out["shift_a_residue"] = C[:i] + [((a % m) + 1, m)] + C[i + 1:]
    j = (i + 1) % len(C)
    out["copy_a_modulus"] = C[:i] + [(a, C[j][1])] + C[i + 1:]
    used = {mm for _, mm in C}
    new_m = next(v for v in range(3, 10 ** 9, 3) if v not in used)
    out["add_a_class"] = C + [(1, new_m)]
    if (3, 3) in C:
        out["(1,3)_instead_of_(3,3)"] = [c if c != (3, 3) else (1, 3) for c in C]
    out["modulus_zero_class"] = C + [(1, 0)]
    return out


def fixture_verdict(raw, min_modulus, max_n=10 ** 9, literal_cap=10 ** 7):
    """Verdict of this script's parser + checker on one fixture file (no family field there)."""
    try:
        c = parse_cert_bytes(raw, require_family=False)
    except CertError:
        return "MALFORMED"
    n, C = c["n"], c["classes"]
    probs = structure_problems(C, None, normalised=False)
    if any(is_int(m) and m < min_modulus for _, m in C):
        probs.append("modulus below the minimum")
    if probs:
        return "REJECT"
    if n > max_n or n > literal_cap:
        return "CANNOT_VERIFY"
    if n < 1:
        return "ACCEPT" if definition_holds(n, C) else "REJECT"
    probs, _, _ = literal_check(n, C, None, normalised=False)
    return "REJECT" if probs else "ACCEPT"


def part4(R, certs, certs_H, raws, load_probs, cfg):
    # 4a: (H) itself
    missing = [key for key in H_LIST if key not in certs]
    R.check("4a.H_files_exist_and_parse_strictly", not missing and not load_probs,
            H_files=len(H_LIST), missing=missing[:5], parse_or_header_problems=load_probs[:5])
    man = manifest_sha256(raws) if not missing else None
    R.check("4a.H_manifest_sha256", man == MANIFEST_SHA256, manifest=man)
    bad = []
    t0 = time.time()
    for fam, n in H_LIST:
        probs, _, _ = literal_check(n, certs[(fam, n)]["classes"], fam)
        if probs:
            bad.append((fam, n, probs[:2]))
    R.check("4a.H_literal_check_with_family_predicate", not bad, seconds=round(time.time() - t0, 1), bad=bad[:3])

    # 4b: all certificate files on disk (redundant ones included)
    if cfg["all_files"]:
        bad = []
        for (fam, n), c in sorted(certs.items()):
            probs, _, _ = literal_check(n, c["classes"], fam)
            if probs:
                bad.append((fam, n, probs[:2]))
        fams = {f: sorted(n for g, n in certs if g == f) for f in ("N3", "M3", "P")}
        R.check("4b.all_certificate_files_literal", not bad, files=len(certs), bad=bad[:3],
                by_family={f: {"count": len(v), "min": v[0], "max": v[-1]} for f, v in fams.items()})

    # 4c: which files the case split requests, for every n in [17, X]
    t0 = time.time()
    cl = closure(cfg["closure_max"], certs_H)
    Hset = set(H_LIST)
    R.check("4c.case_split_requests_exactly_H_n<=%d" % cfg["closure_max"],
            cl["requested"] == Hset and not cl["below_threshold"] and all(k in certs for k in cl["requested"]),
            requested=len(cl["requested"]), not_in_H=sorted(cl["requested"] - Hset)[:5],
            H_unused=sorted(Hset - cl["requested"])[:5], below_threshold=cl["below_threshold"][:5],
            min_M3_step_lanes=cl["min_M3_step_lanes"], min_N3_step_lanes=cl["min_N3_step_lanes"],
            seconds=round(time.time() - t0, 1))
    # per-n cross-check of the closure with the exact recursion
    cnt = Counts(certs_H)
    X2 = cfg["closure_crosscheck"]
    req = {("P", n) for n in range(P_LO, P_HI + 1)} | {("M3", n) for n in range(M3_LO, M3_HI + 1)}
    for n in range(M3_HI + 1, X2 + 1):
        req |= cnt.m3_walk(n)[1]
    cl2 = closure(X2, certs_H)
    R.check("4c.closure_equals_per_n_recursion_n<=%d" % X2, req == cl2["requested"])

    # 4d: random n up to 10^100, exact integer recursion
    rng = random.Random(SEED + 3)
    reqs, mins = set(), [math.inf] * 5
    for _ in range(cfg["bign_count"]):
        e = rng.randint(3, 100)
        n = rng.randint(max(M3_HI + 1, 10 ** (e - 1)), 10 ** e)
        _, rq, mm = cnt.m3_walk(n)
        reqs |= rq
        mins = [min(u, v) for u, v in zip(mins, mm)]
    R.check("4d.random_n_up_to_1e100_request_only_H", reqs <= Hset, samples=cfg["bign_count"],
            distinct_bases=len(reqs), lane_minima=mins)

    # 4e: negative controls
    rng = random.Random(SEED + 4)
    A = PathA(certs_H)
    missed = []
    total = 0
    for n in cfg["mutant_ns"]:
        C = A.P(n)
        for name, Cm in mutants(C, n, rng).items():
            total += 1
            probs, _, _ = literal_check(n, Cm, expected_family(n))
            if not probs:
                missed.append((n, name, "literal"))
            if not (slice_check(n, Cm) + structure_problems(Cm, expected_family(n))):
                missed.append((n, name, "slice"))
    # structural mutants of the rule itself (each must be rejected somewhere in the range)
    rule_bad = {"M3_on_both_recursive_lanes": 0, "N3_step_without_(1,2)": 0,
                "naive_P_lift_(10.4)_P_files": 0, "P_family_with_modulus_2": 0}
    rng_n = range(M3_HI + 1, cfg["rule_mutant_max"] + 1)
    naive_tested = 0
    for n in rng_n:
        l1, l2 = ell(n, 3, 1), ell(n, 3, 2)
        Cm = ((3, 3),) + lift(A.M3(l2), 3, 2) + lift(A.M3(l1), 3, 1)          # l2 >= 109 for n >= 327
        rule_bad["M3_on_both_recursive_lanes"] += bool(slice_check(n, Cm))
        Cn = lift(A.N3(n // 2), 2, 2)
        rule_bad["N3_step_without_(1,2)"] += bool(slice_check(n, Cn))
        # section 10.4: P covers (here the P certificate files on disk, redundant ones included, which
        # exist up to length 330) lifted onto both recursive lanes
        if ("P", l1) in certs and ("P", l2) in certs:
            naive_tested += 1
            Cp = ((3, 3),) + lift(certs[("P", l2)]["classes"], 3, 2) + lift(certs[("P", l1)]["classes"], 3, 1)
            rule_bad["naive_P_lift_(10.4)_P_files"] += bool(slice_check(n, Cp))
    for a in range(N3_HI + 1, cfg["rule_mutant_max"] + 1):
        rule_bad["P_family_with_modulus_2"] += bool(structure_problems(A.N3(a), "P"))
    R.check("4e.negative_controls_rejected", not missed and all(v > 0 for v in rule_bad.values()),
            point_mutants=total, missed=missed[:5], rule_mutants_rejected_at=rule_bad,
            rule_range=[M3_HI + 1, cfg["rule_mutant_max"]], naive_P_lift_lengths_tested=naive_tested)

    # 4f: sanity test of this script's strict parser and literal checker against the expectations of
    #     the repository's verifier fixtures (tests/p05/data/manifest.json; data only, no code is used).
    #     'default' = min modulus 3, min hits 2; 'M2' = min modulus 2, min hits 2.  The verifier contract
    #     also limits JSON nesting depth to 128 and says CANNOT_VERIFY above n = 10^9; the depth limit is
    #     a contract detail that this parser does not implement.
    fx_dir = os.path.join(REPO, "tests", "p05", "data")
    man_path = os.path.join(fx_dir, "manifest.json")
    if os.path.exists(man_path):
        man = json.load(open(man_path))
        agree, differ = 0, []
        for fname, spec in sorted(man["files"].items()):
            if not spec or not spec.get("expect"):
                continue
            raw = open(os.path.join(fx_dir, fname), "rb").read()
            for pset, minmod in (("default", 3), ("M2", 2)):
                exp = spec["expect"].get(pset)
                if exp is None:
                    continue
                got = fixture_verdict(raw, minmod)
                if got == exp:
                    agree += 1
                else:
                    differ.append((fname, pset, exp, got))
        only_depth = all("depth" in f for f, _, _, _ in differ)
        R.check("4f.fixture_agreement_parser_and_checker", only_depth, agree=agree, differ=differ)

    # 4g: slips that still give valid covers (counts are information; asserted only that every slip
    #     fails at SOME length of the range, i.e. that a full sweep would catch it)
    if cfg["slips"]:
        lo, hi = 330, cfg["slip_max"]
        tally = {k: 0 for k in ("D1_M3lane_len-1", "D2_M3lane_len+1", "D3_N3lane_len-1", "D4_N3lane_len+1",
                                "D5_lanes_swapped_lengths_not", "D6_lift_r+qc_both_lifts")}
        for n in range(lo, hi + 1):
            l1, l2 = ell(n, 3, 1), ell(n, 3, 2)
            base = ((3, 3),)
            cand = {
                "D1_M3lane_len-1": base + lift(A.N3(l2), 3, 2) + lift(A.M3(l1 - 1), 3, 1),
                "D2_M3lane_len+1": base + lift(A.N3(l2), 3, 2) + lift(A.M3(l1 + 1), 3, 1),
                "D3_N3lane_len-1": base + lift(A.N3(l2 - 1), 3, 2) + lift(A.M3(l1), 3, 1),
                "D4_N3lane_len+1": base + lift(A.N3(l2 + 1), 3, 2) + lift(A.M3(l1), 3, 1),
                "D5_lanes_swapped_lengths_not": base + lift(A.N3(l2), 3, 1) + lift(A.M3(l1), 3, 2),
                "D6_lift_r+qc_both_lifts": base + tuple((2 + 3 * c, 3 * d) for c, d in A.N3(l2))
                + tuple((1 + 3 * c, 3 * d) for c, d in A.M3(l1)),
            }
            for k, Cd in cand.items():
                tally[k] += not slice_check(n, Cd)
        same = sum(1 for k in range(N3_LO, cfg["slip_max"] // 2 + 1)
                   if set(A.N3(2 * k)) == set(A.N3(2 * k + 1)))
        R.fact("4g.slips_valid_counts", {"range": [lo, hi], "lengths": hi - lo + 1, "valid": tally,
                                         "N3(2k)==N3(2k+1)_for_k_in_41..": same})
        R.check("4g.every_slip_fails_somewhere_in_range", all(v < hi - lo + 1 for v in tally.values()),
                valid_counts=tally, lengths=hi - lo + 1)

    # 4h: side claims of section 9 and Proposition 9.1
    bN = max(cnt.bN.values())
    bM = max(cnt.bM.values())
    argN = [a for a, v in cnt.bN.items() if v == bN]
    argM = [n for n, v in cnt.bM.items() if v == bM]
    bP = max(cnt.bP.values())
    argP = [n for n, v in cnt.bP.items() if v == bP]
    table = {"1e3": cnt.cM(10 ** 3), "1e4": cnt.cM(10 ** 4), "1e5": cnt.cM(10 ** 5), "1e6": cnt.cM(10 ** 6),
             "1e9": cnt.cM(10 ** 9), "1e18": cnt.cM(10 ** 18), "1e100": cnt.cM(10 ** 100),
             "3^13": cnt.cM(3 ** 13), "1e7": cnt.cM(10 ** 7)}
    claimed = {"1e3": 61, "1e4": 122, "1e5": 184, "1e6": 255, "1e9": 495, "1e18": 1599, "1e100": 37722,
               "3^13": 264, "1e7": 328}

    def bound(n):
        return bM + math.log((n - 1) / 108, 3) * (1 + bN + math.log2(n / 41))
    bounds = {k: round(bound(v), 1) for k, v in (("1e3", 10 ** 3), ("1e4", 10 ** 4), ("1e5", 10 ** 5),
                                                  ("1e6", 10 ** 6), ("1e9", 10 ** 9), ("1e18", 10 ** 18),
                                                  ("1e100", 10 ** 100))}
    claimed_b = {"1e3": 128.1, "1e4": 214.3, "1e5": 314.5, "1e6": 428.6, "1e9": 854.4, "1e18": 2883.6,
                 "1e100": 73326.4}
    # arrays for every length up to Y: c_N, c_M, c_P and the bounds of Proposition 9.1
    Y = cfg["sizes_max"]
    cN_l = [0] * (Y + 1)
    for a in range(N3_LO, Y + 1):
        cN_l[a] = cnt.bN[a] if a <= N3_HI else 1 + cN_l[a // 2]
    cM_l = [0] * (Y + 1)
    for n in range(M3_LO, Y + 1):
        cM_l[n] = cnt.bM[n] if n <= M3_HI else 1 + cN_l[(n + 1) // 3] + cM_l[-(-n // 3)]
    cN_arr, cM_arr = np.array(cN_l, dtype=np.int64), np.array(cM_l, dtype=np.int64)
    cP = cM_arr.copy()
    for n in range(P_LO, P_HI + 1):
        cP[n] = cnt.bP[n]
    lim = min(Y, 10 ** 5)
    mx = int(cP[P_LO:lim + 1].max())
    argall = [int(v) for v in np.flatnonzero(cP[:lim + 1] == mx)]
    argmx = argall[-1]              # the proof names n = 75816 = the LARGEST n attaining the maximum
    # 9.1(a) exactly: c_N(a) - beta_N <= log2(a/41)  <=>  41 * 2^(c_N(a) - beta_N) <= a  (when >= 0)
    viol_a = [a for a in range(N3_LO, Y + 1) if cN_arr[a] > bN and 41 * 2 ** int(cN_arr[a] - bN) > a]
    nn = np.arange(M3_LO, Y + 1, dtype=np.float64)
    bnd = bM + np.log((nn - 1) / 108) / math.log(3) * (1 + bN + np.log2(nn / 41))
    margin = bnd - cM_arr[M3_LO:Y + 1]
    ok = (table == claimed and bounds == claimed_b and (bN, argN, bM, argM) == (29, [78], 58, [322])
          and (bP, argP) == (42, [105]) and (mx, argmx) == (193, 75816) and not viol_a and margin.min() > -1e-9)
    R.check("4h.section9_side_claims", ok, counts=table, bounds=bounds, beta_N=(bN, argN), beta_M=(bM, argM),
            max_P_cert=(bP, argP), max_cP_17_1e5=(mx, argmx),
            max_cP_attained_at={"count": len(argall), "first": argall[0], "last": argall[-1],
                                "contiguous": argall == list(range(argall[0], argall[-1] + 1))},
            prop91a_violations=viol_a[:3],
            prop91b_min_margin=round(float(margin.min()), 3), checked_up_to=Y)


# ------------------------------------------------------------------------------------------------
# driver
# ------------------------------------------------------------------------------------------------
FULL = dict(lemma_m=14, enum_max=24, enum_repeat_max=13, zdisj_max=44, lane_max=3000, lift_trials=20000,
            shift_ns=[17, 108, 109, 326, 327, 1000, 4321, 12345, 99999, 531441],
            walk_max=200000, n_random=60, random_hi=10 ** 6, sweep_lit=1000, sweep_ab=20000,
            all_files=True, closure_max=10 ** 7, closure_crosscheck=30000, bign_count=2000,
            mutant_ns=[17, 50, 108, 109, 200, 326, 327, 1000, 4321, 12345], rule_mutant_max=3000,
            slips=True, slip_max=3000, sizes_max=10 ** 6)
QUICK = dict(lemma_m=9, enum_max=21, enum_repeat_max=11, zdisj_max=30, lane_max=600, lift_trials=2000,
             shift_ns=[17, 108, 109, 327, 1000, 4321],
             walk_max=20000, n_random=10, random_hi=10 ** 5, sweep_lit=400, sweep_ab=3000,
             all_files=False, closure_max=10 ** 5, closure_crosscheck=3000, bign_count=200,
             mutant_ns=[17, 108, 109, 327, 1000], rule_mutant_max=700,
             slips=False, slip_max=0, sizes_max=10 ** 5)


def run(quick=False, verbose=True):
    cfg = QUICK if quick else FULL
    R = Report(verbose)
    certs, raws, load_probs = load_all_certs()
    # the construction paths see ONLY the 351 files of (H): a request outside (H) raises KeyError
    certs_H = {key: certs[key] for key in H_LIST if key in certs}
    R.fact("mode", "quick" if quick else "full")
    R.fact("certificate_files", {f: sum(1 for g, _ in certs if g == f) for f in ("N3", "M3", "P")})
    t = {}
    s = time.time()
    sample = part3(R, certs_H, cfg)
    t["part3"] = round(time.time() - s, 1)
    s = time.time()
    part1(R, certs, cfg, sample)
    t["part1"] = round(time.time() - s, 1)
    s = time.time()
    part2(R, certs, certs_H, cfg, sample)
    t["part2"] = round(time.time() - s, 1)
    s = time.time()
    part4(R, certs, certs_H, raws, load_probs, cfg)
    t["part4"] = round(time.time() - s, 1)
    R.fact("seconds_per_part", t)
    summary = {"mode": "quick" if quick else "full", "checks": len(R.checks), "failed": R.failed(),
               "seconds": round(time.time() - R.t0, 1), "results": R.checks, "facts": R.facts,
               "python": sys.version.split()[0], "numpy": np.__version__}
    return summary


class AuditHiddenAssumptionsTest(unittest.TestCase):
    def test_quick_audit(self):
        summary = run(quick=True, verbose=False)
        self.assertEqual(summary["failed"], [], json.dumps(summary["failed"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--json", metavar="OUT")
    args = ap.parse_args()
    summary = run(quick=args.quick)
    if args.json:
        with open(args.json, "w") as f:
            json.dump(summary, f, indent=1, default=str)
    print(json.dumps({"checks": summary["checks"], "failed": summary["failed"], "seconds": summary["seconds"]}))
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
