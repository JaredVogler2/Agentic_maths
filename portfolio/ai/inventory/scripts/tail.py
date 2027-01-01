"""Moment identities for the projected policies with an exponential upper tail.

All output is exact. A conditional inventory distribution is tested as an
algebraic input to (T1), without any assertion that the policy generates it.
"""
import json
from fractions import Fraction as F
from math import factorial


def parameters(w, m):
    # r=1. Uniform component has probability w. The other component is 1+Exp(m).
    mu = w/2 + (1-w)*(1+m)
    c = mu-1
    assert c > 0
    h = (w/3+2*(1-w)*m*m)/(2*c)-m
    return c, h, h+1


def shortfall(y,w,m):
    # Direct integration of (D-y)^+ and its square. For y>1 the two
    # tail terms cancel exactly in the correction by memorylessness.
    if y >= 1:
        return F(0)
    v = 1-y
    first = w*v**2/2 + (1-w)*(m+v)
    second = w*v**3/3 + (1-w)*(2*m*m+2*m*v+v*v)
    return second - 2*m*first


def carry(y,w,m):
    # Independently integrate (Y-D)^+ and its square. The exponential tail
    # produces terms proportional to exp(-(y-1)/m) that must cancel.
    cap = min(y,F(1))
    first = w * (y*cap - cap**2/2)
    second = w * (y*y*cap - y*cap**2 + cap**3/3)
    a = b = F(0)
    if y > 1:
        z = y-1
        first += (1-w)*(z-m)
        second += (1-w)*(z*z-2*z*m+2*m*m)
        a = (1-w)*m
        b = -2*(1-w)*m*m
    assert b+2*m*a == 0
    return second + 2*m*first


def conditional(w,m,q,weight):
    # Given the placement history, the arrival stock J has two atoms.
    c,H,U = parameters(w,m)
    assert 0 <= q <= U and 0 < weight < 1
    support = ((F(0),weight),((U-q)/(1-weight),1-weight))
    assert sum(v*(j+q) for j,v in support) == U
    lhs = rhs = gain = F(0)
    d = q-1
    for j,v in support:
        y = j+q
        term = shortfall(y,w,m)
        lhs += v*(carry(y,w,m) - j*j - 2*m*H)
        rhs += v*(2*H*d - d*d - term)
        gain += v*(d*d + term)
    assert lhs == rhs
    return gain


def exponential_enclosure(t):
    # The terms from order 21 onward are bounded by a geometric series.
    low = sum(t**i/factorial(i) for i in range(21))
    return low, low + t**21/factorial(21)/(1-t/22)


def run():
    trials = corrections = negative = 0
    for j in range(1,16):
        w,m = F(j,24),F(1)
        c,H,U = parameters(w,m)
        for i in range(61):
            y = F(i,30)
            v = max(0,1-y)
            assert shortfall(y,w,m) == (1-2*w)*v*v+w*v**3/3
            corrections += 1
        for i in range(33):
            q = U*i/32
            for u in range(1,10):
                val = conditional(w,m,q,F(u,10))
                bound = max(2*w-1, 0)
                assert (1-bound)*(q-1)**2 <= val <= 2*(q-1)**2
                trials += 1
                negative += int(val < (q-1)**2)
    assert negative > 0
    # A wider tail allows the one-slot inequality to reverse when (T2)
    # fails. This does not make a claim about a realized multi-slot policy.
    control = conditional(F(1,2),F(5),F(3,4),F(3,4))
    assert control < 0

    c,H,U = parameters(F(1,2),F(1))
    alpha = (H+1)/c-1
    assert (c,H,U,alpha)==(F(1,4),F(4,3),F(7,3),F(25,3))
    t = F(3,10)
    _,up = exponential_enclosure(t)
    derivative = ((t-1)*up+1)/(2*t*t)-1/(2*(1+t)**2)
    assert derivative > F(1,100)
    t *= 2
    _,up = exponential_enclosure(t)
    transform = (up-1)/(2*t)+1/(2*(1+t))
    assert transform < F(998,1000)
    return dict(laws=15, correction_checks=corrections,
                conditional_moment_checks=trials, negative_corrections=negative,
                local_sign_reversal_without_T2=str(control),
                example=dict(c=str(c),H=str(H),U=str(U),price=str(alpha),
                             derivative_at_3_over_10_above="1/100",
                             transform_at_3_over_5_below="998/1000"))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),sort_keys=True,indent=2))
