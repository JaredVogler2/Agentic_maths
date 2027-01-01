"""Independent replay of the inventory extension. Uses NumPy for a large finite check."""
from fractions import Fraction as F
from itertools import product
from math import log, pi, sqrt
import json


def exact_windows():
    # A lazy nearest-neighbor instance independent of the article's rare-tail law.
    # X=1,0,-1 with weights 1,5,14.  c=13/20, rho=1/14.  p/h=1/5.
    # 13*u(0)=1, 13*u(b)=20*b-13 for integers b>=1, by first-passage stopping.
    def u13(b):
        return (20*b-13) if b else 1
    xs = ((1,1), (0,5), (-1,14))
    assert F(20, 169) < F(1, 5) < F(3, 10)
    for b in range(100):
        assert 20*u13(b) == sum(w*(13+u13(b+x)) for x, w in xs if b+x>0)
    # Arbitrary noninteger orders and stock. Check the one-step bound before
    # telescoping under all values of the current comparison stock.
    checks = 0
    for b, stock, order in product(range(32), range(0, 225, 5), range(0, 60, 3)):
        j, q = F(stock, 7), F(order, 7)
        m, up, down = max(0, b-j), max(0, q-2), max(0, 2-q)
        left = 0
        for x, w in xs:
            j1 = max(0, j+q-2+x)
            b1 = max(0, b+x)
            left += w*(13*(j1-b1)-u13(b1)*max(0, b1-j1))
        assert left >= 6*13*up - 20*u13(b)*(m+down)
        checks += 1
    vals = [u13(b) for b in range(50)]
    windows = count = 0
    out = {}
    for lead in range(1, 6):
        vals = [sum(w*vals[max(0, b+x)] for x,w in xs) for b in range(len(vals)-1)]
        first = next(i for i,v in enumerate(vals) if 5*v > 13*20**lead)
        stop = first+2
        direct = savings = total = 0
        for path in product(xs, repeat=2*lead):
            count += 1
            b = j = stop
            weight = 1
            alive = True
            exposure = 0
            for i, (x,w) in enumerate(path):
                weight *= w
                b = max(0, b+x)
                j = max(0, j+x-int(i==lead))
                if i+1 == lead:
                    at_start = b
                if i >= lead:
                    alive &= b > 0
                    assert b-j == int(alive)
                    exposure += b-j
                    windows += 1
            direct += weight*u13(at_start)
            savings += weight*exposure
            total += weight
        assert direct == vals[stop]*20**lead and total == 20**(2*lead)
        assert 13*savings <= direct
        out[lead] = dict(threshold=first, saved=round(savings/total, 8),
                         untruncated=round(direct/(13*total), 8))
    return dict(arbitrary_order_comparisons=checks, paired_paths=count,
                window_slots=windows, results=out)


def nearest_neighbor():
    import numpy as np
    # Large test using a banded transition matrix and the same closed form u.
    nmax = 16384
    r = 1/14
    c, sd, cost = 13/20, sqrt(15/20-(13/20)**2), 1/5
    a = c*(cost-20/169)
    target = log(sd*sd/(2*pi*a*a))
    z = np.arange(2*nmax+200, dtype=float)/c-1
    z[0] = 1/13
    ans = {}
    for L in range(1,nmax+1):
        n = (.25*z[:-1] + .05*z[1:])
        n[0] += .7*z[0]
        n[1:] += .7*z[:-2]
        z = n
        if L >= 16 and not L & (L-1):
            b = int(np.searchsorted(z,cost,side="right"))
            assert np.all(np.diff(z) >= -1e-10)
            assert z[b-1] <= cost < z[b]
            q = sqrt(log(L)/L)
            scale = sum((1-r)*r**k*(z[b+k]-cost) for k in range(80))/q
            ans[L] = dict(b=b, upper_excess_normalized=round(scale,7),
                          shift_excess_normalized=round((z[b+2]-cost)/q,7),
                          squared_shift_constant=round((c*L-b)**2/(L*sd*sd)-log(L)+2*log(log(L)),7))
    return dict(asymptotic_log_constant=round(target,7), finite=ans)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(dict(exact=exact_windows(), large=nearest_neighbor()),
                     sort_keys=True, indent=2))
