"""Exact rational phase lotteries and arithmetic tests of the discard theorem.
Returns a probability distribution over *sample sizes*, never fitted decisions.
"""
from collections import Counter
from fractions import Fraction as F
from math import gcd,comb
from functools import lru_cache
import json


def bound(alpha, strict=False):
    """Sharp maximum discard at a rational alpha."""
    if not isinstance(alpha,F) or not 0<alpha<1:
        raise ValueError("Use Fraction(a,b) strictly between zero and one.")
    a,b = alpha.numerator,alpha.denominator
    step = 2*min(a,b-a)
    M = (b-1+step-1)//step
    return M+int(strict and 2*a<b and (b-1)%step==0)


def oriented(n,a,b):
    """The oriented phase multiplied by 2b."""
    x = n*a%b
    return 2*(x if 2*a<=b else b-1-x)


def lottery(n,alpha,strict=False):
    """Implementation uses only n and alpha. Use all data during initialization."""
    a,b = alpha.numerator,alpha.denominator
    M = bound(alpha)
    if n<=M+1:
        return {n:F(1)}
    c = b-1
    v = oriented(n,a,b)
    if v<c:
        old = n-1
        while oriented(old,a,b)<c:
            old -= 1
        p = F(c-v,oriented(old,a,b)-v)
        return {n:1-p,old:p}
    s = n
    while oriented(s-1,a,b)>=c:
        s -= 1
    z = oriented(s,a,b)
    p = F(z-c,z-oriented(s-1,a,b))
    if strict and n>s:
        shift = F(n-s,s+M+2)
        if 2*a<=b:
            p += shift*(1-p)
        elif z>c:
            p *= 1-shift
        else:
            mass = F(1,s+M+2)
            return {s:1-mass,n:mass}
    return {s:F(1)} if p==0 else {s:1-p,s-1:p}


def limits(a,b,r,n,distribution):
    """Leading expected cost relative to E_n at fixed rational phase."""
    tau = (1-r)*b/(b-a)
    lam = r*b/a
    value = 0
    for m,p in distribution.items():
        k = m*a//b-n*a//b
        value += p*tau**(m-n-k)*lam**k
    return value


def phase_checks(alpha,counts):
    a,b=alpha.numerator,alpha.denominator
    M=bound(alpha)
    S=bound(alpha,True)
    if S>M:
        assert a*2*M==b-1
        assert all(k*a//b==0 for k in range(2*M+1))
        counts['strict_obstructions']+=1
    for L in (M-1,M):
        phases=[[(i-j)*a%b for j in range(L+1)] for i in range(b)]
        assert (min(map(max,phases))<max(map(min,phases)))==(L<M)
        counts['window_tests']+=1
    got=[0,0]
    for phase in range(b):
        n=10**9*b+phase
        for mode in (False,True):
            x=lottery(n,alpha,mode)
            y=lottery(n+1,alpha,mode)
            assert 1<=len(x)<=2 and sum(x.values())==1 and min(x.values())>0
            assert max(x)<=n and min(x)>=n-bound(alpha,mode)
            got[int(mode)]=max(got[int(mode)],n-min(x))
            if not mode:
                assert sum(t*oriented(m,a,b) for m,t in x.items())==b-1
            for r in (alpha/2,alpha*F(8,9)):
                current=limits(a,b,r,n,x)
                after=limits(a,b,r,n,y)
                assert after<=current and ((after==current)==(x==y))
                assert not mode or after<current
                counts['leading_comparisons']+=1
    assert got==[M,S]
    counts['thresholds']+=1


@lru_cache(maxsize=None)
def tail(n,a,r):
    x,y=r.numerator,r.denominator
    return F(sum(comb(n,j)*x**j*(y-x)**(n-j)
                 for j in range(int(n*a)+1,n+1)),y**n)


def finite(alpha,counts):
    # The binomial tail itself is a different sequence with the same adjacent limits.
    # These are exact finite calculations for that sequence only.
    for mode in (False,True):
        prior=None
        for n in range(360,360+3*alpha.denominator+1):
            value=sum(t*tail(k,alpha,alpha/2) for k,t in lottery(n,alpha,mode).items())
            if prior is not None:
                assert value<=prior and (not mode or value<prior)
                counts['finite_tail_comparisons']+=1
            prior=value


def irrational_checks():
    """Exact quadratic arithmetic at sqrt(2)-1 and 2-sqrt(2), both with r=1/4.
    A pair denotes x+y*sqrt(2). The oriented phases coincide for both thresholds.
    """
    from math import isqrt
    def phase(n):
        return -isqrt(2*n*n), n
    def positive(z):
        x,y=z
        if x>=0 and y>=0:return x+y>0
        if x<=0 and y<=0:return False
        return x*x>2*y*y if x>0 else x*x<2*y*y
    def diff(z,w):
        return z[0]-w[0],z[1]-w[1]
    def line(high,low):
        # Return the weight on the older of the two listed sample sizes.
        x,y=diff(phase(high),(F(1,2),0))
        u,v=diff(phase(high),phase(low))
        return (x*u-2*y*v)/(u*u-2*v*v),(y*u-x*v)/(u*u-2*v*v)
    def high(n):
        return positive(diff(phase(n),(F(1,2),0)))
    @lru_cache(maxsize=None)
    def number(n,up):
        first=isqrt(2*n*n)-n+1 if up else 2*n-isqrt(2*n*n)
        return F(sum(comb(n,j)*3**(n-j) for j in range(first,n+1)),4**n)
    def cost(n,up,strict):
        if not high(n):
            new=n
            old=next(i for i in (n-1,n-2) if high(i))
            p=line(new,old)
        else:
            new=n if not high(n-1) else n-1
            old=new-1
            assert not high(old)
            p=line(new,old)
            if strict:
                frac=F(n-new,new+4)
                p=((1-frac)*p[0]+(frac if up else 0),(1-frac)*p[1])
        assert n-old<=2 and positive(p) and positive(diff((1,0),p))
        y=number(old,up)-number(new,up)
        return number(new,up)+p[0]*y,p[1]*y
    checked=0
    for up in (True,False):
        for strict in (False,True):
            prior=cost(240,up,strict)
            for n in range(241,321):
                now=cost(n,up,strict)
                assert positive(diff(prior,now)) or (not strict and prior==now)
                checked+=1
                prior=now
    return checked


def run():
    counts=Counter()
    for b in range(2,19):
        for a in range(1,b):
            if gcd(a,b)==1:
                phase_checks(F(a,b),counts)
    for a in (F(37,100),F(70,169),F(99,169)):
        phase_checks(a,counts)
    for a in (F(1,3),F(2,3),F(2,5),F(5,7)):
        finite(a,counts)
    counts['quadratic_tail_comparisons']=irrational_checks()
    for k,j,v in [(100,99,F(11,14)),(101,99,F(25,52)),(102,101,F(49,74))]:
        assert lottery(k,F(37,100))[j]==v
    examples=[dict(alpha=str(v),weak=bound(v),strict=bound(v,True))
              for v in (F(2,7),F(1,3),F(2,3),F(2,5),F(37,100))]
    return dict(checks=dict(counts),examples=examples)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
