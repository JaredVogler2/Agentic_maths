#!/usr/bin/env python3
"""Verification for the P05 side result "minimum modulus lower bound" (Theorem LB).

Theorem LB: every IRDCS of [1, n] has minimum modulus M <= lam*(n+1) + 2.16, lam = (2*sqrt(10)-4)/9.

Dual certificate (weak LP duality): for real K, Theta put w(x) = min(x, N-x, K) - Theta, N = n+1, and for each
modulus m let z_m >= max(0, max over classes C of modulus m of sum_{x in C} w(x)).  If
    sum_{x=1}^{n} w(x) - sum_{m=M}^{n-1} z_m > 0
then no IRDCS of [1, n] has all moduli >= M.

Part A (--small NMAX): for every n <= NMAX, with M' = floor(lam*N + 2.16) + 1, search integer K and rational Theta
    and evaluate the certificate EXACTLY (Fractions), with z_m the exact maximum over all classes (brute force).
Part B (--analytic LO HI): for every N in [LO, HI], evaluate EXACTLY the closed-form certificate used in the proof
    (K = floor((1/2 - d/2) N), Theta = (1/12 + 3d/4) N, z_m bounded by the pair/triple/quad bounds P, T, Q), and check
    the side conditions of the proof.  This is a numerical check of the analytic proof, not a replacement for it.
"""
import math, sys
from fractions import Fraction as Fr

LAM = (2 * math.sqrt(10) - 4) / 9          # only used to pick M'; every certificate below is exact
C0 = Fr(216, 100)

def floor_lam_plus(N):
    """Exact floor(lam*N + 2.16), lam = (2 sqrt(10) - 4)/9.  lam*N + 2.16 = (50 sqrt(10) N - 100 N + 486)/225, so
    k <= lam*N + 2.16  iff  225k + 100N - 486 <= 50 sqrt(10) N  iff  (LHS < 0 or LHS^2 <= 25000 N^2)."""
    def ok(k):
        lhs = 225 * k + 100 * N - 486
        return lhs < 0 or lhs * lhs <= 25000 * N * N
    k = math.floor(LAM * N + 2.16) + 2
    while not ok(k):
        k -= 1
    while ok(k + 1):
        k += 1
    return k

def m_prime(N):
    """M* = floor(lam*N + 2.16) + 1, computed exactly (red-team finding 1 fixed a version that could overshoot)."""
    return floor_lam_plus(N) + 1

def first_unexcluded_n(M):
    """Least n such that Theorem LB does NOT exclude an IRDCS of [1, n] with all moduli >= M, i.e. the least n with
    M*(n+1) > M.  (For every smaller n, M >= M*(n+1) and Theorem LB rules such an IRDCS out.)"""
    n = 1
    while m_prime(n + 1) <= M:
        n += 1
    return n

def exact_small(n):
    N = n + 1
    Mp = m_prime(N)
    if Mp > n - 1:
        return True, "vacuous (M' > n-1)"
    best = None
    d0 = Fr(1, 3) - Fr(Mp, N)
    K0 = max(1, min(N // 2, math.floor((Fr(1, 2) - d0 / 2) * N)))
    order = sorted(range(1, N // 2 + 1), key=lambda K: abs(K - K0))
    for K in order:
        G = [0] + [min(x, N - x, K) for x in range(1, n + 1)]
        # per modulus: list of (sumG, h) maximised per h
        per = {}
        for m in range(Mp, n):
            d = {}
            for a in range(1, m + 1):
                pts = range(a, n + 1, m)
                h = len(pts)
                if h < 2:
                    continue
                s = sum(G[p] for p in pts)
                if s > d.get(h, -1):
                    d[h] = s
            per[m] = d
        totG = sum(G[1:])
        # certificate(Theta) is concave piecewise linear; maximise over its breakpoints Theta = s/h and 0
        cands = {Fr(0)}
        for d in per.values():
            for h, s in d.items():
                cands.add(Fr(s, h))
        for th in cands:
            val = totG - n * th - sum(max([Fr(0)] + [s - h * th for h, s in d.items()]) for d in per.values())
            if best is None or val > best[0]:
                best = (val, K, th)
        if best[0] > 0:
            return True, f"M'={Mp} K={best[1]} Theta={best[2]} cert={best[0]}"
    return False, f"M'={Mp} best={best}"

def analytic(N):
    n = N - 1
    Mp = m_prime(N)
    d = Fr(1, 3) - Fr(Mp, N)
    K = math.floor((Fr(1, 2) - d / 2) * N)
    Th = (Fr(1, 12) + 3 * d / 4) * N
    ok_side = (Fr(1, 15) <= d <= Fr(1, 7)) and 4 * Mp > n - 1 and 1 <= K <= N // 2
    S = K * (N - K) - (N - 1) * Th
    Z = Fr(0)
    for m in range(Mp, n):
        vals = [Fr(0)]
        if 3 * m >= N:                    # pair possible
            vals.append(N - m - 2 * Th)
        if 2 * m <= n - 1 and 4 * m >= N: # triple possible
            vals.append(N - 2 * m + K - 3 * Th)
        if 3 * m <= n - 1 and 5 * m >= N: # quad possible
            vals.append(2 * N - 4 * m - 4 * Th)
        if 4 * m <= n - 1:                # >= 5 points possible: not covered by the proof
            return False, "h>=5 possible"
        Z += max(vals)
    C = S - Z
    return (C > 0 and ok_side), (float(C), float(d), ok_side)

if __name__ == "__main__":
    if sys.argv[1] == "--small":
        bad = 0
        for n in range(2, int(sys.argv[2]) + 1):
            ok, info = exact_small(n)
            if not ok:
                bad += 1
            print(n, "OK" if ok else "FAIL", info, flush=True)
        print("small: failures", bad)
    else:
        lo, hi = int(sys.argv[2]), int(sys.argv[3])
        bad = [N for N in range(lo, hi + 1) if not analytic(N)[0]]
        print("analytic check N in [%d,%d]: failures %d %s" % (lo, hi, len(bad), bad[:20]))
