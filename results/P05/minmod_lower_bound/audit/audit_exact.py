#!/usr/bin/env python3
"""Independent exact checker for Theorem LB, 2 <= n <= NMAX (audit 2026-09-27).

M' = floor(lam*N + 2.16) + 1 computed EXACTLY (integer comparison with sqrt(10)).
Certificate 1 ("proof tent"): K = floor((1-d)N/2), Theta = (1/12 + 3d/4)N, d = 1/3 - M'/N  (as in the proof).
z_m = TRUE max over all classes (a,m), a in [1,m], >=2 hits in [1,n], of sum_x w(x), clipped at 0.
If the proof tent fails (expected for small n), search integer K in [1,N/2] and rational Theta over all
breakpoints of the concave piecewise-linear certificate (0, s/h, and pairwise intersections (s1-s2)/(h1-h2)).
Also compares M' with verify_lb.m_prime.
"""
import math, sys
from fractions import Fraction as Fr

def floor_lamN_plus(N):
    """exact floor((2 sqrt10 N - 4N)/9 + 54/25)."""
    # k <= (2 sqrt10 N - 4N)/9 + 54/25  <=>  225k - 486 + 100N <= 50 sqrt10 N  (x225)
    def le(k):
        L = 225 * k - 486 + 100 * N
        return L <= 0 or L * L <= 25000 * N * N   # (50 sqrt10 N)^2 = 25000 N^2; equality impossible (irrational) unless N=0
    k = int((2 * 10**0.5 - 4) / 9 * N + 2.16) + 2
    while not le(k): k -= 1
    while le(k + 1): k += 1
    return k

def class_maxima(n, G, M):
    """per modulus m in [M, n-1]: dict h -> max sum of G over classes with h hits (h>=2)."""
    per = {}
    for m in range(M, n):
        dct = {}
        for a in range(1, m + 1):
            if a + m > n: break
            s = 0; h = 0
            for x in range(a, n + 1, m):
                s += G[x]; h += 1
            if s > dct.get(h, -10**18): dct[h] = s
        per[m] = dct
    return per

def cert_value(n, G, per, Th):
    tot = sum(G[1:]) - n * Th
    Z = Fr(0)
    for dct in per.values():
        Z += max([Fr(0)] + [s - h * Th for h, s in dct.items()])
    return tot - Z

def brute_value(n, M, K, Th):
    """fully literal re-evaluation with Fraction weights (used for cross-checks)."""
    N = n + 1
    w = [None] + [Fr(min(x, N - x, K)) - Th for x in range(1, n + 1)]
    Z = Fr(0)
    for m in range(M, n):
        best = Fr(0)
        for a in range(1, m + 1):
            pts = [x for x in range(1, n + 1) if (x - a) % m == 0]
            if len(pts) >= 2:
                best = max(best, sum(w[x] for x in pts))
        Z += best
    return sum(w[1:]) - Z

def search(n, M):
    N = n + 1; best = None
    for K in range(1, N // 2 + 1):
        G = [0] + [min(x, N - x, K) for x in range(1, n + 1)]
        per = class_maxima(n, G, M)
        lines = {(h, s) for dct in per.values() for h, s in dct.items()}
        cands = {Fr(0)} | {Fr(s, h) for h, s in lines}
        L = sorted(lines)
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                if L[i][0] != L[j][0]:
                    c = Fr(L[i][1] - L[j][1], L[i][0] - L[j][0])
                    if c >= 0: cands.add(c)
        for Th in cands:
            v = cert_value(n, G, per, Th)
            if best is None or v > best[0]: best = (v, K, Th)
    return best

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    sys.path.insert(0, "..")
    try:
        from verify_lb import m_prime as repo_mp
    except Exception:
        repo_mp = None
    fails, tent_ok, searched, mp_mismatch = [], 0, 0, []
    for n in range(2, NMAX + 1):
        N = n + 1
        Mp = floor_lamN_plus(N) + 1
        if repo_mp and repo_mp(N) != Mp: mp_mismatch.append((n, repo_mp(N), Mp))
        if Mp > n - 1:
            print(n, "vacuous", flush=True); continue
        d = Fr(1, 3) - Fr(Mp, N)
        K = math.floor((1 - d) * N / 2)
        Th = (Fr(1, 12) + 3 * d / 4) * N
        G = [0] + [min(x, N - x, K) for x in range(1, n + 1)]
        per = class_maxima(n, G, Mp)
        v = cert_value(n, G, per, Th)
        if n <= 120 and n % 10 == 0:
            assert brute_value(n, Mp, K, Th) == v, n
        if v > 0:
            tent_ok += 1
            print(n, "M'=%d proof-tent OK d=%.5f cert=%s (%.2f)" % (Mp, float(d), v, float(v)), flush=True)
            continue
        searched += 1
        b = search(n, Mp)
        if b[0] > 0:
            if n <= 150: assert brute_value(n, Mp, b[1], b[2]) == b[0]
            print(n, "M'=%d proof-tent FAIL (%.2f); search OK K=%d Theta=%s cert=%s" % (Mp, float(v), b[1], b[2], b[0]), flush=True)
        else:
            fails.append(n)
            print(n, "M'=%d FAIL best=%s" % (Mp, b), flush=True)
    print("SUMMARY: nmax=%d proof-tent certifies %d, searched %d, failures %s" % (NMAX, tent_ok, searched, fails))
    print("m_prime mismatches (n, repo, exact):", mp_mismatch)
