"""Negative control for the root method: X in {-1,+1} (U = 1, V in {0,2}), where stationary W is geometric
with P(W >= j) = r^j, r = p/q, so E[W] = r/(1-r), E[W^2] = r(1+r)/(1-r)^2."""
from fractions import Fraction as Q
import mpmath as mp
from rt_steady_wh_roots import steady_moments
for p in (Q(1, 5), Q(2, 5), Q(9, 20)):
    q = 1 - p; r = p / q
    m, d = steady_moments({Q(1): Q(1)}, {Q(0): q, Q(2): p}, kmax=2)
    e1 = r / (1 - r); e2 = r * (1 + r) / (1 - r) ** 2
    print("p=%s  E[W]=%s exact=%s  E[W^2]=%s exact=%s  err=%s" % (p, mp.nstr(m[1], 20), e1, mp.nstr(m[2], 20), e2,
          mp.nstr(max(abs(m[1] - mp.mpf(e1.numerator) / e1.denominator), abs(m[2] - mp.mpf(e2.numerator) / e2.denominator)), 3)))
