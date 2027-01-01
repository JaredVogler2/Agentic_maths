"""Independent checks on the three-point fixed instance and its queue rate.

Bridge the reflected recursion and explicit multinomial paths. For large n
the final check is a floating-point diagnostic of the local-limit prefactor,
not an inequality certificate. Only the standard library is required.
"""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import comb, fsum, exp, log, lgamma, pi, sqrt
import json


def constants():
    a=F(1,40)
    beta=2*a
    K=F(9,296)
    g,z,s=F(3,50),F(11,10),F(3,100)
    mean=(1+2+38*66)*a
    assert 25*beta-1==F(1,4)<1-F(25,36)
    assert 1-F(25,36)>0
    assert beta-F(1,25)>F(1,105) and F(1,25)-K>F(1,105)
    assert 1-F(1,25)+2*K < 1+F(1,25)
    assert 105*26 < 110*25
    gain=(1-F(112,2500))*F(25,111)
    assert gain>F(1,5)
    assert z/37<s
    assert (1+z+38*z**(-64))*a<g
    assert (38+38*F(1,37)**64)*a<1
    assert F(3,2)*g*z*z<1 and F(1,36)+4*(g*z*z)**2<F(1,8)
    first=(2*g/37)*3*s**3/(1-s)**2/beta
    assert first<F(1,100000) and F(5,3)*g*s*s<beta
    upper=(66-mean+F(1,36))/(mean-2-F(1,36))
    assert upper<F(54,1000)
    return dict(explicit_lower_factor=str(gain),
                upper_amplification=str(upper),error_over_beta_bound=str(first))


def root_bracket(digits):
    # Keep rational endpoints sharing a decimal denominator. Certify the
    # signs at the returned bracket for the small root in 39x=1+38x**65.
    den=10**digits
    power=den**64
    baseline=den*power
    divisor=39*power
    def residual(x):
        return baseline+38*x**65-divisor*x
    lo,hi=den//39,(den+36)//37
    for _ in range(digits//98+3):
        lo=(baseline+38*lo**65)//divisor
        hi=(baseline+38*hi**65+divisor-1)//divisor
    assert residual(lo)>0>residual(hi)
    assert hi-lo<=2
    return lo,hi,den


def positive_multinomial(n):
    # h large demands, r low demands, n-h-r middle demands.
    total=0
    for h in range((n-1)//65+1):
        r0=64*h
        part=sum((r-r0)*comb(n-h,r) for r in range(r0+1,n-h+1))
        total+=38**h*comb(n,h)*part
    return total


def exact(max_n=256):
    lo,hi,base=root_bracket(2*max_n+20)
    low_H,high_H=F(lo,base-lo),F(hi,base-hi)
    dist=[1]
    moment,den=0,1
    selected=[]
    for n in range(1,max_n+1):
        nxt=[0]*(n+1)
        for j,w in enumerate(dist):
            nxt[j+1]+=w
            nxt[j]+=w
            nxt[max(0,j-64)]+=38*w
        dist=nxt
        den*=40
        assert sum(dist)==den
        old=moment
        moment=sum(j*w for j,w in enumerate(dist))
        gain=moment-40*old
        numerator=positive_multinomial(n)
        assert gain*n==numerator
        if n<=65:
            assert gain==2**(n-1)
        else:
            assert gain>2**(n-1)
        if n==66:
            assert gain-2**(n-1)==38
        diff=low_H-F(moment,den)
        assert diff>=high_H/20**n
        assert (high_H-low_H)*10**30<diff
        if n in (1,3,7,64,65,66,128,256):
            with localcontext() as ctx:
                ctx.prec=16
                selected.append([n,str(Decimal(diff.numerator)/Decimal(diff.denominator))])
    return dict(lead_count=max_n,first_extra_step=66,selected_D_L=selected)


def diagnostic():
    # For n large the exponential tilt resolves probabilities too small for
    # a direct float calculation. Retain 400 positive terminal levels. The
    # omitted contribution before normalization is bounded by
    # sum_{j>400} j*u^{-j}, evaluated below. This controls truncation alone.
    u=2432**(1/65)
    r=(1+u*65/64)/40
    sigma2=65*u/(40*r)
    weights=(u/(40*r),1/(40*r),u/(64*40*r))
    assert abs(fsum(weights)-1)<1e-14
    assert abs(weights[0]-64*weights[2])<1e-14
    prefactor=u/((u-1)**2*sqrt(2*pi*sigma2))
    cutoff=400
    tail=(cutoff+1-cutoff/u)*u**(-cutoff-1)/(1-1/u)**2
    out=[]
    for n in (65,66,128,256,1024,4096,16384,65536):
        # Given the number of high demands, successive positive levels
        # differ by replacing one middle demand with one low demand.
        a,b,c=map(log,weights)
        def terms():
            for h in range((n-1)//65+1):
                end=min(cutoff,n-65*h)
                coef=lgamma(n+1)-lgamma(h+1)+h*c
                for j in range(1,end+1):
                    l=64*h+j
                    mid=n-h-l
                    prob=exp(coef+l*a+mid*b-lgamma(l+1)-lgamma(mid+1))
                    yield j*u**(-j)*prob
        ratio=fsum(terms())*sqrt(n)/prefactor
        assert tail*sqrt(n)/prefactor<1e-11
        if n<=256:
            p=positive_multinomial(n)
            ratio2=exp(log(p)-n*log(40*r))*sqrt(n)/prefactor
            assert abs(ratio-ratio2)<1e-10
        out.append([n,round(ratio,6)])
    assert abs(ratio-1)<.01
    return dict(local_prefactor_ratios=out)


def run():
    return dict(constants=constants(),reflected=exact(),large_n=diagnostic())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run without -O to keep assertions active.")
    print(json.dumps(run(),indent=2,sort_keys=True))
