#!/usr/bin/env python3
"""Audit A1 of research/P05_PROOF.md, sections 1-4: finite and symbolic checks of every lemma.

Companion of research/P05_AUDIT_LEMMAS.md.  Plain unittest (no pytest needed):

    python3 tests/p05/audit_lemmas.py            # full run (about 2-4 minutes on one core)
    python3 tests/p05/audit_lemmas.py --quick    # reduced ranges (about 30 s)
    python3 tests/p05/audit_lemmas.py --summary-out FILE   # also write the JSON summary to FILE

Every check uses only the literal definitions of the proof document (section 1 and the start of
section 2), re-implemented here.  Nothing is imported from src/p05 or verifiers/.

    S_n(a, m) = {x in [n] : m | x - a}       (set-builder, so it also makes sense for m = 1)
    Lambda_r(n, q) = {x in [n] : q | x - r},  l_r(n, q) = floor((n - r)/q) + 1,  phi_r(t) = r + q(t - 1)
    lift_{q,r}(C) = {(r + q(c - 1), q d) : (c, d) in C}
    cover of length n: (C1) distinct moduli, (C2) every x in [n] in exactly one class,
                       (C3) every class has >= 2 hits in [n]; classes are pairs (a, m), m >= 2, 1 <= a <= m.

What is checked (lemma numbers are those of research/P05_PROOF.md):
  * section 1: S_n(a, m) = {a, a+m, ...} and h_n(a, m) = floor((n - a)/m) + 1 for normalised classes;
  * Lemma 2.1 (a)-(c) for every q in [2, 12], n in [1, 300], r in [1, q];
  * Lemma 2.2: the table and the closed forms for every length in [0, 60002];
  * Lemma 2.3 (a)-(c): EXHAUSTIVE for q in [2, 12], n in [1, 300], r in [1, q] and every normalised (c, d)
    with 2 <= d <= max(2, l_r) (the task range), plus d = 1, d = max(2, l_r) + 1, n < r, and
    non-normalised c; S_n(A, M) and phi_r(S_l(c, d)) are compared as sets (indicator vectors over [n]),
    and every membership is decided by the literal test (x - A) mod M == 0; mutated variants must fail;
  * Corollary 2.4 on every exhaustively enumerated cover of length <= 23 and on all 622 certificates;
  * Lemma 2.5 for q in [2, 12], r in [1, q], n in [r, 300];
  * Lemma 2.6 on random lane covers (q = 2, 3, 4; every instance is used: disjoint modulus sets must
    give a cover, overlapping ones must fail exactly (C1)), on ALL pairs of enumerated lane covers for
    q = 2, with negative controls showing that each of the hypotheses (i), (ii), (iii) is needed, and a
    check that hypotheses (i) + (ii) force every class to be a lifted class (q | M, A = r mod q);
  * Lemma 3.1 / 3.2 on all subsets of small ground sets, on all certificate modulus sets, with
    negative controls for the hypotheses m >= 2 and the 3-adic conditions;
  * Proposition 4.1 for every a in [2, 2000] and BOTH lane assignments; Proposition 4.2 for every
    n in [3, 1500] and ALL SIX lane assignments (inputs: certificates, or covers built by 4.1 / 4.2
    and checked literally before use); negative controls with P covers in place of N3 / M3 covers;
  * z3 (required): Lemma 2.3(a),(b),(c) for q = 2, q = 3 and symbolic
    q >= 2, Lemma 2.1(a), Lemma 2.1(c) / 2.2 for q = 2, 3, pointwise forms of Lemmas 3.1 / 3.2, the
    lane-length inequalities used in Theorems A and B, and mutation sanity checks (each mutated
    statement must be refuted by a z3 model that is re-checked literally in Python).
"""
import functools
import itertools
import json
import os
import random
import sys
import time
import unittest
from pathlib import Path

import numpy as np

QUICK = os.environ.get("P05_AUDIT_QUICK") == "1" or "--quick" in sys.argv
REPO = Path(__file__).resolve().parents[2]
CERT_DIR = REPO / "results" / "P05" / "base"
SEED = 20260924

Q_MAX = 12
N_MAX = 120 if QUICK else 300            # Lemma 2.1 / 2.3 / 2.5 range
ENUM_MAX = 20 if QUICK else 23           # exhaustive cover enumeration for lengths <= ENUM_MAX
A41_MAX = 600 if QUICK else 2000         # Proposition 4.1 range
N42_MAX = 700 if QUICK else 1500         # Proposition 4.2 range
N_RANDOM_ASSEMBLY = 400 if QUICK else 3000

SUMMARY = {"mode": "quick" if QUICK else "full", "seed": SEED}


# ----------------------------------------------------------------------------------------------
# literal definitions
# ----------------------------------------------------------------------------------------------
def ell(n, q, r):
    """l_r(n, q) = floor((n - r)/q) + 1 (Python // is the mathematical floor)."""
    return (n - r) // q + 1


def phi(q, r, t):
    return r + q * (t - 1)


def S(n, a, m):
    """S_n(a, m) = {x in [n] : m | x - a}; literal set-builder definition."""
    return {x for x in range(1, n + 1) if (x - a) % m == 0}


def lane(n, q, r):
    return {x for x in range(1, n + 1) if (x - r) % q == 0}


def lift(C, q, r):
    return [(r + q * (c - 1), q * d) for (c, d) in C]


def cover_problems(n, C, family=None):
    """Literal check of (C1)-(C3), class validity and the family predicate.  Returns problem tags."""
    probs = []
    if n < 1:
        return ["n<1"]
    if not C:
        return ["C2"]
    a = np.array([int(c[0]) for c in C], dtype=np.int64)
    m = np.array([int(c[1]) for c in C], dtype=np.int64)
    if (m < 2).any():
        return ["modulus<2"]
    if not ((a >= 1) & (a <= m)).all():
        probs.append("not-normalised")
    if len(set(m.tolist())) != len(m):
        probs.append("C1")
    if family == "N3" and (m % 3 == 0).any():
        probs.append("family-N3")
    if family == "M3" and (m % 3 != 0).any():
        probs.append("family-M3")
    if family == "P" and (m < 3).any():
        probs.append("family-P")
    X = np.arange(1, n + 1, dtype=np.int64)
    hits = ((X[None, :] - a[:, None]) % m[:, None]) == 0        # literal (x - a) mod m == 0
    if (hits.sum(axis=1) < 2).any():
        probs.append("C3")
    if (hits.sum(axis=0) != 1).any():
        probs.append("C2")
    return probs


def is_cover(n, C, family=None):
    return not cover_problems(n, C, family)


