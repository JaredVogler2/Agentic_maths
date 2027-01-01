"""Exact arithmetic checks for the worst-case discard under a strict margin."""
from fractions import Fraction as F
from math import gcd
import json


def sign(a, r, q):
    """Compare R_q(r) to one using integer powers."""
    x, y = a.numerator, a.denominator
    c, d = r.numerator, r.denominator
    k = q*x//y
    num = (d-c)**(q-k)*c**k*y**q
    den = (y-x)**(q-k)*x**k*d**q
    return (num > den) - (num < den)


def least(a, r0):
    if a == r0:
        return a.denominator
    return next(q for q in range(1, a.denominator+1) if sign(a, r0, q) <= 0)


def crosscheck(a, r0, counts):
    b = least(a, r0)
    x, y = a.numerator, a.denominator
    assert 2 <= b <= y
    # A rational value strictly inside the margin witnessing every shorter window.
    factor = 2
    while True:
        r = r0*(factor-1)/factor
        if all(sign(a, r, q) > 0 for q in range(1, b)):
            break
        factor *= 2
        assert factor < (1 << 80)
    assert sign(a, r, b) < 0
    assert sign(a, r0/2, b) < 0
    for n in range(y):
        k = ((n+b)*x)//y-(n*x)//y
        assert k in (b*x//y, b*x//y+1)
        assert ((1-r)/(1-a))**(b-k)*(r/a)**k < 1
        counts['sufficient_phases'] += 1
    for s in range(1, b):
        z = s*x % y
        i = max((j for j in range(s) if j*x % y < z), key=lambda j:j*x % y)
        q = s-i
        n = y+i
        for j in range(s):
            k = ((n+q-j)*x)//y-((n-j)*x)//y
            assert k == q*x//y
            counts['simultaneous_increments'] += 1
        assert sign(a, r, q) > 0
        counts['smaller_windows'] += 1
    counts['cases'] += 1
    counts['strict_improvements'] += int(b < y)


def run():
    counts = dict(cases=0, smaller_windows=0, simultaneous_increments=0,
                  sufficient_phases=0, strict_improvements=0)
    for y in range(2, 21):
        for x in range(1, y):
            if gcd(x, y) > 1:
                continue
            a = F(x, y)
            for t in (F(1,5), F(4,5), F(99,100), F(1)):
                crosscheck(a, a*t, counts)
    # A genuine equality at r0. The guarantee only uses r < r0.
    a, r0 = F(9,19), F(4,19)
    assert least(a, r0) == 3 and sign(a, r0, 3) == 0
    crosscheck(a, r0, counts)
    # Uniformly over a rational enclosure of sqrt(2)-1.
    lo, hi, r0 = F(414,1000), F(415,1000), F(7,20)
    assert (1+lo)**2 < 2 < (1+hi)**2
    assert all(int(q*lo)==int(q*hi)==k for q,k in enumerate([0,0,0,1,1,2]))
    assert r0*(1-r0)**2 > hi*(1-lo)**2
    assert r0**2*(1-r0)**3 < lo**2*(1-hi)**3
    return dict(checks=counts, equality=dict(alpha='9/19', r0='4/19', b=3),
                irrational=dict(alpha='sqrt(2)-1', r0='7/20', b=5))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(), indent=2, sort_keys=True))
