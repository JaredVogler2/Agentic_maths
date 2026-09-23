#!/usr/bin/env python3
"""Computational sanity checks for research/P04_THEORY.md (theory agent).

Every function named ``check_*`` tests one lemma of P04_THEORY.md (the lemma
number is in its docstring) and returns a dict with at least ``{"ok": bool}``.
``python3 src/p04/theory_checks.py quick`` runs all fast checks (about 1 minute,
single thread).  ``python3 src/p04/theory_checks.py mod4 LO HI`` runs the
modulus-4 exclusion scan of Theorem 4.3 for H = 3 and appends one ledger line
per n.

Conventions (as in the theory note).  A *class* is (a, m) with m >= 2 and
1 <= a <= m; for a fixed n it is the set S(a, m) = {a, a+m, ...} ∩ [1, n]
(every point of [1, n] in the residue class a mod m).  An *H-cover* of length
n is a set of classes with pairwise distinct moduli that partitions [1, n] and
has |S| >= H for every class.  H = 2 is the ordinary IRDCS, H = 3 is P04.

This file is independent of the production solvers: it has its own class
generator, its own enumerator (plain depth-first search on the least uncovered
point) and its own plain verifier.  CP-SAT (<= 2 workers) and GLOP are used
only for the relaxation experiments of Sections 4 and 7.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = os.path.join(REPO, "results", "P04", "ledger.jsonl")

Class = Tuple[int, int]  # (a, m)


# ---------------------------------------------------------------------------
# basic objects
# ---------------------------------------------------------------------------

def pts(a: int, m: int, n: int) -> Tuple[int, ...]:
    """S(a, m) as a tuple (a need not be normalised; only points in [1, n])."""
    a0 = (a - 1) % m + 1  # least positive representative in [1, m]
    return tuple(range(a0, n + 1, m))


def hits(a: int, m: int, n: int) -> int:
    return len(pts(a, m, n))


def candidates(n: int, H: int, moduli: Optional[Iterable[int]] = None) -> List[Class]:
    """All normalised classes (a, m), 1 <= a <= m, with >= H points in [1, n]."""
    out = []
    for m in (range(2, n + 1) if moduli is None else moduli):
        for a in range(1, m + 1):
            if a + (H - 1) * m <= n:
                out.append((a, m))
    return out


def verify_cover(n: int, classes: Sequence[Class], H: int) -> bool:
    """Plain definition-level verifier (loops over every x and class)."""
    ms = [m for _, m in classes]
    if not classes or len(set(ms)) != len(ms) or min(ms) < 2:
        return False
    cnt = [0] * (n + 1)
    for a, m in classes:
        k = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cnt[x] += 1
                k += 1
        if k < H:
            return False
    return all(cnt[x] == 1 for x in range(1, n + 1))


def normalise(n: int, classes: Sequence[Class]) -> List[Class]:
    return sorted(((a - 1) % m + 1, m) for a, m in classes)


def enumerate_covers(n: int, H: int, limit: Optional[int] = None) -> List[List[Class]]:
    """All H-covers of [1, n] (unordered sets of classes), by DFS on the least
    uncovered point: that point is necessarily the least element (= normalised
    start a) of its class, so it is enough to try every unused modulus m >= a."""
    full = (1 << n) - 1
    masks: Dict[Class, int] = {}
    for a, m in candidates(n, H):
        mk = 0
        for x in range(a, n + 1, m):
            mk |= 1 << (x - 1)
        masks[(a, m)] = mk
    by_start: Dict[int, List[Tuple[int, int]]] = {a: [] for a in range(1, n + 1)}
    for (a, m), mk in masks.items():
        by_start[a].append((m, mk))
    out: List[List[Class]] = []
    used = [False] * (n + 2)
    chosen: List[Class] = []

    def rec(cov: int) -> bool:
        if cov == full:
            out.append(sorted(chosen))
            return limit is not None and len(out) >= limit
        x = ((~cov) & (cov + 1)).bit_length()  # least uncovered point
        for m, mk in by_start[x]:
            if used[m] or (mk & cov):
                continue
            used[m] = True
            chosen.append((x, m))
            stop = rec(cov | mk)
            chosen.pop()
            used[m] = False
            if stop:
                return True
        return False

    rec(0)
    return out


def reflect(n: int, classes: Sequence[Class]) -> List[Class]:
    """Image under x -> n+1-x (Lemma 1.6)."""
    out = []
    for a, m in classes:
        S = pts(a, m, n)
        out.append((n + 1 - S[-1], m))
    return sorted(out)


# ---------------------------------------------------------------------------
# ledger
# ---------------------------------------------------------------------------

def git_commit() -> str:
    try:
        import subprocess
        return subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except Exception:  # pragma: no cover
        return "unknown"


def ledger_append(rec: dict, ledger: Optional[str] = LEDGER) -> None:
    """Append one JSON line (append-only, fcntl lock), same schema as the other agents."""
    if ledger is None:
        return
    import fcntl
    line = json.dumps(rec, sort_keys=True) + "\n"
    with open(ledger, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            fh.write(line)
            fh.flush()
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


# ---------------------------------------------------------------------------
# Section 1: normal form, hit counts, positions, windows
# ---------------------------------------------------------------------------

def check_hit_count_formula(nmax: int = 80) -> dict:
    """Lemma 1.1: for 1 <= a <= m, k = |S(a,m)| is floor(n/m) or ceil(n/m), and k = ceil(n/m) > floor(n/m)
    iff a <= n mod m; moreover (k-1)m <= n-1 and (k+1)m >= n+1 (for m <= n) and the gaps s = a-1, t = n-e lie
    in [0, m-1] with (k-1)m + s + t = n-1."""
    bad = []
    for n in range(1, nmax + 1):
        for m in range(2, n + 1):
            for a in range(1, m + 1):
                S = pts(a, m, n)
                k = len(S)
                if k not in (n // m, -(-n // m)):
                    bad.append(("k", n, a, m))
                if (n % m and ((k == -(-n // m)) != (a <= n % m))):
                    bad.append(("ceil", n, a, m))
                if k >= 1:
                    s, t = a - 1, n - S[-1]
                    if not (0 <= s <= m - 1 and 0 <= t <= m - 1 and (k - 1) * m + s + t == n - 1):
                        bad.append(("gaps", n, a, m))
                    if not ((k - 1) * m <= n - 1 and (k + 1) * m >= n + 1):
                        bad.append(("window", n, a, m))
    return {"ok": not bad, "bad": bad[:5], "range": f"n<=%d" % nmax}


def check_positions(nmax: int = 150, H: int = 3) -> dict:
    """Lemma 1.2 / 1.3 (H = 3): for every admissible class (a + 2m <= n):
    3a <= n; 3e >= 2n+3; the class meets M = [T+1, n-T] (T = floor(n/3)); a 3-hit class has exactly one point
    in each of [1,T], M, [n-T+1, n]; n-T (resp. T+1) is the middle of a 3-hit class only if n = 3T and the class is
    (T, T) (resp. (1, T)); windows: (n+1)/(k+1) <= m <= (n-1)/(k-1)."""
    assert H == 3
    bad = []
    for n in range(3, nmax + 1):
        T = n // 3
        for a, m in candidates(n, 3):
            S = pts(a, m, n)
            k, e = len(S), S[-1]
            if 3 * a > n or 3 * e < 2 * n + 3:
                bad.append(("pos", n, a, m))
            if not any(T + 1 <= x <= n - T for x in S):
                bad.append(("meetsM", n, a, m))
            if k == 3:
                blocks = [sum(1 for x in S if x <= T), sum(1 for x in S if T < x <= n - T),
                          sum(1 for x in S if x > n - T)]
                if blocks != [1, 1, 1]:
                    bad.append(("3hit-blocks", n, a, m))
                mid = S[1]
                if mid == n - T and not (n == 3 * T and (a, m) == (T, T)):
                    bad.append(("rigid-top", n, a, m))
                if mid == T + 1 and not (n == 3 * T and (a, m) == (1, T)):
                    bad.append(("rigid-bottom", n, a, m))
            if not ((k + 1) * m >= n + 1 and (k - 1) * m <= n - 1):
                bad.append(("window", n, a, m))
    return {"ok": not bad, "bad": bad[:5], "range": f"3<=n<={nmax}, all classes with >=3 hits"}


def rigidity_options(n: int, x: int) -> List[Class]:
    """Classes with exactly 3 hits whose middle point is x (Lemma 1.4)."""
    out = []
    for m in range(2, n):
        a = x - m
        if 1 <= a <= m and a + 2 * m <= n < a + 3 * m:
            out.append((a, m))
    return out


def check_rigidity(nmax: int = 200) -> dict:
    """Lemma 1.4: for x > n/2 the number of 3-hit classes with middle x equals max(0, (n-x) - ceil(x/2) + 1),
    and they are exactly (x-m, m) for ceil(x/2) <= m <= n-x."""
    bad = []
    for n in range(6, nmax + 1):
        for x in range(n // 2 + 1, n + 1):
            opts = rigidity_options(n, x)
            want = [(x - m, m) for m in range(-(-x // 2), n - x + 1) if m >= 2]
            if sorted(opts) != sorted(want):
                bad.append((n, x, opts, want))
    return {"ok": not bad, "bad": bad[:3], "range": f"6<=n<={nmax}"}


# ---------------------------------------------------------------------------
# Section 2: the pair lemma and its corollaries
# ---------------------------------------------------------------------------

def crt_least(a: int, m: int, b: int, mp: int) -> Optional[int]:
    """Least positive integer c with c == a (mod m) and c == b (mod mp), or None."""
    g = math.gcd(m, mp)
    if (a - b) % g:
        return None
    L = m // g * mp
    for c in range((a - 1) % m + 1, L + 1, m):
        if (c - b) % mp == 0:
            return c
    raise AssertionError


def check_pair_lemma(nmax: int = 45, H: int = 2) -> dict:
    """Lemma 2.1 (pair lemma), checked on every pair of normalised classes with >= H hits, n <= nmax:
    with g = gcd(m, m'), the classes are disjoint on [1, n] iff a != b (mod g) or c > n (c the least positive
    common element); if a == b (mod g) then c = b + j0 m' = a + i0 m with 0 <= j0 < m/g, 0 <= i0 < m'/g and
    disjointness <=> j0 >= k_B <=> i0 >= k_A; in particular disjoint & a == b (mod g) => k_B < m/g, k_A < m'/g
    and lcm(m, m') > n."""
    bad = []
    npairs = 0
    for n in range(2, nmax + 1):
        C = candidates(n, H)
        S = {c: set(pts(*c, n)) for c in C}
        for (a, m), (b, mp) in combinations(C, 2):
            if m == mp:
                continue
            npairs += 1
            disj = not (S[(a, m)] & S[(b, mp)])
            g = math.gcd(m, mp)
            kA, kB = len(S[(a, m)]), len(S[(b, mp)])
            c = crt_least(a, m, b, mp)
            if (a - b) % g:
                if not disj or c is not None:
                    bad.append(("res", n, a, m, b, mp))
                continue
            j0, r0 = divmod(c - b, mp)
            i0, r1 = divmod(c - a, m)
            ok = (r0 == 0 and r1 == 0 and 0 <= j0 < m // g and 0 <= i0 < mp // g
                  and disj == (c > n) == (j0 >= kB) == (i0 >= kA))
            if disj and not (kB < m // g and kA < mp // g and m // g * mp > n):
                ok = False
            if not ok:
                bad.append(("idx", n, a, m, b, mp))
    return {"ok": not bad, "bad": bad[:5], "pairs": npairs, "range": f"n<={nmax}, H={H}"}


def cover_corollary_violations(n: int, cover: Sequence[Class], H: int) -> List[tuple]:
    """Corollaries 2.2-2.5 on one H-cover; returns the list of violations (should be empty)."""
    bad = []
    K = {c: hits(*c, n) for c in cover}
    for (a, m), (b, mp) in combinations(cover, 2):
        g = math.gcd(m, mp)
        kA, kB = K[(a, m)], K[(b, mp)]
        if g == 1 and not (kA <= mp - 1 and kB <= m - 1 and m * mp >= n + 1):
            bad.append(("coprime", (a, m), (b, mp)))
        if (a - b) % g == 0 and not (kB <= m // g - 1 and kA <= mp // g - 1 and m // g * mp >= n + 1):
            bad.append(("samecoset", (a, m), (b, mp)))
        for (x, mx), (y, my), ky in (((a, m), (b, mp), kB), ((b, mp), (a, m), kA)):
            if mx // g <= H and (x - y) % g == 0:  # Cor 2.3: m_A/g <= H  =>  residues differ mod g
                bad.append(("separation", (x, mx), (y, my)))
    q = min(m for _, m in cover)
    Q = [c for c in cover if c[1] == q][0]
    kQ = K[Q]
    for (b, mp) in cover:
        if (b, mp) == Q:
            continue
        g = math.gcd(q, mp)
        if (b - Q[0]) % g == 0:
            if not (K[(b, mp)] <= q // g - 1 and mp >= g * (kQ + 1) and g * (kQ + 1) * q >= g * (n + 1)):
                bad.append(("minmod", Q, (b, mp)))
    return bad


def check_cover_corollaries(covers: Dict[int, List[List[Class]]], H: int) -> dict:
    """Corollaries 2.2-2.5 (coprime bound, residue separation, min-modulus structure) on all enumerated covers."""
    bad = []
    tot = 0
    for n, cs in covers.items():
        for cv in cs:
            tot += 1
            v = cover_corollary_violations(n, cv, H)
            if v:
                bad.append((n, cv, v[:2]))
    return {"ok": not bad, "covers": tot, "bad": bad[:3]}


# ---------------------------------------------------------------------------
# Section 3: lanes, lifting, doubling
# ---------------------------------------------------------------------------

def lane_split(n: int, cover: Sequence[Class], d: int) -> Optional[Dict[int, List[Class]]]:
    """If d divides every modulus, return {r: reduced classes of lane r} (lane r = {x == r mod d}, 1 <= r <= d,
    reduced coordinate y = (x - r)/d + 1, reduced modulus m/d); else None."""
    if any(m % d for _, m in cover):
        return None
    lanes: Dict[int, List[Class]] = {r: [] for r in range(1, d + 1)}
    for a, m in cover:
        r = (a - 1) % d + 1
        lanes[r].append((((a - r) // d) + 1, m // d))
    return lanes


def lane_length(n: int, d: int, r: int) -> int:
    return (n - r) // d + 1 if r <= n else 0


def lift(n: int, d: int, lanes: Dict[int, List[Class]]) -> List[Class]:
    """Inverse of lane_split: reduced class (b, e) in lane r -> (r + (b-1) d, d e)."""
    out = []
    for r, cl in lanes.items():
        for b, e in cl:
            out.append((r + (b - 1) * d, d * e))
    return sorted(out)


def check_lanes(covers: Dict[int, List[List[Class]]], H: int) -> dict:
    """Lemma 3.1 / Cor 3.2 on enumerated covers: (i) if modulus p (prime, p <= H) is used then p | every modulus;
    (ii) for every common divisor d >= 2 of all moduli, each lane r carries an H-cover of length
    L_r = floor((n-r)/d)+1 in {floor(n/d), ceil(n/d)} with reduced moduli >= 2, except at most one lane which is the
    single class of modulus d; lifting the lanes back gives the cover."""
    bad = []
    nsplit = 0
    for n, cs in covers.items():
        for cv in cs:
            ms = [m for _, m in cv]
            for p in (2, 3, 5, 7):
                if p <= H and p in ms and any(m % p for m in ms):
                    bad.append(("forced", n, cv, p))
            g = 0
            for m in ms:
                g = math.gcd(g, m)
            for d in range(2, g + 1):
                if g % d:
                    continue
                lanes = lane_split(n, cv, d)
                nsplit += 1
                trivial = 0
                for r, cl in lanes.items():
                    L = lane_length(n, d, r)
                    if L not in (n // d, -(-n // d)):
                        bad.append(("len", n, cv, d, r))
                    if [e for _, e in cl] == [1]:
                        trivial += 1
                        continue
                    if not verify_cover(L, cl, H):
                        bad.append(("lane", n, cv, d, r))
                if trivial > 1 or lift(n, d, lanes) != sorted(cv):
                    bad.append(("lift", n, cv, d))
    return {"ok": not bad, "splits": nsplit, "bad": bad[:3]}


def check_doubling(covers: Dict[int, List[List[Class]]], H: int) -> dict:
    """Cor 3.3 (doubling): from an H-cover C of length L, the class (1, 2) (resp. (2, 2)) plus the lift of C to the
    even (resp. odd) lane is an H-cover of length 2L and 2L+1 (lane of modulus 2 needs >= H points)."""
    bad = []
    made = 0
    for L, cs in covers.items():
        for cv in cs:
            for n in (2 * L, 2 * L + 1):
                # lane 2 (even numbers) has length floor(n/2) = L; lane 1 (odd) is the class (1, 2)
                lanes = {1: [(1, 1)], 2: cv}
                full = lift(n, 2, lanes)
                made += 1
                if hits(1, 2, n) < H or not verify_cover(n, full, H):
                    bad.append((L, n, cv))
                # and the other orientation for n = 2L (odd lane carries C)
                if n == 2 * L:
                    full2 = lift(n, 2, {1: cv, 2: [(1, 1)]})
                    made += 1
                    if not verify_cover(n, full2, H):
                        bad.append((L, n, cv, "odd"))
    return {"ok": not bad, "lifted": made, "bad": bad[:3]}


# ---------------------------------------------------------------------------
# Section 4: restriction and minimality
# ---------------------------------------------------------------------------

def restrict(n: int, cover: Sequence[Class], u: int, v: int) -> Tuple[int, List[Tuple[Class, int]]]:
    """Traces on [u, v], translated to [1, v-u+1]: returns (length, [((a', m), hits)])."""
    out = []
    for a, m in cover:
        S = [x for x in pts(a, m, n) if u <= x <= v]
        if S:
            out.append((((S[0] - u) + 1, m), len(S)))
    return v - u + 1, out


def check_restriction_and_minimality(covers: Dict[int, List[List[Class]]], H: int) -> dict:
    """Lemma 4.1 (restriction) and Lemma 4.2 (minimality) on enumerated H-covers:
    every restriction to [u, v] is an exact cover by full classes with distinct moduli (hits >= 1);
    if the class of 1 (resp. n) has > H points, the restriction to [2, n] (resp. [1, n-1]) is an H-cover of length
    n-1 and therefore appears in the enumeration of length n-1;
    if there is no H-cover of length n-1, the classes of 1 and n in every H-cover of length n have exactly H hits."""
    bad = []
    tested = 0
    keyset = {n: {tuple(c) for c in cs} for n, cs in covers.items()}
    for n, cs in covers.items():
        for cv in cs:
            for u, v in ((1, n), (2, n), (1, n - 1), (2, n - 1), (1, max(1, n // 2)), (n // 3 + 1, n)):
                if u > v:
                    continue
                Ln, tr = restrict(n, cv, u, v)
                cl = [c for c, _ in tr]
                if not verify_cover(Ln, cl, 1):
                    bad.append(("restrict", n, cv, u, v))
                tested += 1
            K = {c: hits(*c, n) for c in cv}
            c1 = [c for c in cv if c[0] == 1][0]
            cn = [c for c in cv if pts(*c, n)[-1] == n][0]
            if K[c1] > H and (n - 1) in keyset:
                Ln, tr = restrict(n, cv, 2, n)
                red = tuple(sorted(c for c, _ in tr))
                if red not in keyset[n - 1]:
                    bad.append(("left", n, cv))
            if K[cn] > H and (n - 1) in keyset:
                Ln, tr = restrict(n, cv, 1, n - 1)
                red = tuple(sorted(c for c, _ in tr))
                if red not in keyset[n - 1]:
                    bad.append(("right", n, cv))
            if (n - 1) in keyset and not keyset[n - 1] and (K[c1] != H or K[cn] != H):
                bad.append(("minimal", n, cv))
    return {"ok": not bad, "restrictions": tested, "bad": bad[:3]}


# ---------------------------------------------------------------------------
# Section 5: moment identities and heft
# ---------------------------------------------------------------------------

def check_moments(covers: Dict[int, List[List[Class]]]) -> dict:
    """Lemma 5.1: sum k = n; sum k (s - t) = 0; second moment
    sum_i [k_i (mu_i - c)^2 + m_i^2 k_i (k_i^2 - 1)/12] = n (n^2 - 1)/12  (c = (n+1)/2, mu_i = (a_i + e_i)/2);
    heft identity (n-1)(1-h) = r - 1 - sum (s_i + t_i)/m_i;  and |1 - h| bounds of Cor 5.2."""
    bad = []
    tot = 0
    for n, cs in covers.items():
        for cv in cs:
            tot += 1
            r = len(cv)
            c0 = Fraction(n + 1, 2)
            k_sum = 0
            m1 = 0
            m2 = Fraction(0)
            h = Fraction(0)
            gaps = Fraction(0)
            for a, m in cv:
                S = pts(a, m, n)
                k, e = len(S), S[-1]
                s, t = a - 1, n - e
                k_sum += k
                m1 += k * (s - t)
                mu = Fraction(a + e, 2)
                m2 += k * (mu - c0) ** 2 + Fraction(m * m * k * (k * k - 1), 12)
                h += Fraction(1, m)
                gaps += Fraction(s + t, m)
            ok = (k_sum == n and m1 == 0 and m2 == Fraction(n * (n * n - 1), 12)
                  and (n - 1) * (1 - h) == r - 1 - gaps
                  and 2 * h - r - 1 <= (n - 1) * (1 - h) <= r - 1)
            if not ok:
                bad.append((n, cv))
    return {"ok": not bad, "covers": tot, "bad": bad[:3]}


def check_gf_identity(covers: Dict[int, List[List[Class]]], orders: Iterable[int] = range(2, 40)) -> dict:
    """Lemma 5.3: sum_i z^{a_i} (1 - z^{k_i m_i})/(1 - z^{m_i}) = z (1 - z^n)/(1 - z) as polynomials, checked
    at the primitive M-th roots of unity for M in `orders` (terms with z^{m_i} = 1 replaced by k_i z^{a_i})."""
    import cmath
    bad = []
    tot = 0
    for n, cs in covers.items():
        for cv in cs:
            for M in orders:
                z = cmath.exp(2j * math.pi / M)
                lhs = 0
                for a, m in cv:
                    k = hits(a, m, n)
                    lhs += k * z ** a if m % M == 0 else z ** a * (1 - z ** (k * m)) / (1 - z ** m)
                rhs = n if M == 1 else (z * (1 - z ** n) / (1 - z))
                tot += 1
                if abs(lhs - rhs) > 1e-7 * (1 + n):
                    bad.append((n, cv, M))
    return {"ok": not bad, "evaluations": tot, "bad": bad[:3]}


# ---------------------------------------------------------------------------
# Section 6: counting obstructions
# ---------------------------------------------------------------------------

def theorem_A_pigeonhole(Tmax: int = 2000) -> dict:
    """Theorem 6.1 (all classes 3-hit is impossible), pigeonhole form: with n = 3T, a 3-hit class has modulus in
    [ceil((n+1)/4), floor((n-1)/2)], an interval with fewer than T integers for every T >= 1."""
    bad = [T for T in range(1, Tmax + 1)
           if max(0, (3 * T - 1) // 2 - max(2, -(-(3 * T + 1) // 4)) + 1) >= T]
    return {"ok": not bad, "bad": bad[:5], "range": f"1<=T<={Tmax}"}


def theorem_A_exhaustive(Tmax: int = 14) -> dict:
    """Theorem 6.1 by exhaustive search (independent of the proof): no exact cover of [1, 3T] by classes with
    exactly 3 hits and distinct moduli, T <= Tmax."""
    found = []
    for T in range(1, Tmax + 1):
        n = 3 * T
        C = [(a, m) for a, m in candidates(n, 3) if hits(a, m, n) == 3]
        by_start: Dict[int, List[Tuple[int, int]]] = {}
        for a, m in C:
            mk = sum(1 << (x - 1) for x in pts(a, m, n))
            by_start.setdefault(a, []).append((m, mk))
        full = (1 << n) - 1
        used = set()

        def rec(cov: int) -> bool:
            if cov == full:
                return True
            x = ((~cov) & (cov + 1)).bit_length()
            for m, mk in by_start.get(x, []):
                if m in used or mk & cov:
                    continue
                used.add(m)
                if rec(cov | mk):
                    return True
                used.discard(m)
            return False

        if rec(0):
            found.append(T)
    return {"ok": not found, "found": found, "range": f"T<={Tmax}"}


def harmonic_capacity(n: int, H: int = 3) -> int:
    """Cor 6.2 (harmonic capacity): the largest t0 such that sum_{m=t0}^{floor((n-1)/(H-1))} ceil(n/m) >= n.
    Since a class of modulus m has at most ceil(n/m) points and the moduli are distinct, every H-cover of length n
    uses some modulus <= t0."""
    top = (n - 1) // (H - 1)
    s = 0
    for m in range(top, 1, -1):
        s += -(-n // m)
        if s >= n:
            return m
    return 1


# ---------------------------------------------------------------------------
# Section 4.3: modulus-4 structure and the lane relaxation
# ---------------------------------------------------------------------------

def mod4_structure_violations(n: int, cover: Sequence[Class], H: int) -> List[tuple]:
    """Theorem 4.3 (structure part) for a cover containing a class (c, 4): odd-modulus classes have <= 3 hits and
    their points avoid c mod 4; classes with m == 2 (mod 4) have start of parity != c; classes with 4 | m, m != 4,
    lie in one residue != c mod 4; the lane c+2 (mod 4) is covered by 4|m classes and by the points of odd classes
    (a 3-hit odd class contributes exactly its middle point, a 2-hit odd class exactly one of its points)."""
    bad = []
    Q = [cl for cl in cover if cl[1] == 4]
    if not Q:
        return bad
    c = Q[0][0]
    for b, m in cover:
        if m == 4:
            continue
        S = pts(b, m, n)
        if any((x - c) % 4 == 0 for x in S):
            bad.append(("hitsQ", (b, m)))
        if m % 2 == 1:
            if len(S) > 3:
                bad.append(("odd>3", (b, m)))
            lam = [x for x in S if (x - c - 2) % 4 == 0]
            if len(S) == 3 and lam != [S[1]]:
                bad.append(("odd3mid", (b, m)))
            if len(S) == 2 and len(lam) != 1:
                bad.append(("odd2", (b, m)))
        elif m % 4 == 2:
            if (b - c) % 2 == 0:
                bad.append(("2mod4", (b, m)))
        else:
            if (b - c) % 4 == 0:
                bad.append(("0mod4", (b, m)))
    return bad


def check_mod4_structure(covers: Dict[int, List[List[Class]]], H: int) -> dict:
    tot = 0
    bad = []
    for n, cs in covers.items():
        for cv in cs:
            if any(m == 4 for _, m in cv):
                tot += 1
                v = mod4_structure_violations(n, cv, H)
                if v:
                    bad.append((n, cv, v))
    return {"ok": not bad, "covers_with_4": tot, "bad": bad[:3]}


def mod4_lane_model(n: int, c: int, H: int):
    """CP-SAT model of the lane relaxation R4(n, c, H) of Theorem 4.3.

    Necessary condition for an H-cover of [1, n] containing (c, 4): the lane Lam = {x in [1,n]: x == c+2 mod 4} is
    partitioned by (i) classes (b, m) with 4 | m, m >= 8, b == c+2 (mod 4), >= H hits (all their points lie in Lam)
    and (ii) the Lam-points of odd-modulus classes (b, m) with H <= k <= 3 hits none of whose points is == c (mod 4);
    all moduli distinct.  Returns (model, info) or (None, reason)."""
    from ortools.sat.python import cp_model
    if hits(c, 4, n) < H:
        return None, "Q has < H hits"
    lam = [x for x in range(1, n + 1) if (x - c - 2) % 4 == 0]
    md = cp_model.CpModel()
    cov: Dict[int, list] = {x: [] for x in lam}
    bym: Dict[int, list] = {}
    nvar = 0
    for a, m in candidates(n, H):
        if m == 4:
            continue
        if m % 4 == 0:
            if (a - c - 2) % 4:
                continue
            S = pts(a, m, n)
        elif m % 2 == 1:
            S = pts(a, m, n)
            if len(S) > 3 or any((x - c) % 4 == 0 for x in S):
                continue
            S = [x for x in S if (x - c - 2) % 4 == 0]
            if not S:
                continue
        else:
            continue  # m == 2 mod 4: never meets Lam (Cor 2.3)
        v = md.NewBoolVar(f"y_{a}_{m}")
        nvar += 1
        bym.setdefault(m, []).append(v)
        for x in S:
            cov[x].append(v)
    for vs in bym.values():
        if len(vs) > 1:
            md.AddAtMostOne(vs)
    for x in lam:
        if not cov[x]:
            return None, f"lane point {x} has no option"
        md.AddExactlyOne(cov[x])
    return md, {"lane_len": len(lam), "vars": nvar}


def solve_mod4_lane(n: int, c: int, H: int = 3, time_limit: float = 60.0, workers: int = 2) -> Tuple[str, float, dict]:
    from ortools.sat.python import cp_model
    t0 = time.time()
    md, info = mod4_lane_model(n, c, H)
    if md is None:
        st = "Q_TOO_SHORT" if info == "Q has < H hits" else "INFEASIBLE"
        return st, time.time() - t0, {"reason": info}
    s = cp_model.CpSolver()
    s.parameters.num_workers = workers
    s.parameters.max_time_in_seconds = time_limit
    st = s.Solve(md)
    return s.StatusName(st), time.time() - t0, info


def mod4_lane_dfs(n: int, c: int, H: int = 3, node_limit: int = 50_000_000) -> Tuple[str, int]:
    """Independent re-implementation of R4(n, c, H) (Theorem 4.3) for cross-checking CP-SAT, written directly
    from the statement: walk through the lane points x of Lam = {x == c+2 (mod 4)} in increasing order; the least
    uncovered lane point is either the least point of a new class (b = x, m = 4d, d >= 2, >= H hits, modulus
    unused) or a point contributed by an odd-modulus class ("hole").  Odd moduli are matched to holes at the end
    by a bipartite matching (the two kinds of moduli never collide: 4 | m versus m odd).
    Returns ('SAT'|'UNSAT'|'LIMIT', nodes)."""
    if hits(c, 4, n) < H:
        return "UNSAT", 0
    lam = [x for x in range(1, n + 1) if (x - c - 2) % 4 == 0]
    idx = {x: i for i, x in enumerate(lam)}
    L = len(lam)
    # lane classes starting at each lane point (as bitmasks over lane indices)
    starts: Dict[int, List[Tuple[int, int]]] = {i: [] for i in range(L)}
    for m in range(8, n + 1, 4):
        for x in lam:
            if x > m:
                break
            S = pts(x, m, n)
            if len(S) >= H:
                starts[idx[x]].append((m, sum(1 << idx[y] for y in S)))
    # odd classes: their lane points (for H=3 exactly the middle); options per lane point
    hole_opts: Dict[int, List[int]] = {i: [] for i in range(L)}
    for a, m in candidates(n, H):
        if m % 2 == 0:
            continue
        S = pts(a, m, n)
        if len(S) > 3 or any((y - c) % 4 == 0 for y in S):
            continue
        lp = [y for y in S if y in idx]
        if len(lp) == 1:
            hole_opts[idx[lp[0]]].append(m)
        elif len(lp) > 1:
            raise AssertionError("odd class with two lane points")  # impossible by Theorem 4.3(i)
    full = (1 << L) - 1
    used = set()
    holes: List[int] = []
    nodes = [0]

    def matching_ok() -> bool:
        match: Dict[int, int] = {}

        def aug(h, seen):
            for m in hole_opts[h]:
                if m in seen:
                    continue
                seen.add(m)
                if m not in match or aug(match[m], seen):
                    match[m] = h
                    return True
            return False

        return all(aug(h, set()) for h in holes)

    def rec(cov: int) -> Optional[bool]:
        nodes[0] += 1
        if nodes[0] > node_limit:
            return None
        if cov == full:
            return matching_ok()
        i = ((~cov) & (cov + 1)).bit_length() - 1
        for m, mk in starts[i]:
            if m in used or mk & cov:
                continue
            used.add(m)
            r = rec(cov | mk)
            used.discard(m)
            if r is None or r:
                return r
        if hole_opts[i]:
            holes.append(i)
            ok = matching_ok()  # partial Hall check
            r = rec(cov | (1 << i)) if ok else False
            holes.pop()
            if r is None or r:
                return r
        return False

    r = rec(0)
    return ("LIMIT" if r is None else ("SAT" if r else "UNSAT")), nodes[0]


def check_mod4_dfs_vs_cpsat(ns: Iterable[int], H: int = 3) -> dict:
    """Cross-check of the two independent implementations of R4 on the given n (and c = 1..4); for H = 2 the DFS
    must also agree with the existence of IRDCS containing (c, 4)."""
    bad = []
    tested = 0
    for n in ns:
        for c in range(1, 5):
            st, _, _ = solve_mod4_lane(n, c, H, time_limit=120, workers=2)
            ds, nodes = mod4_lane_dfs(n, c, H)
            tested += 1
            cp = {"INFEASIBLE": "UNSAT", "Q_TOO_SHORT": "UNSAT", "OPTIMAL": "SAT", "FEASIBLE": "SAT"}.get(st, st)
            if ds != "LIMIT" and cp in ("SAT", "UNSAT") and cp != ds:
                bad.append((n, c, cp, ds))
            if ds == "LIMIT" or cp not in ("SAT", "UNSAT"):
                bad.append((n, c, "undecided", cp, ds))
    return {"ok": not bad, "instances": tested, "bad": bad[:5]}


def check_mod4_relaxation_H2(nmax: int = 22, covers: Optional[Dict[int, List[List[Class]]]] = None) -> dict:
    """Soundness test of mod4_lane_model on H = 2: for every IRDCS of length n <= nmax containing (c, 4), the
    relaxation R4(n, c, 2) must be FEASIBLE and the assignment induced by the cover must satisfy it."""
    if covers is None:
        covers = {n: enumerate_covers(n, 2) for n in range(3, nmax + 1)}
    bad = []
    tested = 0
    for n, cs in covers.items():
        cs4 = [cv for cv in cs if any(m == 4 for _, m in cv)]
        for c in range(1, 5):
            with_c = [cv for cv in cs4 if (c, 4) in cv]
            if not with_c:
                continue
            st, _, _ = solve_mod4_lane(n, c, 2, time_limit=30, workers=1)
            tested += 1
            if st not in ("FEASIBLE", "OPTIMAL"):
                bad.append((n, c, st))
            # induced assignment: lane points covered exactly once by the allowed variable types
            lam = [x for x in range(1, n + 1) if (x - c - 2) % 4 == 0]
            for cv in with_c:
                cnt = {x: 0 for x in lam}
                for a, m in cv:
                    if m == 4:
                        continue
                    for x in pts(a, m, n):
                        if x in cnt:
                            if m % 2 == 1 or (m % 4 == 0 and (a - c - 2) % 4 == 0):
                                cnt[x] += 1
                            else:
                                bad.append(("type", n, cv, (a, m)))
                if any(v != 1 for v in cnt.values()):
                    bad.append(("induced", n, cv))
    return {"ok": not bad, "instances": tested, "bad": bad[:3]}


def mod4_scan(nlo: int, nhi: int, time_limit: float = 60.0, workers: int = 2,
              ledger: Optional[str] = LEDGER, H: int = 3) -> List[dict]:
    """Theorem 4.3 applied: for each n, solve R4(n, c, 3) for c = 1..4.  If all four are INFEASIBLE (or Q is too
    short), NO H=3 cover of length n contains a modulus-4 class (unconditional).  One ledger line per n, solver
    'theory_mod4_lane_cpsat_restricted' (it refutes only covers that use modulus 4)."""
    import ortools
    rows = []
    commit = git_commit()
    for n in range(nlo, nhi + 1):
        t0 = time.time()
        per = {}
        for c in range(1, 5):
            st, sec, info = solve_mod4_lane(n, c, H, time_limit, workers)
            per[c] = {"status": st, "seconds": round(sec, 3), **{k: v for k, v in info.items() if k != "reason"}}
        allinf = all(v["status"] in ("INFEASIBLE", "Q_TOO_SHORT") for v in per.values())
        anysat = any(v["status"] in ("FEASIBLE", "OPTIMAL") for v in per.values())
        status = "UNSAT" if allinf else "UNKNOWN"
        rec = {
            "n": n, "min_hits": H, "solver": "theory_mod4_lane_cpsat_restricted", "status": status,
            "seconds": round(time.time() - t0, 3), "threads": workers,
            "params": {"relaxation": "R4(n,c,H) of research/P04_THEORY.md Thm 4.3", "per_c": per,
                       "time_limit_per_c": time_limit, "ortools": ortools.__version__, "git_commit": commit,
                       "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
            "note": ("RESTRICTED: refutes only H=3 covers that contain a modulus-4 class (lane relaxation "
                     "infeasible for every residue c); NOT a refutation of n. Unconditional (no induction)."
                     if allinf else
                     ("RESTRICTED relaxation feasible for some c (relaxation only; says nothing about n)"
                      if anysat else "RESTRICTED relaxation timed out for some c")),
        }
        ledger_append(rec, ledger)
        rows.append(rec)
        print(n, status, {c: v["status"] for c, v in per.items()}, round(time.time() - t0, 2), flush=True)
    return rows


# ---------------------------------------------------------------------------
# Section 7: LP experiments
# ---------------------------------------------------------------------------

def lp_beta(n: int, H: int) -> Optional[float]:
    """Section 7.2: least beta such that a fractional exact cover of [1, n] by classes with >= H hits exists with
    sum_a y(a, m) <= beta for every modulus m (beta <= 1 is the LP relaxation of the problem)."""
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("GLOP")
    b = s.NumVar(0, 10, "b")
    cov: List[list] = [[] for _ in range(n + 1)]
    bym: Dict[int, list] = {}
    for a, m in candidates(n, H):
        v = s.NumVar(0, 1, "")
        bym.setdefault(m, []).append(v)
        for x in pts(a, m, n):
            cov[x].append(v)
    for x in range(1, n + 1):
        if not cov[x]:
            return None
        s.Add(sum(cov[x]) == 1)
    for vs in bym.values():
        s.Add(sum(vs) <= b)
    s.Minimize(b)
    st = s.Solve()
    return b.solution_value() if st == 0 else None


def lp_fixed_min_class(n: int, q: int, c: int, H: int = 3) -> str:
    """Section 7.3: LP(q, c): the class (c, q) is fixed, every other class has modulus > q and is disjoint from it;
    fractional exact cover of the rest with each modulus <= 1.  'INF' => no H-cover of length n has minimum
    modulus q attained by (c, q)."""
    from ortools.linear_solver import pywraplp
    Qs = set(pts(c, q, n))
    if len(Qs) < H:
        return "noQ"
    s = pywraplp.Solver.CreateSolver("GLOP")
    cov: Dict[int, list] = {x: [] for x in range(1, n + 1) if x not in Qs}
    bym: Dict[int, list] = {}
    for a, m in candidates(n, H, range(q + 1, n + 1)):
        S = pts(a, m, n)
        if any(x in Qs for x in S):
            continue
        v = s.NumVar(0, 1, "")
        bym.setdefault(m, []).append(v)
        for x in S:
            cov[x].append(v)
    for x, vs in cov.items():
        if not vs:
            return "INF"
        s.Add(sum(vs) == 1)
    for vs in bym.values():
        s.Add(sum(vs) <= 1)
    st = s.Solve()
    return {0: "FEAS", 2: "INF"}.get(st, f"status{st}")


# ---------------------------------------------------------------------------
# Section 8: residual dual bound (pruning rule P6), validated by a small DFS
# ---------------------------------------------------------------------------

def dfs_with_dual_bound(n: int, H: int, weight=None, use_bound: bool = True) -> Tuple[int, int]:
    """Least-uncovered-point DFS that prunes with rule P6 (Prop. 8.1): with U the uncovered points,
    s = number of uncovered points in [1, floor(n/H)] (every new class has its start there), and for each unused
    modulus m the maximum weight W(a, m) of a still-available class, prune if sum_{x in U} w(x) exceeds the sum of
    the s largest positive values.  Returns (number of covers, nodes).  Used to validate soundness on H = 2."""
    if weight is None:
        weight = lambda x: 1.0
    C = candidates(n, H)
    info = []
    for a, m in C:
        S = pts(a, m, n)
        info.append((a, m, sum(1 << (x - 1) for x in S), sum(weight(x) for x in S)))
    by_start: Dict[int, list] = {}
    for t in info:
        by_start.setdefault(t[0], []).append(t)
    full = (1 << n) - 1
    used = set()
    T = n // H
    stats = [0, 0]

    def bound_ok(cov: int) -> bool:
        need = 0.0
        s = 0
        for x in range(1, n + 1):
            if not (cov >> (x - 1)) & 1:
                need += weight(x)
                if x <= T:
                    s += 1
        best: Dict[int, float] = {}
        for a, m, mk, W in info:
            if m in used or mk & cov:
                continue
            if W > best.get(m, 0.0):
                best[m] = W
        vals = sorted(best.values(), reverse=True)[:s]
        return sum(vals) >= need - 1e-9

    def rec(cov: int):
        if cov == full:
            stats[0] += 1
            return
        if use_bound and not bound_ok(cov):
            return
        x = ((~cov) & (cov + 1)).bit_length()
        for a, m, mk, W in by_start.get(x, []):
            if m in used or mk & cov:
                continue
            stats[1] += 1
            used.add(m)
            rec(cov | mk)
            used.discard(m)

    rec(0)
    return stats[0], stats[1]


def check_dual_bound(nmax: int = 20) -> dict:
    """Prop. 8.1 soundness on H = 2 (for H = 2 the start window is [1, floor(n/2)]): counts with and without the
    bound agree for two weight functions."""
    bad = []
    for n in range(3, nmax + 1):
        base, _ = dfs_with_dual_bound(n, 2, use_bound=False)
        for w in (lambda x: 1.0, lambda x, n=n: min(1.0, 5 * min(x / n, abs(x / n - 0.5), 1 - x / n))):
            cnt, _ = dfs_with_dual_bound(n, 2, weight=w)
            if cnt != base:
                bad.append((n, base, cnt))
    return {"ok": not bad, "bad": bad, "range": f"3<=n<={nmax}"}


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------

KNOWN_H2_COUNTS = {11: 2, 12: 0, 13: 0, 14: 0, 15: 0, 16: 0, 17: 4, 18: 6, 19: 18, 20: 14, 21: 26, 22: 84,
                   23: 88, 24: 46, 25: 176, 26: 380}


def run_quick(nmax_h2: int = 22) -> bool:
    t0 = time.time()
    results = {}
    covers2 = {n: enumerate_covers(n, 2) for n in range(3, nmax_h2 + 1)}
    counts = {n: len(v) for n, v in covers2.items()}
    ok_counts = all(counts[n] == KNOWN_H2_COUNTS.get(n, 0) for n in counts if n >= 3)
    results["enumeration_H2_counts"] = {"ok": ok_counts, "counts": {n: c for n, c in counts.items() if c}}
    covers3 = {n: enumerate_covers(n, 3) for n in range(3, 41)}
    results["enumeration_H3_none_n<=40"] = {"ok": all(not v for v in covers3.values())}
    results["L1.1 hit-count formula"] = check_hit_count_formula(80)
    results["L1.2-1.3 positions/windows"] = check_positions(150)
    results["L1.4 rigidity options"] = check_rigidity(200)
    results["L2.1 pair lemma (H=2 classes)"] = check_pair_lemma(40, 2)
    results["L2.1 pair lemma (H=3 classes)"] = check_pair_lemma(60, 3)
    results["C2.2-2.5 on all IRDCS"] = check_cover_corollaries(covers2, 2)
    results["L3.1 lanes on all IRDCS"] = check_lanes(covers2, 2)
    results["C3.3 doubling lifts"] = check_doubling({n: v for n, v in covers2.items() if n <= 20}, 2)
    results["L4.1-4.2 restriction/minimality"] = check_restriction_and_minimality(covers2, 2)
    results["L5.1 moments/heft"] = check_moments(covers2)
    results["L5.3 generating function"] = check_gf_identity({n: v for n, v in covers2.items() if n <= 20})
    results["T6.1 pigeonhole"] = theorem_A_pigeonhole(2000)
    results["T6.1 exhaustive"] = theorem_A_exhaustive(14)
    results["T4.3 mod-4 structure on IRDCS"] = check_mod4_structure(covers2, 2)
    results["T4.3 lane model soundness (H=2)"] = check_mod4_relaxation_H2(nmax_h2, covers2)
    results["P8.1 dual bound soundness (H=2)"] = check_dual_bound(20)
    allok = True
    for k, v in results.items():
        allok &= bool(v["ok"])
        short = {kk: vv for kk, vv in v.items() if kk != "bad" or vv}
        print(f"{'PASS' if v['ok'] else 'FAIL'}  {k}: {json.dumps(short, default=str)[:300]}")
    print(f"all ok = {allok}   ({time.time() - t0:.1f} s)")
    return allok


def main(argv: List[str]) -> int:
    if not argv or argv[0] == "quick":
        return 0 if run_quick() else 1
    if argv[0] == "mod4":
        lo, hi = int(argv[1]), int(argv[2])
        tl = float(argv[3]) if len(argv) > 3 else 60.0
        led = None if "--no-ledger" in argv else LEDGER
        mod4_scan(lo, hi, time_limit=tl, workers=2, ledger=led)
        return 0
    if argv[0] == "beta":
        H = int(argv[1])
        for n in [int(v) for v in argv[2].split(",")]:
            print(H, n, lp_beta(n, H), flush=True)
        return 0
    if argv[0] == "lpq":
        qmax = int(argv[2])
        for n in [int(v) for v in argv[1].split(",")]:
            row = []
            for q in range(4, qmax + 1):
                res = "".join("F" if lp_fixed_min_class(n, q, c) == "FEAS" else "." for c in range(1, q + 1))
                row.append(f"q={q}:{res}")
            print(n, " ".join(row), flush=True)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
