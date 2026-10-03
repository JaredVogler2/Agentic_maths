#!/usr/bin/env python3
"""
Red-team independent replication for PS-A01 (conjecture (2.34), Lin/Con/k/n:F).

Written from the problem statement only, WITHOUT looking at the project's own
code or proof.  All arithmetic is exact (Python int / fractions.Fraction).

Model
-----
Components 1..n in a line, state x_j = 1 (working) or 0 (failed), i.i.d.
reliability p.  The Lin/Con/k/n:F system FAILS iff at least k consecutive
components fail.  R_n(p_1..p_n) = P(system works).  Birnbaum importance
I_n(i) = dR_n/dp_i, evaluated at p_1 = ... = p_n = 1/2.
Relation:  i >c j  iff  I_n(i) > I_n(j) (strict), at p = 1/2.

Conjecture (2.34), first-half convention (n >= 2i):
    for every t >= 2 and every i with t*k+1 < i <= floor(n/2):  i >c t*k+1.

Three independent ways of computing I_n(i) at p = 1/2 are implemented:

 (A) bi_bruteforce_general : enumerate all 2^n states, build R as an exact
     rational function of p_i (others fixed), and take the exact symmetric
     difference quotient (R is affine in p_i because it is multilinear, so the
     quotient IS the derivative; we check two step sizes agree).
     bi_bruteforce_half   : same enumeration, integer form at p = 1/2,
     using d/dp [p^x (1-p)^(1-x)] = 2x - 1.
 (B) bi_dp_numerator      : transfer-matrix DP over "current run of failures"
     that counts working states with x_i forced to 1 and to 0 (no product
     formula used).
 (C) bi_closed_numerator  : closed form 2*N(i-1)*N(n-i) - N(n), where N(m) is
     the number of 0/1 strings of length m with no run of k zeros.

For (B) and (C) the returned integer D satisfies I_n(i) = D / 2^(n-1).
"""
from fractions import Fraction
from itertools import product
from functools import lru_cache
import math


# ---------------------------------------------------------------- structure
def works(x, k):
    """x: sequence of 0/1 (1 = working). True iff no run of >= k zeros."""
    run = 0
    for b in x:
        if b:
            run = 0
        else:
            run += 1
            if run >= k:
                return False
    return True


# ------------------------------------------------------ (A) brute force
def reliability_bruteforce(n, k, probs):
    """Exact R(p_1..p_n) by enumerating all 2^n states."""
    total = Fraction(0)
    for x in product((0, 1), repeat=n):
        if works(x, k):
            w = Fraction(1)
            for xj, pj in zip(x, probs):
                w *= pj if xj else (1 - pj)
            total += w
    return total


def bi_bruteforce_general(n, k, i, p=Fraction(1, 2), h1=Fraction(1, 7), h2=Fraction(1, 5)):
    """dR/dp_i at p_j = p (all j), from the definition, by full enumeration.
    R is affine in p_i, so the symmetric difference quotient is exact; we
    compute it for two step sizes and assert they agree."""
    vals = []
    for h in (h1, h2):
        pp = [p] * n
        pm = [p] * n
        pp[i - 1] = p + h
        pm[i - 1] = p - h
        vals.append((reliability_bruteforce(n, k, pp) - reliability_bruteforce(n, k, pm)) / (2 * h))
    assert vals[0] == vals[1], "R not affine in p_i ?!"
    return vals[0]


def bi_bruteforce_half(n, k, i):
    """Integer numerator D with I_n(i) = D / 2^(n-1), at p = 1/2, by enumeration:
    dR/dp_i = sum_x phi(x) * (2 x_i - 1) * prod_{j != i} (1/2)."""
    s = 0
    for x in product((0, 1), repeat=n):
        if works(x, k):
            s += 1 if x[i - 1] else -1
    return s


# ------------------------------------------------------ (B) DP counting
def count_working_with_fixed(n, k, i, c):
    """Number of working states of length n with x_i forced to c (0/1).
    DP state = length of current trailing run of failures (0..k-1)."""
    cnt = [0] * k
    cnt[0] = 1
    for pos in range(1, n + 1):
        new = [0] * k
        choices = (c,) if pos == i else (0, 1)
        for r, v in enumerate(cnt):
            if not v:
                continue
            for b in choices:
                if b:
                    new[0] += v
                elif r + 1 < k:
                    new[r + 1] += v
        cnt = new
    return sum(cnt)


def bi_dp_numerator(n, k, i):
    return count_working_with_fixed(n, k, i, 1) - count_working_with_fixed(n, k, i, 0)


