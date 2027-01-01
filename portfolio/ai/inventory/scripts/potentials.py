"""Exact offline checks for the two-potential proof of Theorem 4. Python 3.10+."""
from fractions import Fraction as F
from itertools import product
import json

D = ((1, 1), (2, 1), (66, 38))
a, beta, g, z, s = F(1, 40), F(1, 20), F(3, 50), F(11, 10), F(3, 100)
mean = sum(w*d for d, w in D) * a
K = F(9, 296)
Ucap = 2 + F(1, 36)


def expect(fun):
    return a * sum(w * fun(d) for d, w in D)


def constants():
    assert mean == F(2511, 40) and mean-2 > 37
    assert expect(lambda d: F(37)**(2-d)) < 1
    assert expect(lambda d: z**(2-d)) < g and z/37 < s
    assert a + 2*beta == F(1, 8)
    assert F(3, 2)*g*z*z < 1 and F(1, 36) + 4*(g*z*z)**2 < F(1, 8)
    assert K == (1 + F(1, 8))/37
    eta_ratio = (2*g/37)*3*s**3/(1-s)**2/beta
    assert eta_ratio < F(1, 100000) == a/2500
    assert F(5, 3)*g*s*s/beta < 1
    assert min(beta-F(1, 25), F(1, 25)-K) >= F(1, 105)
    assert (1 + F(1, 36))/37 == F(1, 36)
    assert min(25*beta-1, 1-F(25, 36)) == F(1, 4)
    assert F(26, 25)*105 < 110 and K < F(1, 25)
    low = F(25, 111)*(1-F(112, 2500))
    assert low > F(1, 5) and a/5 == F(1, 200)
    high = (F(1, 36)+66-mean)/(mean-Ucap)
    assert high < F(54, 1000)
    return dict(eta_ratio_bound=str(eta_ratio), gap_factor_bound=str(low),
                upper_amplification_bound=str(high))


def check_stocks():
    # Multiply inventories by 36 so each comparison uses only integers.
    margins = {}
    count = 0
    for b in range(256):
        lhs = sum(w*(38+b+2-d) for d, w in D if b+2-d > 0)
        margin = 40*(1+b) - lhs
        assert margin >= 0
        if b in (0, 1, 2, 63, 64, 65, 66, 255):
            margins[b] = margin
        for j, q in product((0, 1, 36, 36*b, 36*b+1, 2304, 2375, 2400, 9100),
                            (0, 1, 36, 71, 72, 73, 74, 360)):
            p, m = max(j-36*b, 0), max(36*b-j, 0)
            up, down = max(q-72, 0), max(72-q, 0)
            low_m = low_a = 0
            for d, weight in D:
                b1, j1 = max(0, b+2-d), max(0, j+q-36*d)
                p1, m1 = max(j1-36*b1, 0), max(36*b1-j1, 0)
                assert m1 <= (b1>0)*(m+down)
                assert p1-m1 >= (d<=2)*up - (b1>0)*(m+down)
                assert p1 <= (j1>0)*(p+up)
                if q <= 73:
                    # Clear the denominator of 1+v at U=73/36.
                    assert (j1>0)*(j1+36*66-73) <= j+36*(66-d)
                low_m += weight*(38+b1)*m1
                low_a += weight*(37*(p1-m1)-(1+b1)*m1)
                count += 1
            assert low_m <= 40*(1+b)*(m+down)
            assert low_a >= 2*37*up - 40*(1+b)*(m+down)
    return dict(path_checks=count, u_slack_times_1480={str(k):v for k,v in margins.items()})


def check_forecasts():
    # Unnormalized finite-horizon transition kernel, m_l(b)=values[b]/40**l.
    values = list(range(385))
    count = 0
    for lead in range(1, 129):
        values = [sum(w*values[max(0, b+2-d)] for d, w in D)
                  for b in range(len(values)-1)]
        denom = 40**lead
        assert 36*values[0] <= denom
        for b, val in enumerate(values):
            assert (val-values[0])*20**lead >= b*denom
            assert (val-values[0])*50**lead*10**b <= b*denom*3**lead*11**b
            if b <= 2*lead:
                assert 8*val <= denom
            count += 1
    return dict(forecast_states=count, max_lead=128)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    print(json.dumps(dict(constants=constants(), stocks=check_stocks(),
                          forecasts=check_forecasts()), indent=2, sort_keys=True))