# ----------------------------------------------------------------------------------------------
# covers: exhaustive enumeration of small lengths, random generation, certificates
# ----------------------------------------------------------------------------------------------
def enum_covers(L):
    """All covers of [L] (moduli >= 2, distinct, >= 2 hits each).  DFS on the least uncovered point t:
    the class through t must be (t, m) with m >= t (otherwise t - m >= 1 would be an earlier, already
    covered point of the same class) and t + m <= L (two hits)."""
    cov = [False] * (L + 2)
    used, cur, out = set(), [], []

    def rec():
        try:
            t = cov.index(False, 1, L + 1)
        except ValueError:
            out.append(tuple(sorted(cur, key=lambda c: c[1])))
            return
        for m in range(max(2, t), L - t + 1):
            if m in used:
                continue
            pts = range(t, L + 1, m)
            if any(cov[x] for x in pts):
                continue
            for x in pts:
                cov[x] = True
            used.add(m)
            cur.append((t, m))
            rec()
            cur.pop()
            used.discard(m)
            for x in pts:
                cov[x] = False

    rec()
    return out


def random_cover(L, rng, forbidden=frozenset(), node_limit=20000, tries=10):
    """A random cover of [L] avoiding the moduli in `forbidden` (randomised DFS), or None."""
    for _ in range(tries):
        cov = [False] * (L + 2)
        used, cur, nodes = set(forbidden), [], [0]

        def rec():
            nodes[0] += 1
            if nodes[0] > node_limit:
                return None
            try:
                t = cov.index(False, 1, L + 1)
            except ValueError:
                return list(cur)
            ms = [m for m in range(max(2, t), L - t + 1) if m not in used]
            rng.shuffle(ms)
            for m in ms:
                pts = range(t, L + 1, m)
                if any(cov[x] for x in pts):
                    continue
                for x in pts:
                    cov[x] = True
                used.add(m)
                cur.append((t, m))
                res = rec()
                if res is not None:
                    return res
                cur.pop()
                used.discard(m)
                for x in pts:
                    cov[x] = False
            return None

        res = rec()
        if res is not None:
            return res
    return None


@functools.lru_cache(None)
def enumerated_pool():
    t0 = time.time()
    pool = {L: enum_covers(L) for L in range(1, ENUM_MAX + 1)}
    SUMMARY["enumeration"] = {"max_length": ENUM_MAX,
                              "covers_per_length": {L: len(v) for L, v in pool.items() if v},
                              "lengths_without_any_cover": [L for L, v in pool.items() if not v],
                              "seconds": round(time.time() - t0, 1)}
    return pool


@functools.lru_cache(None)
def certificates():
    certs = {"P": {}, "N3": {}, "M3": {}}
    for fam in certs:
        for p in sorted((CERT_DIR / fam).glob("n*.json")):
            c = json.loads(p.read_text())
            certs[fam][int(c["n"])] = [tuple(int(v) for v in cl) for cl in c["classes"]]
    return certs


@functools.lru_cache(None)
def checked_certificates():
    """Certificates, each checked literally against its family before any use as a lemma input."""
    certs = certificates()
    bad = [(fam, n) for fam in certs for n, C in certs[fam].items() if not is_cover(n, C, fam)]
    SUMMARY["certificate_inputs"] = {"files": sum(len(v) for v in certs.values()),
                                     "rejected": bad,
                                     "all_normalised": all(1 <= a <= m for fam in certs
                                                           for C in certs[fam].values() for a, m in C)}
    assert not bad, bad
    return certs


@functools.lru_cache(None)
def n3_cover(L):
    """An N3 cover of length L: certificate, else Theorem A's step (Prop 4.1 with r = 2, r_s = 1)."""
    certs = checked_certificates()["N3"]
    if L in certs:
        return tuple(certs[L])
    if L < 101:
        return None
    C = n3_cover(ell(L, 2, 2))
    if C is None:
        return None
    Cp = tuple([(1, 2)] + lift(C, 2, 2))
    assert is_cover(L, Cp, "N3"), L
    return Cp


@functools.lru_cache(None)
def m3_cover(L):
    """An M3 cover of length L: certificate, else Theorem B's step (Prop 4.2, r_v = 1, r_i = 2, r_s = 3)."""
    certs = checked_certificates()["M3"]
    if L in certs:
        return tuple(certs[L])
    if L < 341:
        return None
    CN, CM = n3_cover(ell(L, 3, 2)), m3_cover(ell(L, 3, 1))
    if CN is None or CM is None:
        return None
    Cp = tuple([(3, 3)] + lift(CN, 3, 2) + lift(CM, 3, 1))
    assert is_cover(L, Cp, "M3"), L
    return Cp


# ----------------------------------------------------------------------------------------------
# Lemma 2.3 engine: one (q, n, r) block, all requested (c, d) at once, fully literal
# ----------------------------------------------------------------------------------------------
def lane_lemma_block(q, n, r, pairs, mutate=None):
    """Return boolean arrays ok_a, ok_b, ok_c, ok_in_lane over `pairs` [(c, d), ...].
    ok_b compares S_n(A, M) with phi_r(S_l(c, d)) as sets (indicator vectors over [n]);
    membership is decided by the literal tests (x - A) mod M == 0 and (t - c) mod d == 0."""
    l = ell(n, q, r)
    if mutate == "l+1":
        l += 1
    cs = np.array([p[0] for p in pairs], dtype=np.int64)
    ds = np.array([p[1] for p in pairs], dtype=np.int64)
    A = r + q * (cs - 1)
    M = q * ds
    if mutate == "A+q":
        A = A + q
    if mutate == "M+q":
        M = M + q
    X = np.arange(1, n + 1, dtype=np.int64)
    inS = ((X[None, :] - A[:, None]) % M[:, None]) == 0
    T = np.arange(1, max(l, 0) + 1, dtype=np.int64)
    inT = ((T[None, :] - cs[:, None]) % ds[:, None]) == 0
    ph = r + q * (T - 1) if mutate != "phi+q" else r + q * T
    img = np.zeros_like(inS)
    ok_range = np.ones(len(pairs), dtype=bool)
    if len(T):
        inside = (ph >= 1) & (ph <= n)
        if not inside.all():                       # an image point outside [n] is itself a failure
            ok_range &= ~inT[:, ~inside].any(axis=1)
        img[:, ph[inside] - 1] = inT[:, inside]
    ok_b = (inS == img).all(axis=1) & ok_range
    ok_a = (A >= 1) & (A <= M) & (M >= 2)
    ok_c = inS.sum(axis=1) == inT.sum(axis=1)
    in_lane = ((X - r) % q) == 0
    ok_in_lane = ~inS[:, ~in_lane].any(axis=1)
    return ok_a, ok_b, ok_c, ok_in_lane


def normalised_pairs(dlo, dhi):
    return [(c, d) for d in range(dlo, dhi + 1) for c in range(1, d + 1)]


