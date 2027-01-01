"""Numerical checks of the leading term and the two constructed actions.

The finite examples are losses at the two baseline maximizing alternatives,
not estimates of the finite-grid minimax value. Use Python 3.10+.
"""
import json
from math import erfc, exp, fsum, log, pi, sqrt
from pathlib import Path


def cdf(x):
    return erfc(-x/sqrt(2))/2


def pdf(x):
    return exp(-x*x/2)/sqrt(2*pi)


def integral(f,n=2048):
    # Composite Simpson after u=t^2, including the kappa=0 endpoint.
    return fsum((1 if j in (0,n) else 4 if j%2 else 2)*2*(j/n)*f((j/n)**2)
                for j in range(n+1))/(3*n)


def analytic(k,x):
    lo,hi=x*sqrt(k),x
    scale=(1-k)*x*x
    def p(y):return y*y*cdf(-y)-y*pdf(y)+cdf(y)
    def q(y):return y*y*cdf(-y)+y*pdf(y)-cdf(y)
    return ((p(hi)-p(lo))/scale,2*(pdf(lo)-pdf(hi))/scale,
            (q(hi)-q(lo))/scale)


def argmax(k,K):
    low,high=0,K
    if analytic(k,K)[2]>=0:
        return K
    for _ in range(65):
        mid=(low+high)/2
        if analytic(k,mid)[2]>0:
            low=mid
        else:
            high=mid
    return (low+high)/2


def case(k,K):
    x=argmax(k,K)
    F,G,der=analytic(k,x)
    assert x==K or abs(der)<1e-12
    y=lambda u:x*sqrt(k+(1-k)*u)
    assert abs(F-integral(lambda u:cdf(-y(u))))<1e-11
    assert abs(G-integral(lambda u:pdf(y(u))))<1e-11
    assert abs(der-integral(lambda u:cdf(-y(u))-y(u)*pdf(y(u))))<1e-11
    J=x*F
    assert all(w*analytic(k,w)[0]<=J+1e-12 for w in (K*j/500 for j in range(1,501)))
    b=1/(2*G)
    coeff=x/2-J
    assert coeff>0
    rows=[]
    # alpha=1/2, lead 1. Reserve R=m+1 ticks. In stationarity the full
    # reserve state has probability C/g, where C is its reading frequency.
    for m in (10,16,22,28):
        g=2**m
        R=1+m
        delta=m/g
        C=1/(1+1/(2*g))
        thinning=1-1/g
        assert C>=thinning
        off=3*(1-C/g)/g
        on=off+1-R/g
        assert 0<off<on<1
        def prob(u,sign):
            return cdf(-x*sqrt(k+(1-k)*thinning*u)+sign*b*delta)
        eplus=integral(lambda u:prob(u,-1))
        eminus=integral(lambda u:prob(u,1))
        plus=x*(1-on+(on-off)*eplus)
        minus=x*(off+(on-off)*eminus)
        c1=(plus-J)/delta
        c2=(minus-J)/delta
        assert abs(c1-coeff)<6*K/m and abs(c2-coeff)<6*K/m
        rows.append(dict(g=g,plus=round(plus,12),minus=round(minus,12),
                         plus_coefficient=round(c1,7),minus_coefficient=round(c2,7)))
    return dict(kappa=k,K=K,x_star=round(x,10),J=round(J,10),
                coefficient_per_delta=round(coeff,10),
                coefficient_per_log_g_over_g=round(coeff/log(2),10),rows=rows)


def run():
    return [case(k,K) for k in (0,0.25,0.8) for K in (0.5,2)]


def compare(a,b):
    if isinstance(a,float):
        assert abs(a-b)<2e-6
    elif isinstance(a,dict):
        assert set(a)==set(b)
        for key in a:compare(a[key],b[key])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):compare(x,y)
    else:
        assert a==b


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base=Path(__file__).resolve().parents[1]/"evidence"
    compare(run(),json.loads((base/"refinement.json").read_text()))
    print("PASS Gaussian integrals and constructed fine-grid actions")
