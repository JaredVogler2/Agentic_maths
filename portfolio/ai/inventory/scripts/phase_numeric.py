"""Independent numerical checks for HYPER.md and IFR.md (lead one).

Constant-order means and prices are computed via finite running-maximum
sums and direct convolution of gamma laws. The PIL calculation iterates
the actual transition kernel. All arithmetic here is floating point.
"""
import json
from math import comb, exp, lgamma, log
from functools import lru_cache
import numpy as np
from scipy.special import gammainc
from scipy.optimize import brentq, minimize_scalar
from numpy.polynomial.chebyshev import chebvander


@lru_cache(maxsize=None)
def gauss(n):
    z,w=np.polynomial.legendre.leggauss(n)
    return (z+1)/2,w/2


def convolution(x,j,a,k,m,n):
    # Distribution and first partial moment of the sum of Gamma(j,a)
    # and Gamma(k,m), with a,m the scale parameters.
    if not k:
        y=x/a
        return gammainc(j,y),x*gammainc(j,y)-j*a*gammainc(j+1,y)
    if not j:
        return convolution(x,k,m,0,a,n)
    grid,weights=gauss(n)
    y=x*grid
    law=x*weights*np.exp((k-1)*np.log(y)-y/m-k*log(m)-lgamma(k))
    f=gammainc(j,(x-y)/a)
    return law@f,law@((x-y)*f-j*a*gammainc(j+1,(x-y)/a))


def spitzer(row,n,N):
    w,a,m,r=row
    mean=gradient=0.
    for k in range(1,N+1):
        if w<0:
            jlist=[(k,k,1.)]
        else:
            jlist=[(j,k-j,comb(k,j)*w**j*(1-w)**(k-j)) for j in range(k+1)]
        for j,l,q in jlist:
            f,g=convolution(r*k,j,a,l,m,n)
            mean+=q*g/k
            gradient+=q*f
    t=.2 if w>0 else 2
    rate=exp(r*t)*(w/(1+a*t)+(1-w)/(1+m*t))
    tail=rate**(N+1)/(1-rate)
    assert tail<1e-15
    return mean,gradient,tail


def formula(row):
    w,a,m,r=row
    c=w*a+(1-w)*m-r
    k=w*m+(1-w)*a
    root=lambda z:(1-a*z)*(1-m*z)-exp(-r*z)*(1-k*z)
    rng=(1/m,1/a) if w>0 else (1/a,2/a)
    z=brentq(root,*rng,xtol=1e-15)
    R=c/(-a-m+2*a*m*z+exp(-r*z)*(r*(1-k*z)+k))
    beta=a+m-1/z
    eta=(1-a*z)*(m-1/z)
    H=(r*r-2*r*(r+c)+2*(w*a*a+(1-w)*m*m))/(2*c)-beta
    return H,(H+beta-eta*R)/c-1


@lru_cache(maxsize=None)
def cheb(n):
    cs=np.cos(np.pi*(np.arange(n)+.5)/n)
    basis=chebvander(cs,n-1)
    return (cs+1)/2,np.linalg.inv(basis)


def gain(row,H,price,V,n):
    w,a,m,r=row
    s=1-w
    def carry(y):
        return y+w*a*np.expm1(-y/a)+s*m*np.expm1(-y/m)
    upper=brentq(lambda y:carry(y)-V,V,V+w*a+s*m)
    x,synthesis=cheb(n)
    x=upper*x
    q=V-carry(x)
    assert min(q)>0 and max(x+q)<upper+1e-11
    def design(y):
        return chebvander(2*y/upper-1,n-1)
    p=w*np.exp(-x/a)+s*np.exp(-x/m)
    # Demand >=x produces a reset atom. Otherwise use direct Gaussian
    # integration of each polynomial at the non-reset next state.
    matrix=p[:,None]*design(q)
    z,vol=gauss(n)
    u=x[:,None]*z[None,:]
    density=w/a*np.exp(-u/a)+s/m*np.exp(-u/m)
    mass=vol[None,:]*x[:,None]*density
    matrix+=np.einsum('ij,ijk->ik',mass,design((x+q)[:,None]-u))
    matrix=matrix@synthesis
    assert np.max(abs(matrix.sum(axis=1)-1))<1e-11
    assert np.max(abs(matrix@x-V))<1e-11
    # Compute the one-period excess directly by expected holding/lost
    # demand, then iterate the original projected policy.
    values=(1+price)*carry(x)-price*(x-r)-H
    for _ in range(65):
        values=matrix@values
    assert np.ptp(values)<3e-11
    return float(np.mean(values))


def check(name,row):
    w,a,m,r=row
    S=[]
    for n in (64,128):
        h,p,tail=spitzer(row,n,32 if w>0 else 70)
        S.append((h,p))
    h,p=S[-1]
    H,P=formula(row)
    assert max(abs(h-H),abs(p-P),abs(S[0][0]-h),abs(S[0][1]-p))<3e-11
    if name=="mixture_integer_ratio":assert abs(p-1/9)<1e-12
    def cash(V,n=48):
        return gain(row,h,p,V,n)
    matched=[cash(r+h,n) for n in (40,64)]
    assert abs(matched[0]-matched[1])<5e-12
    assert (matched[-1]>0)==(w>0)
    # A numerical search over a sampled interval. Global conclusions
    # must come from the separate analytical comparison.
    grid=np.linspace((r+h)*.6,(r+h)*1.25,27)
    trial=[cash(t,32) for t in grid]
    j=int(np.argmin(trial))
    assert 0<j<len(grid)-1
    result=minimize_scalar(cash,method="bounded",bounds=(grid[j-1],grid[j+1]),options={"xatol":1e-10})
    assert result.success
    best=[cash(result.x,n) for n in (40,64)]
    assert abs(best[0]-best[1])<5e-12
    assert best[-1]<=matched[-1] and (best[-1]>0)==(w>0)
    cop=h+p*(w*a+(1-w)*m-r)
    return dict(family=name,constant_order=r,constant_mean=h,price=p,
                constant_cost=cop,spitzer_rate_tail=tail,matched_target=h+r,
                matched_excess=matched,numerical_target=result.x,
                numerical_target_excess=best, relative_excess=best[-1]/cop)


if __name__=='__main__':
    rows=[check("mixture",(.1,1/3,200.,1.)),
          check("mixture_integer_ratio",(.1,1/3,200.,.947313430478785)),
          check("sum",(-1/15,1/16,1.,.25))]
    print(json.dumps(rows,indent=2))