def bi_dp_general(n, k, i, p):
    """Exact I_n(i) at common reliability p via weighted DP (for cross-checks)."""
    def weighted(c):
        cnt = [Fraction(0)] * k
        cnt[0] = Fraction(1)
        for pos in range(1, n + 1):
            new = [Fraction(0)] * k
            for r, v in enumerate(cnt):
                if not v:
                    continue
                if pos == i:
                    if c:
                        new[0] += v
                    elif r + 1 < k:
                        new[r + 1] += v
                else:
                    new[0] += v * p
                    if r + 1 < k:
                        new[r + 1] += v * (1 - p)
            cnt = new
        return sum(cnt)
    return weighted(1) - weighted(0)


# ------------------------------------------------------ (C) closed form
def N_table(k, M):
    """N[m] = # 0/1 strings of length m with no run of k zeros, m = 0..M."""
    N = [0] * (M + 1)
    for m in range(M + 1):
        if m < k:
            N[m] = 1 << m
        else:
            N[m] = sum(N[m - j] for j in range(1, k + 1))
    return N


def bi_closed_numerator(n, k, i, N=None):
    if N is None:
        N = N_table(k, n)
    return 2 * N[i - 1] * N[n - i] - N[n]


# ------------------------------------------------------ conjecture (2.34)
def half_bound(n, half="floor"):
    """Upper end of the 'first half'.  'floor': n >= 2i (Yao 2011 p.10, 'i.e. n >= 2i');
    'ceil': i <= ceil(n/2) (Yao 2011 p.10, 'first half components i <= ceil(n/2)').
    The two differ only for odd n (the middle component)."""
    return n // 2 if half == "floor" else (n + 1) // 2


def violations_234(n, k, N=None, all_pairs=True, half="floor"):
    """List of (t, j, i, Dj, Di) with j = t*k+1, t >= 2, j < i <= half_bound(n),
    and NOT (I_n(i) > I_n(j)), i.e. D_i <= D_j."""
    if N is None:
        N = N_table(k, n)
    h = half_bound(n, half)
    D = [None] + [bi_closed_numerator(n, k, i, N) for i in range(1, h + 1)]
    out = []
    t = 2
    while t * k + 1 < h:
        j = t * k + 1
        for i in range(j + 1, h + 1):
            if D[i] <= D[j]:
                out.append((t, j, i, D[j], D[i]))
                if not all_pairs:
                    break
        t += 1
    return out


def has_violation_fast(n, k, N, half="floor"):
    """Suffix-minimum test: True iff some (t, i) violates (2.34) at this n."""
    h = half_bound(n, half)
    if 2 * k + 2 > h:
        return False
    # P(i) = N(i-1) N(n-i) is an order-equivalent key for I_n(i)
    P = [None] + [N[i - 1] * N[n - i] for i in range(1, h + 1)]
    sufmin = [None] * (h + 2)
    cur = None
    for i in range(h, 0, -1):
        cur = P[i] if cur is None or P[i] < cur else cur
        sufmin[i] = cur
    t = 2
    while t * k + 2 <= h:
        j = t * k + 1
        if sufmin[j + 1] <= P[j]:
            return True
        t += 1
    return False


def check_witness(k, n, i, j, method="closed"):
    """Validate a claimed counterexample (k, n, i, j) to (2.34).
    Returns (ok, message, detail)."""
    if k < 2 or n < 1:
        return False, "bad k or n", None
    if (j - 1) % k != 0:
        return False, "j is not of the form t*k+1", None
    t = (j - 1) // k
    if t < 2:
        return False, "t < 2", None
    if not (j < i):
        return False, "need i > j = t*k+1", None
    if not (2 * i <= n):
        return False, "i not in first half (need n >= 2i)", None
    if method == "closed":
        N = N_table(k, n)
        Di = bi_closed_numerator(n, k, i, N)
        Dj = bi_closed_numerator(n, k, j, N)
    elif method == "dp":
        Di = bi_dp_numerator(n, k, i)
        Dj = bi_dp_numerator(n, k, j)
    else:
        raise ValueError(method)
    if Di > Dj:
        return False, "no violation: I_n(i) > I_n(j), i.e. i >c j holds", (t, Di, Dj)
    gap = Dj - Di
    rel = None if gap == 0 else math.log10(gap) - math.log10(Dj)
    kind = "equality" if gap == 0 else "strict reversal I_n(i) < I_n(j)"
    return True, f"violation ({kind}); t={t}; log10((I(j)-I(i))/I(j)) = {rel}", (t, Di, Dj)
