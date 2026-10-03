"""Independent BI at p = 1/2 by counting: strings s in {0,1}^n (1 = component works) with no k consecutive 0s.
I(i) = [#good strings with s_i = 1  -  #good strings with s_i = 0] / 2^(n-1).  (Run-length DP; no polynomials.)"""
from fractions import Fraction as Fr
def count_good(n, k, i, b):
    # dp[r] = number of prefixes whose current trailing run of zeros has length r (r < k)
    dp = [1] + [0] * (k - 1)
    for pos in range(1, n + 1):
        allowed = (b,) if pos == i else (0, 1)
        nd = [0] * k
        for r, c in enumerate(dp):
            if not c: continue
            if 1 in allowed: nd[0] += c
            if 0 in allowed and r + 1 < k: nd[r + 1] += c
        dp = nd
    return sum(dp)
def bi_half(n, k, i):
    return Fr(count_good(n, k, i, 1) - count_good(n, k, i, 0), 2 ** (n - 1))
if __name__ == "__main__":
    import sys
    from bi import I, at_half
    # agreement test against the polynomial implementation on many (n,k,i)
    bad = 0
    for k in (2, 3, 4, 5):
        for n in range(k, 40):
            for i in range(1, n + 1):
                if bi_half(n, k, i) != at_half(I(n, k=k, i=i) if False else I(n, i, k)): bad += 1
    print("polynomial vs counting disagreements (k=2..5, n<40, all i):", bad)
