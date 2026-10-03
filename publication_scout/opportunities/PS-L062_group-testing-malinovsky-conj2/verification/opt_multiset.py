"""PS-L062 implementation C (independent of work/nested_dp.py): optimal nested procedure by DP over
EXCHANGEABLE states. A state is (b, d): b = sorted tuple of p-values of the binomial units, d = sorted tuple of
p-values of the contaminated set (empty if none). Actions enumerate sub-multisets (not subsets), so the algorithm,
the state space and the enumeration differ from implementation A. Exact Fractions only.

Recurrence written from the definition (Sobel-Groll nested class):
  W((),()) = 0
  d = (): choose a nonempty sub-multiset t of b. P(neg) = prod(1-p for p in t).
          neg -> (b - t, ()), pos -> (b - t, t) if |t| >= 2 else (b - t, ()).
  |d| >= 2: choose a nonempty proper sub-multiset t of d. P(pos | d contaminated) = (1 - prod_t q)/(1 - prod_d q).
          pos -> (b + (d - t), t) [t of size 1 is classified -> (b + (d - t), ())]
          neg -> (b, d - t) [size 1 remainder classified -> (b, ())].
"""
from fractions import Fraction as F
from functools import lru_cache
from collections import Counter
from itertools import product


def sub_multisets(ms):
    c = sorted(Counter(ms).items())
    vals = [v for v, _ in c]
    for ks in product(*[range(k + 1) for _, k in c]):
        t = []
        for v, k in zip(vals, ks):
            t += [v] * k
        yield tuple(t)


def minus(a, t):
    c = Counter(a); c.subtract(Counter(t))
    return tuple(sorted(c.elements()))


def prodq(t):
    r = F(1)
    for p in t:
        r *= 1 - p
    return r


@lru_cache(maxsize=None)
def W(b, d):
    if not b and not d:
        return F(0)
    best = None
    if not d:
        for t in sub_multisets(b):
            if not t:
                continue
            r = minus(b, t); pn = prodq(t)
            v = 1 + pn * W(r, ()) + (1 - pn) * (W(r, t) if len(t) >= 2 else W(r, ()))
            best = v if best is None or v < best else best
        return best
    den = 1 - prodq(d)
    for t in sub_multisets(d):
        if not t or len(t) == len(d):
            continue
        r = minus(d, t); pp = (1 - prodq(t)) / den
        nb = tuple(sorted(b + r))
        vpos = W(nb, t) if len(t) >= 2 else W(nb, ())
        vneg = W(b, r) if len(r) >= 2 else W(b, ())
        v = 1 + pp * vpos + (1 - pp) * vneg
        best = v if best is None or v < best else best
    return best


def opt(ps):
    return W(tuple(sorted(F(x) for x in ps)), ())


if __name__ == "__main__":
    import sys
    v = opt([F(s) for s in sys.argv[1:]])
    print(v, float(v))
