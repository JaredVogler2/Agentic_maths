"""Mechanism probe for (2.34) at p = 1/2 (exploratory, high-precision floats, not a proof).
R(m) = N_k(m)/2^m where N_k(m) = #binary strings of length m with no k consecutive failures (k-bonacci numbers).
Dominant term: R(m) ~ c * lam^m, lam = phi_k/2 (phi_k = real root of y^k - y^{k-1} - ... - 1 in (1,2)).
Relative error e(m) = R(m)/(c lam^m) - 1. Asymptotic criterion (derived in the deep dive): for i ~ n/2, n -> oo,
q (I_n(i) - I_n(tk+1)) / (c lam^(n-1)) -> -e(tk). So (2.34) fails for all large n iff e(tk) > 0 for some t >= 2."""
import mpmath as mp
from fractions import Fraction as Fr
mp.mp.dps = 80
def R_half(M, k):
    R = []
    for m in range(M + 1):
        if m < k: R.append(Fr(1))
        elif m == k: R.append(1 - Fr(1, 2 ** k))
        else: R.append(R[m - 1] - Fr(1, 2 ** (k + 1)) * R[m - k - 1])
    return R
for k in range(3, 13):
    phi = mp.findroot(lambda y: y ** k - sum(y ** j for j in range(k)), 1.99)
    lam = phi / 2
    R = R_half(40 * k, k)
    # c from a far-out term (relative error there is below 1e-40 for these k)
    M = 40 * k; c = mp.mpf(R[M].numerator) / R[M].denominator / lam ** M
    e = lambda m: mp.mpf(R[m].numerator) / R[m].denominator / (c * lam ** m) - 1
    signs = ''.join('+' if e(t * k) > 0 else '-' for t in range(2, 31))
    firstpos = next((t for t in range(2, 31) if e(t * k) > 0), None)
    print(f"k={k:2d} phi_k={mp.nstr(phi, 8)} signs of e(tk), t=2..30: {signs}  first t with e(tk)>0: {firstpos}")
