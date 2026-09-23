#!/usr/bin/env python3
"""Referee checks for research/P04_PROOF_ATTEMPT.md (see research/P04_PROOF_REFEREE.md).

Written independently of src/p04/proof_checks.py (no shared code).  Pure Python, exact
arithmetic, single core.  Sub-commands:

  thmB [NMAX]          Theorem B certificate for 1 <= n <= NMAX (default 400), exact integers:
                       per-class bound W(a,m) <= Ubar(m/n) for EVERY admissible class with
                       m > n/5, and A(n) > B(n) = sum over moduli m in (n/5, (n-1)/2] of Ubar(m/n).
  lemmaB1              Lemma B1 (continuous class bound) by exact vertex enumeration of the line
                       arrangement, plus the integrals and the tail estimates up to n = 3000.
  thmA [NMAX]          Complete MRV search: no exact cover of [1,n] by classes with exactly three
                       hits and distinct moduli, n <= NMAX (default 150).
  h3 [NMAX]            Complete leftmost-point search: no H=3 cover for n <= NMAX (default 30);
                       this is the base case n <= 9 of Theorem B.
  irdcs N1 N2          Enumerate all IRDCS of length N1..N2 (leftmost branching), print the
                       histogram of 2-hit classes (table 4.1), check Corollary B3 on every cover,
                       and count covers meeting the positional H=3 constraints (section 4.3).
  certs                Definition-level check of the certificates quoted in sections 4.1-4.3.

Scaling: every weight is multiplied by 10n, which makes w(x/n) and Ubar(m/n) integers:
  10n w(x/n)    = min(10n, 50x, 50(n-x), 25|2x-n|)
  10n Ubar(m/n) = 50n-100m (10m <= 3n);  35n-50m (3n <= 10m <= 4n);  75n-150m (5m >= 2n).
"""
from __future__ import annotations

import random
import sys
import time
from collections import Counter
from fractions import Fraction as Fr


# ----------------------------------------------------------------------------- weights
def w10(x: int, n: int) -> int:
    return min(10 * n, 50 * x, 50 * (n - x), 25 * abs(2 * x - n))


def U10(m: int, n: int) -> int:
    if 10 * m <= 3 * n:
        return 50 * n - 100 * m
    if 5 * m <= 2 * n:
        return 35 * n - 50 * m
    return 75 * n - 150 * m


def A10(n: int) -> int:
    return sum(w10(x, n) for x in range(1, n + 1))