# ----------------------------------------------------------------------------------------------
class T1_Definitions(unittest.TestCase):
    def test_section1_S_and_h(self):
        """S_n(a, m) = {a, a+m, ...} cap [n] and h_n(a, m) = floor((n-a)/m) + 1 (a <= n) for normalised classes."""
        cnt = 0
        for n in range(1, (40 if QUICK else 80) + 1):
            for m in range(2, n + 3):
                for a in range(1, m + 1):
                    s = S(n, a, m)
                    self.assertEqual(s, set(range(a, n + 1, m)))
                    self.assertEqual(len(s), (n - a) // m + 1 if a <= n else 0)
                    cnt += 1
        SUMMARY["section1_classes_checked"] = cnt


class T21_Lanes(unittest.TestCase):
    def test_lemma_2_1(self):
        cnt = {"a_in_domain": 0, "a_outside_domain_n_lt_r": 0, "b_n_ge_q": 0, "b_n_lt_q_formula": 0,
               "c_bounds": 0, "c_monotone_n_ge_q": 0, "c_monotone_n_lt_q_formula": 0}
        for q in range(2, Q_MAX + 1):
            for n in range(1, N_MAX + 1):
                lanes = {}
                for r in range(1, q + 1):
                    lam, l = lane(n, q, r), ell(n, q, r)
                    lanes[r] = lam
                    if n >= r:
                        img = [phi(q, r, t) for t in range(1, l + 1)]
                        self.assertEqual(len(set(img)), l)                  # injective
                        self.assertEqual(set(img), lam)                     # into and onto Lambda_r
                        self.assertEqual(len(lam), l)
                        self.assertTrue(n // q <= l <= -(-n // q))          # (c) bounds
                        cnt["a_in_domain"] += 1
                        cnt["c_bounds"] += 1
                    else:                                                   # outside the stated domain
                        self.assertEqual(l, 0)
                        self.assertEqual(lam, set())
                        cnt["a_outside_domain_n_lt_r"] += 1
                union = set().union(*lanes.values())
                self.assertEqual(union, set(range(1, n + 1)))
                self.assertEqual(sum(len(v) for v in lanes.values()), n)    # pairwise disjoint + union
                L = [ell(n, q, r) for r in range(1, q + 1)]
                self.assertEqual(sum(L), n)
                self.assertTrue(all(L[i] >= L[i + 1] for i in range(q - 1)))
                if n >= q:
                    self.assertTrue(all(lanes[r] for r in lanes))             # lanes non-empty
                    cnt["b_n_ge_q"] += 1
                    cnt["c_monotone_n_ge_q"] += 1
                else:
                    cnt["b_n_lt_q_formula"] += 1
                    cnt["c_monotone_n_lt_q_formula"] += 1
        SUMMARY["lemma_2_1"] = cnt


class T22_LaneLengths(unittest.TestCase):
    def test_lemma_2_2(self):
        K = 5000 if QUICK else 20000
        rows_outside_domain = 0
        for k in range(0, K + 1):
            self.assertEqual((ell(2 * k, 2, 1), ell(2 * k, 2, 2)), (k, k))
            self.assertEqual((ell(2 * k + 1, 2, 1), ell(2 * k + 1, 2, 2)), (k + 1, k))
            self.assertEqual(tuple(ell(3 * k, 3, r) for r in (1, 2, 3)), (k, k, k))
            self.assertEqual(tuple(ell(3 * k + 1, 3, r) for r in (1, 2, 3)), (k + 1, k, k))
            self.assertEqual(tuple(ell(3 * k + 2, 3, r) for r in (1, 2, 3)), (k + 1, k + 1, k))
            if k == 0:
                rows_outside_domain += 5    # a in {0,1}, n in {0,1,2}: some l_r with n < r
        for a in range(0, 3 * K + 3):
            self.assertEqual(ell(a, 2, 1), -(-a // 2))
            self.assertEqual(ell(a, 2, 2), a // 2)
            self.assertEqual(ell(a, 3, 1), -(-a // 3))
            self.assertEqual(ell(a, 3, 2), (a + 1) // 3)
            self.assertEqual(ell(a, 3, 3), a // 3)
        SUMMARY["lemma_2_2"] = {"k_range": [0, K], "closed_forms_range": [0, 3 * K + 2],
                                "table_rows_with_k0_outside_stated_domain_but_true_by_formula": rows_outside_domain}


class T23_LaneLemma(unittest.TestCase):
    def test_lemma_2_3_exhaustive(self):
        t0 = time.time()
        cnt = {"task_range": 0, "ext_d_eq_1": 0, "ext_d_eq_max_plus_1": 0, "ext_n_lt_r": 0}
        fails = []
        for q in range(2, Q_MAX + 1):
            for n in range(1, N_MAX + 1):
                for r in range(1, q + 1):
                    l = ell(n, q, r)
                    D = max(2, l)
                    groups = {"task_range": normalised_pairs(2, D), "ext_d_eq_1": [(1, 1)],
                              "ext_d_eq_max_plus_1": normalised_pairs(D + 1, D + 1)}
                    if n < r:
                        groups = {"ext_n_lt_r": normalised_pairs(1, D + 1)}
                    for g, pairs in groups.items():
                        ok_a, ok_b, ok_c, ok_lane = lane_lemma_block(q, n, r, pairs)
                        ok = ok_a & ok_b & ok_c & ok_lane
                        if not ok.all():
                            fails.extend((q, n, r) + pairs[i] for i in np.flatnonzero(~ok)[:5])
                        cnt[g] += len(pairs)
        cnt["seconds"] = round(time.time() - t0, 1)
        cnt["range"] = {"q": [2, Q_MAX], "n": [1, N_MAX], "r": "[1,q]", "d_task": "[2, max(2, l_r)]"}
        cnt["failures"] = len(fails)
        SUMMARY["lemma_2_3_exhaustive"] = cnt
        self.assertEqual(fails, [])

    def test_lemma_2_3_non_normalised_c(self):
        """(b) and (c) do not need 1 <= c <= d (with the set-builder S); only (a) does."""
        a_fail = b_fail = checked = 0
        for q in range(2, 7):
            for n in range(1, (50 if QUICK else 100) + 1):
                for r in range(1, min(q, n) + 1):
                    D = max(2, ell(n, q, r))
                    pairs = [(c, d) for d in range(1, D + 1) for c in range(1 - 2 * d, 3 * d + 1)
                             if not 1 <= c <= d]
                    ok_a, ok_b, ok_c, ok_lane = lane_lemma_block(q, n, r, pairs)
                    a_fail += int((~ok_a).sum())
                    b_fail += int((~(ok_b & ok_c & ok_lane)).sum())
                    checked += len(pairs)
        SUMMARY["lemma_2_3_non_normalised_c"] = {"pairs": checked, "(b)(c)_failures": b_fail,
                                                 "(a)_failures": a_fail}
        self.assertEqual(b_fail, 0)
        self.assertEqual(a_fail, checked)       # 1 <= A <= M fails for every non-normalised c

    def test_lemma_2_3_mutations_are_detected(self):
        res = {}
        for mut in ("A+q", "l+1", "M+q", "phi+q"):
            bad = 0
            for q in range(2, 6):
                for n in range(1, 61):
                    for r in range(1, min(q, n) + 1):
                        ok_a, ok_b, ok_c, ok_lane = lane_lemma_block(q, n, r,
                                                                     normalised_pairs(2, max(2, ell(n, q, r))),
                                                                     mutate=mut)
                        bad += int((~(ok_a & ok_b & ok_c & ok_lane)).sum())
            res[mut] = bad
            self.assertGreater(bad, 0, mut)
        SUMMARY["lemma_2_3_mutations_detected"] = res


class T24_LiftCorollary(unittest.TestCase):
    @staticmethod
    def _hits(L, C):
        """h_L(c, d) for every class of C, by the literal test (t - c) mod d == 0 over t in [L]."""
        T = np.arange(1, L + 1, dtype=np.int64)
        c = np.array([cl[0] for cl in C], dtype=np.int64)
        d = np.array([cl[1] for cl in C], dtype=np.int64)
        return (((T[None, :] - c[:, None]) % d[:, None]) == 0).sum(axis=1)

    def _check_lift(self, C, L, q, r, n, hl):
        """Corollary 2.4 (i)-(iv) for the cover C of length L = l_r(n, q), literally (hl = h_L of C)."""
        F = lift(C, q, r)
        self.assertEqual(ell(n, q, r), L)
        # (i) normalised classes (and M = qd >= 2q)
        self.assertTrue(all(1 <= A <= M and M >= 2 * q for A, M in F))
        # (ii) moduli q*mod(C), pairwise distinct, (c,d) -> (A,M) a bijection C -> lift
        self.assertEqual(sorted(M for _, M in F), sorted(q * d for _, d in C))
        self.assertEqual(len({M for _, M in F}), len(C))
        self.assertEqual(len(set(F)), len(C))
        # (iii) S_n(A,M) inside Lambda_r and partition Lambda_r; (iv) hit counts preserved and >= 2
        X = np.arange(1, n + 1, dtype=np.int64)
        a = np.array([A for A, _ in F], dtype=np.int64)
        m = np.array([M for _, M in F], dtype=np.int64)
        inS = ((X[None, :] - a[:, None]) % m[:, None]) == 0
        in_lane = ((X - r) % q) == 0
        self.assertFalse(inS[:, ~in_lane].any())
        self.assertTrue((inS.sum(axis=0)[in_lane] == 1).all())
        hS = inS.sum(axis=1)
        self.assertTrue((hS == hl).all() and (hS >= 2).all())

    def test_corollary_2_4_enumerated_covers(self):
        pool = enumerated_pool()
        lifts = 0
        for L, covers in pool.items():
            for C in covers:
                self.assertTrue(is_cover(L, C))
                hl = self._hits(L, C)
                for q in range(2, Q_MAX + 1):
                    for r in range(1, q + 1):
                        for n in range(r + q * (L - 1), r + q * L):     # all n with l_r(n, q) = L
                            self._check_lift(C, L, q, r, n, hl)
                            lifts += 1
        SUMMARY["corollary_2_4_enumerated"] = {"covers": sum(len(v) for v in pool.values()), "lifts": lifts}

    def test_corollary_2_4_certificates(self):
        certs = checked_certificates()
        lifts = 0
        k = 0
        for fam in ("P", "N3", "M3"):
            for L, C in sorted(certs[fam].items()):
                qs = [2, 3]
                if k % (29 if QUICK else 7) == 0:
                    qs += list(range(4, Q_MAX + 1))
                k += 1
                hl = self._hits(L, C)
                for q in qs:
                    for r in range(1, q + 1):
                        ns = range(r + q * (L - 1), r + q * L) if q <= 3 else [r + q * (L - 1)]
                        for n in ns:
                            self._check_lift(C, L, q, r, n, hl)
                            lifts += 1
        SUMMARY["corollary_2_4_certificates"] = {"certificates": k, "lifts": lifts}


class T25_SingleLaneClass(unittest.TestCase):
    def test_lemma_2_5(self):
        cnt = {"q_le_n": 0, "r_le_n_lt_q_(outside stated hypothesis)": 0}
        for q in range(2, Q_MAX + 1):
            for r in range(1, q + 1):
                for n in range(r, N_MAX + 1):
                    s = S(n, r, q)
                    self.assertTrue(1 <= r <= q)
                    self.assertEqual(s, lane(n, q, r))
                    self.assertEqual(len(s), ell(n, q, r))
                    cnt["q_le_n" if n >= q else "r_le_n_lt_q_(outside stated hypothesis)"] += 1
        SUMMARY["lemma_2_5"] = cnt


@functools.lru_cache(None)
def lane_pool(L, doubled=True):
    """Covers of [L] usable on a lane: exhaustive enumeration (L <= ENUM_MAX), certificates, the covers
    N3(L) / M3(L) built by Propositions 4.1 / 4.2, and 'doubled' covers {(1,2)} u 2.C for C in the pool
    of floor(L/2) (checked literally before use).  Every member is a cover of [L]."""
    pool = list(enumerated_pool().get(L, []))
    certs = checked_certificates()
    cands = [certs[fam].get(L) for fam in ("P", "N3", "M3")] + [n3_cover(L), m3_cover(L)]
    if doubled and L >= 34:
        cands += [[(1, 2)] + lift(C, 2, 2) for C in lane_pool(L // 2, False)[:6]]
    for C in cands:
        if not C:
            continue
        C = tuple(sorted(C, key=lambda cl: cl[1]))
        if C not in pool:
            assert is_cover(L, C), (L, C)
            pool.append(C)
    return tuple(pool)


def assembly_hypotheses_ok(n, q, F):
    """Hypotheses (i)-(iii) of Lemma 2.6, checked literally."""
    allm = []
    for r in range(1, q + 1):
        lam = lane(n, q, r)
        sets = [S(n, A, M) for A, M in F[r]]
        if any(not s <= lam for s in sets):                                  # (i) contained
            return False, "i"
        if sum(len(s) for s in sets) != len(lam) or set().union(*sets) != lam:  # (i) partition
            return False, "i"
        if any(len(s) < 2 for s in sets):                                    # (ii)
            return False, "ii"
        if not all(1 <= A <= M and M >= 2 for A, M in F[r]):
            return False, "class"
        allm += [M for _, M in F[r]]
    if len(set(allm)) != len(allm):                                          # (iii)
        return False, "iii"
    return True, ""


class T26_Assembly(unittest.TestCase):
    def test_lemma_2_6_random_lane_covers(self):
        """Random q, n, lane roles and lane covers.  Every instance satisfies (i) and (ii).  If the lanes'
        d-sets are pairwise disjoint, (iii) holds and the union must be a cover (positive instance);
        otherwise (iii) fails and exactly (C1) must fail (negative instance)."""
        rng = random.Random(SEED)
        stats = {"trials": 0, "positive_(i)-(iii)_hold_and_cover": {}, "negative_(iii)_fails_and_only_C1_fails": {},
                 "skipped_empty_pool": 0, "positive_with_single_class_lane": 0,
                 "positive_without_single_class_lane": 0}
        for _ in range(N_RANDOM_ASSEMBLY):
            q = rng.choice([2, 2, 3, 3, 4])
            hi = {2: 1400, 3: 1500, 4: 1200}[q] if not QUICK else {2: 500, 3: 600, 4: 400}[q]
            n = rng.randint(17 * q, hi)
            stats["trials"] += 1
            Ls = {r: ell(n, q, r) for r in range(1, q + 1)}
            single = rng.choice(list(Ls)) if rng.random() < 0.4 else None
            F, dsets, ok = {}, [], True
            for r in rng.sample(list(Ls), q):
                if r == single:
                    F[r] = [(r, q)]                                  # Lemma 2.5 class = lift of (1, 1)
                    dsets.append({1})
                    continue
                pool = lane_pool(Ls[r])
                if not pool:
                    ok = False
                    break
                used = set().union(*dsets) if dsets else set()
                disjoint = [C for C in pool if not used & {d for _, d in C}]
                C = rng.choice(disjoint if disjoint and rng.random() < 0.8 else pool)
                dsets.append({d for _, d in C})
                F[r] = lift(C, q, r)
            if not ok:
                stats["skipped_empty_pool"] += 1
                continue
            Call = [cl for r in F for cl in F[r]]
            pairwise_disjoint = sum(len(s) for s in dsets) == len(set().union(*dsets))
            hyp, why = assembly_hypotheses_ok(n, q, F)
            probs = cover_problems(n, Call)
            if pairwise_disjoint:
                self.assertTrue(hyp, why)
                self.assertEqual(probs, [], (n, q))                        # conclusion of Lemma 2.6
                key = "positive_(i)-(iii)_hold_and_cover"
                stats["positive_with_single_class_lane" if single else "positive_without_single_class_lane"] += 1
            else:
                self.assertEqual((hyp, why), (False, "iii"))
                self.assertEqual(probs, ["C1"], (n, q))
                key = "negative_(iii)_fails_and_only_C1_fails"
            stats[key][q] = stats[key].get(q, 0) + 1
        SUMMARY["lemma_2_6_random"] = stats
        pos = stats["positive_(i)-(iii)_hold_and_cover"]
        self.assertTrue(pos.get(2, 0) > 0 and pos.get(3, 0) > 0, stats)
        self.assertGreater(stats["positive_without_single_class_lane"], 0, stats)
        self.assertGreater(sum(stats["negative_(iii)_fails_and_only_C1_fails"].values()), 0, stats)

    def test_lemma_2_6_all_pairs_q2(self):
        """q = 2: every pair of lane covers from the exhaustive pools (plus the single class on one lane).
        Disjoint d-sets: the union must be a cover.  Overlapping d-sets: (C1) must fail, and only (C1)."""
        pool = enumerated_pool()
        pos = neg = 0
        for n in range(34, 2 * ENUM_MAX + 2):
            L1, L2 = ell(n, 2, 1), ell(n, 2, 2)
            if L1 > ENUM_MAX or L2 > ENUM_MAX:
                continue
            opts1 = [((1, 1),)] + list(pool[L1])           # (1,1) = trivial cover, lifts to the class (r, 2)
            opts2 = [((1, 1),)] + list(pool[L2])
            for C1 in opts1:
                for C2 in opts2:
                    F = {1: lift(C1, 2, 1), 2: lift(C2, 2, 2)}
                    Call = F[1] + F[2]
                    d1, d2 = {d for _, d in C1}, {d for _, d in C2}
                    probs = cover_problems(n, Call)
                    if d1 & d2:
                        self.assertEqual(probs, ["C1"], (n, C1, C2))
                        neg += 1
                    else:
                        self.assertTrue(assembly_hypotheses_ok(n, 2, F)[0])
                        self.assertEqual(probs, [], (n, C1, C2))
                        pos += 1
        SUMMARY["lemma_2_6_all_pairs_q2"] = {"n_range": [34, 2 * ENUM_MAX + 1], "positive": pos,
                                             "negative_(iii)_violated": neg}
        self.assertGreater(pos, 0)
        self.assertGreater(neg, 0)

    def test_lemma_2_6_random_generated_lane_covers(self):
        """Lane covers drawn by a randomised search (no pool): q = 2, lanes of length 20..25.
        Disjoint d-sets: the union must be a cover; overlapping d-sets: exactly (C1) must fail."""
        rng = random.Random(SEED + 1)
        stats = {"trials": 0, "positive": 0, "negative": 0, "generator_gave_up": 0}
        for _ in range(10 if QUICK else 40):
            n = rng.randint(40, 50)
            stats["trials"] += 1
            single = rng.choice([None, None, 1, 2])
            F, dsets = {}, []
            for r in (1, 2):
                if r == single:
                    F[r] = [(r, 2)]
                    dsets.append({1})
                    continue
                C = random_cover(ell(n, 2, r), rng, node_limit=20000, tries=3)
                if C is None:
                    break
                self.assertTrue(is_cover(ell(n, 2, r), C))
                dsets.append({d for _, d in C})
                F[r] = lift(C, 2, r)
            if len(F) < 2:
                stats["generator_gave_up"] += 1
                continue
            probs = cover_problems(n, F[1] + F[2])
            if dsets[0] & dsets[1]:
                self.assertEqual(probs, ["C1"])
                stats["negative"] += 1
            else:
                self.assertTrue(assembly_hypotheses_ok(n, 2, F)[0])
                self.assertEqual(probs, [])
                stats["positive"] += 1
        SUMMARY["lemma_2_6_random_generated"] = stats
        self.assertGreater(stats["positive"] + stats["negative"], 0)

    def test_lemma_2_6_negative_controls(self):
        """Dropping (i), (ii) or (iii) breaks the conclusion in the predicted way (and only that way)."""
        certs = checked_certificates()
        out = {"iii_violated": 0, "ii_violated": 0, "i_violated_drop": 0, "i_violated_overlap": 0}
        for n in range(2 * 41 - 1, 2 * 100 + 1):                  # q = 2, lane 1 carries an N3 certificate
            L1, L2 = ell(n, 2, 1), ell(n, 2, 2)
            C1 = certs["N3"].get(L1)
            if C1 is None:
                continue
            d1 = {d for _, d in C1}
            base = lift(C1, 2, 1) + [(2, 2)]
            self.assertEqual(cover_problems(n, base), [])
            # (iii) violated: lane 2 carries the lift of a cover sharing a d with lane 1's cover
            for fam in ("P", "N3", "M3"):
                C2 = certs[fam].get(L2)
                if C2 is not None and {d for _, d in C2} & d1:
                    self.assertEqual(cover_problems(n, lift(C1, 2, 1) + lift(C2, 2, 2)), ["C1"])
                    out["iii_violated"] += 1
            # (ii) violated: lane 2 covered by singletons (2t, 2 D_t), distinct D_t > L2: only (C3) fails
            D = [d for d in range(L2 + 1, 10 * n) if d not in d1][:L2]
            sing = [(phi(2, 2, t), 2 * D[t - 1]) for t in range(1, L2 + 1)]
            self.assertTrue(all(1 <= A <= M for A, M in sing))
            self.assertEqual(cover_problems(n, lift(C1, 2, 1) + sing), ["C3"])
            out["ii_violated"] += 1
            # (i) violated: drop one class of lane 1 (points uncovered): only (C2) fails
            self.assertEqual(cover_problems(n, base[1:]), ["C2"])
            out["i_violated_drop"] += 1
            # (i) violated: an extra class (1, 2e), e unused, with >= 2 hits overlaps lane 1: only (C2) fails
            e = next(e for e in range(2, (n - 1) // 2 + 1) if e not in d1)
            self.assertEqual(cover_problems(n, base + [(1, 2 * e)]), ["C2"])
            out["i_violated_overlap"] += 1
        SUMMARY["lemma_2_6_negative_controls"] = out
        self.assertTrue(all(v > 0 for v in out.values()), out)

    def test_hypotheses_i_ii_force_lifted_classes(self):
        """If S_n(A, M) lies in one lane Lambda_r and has >= 2 points, then q | M and A = r (mod q):
        every family allowed by Lemma 2.6 (i)+(ii) is the lift of a (generalised) cover of [l_r]."""
        cnt = 0
        for q in range(2, 8):
            for n in range(1, (50 if QUICK else 90) + 1):
                for M in range(2, n + 1):
                    for A in range(1, M + 1):
                        s = S(n, A, M)
                        if len(s) < 2:
                            continue
                        rs = {(x - 1) % q + 1 for x in s}
                        if len(rs) == 1:
                            r = rs.pop()
                            self.assertEqual(M % q, 0)
                            self.assertEqual((A - r) % q, 0)
                            cnt += 1
        SUMMARY["lemma_2_6_structure_classes_checked"] = cnt


class T3_Valuation(unittest.TestCase):
    @staticmethod
    def _l31(D):
        U = [2] + [2 * d for d in D]
        return len(set(U)) == len(D) + 1 and all(u % 3 for u in U)

    @staticmethod
    def _l32(DN, DM):
        A, B, C = {3}, [3 * d for d in DN], [3 * d for d in DM]
        inj = len(set(B)) == len(DN) and len(set(C)) == len(DM)
        disj = not (A & set(B)) and not (A & set(C)) and not (set(B) & set(C))
        div = all(x % 3 == 0 and x >= 3 for x in list(A) + B + C)
        return inj and disj and div

    def test_lemma_3_1(self):
        ground = [d for d in range(2, 21) if d % 3]
        n_sub = 0
        for k in range(len(ground) + 1):
            for D in itertools.combinations(ground, k):
                self.assertTrue(self._l31(D))
                n_sub += 1
        for L, C in checked_certificates()["N3"].items():
            self.assertTrue(self._l31(sorted({m for _, m in C})))
        neg_one = sum(not self._l31(D + (1,)) for D in itertools.combinations(ground[:6], 2))
        neg_three = sum(not self._l31(D + (3,)) for D in itertools.combinations(ground[:6], 2))
        SUMMARY["lemma_3_1"] = {"subsets": n_sub, "ground": ground,
                                "N3_certificate_sets": len(checked_certificates()["N3"]),
                                "negative_control_1_in_D_rejected": neg_one,
                                "negative_control_3_in_D_rejected": neg_three}
        self.assertEqual(neg_one, 15)
        self.assertEqual(neg_three, 15)

    def test_lemma_3_2(self):
        gN = [d for d in range(2, 17) if d % 3]
        gM = [d for d in range(3, 28, 3)]
        subsN = [D for k in range(len(gN) + 1) for D in itertools.combinations(gN, k)]
        subsM = [D for k in range(len(gM) + 1) for D in itertools.combinations(gM, k)]
        if QUICK:
            subsN, subsM = subsN[::7], subsM[::5]
        pairs = 0
        for DN in subsN:
            for DM in subsM:
                self.assertTrue(self._l32(DN, DM))
                pairs += 1
        certs = checked_certificates()
        cert_pairs = 0
        for CN in certs["N3"].values():
            DN = sorted({m for _, m in CN})
            for CM in certs["M3"].values():
                self.assertTrue(self._l32(DN, sorted({m for _, m in CM})))
                cert_pairs += 1
        neg = {"1_in_D_N": not self._l32((1, 2), (3,)),
               "D_N_with_multiple_of_3": not self._l32((3,), (3,)),
               "D_M_with_non_multiple_of_3": not self._l32((2,), (2,))}
        SUMMARY["lemma_3_2"] = {"subset_pairs": pairs, "ground_N": gN, "ground_M": gM,
                                "certificate_pairs": cert_pairs, "negative_controls_rejected": neg}
        self.assertTrue(all(neg.values()))


class T4_Propositions(unittest.TestCase):
    def test_proposition_4_1_both_assignments(self):
        cnt = {"(r,r_s)=(2,1)": 0, "(r,r_s)=(1,2)": 0}
        min_a = None
        for a in range(2, A41_MAX + 1):
            for r, rs in ((2, 1), (1, 2)):
                if ell(a, 2, rs) < 2:
                    continue
                C = n3_cover(ell(a, 2, r))
                if C is None:
                    continue
                self.assertTrue(is_cover(ell(a, 2, r), C, "N3"))
                Cp = [(rs, 2)] + lift(C, 2, r)
                self.assertEqual(cover_problems(a, Cp, "N3"), [], (a, r, rs))
                cnt["(r,r_s)=(%d,%d)" % (r, rs)] += 1
                min_a = a if min_a is None else min(min_a, a)
        # negative control: a P cover (moduli may be multiples of 3) in place of the N3 cover
        certs = checked_certificates()
        neg = {"instances": 0, "N3_predicate_fails": 0, "cover_fails": 0}
        for a in range(34, 2 * 330 + 2):
            C = certs["P"].get(ell(a, 2, 2))
            if C is None:
                continue
            probs = cover_problems(a, [(1, 2)] + lift(C, 2, 2), "N3")
            neg["instances"] += 1
            neg["N3_predicate_fails"] += "family-N3" in probs
            neg["cover_fails"] += any(p in probs for p in ("C1", "C2", "C3"))
        SUMMARY["proposition_4_1"] = {"a_range": [2, A41_MAX], "instances": cnt,
                                      "smallest_a_with_an_instance": min_a,
                                      "negative_control_P_cover_on_lane_2": neg}
        self.assertTrue(all(v > 0 for v in cnt.values()))
        self.assertEqual(neg["cover_fails"], 0)       # still a cover (Lemma 3.1 not needed for that) ...
        self.assertGreater(neg["N3_predicate_fails"], 0)   # ... but not an N3 cover

    def test_proposition_4_2_all_assignments(self):
        cnt = {str(p): 0 for p in itertools.permutations((1, 2, 3))}
        min_n = None
        for n in range(3, N42_MAX + 1):
            for rs, ri, rv in itertools.permutations((1, 2, 3)):
                if ell(n, 3, rs) < 2:
                    continue
                CN, CM = n3_cover(ell(n, 3, ri)), m3_cover(ell(n, 3, rv))
                if CN is None or CM is None:
                    continue
                self.assertTrue(is_cover(ell(n, 3, ri), CN, "N3"))
                self.assertTrue(is_cover(ell(n, 3, rv), CM, "M3"))
                Cp = [(rs, 3)] + lift(CN, 3, ri) + lift(CM, 3, rv)
                self.assertEqual(cover_problems(n, Cp, "M3"), [], (n, rs, ri, rv))
                cnt[str((rs, ri, rv))] += 1
                min_n = n if min_n is None else min(min_n, n)
        # negative controls: P covers in place of the M3 cover or of the N3 cover (section 10.4)
        certs = checked_certificates()
        neg = {"P_on_M3_lane": {"instances": 0, "C1_collisions": 0},
               "P_on_N3_lane": {"instances": 0, "C1_collisions": 0}}
        for n in range(3 * 17, 3 * 330 + 3):
            L1, L2, L3 = (ell(n, 3, r) for r in (1, 2, 3))
            CN, CP1, CP2 = n3_cover(L2), certs["P"].get(L1), certs["P"].get(L2)
            CM = m3_cover(L1)
            if CN is not None and CP1 is not None and L3 >= 2:
                probs = cover_problems(n, [(3, 3)] + lift(CN, 3, 2) + lift(CP1, 3, 1))
                neg["P_on_M3_lane"]["instances"] += 1
                neg["P_on_M3_lane"]["C1_collisions"] += "C1" in probs
                self.assertTrue(set(probs) <= {"C1"})
            if CM is not None and CP2 is not None and L3 >= 2:
                probs = cover_problems(n, [(3, 3)] + lift(CP2, 3, 2) + lift(CM, 3, 1))
                neg["P_on_N3_lane"]["instances"] += 1
                neg["P_on_N3_lane"]["C1_collisions"] += "C1" in probs
                self.assertTrue(set(probs) <= {"C1"})
        SUMMARY["proposition_4_2"] = {"n_range": [3, N42_MAX], "instances_by_(r_s,r_i,r_v)": cnt,
                                      "smallest_n_with_an_instance": min_n, "negative_controls": neg}
        self.assertTrue(all(v > 0 for v in cnt.values()), cnt)
        self.assertGreater(neg["P_on_M3_lane"]["C1_collisions"], 0)


# ----------------------------------------------------------------------------------------------
# z3 (required for publication verification)
# ----------------------------------------------------------------------------------------------
import z3


LAST_Z3_MODEL = {}


def z3_check(constraints, timeout_ms=60000):
    """Check the conjunction; 'unsat' means the negated statement has no model, i.e. it is proved."""
    s = z3.Solver()
    s.set("timeout", timeout_ms)
    s.add(*constraints)
    t0 = time.time()
    res = s.check()
    if res == z3.unknown:
        print("Z3_UNKNOWN:", s.reason_unknown(), flush=True)
    LAST_Z3_MODEL.clear()
    if res == z3.sat:
        mdl = s.model()
        LAST_Z3_MODEL.update({str(v): mdl[v] for v in mdl.decls()})
    return str(res), round(time.time() - t0, 2)


def verify_mutated_counterexample(qv, part, mutate, model):
    """Literal re-check (plain Python integers) that z3's model refutes the MUTATED Lemma 2.3(b)."""
    g = {k: int(str(v)) for k, v in model.items() if str(v).lstrip("-").isdigit()}
    n, r, c, d, x = (g.get(v, 0) for v in ("n", "r", "c", "d", "x"))
    q = qv
    if not (1 <= r <= q and n >= r and d >= 1 and 1 <= c <= d):
        return False
    A = r + q * c if mutate == "A+q" else r + q * (c - 1)
    M = q * d
    L = ell(n, q, r) + (1 if mutate == "l+1" else 0)
    in_S = 1 <= x <= n and (x - A) % M == 0
    t = (x - r) // q + 1
    in_img = (x - r) % q == 0 and 1 <= t <= L and (t - c) % d == 0     # phi_r injective: t is unique
    return (in_img and not in_S) if part == "b_sup" else (in_S and not in_img)


def z3_lane_lemma(qval, part, encoding="witness", mode="forall", mutate=None, timeout_ms=60000):
    """Negation of one part of Lemma 2.3 for q = qval (None: symbolic q >= 2).  'unsat' = proved.
    witness encoding: m | y is written as  exists k: y = k m  (the definition);  mode 'forall' keeps the
    universal quantifiers produced by the negation, mode 'inst' replaces them by the one relevant instance
    (sound for 'unsat' only).  encoding 'mod' uses z3's non-linear `%` instead."""
    n, r, c, d, x, t, j, k, t2 = z3.Ints("n r c d x t j k t2")
    q = z3.Int("q") if qval is None else qval
    A = r + q * (c - 1) if mutate != "A+q" else r + q * c
    M = q * d
    L = (n - r) / q + 1 if mutate != "l+1" else (n - r) / q + 2   # SMT-LIB div; q > 0 => floor
    hyp = [1 <= r, r <= q, n >= r, d >= 1, 1 <= c, c <= d]
    if qval is None:
        hyp.append(q >= 2)
    if part == "a":
        return z3_check(hyp + [z3.Not(z3.And(1 <= A, A <= M, M >= 2))], timeout_ms)
    if part == "c_injective":
        return z3_check(hyp + [r + q * (t - 1) == r + q * (t2 - 1), t != t2], timeout_ms)
    if encoding == "witness":
        if part == "b_sup":        # x = phi_r(t), t in S_l(c,d)  =>  x in S_n(A,M)
            cons = [1 <= t, t <= L, t - c == j * d, x == r + q * (t - 1)]
            notlhs = z3.Or(x < 1, x > n, z3.ForAll([k], x - A != k * M)) if mode == "forall" \
                else z3.Or(x < 1, x > n, x - A != j * M)
            return z3_check(hyp + cons + [notlhs], timeout_ms)
        if part == "b_sub":        # x in S_n(A,M)  =>  x = phi_r(t) for some t in S_l(c,d)
            cons = [1 <= x, x <= n, x - A == k * M]
            if mode == "forall":
                notrhs = z3.ForAll([t, j], z3.Not(z3.And(1 <= t, t <= L, t - c == j * d, x == r + q * (t - 1))))
            else:
                tx = (x - r) / q + 1
                notrhs = z3.Not(z3.And(1 <= tx, tx <= L, tx - c == k * d, x == r + q * (tx - 1)))
            return z3_check(hyp + cons + [notrhs], timeout_ms)
    if encoding == "mod":          # the direct `%` encoding (non-linear mod); may time out
        lhs = z3.And(1 <= x, x <= n, (x - A) % M == 0)
        if part == "b_sup":
            return z3_check(hyp + [1 <= t, t <= L, (t - c) % d == 0, x == r + q * (t - 1), z3.Not(lhs)],
                            timeout_ms)
        tx = (x - r) / q + 1
        return z3_check(hyp + [lhs, z3.Not(z3.And(1 <= tx, tx <= L, (tx - c) % d == 0,
                                                  x == r + q * (tx - 1)))], timeout_ms)
    raise ValueError(part)


class T9_Z3(unittest.TestCase):
    def test_lemma_2_3_symbolic(self):
        res = {"z3_version": z3.get_version_string()}
        for qv in (2, 3, None):
            key = "q=%s" % ("symbolic" if qv is None else qv)
            res[key] = {
                "(a)": z3_lane_lemma(qv, "a"),
                # Explicit witnesses prove the same inclusions, for symbolic q too.
                # Forward witness: k=j. Inverse: t=(x-r)/q+1, j=k.
                # A counterexample with no witness also fails these witnesses;
                # UNSAT of that larger counterexample set proves the original.
                "(b) phi(S_l) subset S_n, explicit witness": z3_lane_lemma(qv, "b_sup", mode="inst"),
                "(b) S_n subset phi(S_l), explicit witnesses": z3_lane_lemma(qv, "b_sub", mode="inst"),
                "(c) phi_r injective": z3_lane_lemma(qv, "c_injective"),
            }
            for name, (verdict, _) in res[key].items():
                self.assertEqual(verdict, "unsat", (key, name))
        # the direct `%` encoding: reported, not asserted (z3's non-linear `mod` is erratic)
        res["mod_encoding_(reported_only)"] = {
            "q=%d %s" % (qv, part): z3_lane_lemma(qv, part, encoding="mod", timeout_ms=60000 if not QUICK else 10000)
            for qv in (2, 3) for part in ("b_sup", "b_sub")}
        # sanity: mutated statements must be refuted; each z3 model is re-checked literally in Python
        muts = {}
        for qv in (2, 3):
            for mut in ("A+q", "l+1"):
                refuted = False
                for part in ("b_sup", "b_sub"):
                    verdict, secs = z3_lane_lemma(qv, part, mode="forall", mutate=mut)
                    ok = verdict == "sat" and verify_mutated_counterexample(qv, part, mut, dict(LAST_Z3_MODEL))
                    muts["q=%d %s %s" % (qv, mut, part)] = [verdict, secs, "model verified" if ok else "-"]
                    refuted |= ok
                self.assertTrue(refuted, (qv, mut))
        res["mutations_(a verified counterexample is required)"] = muts
        SUMMARY["z3_lemma_2_3"] = res

    def test_lemma_2_1_2_2_and_steps_symbolic(self):
        out = {}
        n, r, t, t2, x, j, a = z3.Ints("n r t t2 x j a")
        for qv in (2, 3, None):
            q = z3.Int("q") if qv is None else qv
            base = [1 <= r, r <= q, n >= r] + ([q >= 2] if qv is None else [])
            L = (n - r) / q + 1
            key = "q=%s" % ("symbolic" if qv is None else qv)
            out[key] = {
                "2.1(a) phi_r maps [l_r] into [n] (phi_r(t) = r mod q by its form)": z3_check(base + [1 <= t, t <= L, z3.Or(
                    r + q * (t - 1) < 1, r + q * (t - 1) > n)]),
                # If x-r=j*q, the inverse witness is t=j+1. Proving this
                # particular witness works proves existence without quantifier search.
                "2.1(a) onto Lambda_r, explicit witness t=j+1": z3_check(base + [1 <= x, x <= n, x - r == j * q,
                                                          z3.Or(j + 1 < 1, j + 1 > L, x != r + q * j)]),
            }
        for qv in (2, 3):
            Ls = [(n - rr) / qv + 1 for rr in range(1, qv + 1)]
            nonneg = [n >= qv]
            out["q=%d" % qv]["2.1(b) sum = n (n >= q)"] = z3_check(nonneg + [sum(Ls) != n])
            out["q=%d" % qv]["2.1(c) bounds and monotone (n >= q)"] = z3_check(nonneg + [z3.Or(
                *[z3.Or(Ls[i] < n / qv, Ls[i] > (n + qv - 1) / qv) for i in range(qv)],
                *[Ls[i] < Ls[i + 1] for i in range(qv - 1)])])
        out["2.2 closed forms (all n >= 0)"] = z3_check([n >= 0, z3.Or(
            (n - 1) / 2 + 1 != (n + 1) / 2, (n - 2) / 2 + 1 != n / 2, (n - 1) / 3 + 1 != (n + 2) / 3,
            (n - 2) / 3 + 1 != (n + 1) / 3, (n - 3) / 3 + 1 != n / 3)])
        out["Thm A step: a >= 82 => 41 <= l_2(a,2) < a and l_1(a,2) >= 2"] = z3_check(
            [a >= 82, z3.Or((a - 2) / 2 + 1 < 41, (a - 2) / 2 + 1 >= a, (a - 1) / 2 + 1 < 2)])
        out["Thm B step: n >= 327 => 109 <= l_1 < n, l_2 >= 41, l_3 >= 2"] = z3_check(
            [n >= 327, z3.Or((n - 1) / 3 + 1 < 109, (n - 1) / 3 + 1 >= n, (n - 2) / 3 + 1 < 41, (n - 3) / 3 + 1 < 2)])
        d, e = z3.Ints("d e")
        out["3.1 pointwise: d >= 2, 3 !| d => 2d != 2, 3 !| 2d"] = z3_check(
            [d >= 2, d % 3 != 0, z3.Or(2 * d == 2, (2 * d) % 3 == 0)])
        out["3.1 injective: 2d = 2e => d = e"] = z3_check([2 * d == 2 * e, d != e])
        out["3.2 pointwise: 3 !| d >= 2, 3 | e >= 2 => 3d, 3e, 3 pairwise distinct"] = z3_check(
            [d >= 2, d % 3 != 0, e >= 2, e % 3 == 0, z3.Or(3 * d == 3, 3 * e == 3, 3 * d == 3 * e)])
        for key, val in out.items():
            items = val.items() if isinstance(val, dict) else [(key, val)]
            for name, (verdict, _) in items:
                self.assertEqual(verdict, "unsat", (key, name))
        SUMMARY["z3_other"] = out


def tearDownModule():
    text = json.dumps(SUMMARY, indent=1, default=str)
    print("\nAUDIT_A1_SUMMARY " + text)
    if SUMMARY_OUT:
        Path(SUMMARY_OUT).write_text(text + "\n")


SUMMARY_OUT = None
if __name__ == "__main__":
    argv = [a for a in sys.argv if a != "--quick"]
    if "--summary-out" in argv:
        i = argv.index("--summary-out")
        SUMMARY_OUT = argv[i + 1]
        del argv[i:i + 2]
    unittest.main(argv=argv, verbosity=2)
