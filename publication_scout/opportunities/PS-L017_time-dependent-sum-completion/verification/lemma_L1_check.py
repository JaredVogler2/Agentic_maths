"""Exact checks for Lemma L1 (findings/F04): window identity, swap identity, and the strict-improvement consequence.

(W)  sum_{j=0}^{n} C_j = (n+1) + sum_{1<=l<=r<=n} prod_{k=l}^{r} a_k   for a schedule (a_0, a_1..a_n)  [a_0 irrelevant].
(S)  For x = (y, M, z, w) (positions 1, 2..n-2, n-1, n) and x' = (z, M, y, w):
       F(x') - F(x) = (z - y) * (A - (1 + w) * B),
     A = sum_{t=0}^{m} prod(first t of M), B = sum_{t=0}^{m} prod(last t of M), m = |M|.
(L1) If w = c_1 and z = c_2 are the two largest of a_1..a_n and m = n - 3 <= c_1, then F(x') < F(x).
Negative controls: a deliberately wrong identity (1 + w replaced by w) must FAIL on some instance, and (L1) with the
hypothesis m <= c_1 dropped must FAIL on some instance (i.e. the hypothesis is not vacuous for the swap move).
All arithmetic exact (Fraction). Prints counts.
"""
import random, sys, os
from fractions import Fraction
sys.path.insert(0, os.path.dirname(__file__))
from pdef import total_completion


def F(x):
    """window form without the (n+1) constant."""
    n = len(x); s = 0
    for l in range(n):
        p = 1
        for r in range(l, n):
            p *= x[r]; s += p
    return s


def AB(M):
    A = B = 0; p = 1; q = 1
    A += 1; B += 1
    for t in range(1, len(M) + 1):
        p *= M[t - 1]; A += p
        q *= M[len(M) - t]; B += q
    return A, B


rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 2026)
nW = nS = nL1 = 0; neg_identity_failed = False; neg_hyp_failed = False
for trial in range(4000):
    n = rng.randint(3, 12)
    D = rng.choice([1, 7, 100])
    lo, hi = D + 1, rng.choice([2 * D, 5 * D, 100 * D])
    if hi - lo + 1 < n + 1: hi = lo + n + 5
    vals = [Fraction(b, D) for b in rng.sample(range(lo, hi + 1), n + 1)]
    a0 = max(vals); rest = [v for v in vals if v != a0]
    rng.shuffle(rest)
    # (W)
    assert total_completion([a0] + rest) == (n + 1) + F(rest); nW += 1
    # (S) on an arbitrary arrangement
    y, M, z, w = rest[0], rest[1:-2], rest[-2], rest[-1]
    A, B = AB(M)
    xp = [z] + M + [y, w]
    assert F(xp) - F(rest) == (z - y) * (A - (1 + w) * B); nS += 1
    if F(xp) - F(rest) != (z - y) * (A - w * B):
        neg_identity_failed = True
    # (L1): put the two largest at n, n-1
    srt = sorted(rest, reverse=True); c1, c2 = srt[0], srt[1]
    others = srt[2:]; rng.shuffle(others)
    x = others[:1] + others[1:] + [c2, c1]          # y = others[0], M = others[1:]
    xs = [c2] + others[1:] + [others[0], c1]
    m = n - 3
    if m <= c1:
        assert F(xs) < F(x), (x, xs); nL1 += 1
    elif F(xs) >= F(x):
        neg_hyp_failed = True
# explicit control: a V-shaped arrangement with m = 16 > c_1 = 3/2 where the swap does NOT improve, so the hypothesis
# m <= c_1 cannot simply be dropped from the swap argument (it says nothing about optimality of this arrangement).
c1, c2, y = Fraction(150, 100), Fraction(149, 100), Fraction(148, 100)
M = [Fraction(147 - i, 100) for i in range(4)] + [Fraction(1001 + i, 1000) for i in range(12)]
xa = [y] + M + [c2, c1]; xb = [c2] + M + [y, c1]
A, B = AB(M)
assert A > (1 + c1) * B and F(xb) > F(xa)
neg_hyp_failed = neg_hyp_failed or F(xb) >= F(xa)
print(f"window_identity_checked={nW} swap_identity_checked={nS} L1_cases_checked={nL1}")
print(f"negative_control_wrong_identity_rejected={neg_identity_failed} "
      f"negative_control_L1_without_hypothesis_fails_somewhere={neg_hyp_failed}")
assert nW > 0 and nS > 0 and nL1 > 0 and neg_identity_failed and neg_hyp_failed
