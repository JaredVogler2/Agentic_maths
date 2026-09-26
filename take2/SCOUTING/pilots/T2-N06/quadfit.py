"""quadfit.py -- which values of a(10) are consistent with a(n) = ceil(n^2 - b*n + c) fitted to known a(6..9)
(and optionally a(5..9))? Exact rational grid scan. Heuristic only (EXPERIMENTAL_OBSERVATION)."""
from fractions import Fraction as Fr
import math
a = {5: 19, 6: 28, 7: 39, 8: 52, 9: 66}
def ceilf(x): return math.ceil(x)
for nmin in (6, 5):
    pred = {}
    for bi in range(0, 1201):            # b in [1.8, 3.0] step 0.001
        b = Fr(1800 + bi, 1000)
        lo, hi = Fr(-10**9), Fr(10**9)   # need a(n)-1 < n^2 - b n + c <= a(n)
        for n in range(nmin, 10):
            base = n * n - b * n
            lo = max(lo, a[n] - 1 - base); hi = min(hi, a[n] - base)
        if lo < hi:
            vals = {ceilf(100 - 10 * b + lo + Fr(1, 10**9)), ceilf(100 - 10 * b + hi)}
            for v in vals: pred.setdefault(v, []).append(float(b))
    print(f"fit to a({nmin}..9): predicted a(10) values ->", {k: (min(v), max(v), len(v)) for k, v in sorted(pred.items())})
