"""Rational tests of the sufficient bounds in Theorem 9.

Positive exponents are evaluated at a reduced argument in [0,1] with a
Taylor enclosure, then raised to an integer power. The perturbation tests
also exercise the comparison at and immediately on either side of ties.
No samples from a floating-point approximation to a narrow bump are used.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json
from math import ceil


@lru_cache(None)
def bounds(t):
    """Return rational lower and upper bounds for exp(t)."""
    t = Q(t)
    if t < 0:
        lo, hi = bounds(-t)
        return 1 / hi, 1 / lo
    n = max(1, ceil(t))
    x = t / n
    total = term = Q(1)
    for j in range(1, 29):
        term *= x / j
        total += term
    rest = term * x / 29 / (1 - x / 30)
    return total**n, (total + rest)**n


def lo(t):
    return bounds(t)[0]


def hi(t):
    return bounds(t)[1]


def check_constants():
    units = {}
    def check(label, *inequalities):
        assert label not in units
        assert all(inequalities), (label, inequalities)
        units[label] = len(inequalities)

    delta = Q('1e-6')
    epsilon = Q('.51') * delta
    o = Q(1)
    alpha = o/25
    g = Q('.06')
    mu0 = o/40 + 2*o/40 + 66*o*19/20
    check('coupling', (hi(3)+66)*delta<Q('.01'), mu0+epsilon < 64)

    def mgf(t):
        return (hi(3*t*delta/2)*((hi(t)+1)/40+19*o/20*hi(-64*t))
                + delta*hi(t*(2+delta/2)))

    check('transform and derivative',
          mgf(o/10)<g, mgf(Q('3.5'))<1,
          (1-delta)*lo(4*(1-3*delta/2))/40>1,
          (1-delta)*(1-3*delta/2)*lo(1-3*delta/2)/40>g,
          (o/40+delta)*hi(-1)+63*hi(-63)<o/100)
    check('slope bracket',
          11*o/320+delta+g*g/(1-g)<alpha,
          (1-delta)*13*o/320>alpha)
    # Short leads. In the third inequality use G+eta+2eps >= 0
    # before increasing the coefficient of that expression to 110.
    check('short comparison',
          1+(2+o/36)/37<2,
          2*hi(o/5)/(1-g)<3,
          o/20-alpha>=o/105, alpha-9*o/296>=o/105,
          (1+alpha)*105<110,
          (1-112*o/2500)/111>=o/125, 224*o/111<=3)
    check('A3 at each short lead', *(o/(40*20**L*250)>6*epsilon
                                    for L in range(1,2)))
    L = 2
    v = Q('.11')
    tiny = Q('3e-10')
    xi = Q('3.5')
    pi = Q('.935')
    growth = Q('.99')
    tau = Q('20.4')
    ratio = Q('1.15')
    maxq = Q('.164')
    check('tails and A5',
          1-g/(1-g)>pi,
          1+2*(1-pi)/pi**2<ratio, (1-delta)/40>o/41,
          1-5*delta/4>growth, growth**2/(41*ratio)>o/50,
          2/xi**2<maxq, (xi-o/10)*6==tau,
          41**2*hi(-tau)<Q('2.4e-6'), 50*Q('2.4e-6')**L<=tiny,
          xi/(xi-o/10)<2)
    check('A6', (1-delta**2)*mu0-(2+delta/4)>60, 64+5*delta/4<65,
          Q('6.41')**2>41, ratio*(65*Q('6.41')/growth+1)**2/60**2<60)
    c = Q('.00095')
    check('A7', hi(3*o/5)*g<v,
          g/(1-g)<Q('.064'), g*xi/(xi-o/10)<v,
          Q('.064')*v**L<c)
    z = 3*o/4
    check('reset probability and density',
          19*(1-delta)/20>Q('.949'),
          (pi-v**3/g)*Q('.949')>Q('.86'), Q('.949')**2>Q('.86'),
          6*2 + 2+delta/4 < 66-delta,
          lo(-z**16/(1-z*z))>Q('.97'),
          (1-delta)*Q('.97')/80>Q('.012'),
          Q('.86')*Q('.012')*3/8/2>2*c)
    rel = Q('1e-6')
    phi = Q('17')
    check('A8', o/2+64*alpha<4, 64+4+rel*maxq<70,
          2*80*3+c*80<500,
          (rel+500*tiny+60*delta/(4*c))/c<phi)
    upper = Q('2.01')
    weight = Q('1.05')
    small = Q('.00413')
    carry = Q('.00141')
    mass = Q('.0011')
    cap = Q('.045')
    check('weighted comparison',
          2+delta/4<upper,
          xi/(xi-o/10)+v**L<weight,
          g<o/16,g/(1-g)<Q('.064'),
          10*hi(-1)*v**L<cap,
          xi/(xi-o/10)**2*g**L<mass,
          small**2>delta*phi,
          rel*mass+(1+alpha)*(small+phi*mass)<Q('.024'),
          carry**2>(weight*delta*phi+2*upper**2*tiny)/9,
          small+carry<Q('.006'),
          cap*(phi+Q('.064')*(weight*phi+2*upper*tiny))<Q('.82'),
          upper+1/xi < Q('2.5'),
          400*hi(-2)+25*hi(-1)<64,
          128*tiny<rel,
          Q('.024')+Q('.006')+Q('.82')+rel<1)
    return units


def reflected_tests(eps):
    pos = lambda y: max(y, 0)
    total = failures = 0
    for b, old, change in product([0,1,2,63,64,65,76], [1,2,66],
                                    [-eps, -eps/2, 0, eps/2, eps, -Q(1,3), Q(9,2)]):
        demand = old+change
        after = pos(b+2-old)
        u = (1+Q(after))/37
        for J,q in product([0,eps,1,pos(b-eps),b,b+eps,old+3],
                           [0,1,2-eps,2,2+eps,4,old]):
            A = pos(J+q-demand)-after
            M = pos(-A)
            R = (1+u)*(after>0)*(pos(b-J)+pos(2-q))
            credit = (old<=2)*pos(q-2)
            cost = (1+u)*abs(change)
            assert M*(1+u)<=R+cost
            assert A-u*M>=credit-R-cost
            failures += int(M*(1+u)>R or A-u*M<credit-R)
            total += 1
    assert failures

    # Test both signs of d over the entire allowed band for X.
    # The first residual on a strict reset is exactly J.
    resets = missing_first = 0
    for m,sgn,t in product([eps/100,eps/2,eps,2*eps,Q(1,10),Q(2),Q(80)],
                           [-1,1],range(1,33)):
        if sgn<0 and m>2:
            continue
        d = sgn*m
        X = -sgn*min(m/2,eps/2)*Q(t,32)
        for J in [0,eps/10,m/2,m,m+eps,80]:
            R = pos(J+d+X)-pos(X)-int(X>0)*(J+d)
            assert J+R>=m-abs(X)>=m/2, (m,J,R,X)
            missing_first += int(R<m/2)
            resets += 1
    assert missing_first
    return {'perturbed_reflections': total,
            'omitting_perturbation_failures': failures,
            'reset_pairs': resets, 'omitting_first_residual_failures': missing_first}


def weighted_paths():
    """Independent rational identities for the weighted shortfall argument.

    The proxy law has three atoms. Only the algebraic comparison is being
    checked, not the density bound or the asymptotic cost separation.
    """
    delta = Q('1e-6')
    law = ((1+delta/2,1), (2-delta/4,1), (66+delta,38))
    r = Q(2)
    counts = dict(placements=0,positive_weight=0,zero_weight=0,unrolled=0,
                  missing_shortfall=0,small_survivals=0,large_survivals=0)

    def branch(B,J,q,D):
        return max(0,B+r-D),max(0,J+q-D)

    # Compute fresh forecasts without carrying forward any differential bound.
    @lru_cache(None)
    def forecast(B,J,pipe):
        if not pipe:
            return Q(B),Q(J),max(Q(0),B-J)
        EB,EJ,EZ = Q(0),Q(0),Q(0)
        for D,w in law:
            b,j = branch(B,J,pipe[0],D)
            x,y,z = forecast(b,j,pipe[1:])
            EB += w*x
            EJ += w*y
            EZ += w*z
        return EB/40,EJ/40,EZ/40

    def visit(B,J,pipe,U,initial,past,n):
        EB,EJ,EZ = forecast(B,J,pipe)
        q = U-EJ
        assert 0 <= q <= U
        Y = max(0,EB-center)
        z = max(0,r-q)
        remainder = max(0,U-r-center)+z
        assert Y**2 <= Y*(remainder+EZ)
        counts["missing_shortfall"] += int(Y**2 > Y*remainder)
        counts["placements"] += 1
        counts["positive_weight"] += int(Y>0)
        counts["zero_weight"] += int(Y==0)
        for D,_ in law:
            b,j = branch(B,J,pipe[0],D)
            next_steps = past+[(max(0,r-pipe[0]),int(b>0))]
            small,large,alive = Q(0),Q(0),1
            for reduction,ok in reversed(next_steps):
                alive *= ok
                if reduction<=delta:
                    small += reduction*alive
                else:
                    large += reduction*alive
            assert max(0,b-j) <= initial*alive+small+large
            counts['unrolled'] += 1
            counts['small_survivals'] += int(small>0)
            counts['large_survivals'] += int(large>0)
            if n>1:
                visit(b,j,pipe[1:]+(q,),U,initial,next_steps,n-1)

    for L,first,U,center in product([2,3], [Q(0),Q(1),Q(6)],
                                    [r-delta/2,r+Q(1,40),r+Q(1,2)],
                                    [Q(1,40),Q(1,25)]):
        visit(first,Q(0),(Q(0),)*L,U,first,[],5)
    assert min(counts.values())>0
    return counts


def run():
    constants = check_constants()
    a = reflected_tests(Q("1e-6"))
    b = reflected_tests(Q("1e-32"))
    assert float(66+Q("1e-6")) > 66 and float(2+Q("1e-32")) == 2
    assert a==b
    return {'weighted':weighted_paths(), 'bounds': constants, 'inequalities': sum(constants.values()),
            'paths': {k:a[k]+b[k] for k in a}}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
