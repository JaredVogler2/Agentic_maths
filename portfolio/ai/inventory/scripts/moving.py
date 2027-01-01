"""Independent rational tests for the inventory kink support and extensions."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb, prod
import json


def sandwich():
    # The maximum suffix ending at or before time 15 is the number of +1's
    # following the last -64. Sum by total positive and large demands, last
    # large-demand position and number of trailing positive observations.
    def stocks(L, b):
        masses = Counter()
        for ones in range(L+1):
            masses[b+ones] += comb(L, ones)
        for negatives in range(1, L+1):
            for trailing in range(L-negatives+1):
                earlier = L-trailing-negatives
                many = comb(L-trailing-1, negatives-1) * 38**negatives
                for i, j in product(range(earlier+1), range(trailing+1)):
                    end = max(j, b+i+j-64*negatives)
                    masses[end] += many * comb(earlier, i) * comb(trailing, j)
        assert sum(masses.values()) == 40**L
        return masses

    # 37 * 40^2 times the two-step killed continuation, by path enumeration.
    increments = [(1, 1), (0, 1), (-64, 38)]
    def terminal(b):
        total = 0
        for (x, wx), (y, wy) in product(increments, repeat=2):
            if b+x <= 0:
                continue
            total += wx*wy*(37+(0 if b+x+y <= 0 else 38+b+x+y))
        return total
    values = []
    for L in range(1, 16):
        d = (64 if L <= 2 else 48)*L
        result = Q(sum(terminal(b)*w for b, w in stocks(L,d-1).items()), 37*40**(L+2))
        assert result < Q(3836, 100000)
        values.append(result)
        assert Q(50*(d+2), 37) * Q(10,389)**d < Q(1, 10**(75*L))
    z = Q(26,25)
    psi = (1 + z + 38/z**64)/40
    assert psi < Q(13,100) and z**48 * psi < Q(17,20)
    assert Q(1,36) + Q(17,20)**16 * Q(13,87) < Q(1,25)
    assert Q(389,10)**48 > 10**76
    return dict(leads=15, largest=str(max(values)), worst_lead=1 + values.index(max(values)))


def supports():
    # Genuine time-varying weights. Current theta is a function of the
    # comparison stock observed at placement, with an explicit lag.
    stats = Counter()
    laws = (((1,1),(0,3),(-4,2)), ((1,1),(0,1),(-64,38)),
            ((1,1),(0,1),(-1,6)), ((1,3),(-2,4)))
    for law in laws:
        den = sum(w for x,w in law)
        ix = dict(law)
        @lru_cache(None)
        def value(hist, j):
            if j == 0:
                return Q(0)
            result = Q(0)
            for x, w in law:
                z = hist[-1]+x
                after = hist[1:] + (max(z,0),)
                slope = 8 if z>0 else 6-min(hist[0],6) if z==0 else 0
                result += w*slope*(1+value(after,j-1))
            return result/(8*den)

        def enumeration(hist, j):
            summ = 0
            for path in product(law, repeat=j):
                coeff = 1
                b = hist[-1]
                trace = list(hist)
                for k,(x,w) in enumerate(path):
                    z = b+x
                    coeff *= (8 if z>0 else 6-min(trace[k],6) if z==0 else 0)
                    if not coeff:
                        break
                    b = max(z,0)
                    trace.append(b)
                    summ += prod(m for y,m in path)*coeff*8**(j-1-k)
            return Q(summ, (8*den)**j)

        for L in (1,2,3):
            paths = set()
            for b in range(5):
                for xs in product(ix, repeat=L):
                    chain = [b]
                    for x in xs:
                        chain.append(max(0,chain[-1]+x))
                    paths.add(tuple(chain))
            for hist, j in product(sorted(paths), range(1,5)):
                v = value(hist,j)
                assert v == enumeration(hist,j)
                stats["dynamic_products"] += 1
                b = hist[-1]
                for J, q in product((Q(0), Q(1,3), Q(3,2), Q(5)), (Q(0),Q(1,2),Q(2),Q(11,4),Q(6))):
                    change = J-b+q-2
                    actual = Q(0)
                    for x,w in law:
                        after = hist[1:]+(max(0,b+x),)
                        diff = max(Q(0), b+x+change)-after[-1]
                        actual += w*(1+value(after,j-1))*diff
                    floor = v*change
                    if b == 0 and q > 2:
                        floor += Q(ix.get(0,0), 4*den)*(q-2)
                    assert actual/den >= floor
                    stats["fractional_supports"] += 1
                    stats["binding"] += int(actual/den == floor)
    return dict(stats)


def passage():
    # Periodic (+1,-2) walk with exact geometric parameter 1/2.
    rho, up, down = Q(1,2), Q(3,7), Q(4,7)
    assert up+down*rho**3 == rho
    # Closed form for the killed time by solving the difference equation
    # with roots 1, 2, -2/3, keeping only terms with linear growth.
    def u(b):
        return Q(1) if not b else Q(7*b,5) + Q(14,25)*(1-Q(-2,3)**b) - 1
    theta = Q(9,25)
    fp = rho/(1-3*down*rho**2)
    bar = fp/(1-rho)
    upper = bar/rho-1
    alpha = Q(2)
    R = 1-up/rho
    ratio = theta*(1-R)/(1-theta*R)
    def w(b):
        return u(b)+ratio*(u(b+1)-u(b))
    mixed = bar + ratio*(upper-bar)
    assert bar == Q(7,4) and upper == Q(5,2) and mixed < alpha
    assert mixed == bar + theta*up*(fp-rho)/rho**2/(1-theta*R)
    assert 2*(alpha-mixed)/3 < (1-theta)*up**2*down*(1-rho)/2
    for b in range(129):
        z = b-2
        assert u(b) == up*(1+u(b+1)) + (down*(1+u(z)) if z > 0 else 0)
        assert w(b) == up*(1+w(b+1)) + (down*(1+w(z))*(theta if z==0 else 1) if z>=0 else 0)
    pattern_checks = 0
    for m in (1,2,3,4,5):
        for increments in product((Q(-2),Q(-1,2),Q(0),Q(2,3)), repeat=m+1):
            for initial in (Q(0),Q(1,2),Q(4)):
                J = initial
                for delta in increments[:-1]:
                    J = max(0,J+1+delta)
                change = J-m+increments[-1]
                assert change >= sum(increments)
                assert max(0,change)-theta*change >= (1-theta)*max(0,sum(increments))
                pattern_checks += 1

    # Check the finite semigroup deconvolution without a matrix inverse.
    def push(vector):
        return [up*vector[b+1]+down*vector[max(0,b-2)] for b in range(len(vector)-1)]
    rows=[[w(b) for b in range(210)]]
    for _ in range(145):
        rows.append(push(rows[-1]))
    checks=0
    for ell, periods in product((3,7,11,23,47,95),(1,2,4,8,16)):
        d=3
        mark = Q(1,11**ell)
        y = [(alpha-mixed+mark)/d - sum(rows[ell+d*k][b]-rows[ell+d*k+1][b] for k in range(periods))
             for b in range(60)]
        second = push(y)
        third = push(second)
        for b in range(58):
            assert rows[ell][b]+y[b]+second[b]+third[b] == alpha+mark-mixed+rows[ell+3*periods][b]
            checks+=1
    return dict(periodic_prices=[str(bar),str(alpha),str(upper)], theta=str(theta),
                mixed=str(mixed), window_checks=pattern_checks, finite_projection_checks=checks)


def run():
    return dict(sandwich=sandwich(), dynamic=supports(), extension=passage())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(run(), indent=2, sort_keys=True))