def B10(n: int) -> int:
    return sum(U10(m, n) for m in range(n // 5 + 1, (n - 1) // 2 + 1) if m >= 2)


# ----------------------------------------------------------------------------- Theorem B
def thmB(nmax: int = 400):
    fails, viol, worst = [], [], None
    for n in range(1, nmax + 1):
        wt = [0] + [w10(x, n) for x in range(1, n + 1)]
        A = sum(wt)
        moduli = [m for m in range(2, n + 1) if 5 * m > n and 1 + 2 * m <= n]
        if not moduli:
            continue
        B = 0
        for m in moduli:
            u = U10(m, n)
            assert u >= 0
            B += u
            for a in range(1, min(m, n - 2 * m) + 1):
                W = sum(wt[x] for x in range(a, n + 1, m))
                if W > u:
                    viol.append((n, a, m))
        d = Fr(A - B, 10 * n)
        if d <= 0:
            fails.append((n, d))
        elif n >= 10 and (worst is None or d < worst[1]):
            worst = (n, d)
    print(f"thmB n<={nmax}: class-bound violations={viol[:5]} (#{len(viol)}); "
          f"n with A-B<=0: {[(n, str(d)) for n, d in fails]}; min A-B over n>=10: {worst}")
    return not viol and all(n == 9 for n, _ in fails)


# ----------------------------------------------------------------------------- Lemma B1
_WBP = [Fr(0), Fr(1, 5), Fr(3, 10), Fr(1, 2), Fr(7, 10), Fr(4, 5), Fr(1)]


def _w(xi: Fr) -> Fr:
    return min(Fr(1), 5 * min(xi, abs(xi - Fr(1, 2)), 1 - xi))


def _U(mu: Fr) -> Fr:
    if mu <= Fr(3, 10):
        return 5 - 10 * mu
    if mu <= Fr(2, 5):
        return Fr(7, 2) - 5 * mu
    return Fr(15, 2) - 15 * mu


def _F(al: Fr, mu: Fr) -> Fr:
    s, j = Fr(0), 0
    while al + j * mu <= 1:
        s += _w(al + j * mu)
        j += 1
    return s


def lemmaB1(tail_nmax: int = 3000):
    lines = [(Fr(1), Fr(j), b) for j in range(8) for b in _WBP]
    lines += [(Fr(0), Fr(1), mu) for mu in (Fr(1, 5), Fr(3, 10), Fr(2, 5), Fr(1, 2))]
    lines += [(Fr(1), Fr(2), Fr(1)), (Fr(1), Fr(0), Fr(0))]
    pts = set()
    for i in range(len(lines)):
        for k in range(i + 1, len(lines)):
            p1, q1, r1 = lines[i]
            p2, q2, r2 = lines[k]
            det = p1 * q2 - p2 * q1
            if det:
                al, mu = (r1 * q2 - r2 * q1) / det, (p1 * r2 - p2 * r1) / det
                if Fr(1, 5) <= mu <= Fr(1, 2) and 0 <= al <= 1 - 2 * mu:
                    pts.add((al, mu))
    gap = min(_U(mu) - _F(al, mu) for al, mu in pts)
    rnd = random.Random(1)
    rgap = None
    for _ in range(50000):
        D = rnd.randint(50, 10 ** 6)
        mu = Fr(rnd.randint(D // 5 + 1, D // 2), D)
        al = Fr(rnd.randint(0, int((1 - 2 * mu) * D)), D)
        g = _U(mu) - _F(al, mu)
        rgap = g if rgap is None else min(rgap, g)
    Iw = sum((_WBP[i + 1] - _WBP[i]) * (_w(_WBP[i]) + _w(_WBP[i + 1])) / 2 for i in range(6))
    K = [Fr(1, 5), Fr(3, 10), Fr(2, 5), Fr(1, 2)]
    IU = sum((K[i + 1] - K[i]) * (_U(K[i]) + _U(K[i + 1])) / 2 for i in range(3))
    bad = [n for n in range(10, tail_nmax + 1)
           if A10(n) < 6 * n * n - 25 * n or B10(n) > 5 * n * n + 30 * n]
    print(f"lemmaB1: {len(pts)} vertices, min(Ubar-F)={gap}; random min gap={rgap}; "
          f"int w={Iw}, int Ubar={IU}; tail-estimate failures for 10<=n<={tail_nmax}: {bad}")
    return gap >= 0 and rgap >= 0 and Iw == Fr(3, 5) and IU == Fr(1, 2) and not bad


# ----------------------------------------------------------------------------- searches
def mrv_count(n: int, pred):
    """Complete MRV exact-cover search with distinct moduli; returns (#covers, nodes)."""
    cl = []
    for m in range(2, n + 1):
        for a in range(1, m + 1):
            S = list(range(a, n + 1, m))
            if pred(a, m, S):
                cl.append((m, sum(1 << x for x in S)))
    full = sum(1 << x for x in range(1, n + 1))
    by_pt = {x: [c for c in cl if c[1] >> x & 1] for x in range(1, n + 1)}
    cnt = [0, 0]

    def rec(cov, used):
        cnt[1] += 1
        if cov == full:
            cnt[0] += 1
            return
        best = None
        for x in range(1, n + 1):
            if not cov >> x & 1:
                o = [c for c in by_pt[x] if not c[1] & cov and not used >> c[0] & 1]
                if best is None or len(o) < len(best):
                    best = o
                    if not o:
                        return
        for m, mask in best:
            rec(cov | mask, used | (1 << m))

    rec(0, 0)
    return cnt[0], cnt[1]


def leftmost_covers(n: int, H: int):
    """All exact covers of [1,n] by classes with >= H hits and distinct moduli (leftmost branching)."""
    full = sum(1 << x for x in range(1, n + 1))
    opts = {x: [(m, sum(1 << y for y in range(x, n + 1, m))) for m in range(max(2, x), n + 1)
                if len(range(x, n + 1, m)) >= H] for x in range(1, n + 1)}
    out = []

    def rec(cov, used, ch):
        if cov == full:
            out.append(list(ch))
            return
        x = 1
        while cov >> x & 1:
            x += 1
        for m, mask in opts[x]:
            if not used >> m & 1 and not mask & cov:
                ch.append((x, m))
                rec(cov | mask, used | (1 << m), ch)
                ch.pop()

    rec(0, 0, [])
    return out


def thmA(nmax: int = 150):
    found = [(n, c) for n in range(1, nmax + 1)
             for c in [mrv_count(n, lambda a, m, S: len(S) == 3)[0]] if c]
    print(f"thmA: all-3-hit covers for n<={nmax}: {found or 'none'}")
    return not found


def h3(nmax: int = 30):
    found = [(n, len(c)) for n in range(1, nmax + 1) for c in [leftmost_covers(n, 3)] if c]
    print(f"h3: H=3 covers for n<={nmax}: {found or 'none'}")
    return not found


def b3_ok(n: int, cover) -> bool:
    A, B = A10(n), B10(n)
    lhs = tot = 0
    for a, m in cover:
        S = range(a, n + 1, m)
        W = sum(w10(x, n) for x in S)
        tot += W
        if len(S) == 2:
            lhs += 20 * n
        elif 5 * m > n:
            if W > U10(m, n):
                return False
        else:
            lhs += 10 * n * len(S)
    return tot == A and lhs >= A - B


def irdcs(n1: int, n2: int):
    ok = True
    for n in range(n1, n2 + 1):
        covs = leftmost_covers(n, 2)
        hist = Counter(sum(1 for a, m in c if len(range(a, n + 1, m)) == 2) for c in covs)
        b = all(b3_ok(n, c) for c in covs)
        ok &= b
        # positional H=3 consequences (Lemma 1.1): every start a has 3a <= n, every end e has 3e >= 2n+3
        pos = sum(1 for c in covs if all(3 * a <= n and 3 * list(range(a, n + 1, m))[-1] >= 2 * n + 3
                                         for a, m in c))
        print(f"irdcs n={n}: total={len(covs)} hist={dict(sorted(hist.items()))} B3 holds={b} "
              f"positional={pos}", flush=True)
    return ok


CERTS = {  # name: (n, classes, min hits, extra claim)
    "L(13)=26": (26, [(1, 8), (2, 12), (3, 4), (4, 9), (5, 11), (6, 6), (8, 13), (10, 10)], 1),
    "n=43, moduli<=21": (43, [(6, 7), (7, 8), (1, 9), (2, 10), (3, 11), (9, 12), (4, 13), (8, 16), (11, 18),
                              (16, 19), (18, 20), (5, 21)], 2),
    "n=53 two 2-hit": (53, [(1, 18), (9, 22), (6, 23), (2, 12), (13, 15), (7, 20), (5, 10), (3, 9), (8, 16),
                            (4, 14), (11, 11), (17, 17), (20, 21), (16, 26), (10, 13)], 2),
    "n=55 two 2-hit": (55, [(1, 20), (11, 22), (9, 10), (12, 15), (2, 26), (14, 16), (7, 9), (3, 21), (4, 11),
                            (5, 13), (13, 19), (20, 27), (6, 17), (17, 18), (10, 28), (8, 14)], 2),
    "n=57 two 2-hit": (57, [(4, 7), (10, 10), (5, 11), (12, 12), (8, 13), (9, 17), (15, 18), (3, 19), (17, 20),
                            (14, 21), (1, 22), (6, 23), (7, 24), (19, 25), (2, 26), (13, 29)], 2),
    "n=53 positional": (53, [(9, 9), (10, 10), (2, 11), (7, 12), (8, 13), (11, 15), (16, 16), (5, 17), (15, 18),
                             (4, 19), (17, 20), (6, 23), (1, 24), (3, 25), (12, 26), (14, 30)], 2),
}


def plain_verify(n, classes, H):
    ms = [m for _, m in classes]
    if len(set(ms)) != len(ms) or min(ms) < 2:
        return False
    cnt = [0] * (n + 1)
    for a, m in classes:
        hit = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(hit) < H:
            return False
        for x in hit:
            cnt[x] += 1
    return all(c == 1 for c in cnt[1:])


def certs():
    ok = True
    for name, (n, cl, H) in CERTS.items():
        v = plain_verify(n, cl, H)
        ok &= v
        S = [list(range(a, n + 1, m)) for a, m in cl]
        pos = all(3 * s[0] <= n and 3 * s[-1] >= 2 * n + 3 for s in S)
        print(f"cert {name}: valid={v} maxmod={max(m for _, m in cl)} "
              f"2-hit={[s for s in S if len(s) == 2]} positional={pos} B3={b3_ok(n, cl)}")
    return ok


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    arg = [int(v) for v in sys.argv[2:]]
    t = time.time()
    if cmd == "thmB":
        r = thmB(*arg)
    elif cmd == "lemmaB1":
        r = lemmaB1(*arg)
    elif cmd == "thmA":
        r = thmA(*arg)
    elif cmd == "h3":
        r = h3(*arg)
    elif cmd == "irdcs":
        r = irdcs(*(arg or [10, 22]))
    elif cmd == "certs":
        r = certs()
    elif cmd == "all":
        r = all([thmB(400), lemmaB1(3000), thmA(150), h3(30), irdcs(10, 22), certs()])
    else:
        raise SystemExit(__doc__)
    print("RESULT:", "PASS" if r else "FAIL", f"({time.time() - t:.1f}s)")
