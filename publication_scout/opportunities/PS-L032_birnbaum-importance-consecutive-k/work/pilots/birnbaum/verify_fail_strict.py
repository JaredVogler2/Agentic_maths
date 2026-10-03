"""Re-check every logged failure of (2.34) with a third, independent evaluation: the reliability recursion evaluated
directly in rationals at p = 1/2 (no polynomials), R(m) = R(m-1) - p q^k R(m-k-1), I(i) = (R(i-1)R(n-i) - R(n))/q.
Reports whether each failure is a strict reversal (I(i) < I(tk+1)) or a tie, and the relative gap.
A random sample is also re-checked with the run-length counting DP of bi_count.py.
Usage: python3 verify_fail_strict.py conj_k3-12_f30.jsonl"""
import sys, json, random
from fractions import Fraction as Fr
from functools import lru_cache
from bi_count import bi_half
HALF = Fr(1, 2)
@lru_cache(maxsize=None)
def Rh(m, k):
    if m < k: return Fr(1)
    if m == k: return 1 - HALF ** k
    return Rh(m - 1, k) - HALF * HALF ** k * Rh(m - k - 1, k)
def Ih(n, i, k): return (Rh(i - 1, k) * Rh(n - i, k) - Rh(n, k)) / HALF
recs = [json.loads(l) for l in open(sys.argv[1])]
strict = ties = other = 0; worst = {}
for r in recs:
    n, k, i, j = r['n'], r['k'], r['i'], r['j']
    a, b = Ih(n, i, k), Ih(n, j, k)
    if a < b:
        strict += 1; g = (b - a) / b
        if k not in worst or g > worst[k][0]: worst[k] = (g, n, i, j)
    elif a == b: ties += 1
    else: other += 1
print(f"records {len(recs)}: strict reversals {strict}, ties {ties}, not a failure {other}")
for k in sorted(worst):
    g, n, i, j = worst[k]; print(f"  k={k}: largest relative gap {float(g):.3e} at n={n}, i={i}, j={j}")
random.seed(0); sample = random.sample(recs, min(300, len(recs)))
bad = sum(1 for r in sample if (bi_half(r['n'], r['k'], r['i']) < bi_half(r['n'], r['k'], r['j'])) != (Ih(r['n'], r['i'], r['k']) < Ih(r['n'], r['j'], r['k'])))
print(f"counting-DP cross-check on a random sample of {len(sample)} (seed 0): disagreements {bad}")
