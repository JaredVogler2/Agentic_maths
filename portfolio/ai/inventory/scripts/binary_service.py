"""One-period lead and two-point demand. Integer polynomial certificates."""
from fractions import Fraction as F
from math import comb,lcm
from pathlib import Path
import json

K=14
POWER=26


class P(tuple):
    def __new__(cls, xs):
        if isinstance(xs,(int,F)):xs=[xs]
        return super().__new__(cls,xs)

    def __neg__(self):return P(-a for a in self)
    def __add__(self,x):
        y=P(x)
        a=list(self)
        a.extend([0]*max(0,len(y)-len(a)))
        for j,v in enumerate(y):a[j]+=v
        return P(a)
    __radd__=__add__
    def __sub__(self,x):return self+(-P(x))
    def __rsub__(self,x):return P(x)+(-self)

    def __mul__(self,x):
        b=P(x)
        r=[0]*(len(self)+len(b)-1)
        for j,u in enumerate(self):
            for k,v in enumerate(b):r[j+k]+=u*v
        return P(r)
    __rmul__=__mul__

    def __pow__(self,n):
        assert n>=0
        x=P(1)
        for _ in range(n):x=x*self
        return x


def certificates():
    s=P([0,1])
    t=1-s
    b=s*t
    H=1+s
    A=1+b+b**2
    # Each tuple is a slope numerator, denominator and interval.
    bounds=[(A,A-t**2,F(8,17),F(2,3)),
            (2*s,P(1),F(2,3),F(25,33)),
            ((1+b)*A,H*A-(1+b),F(8,17),F(25,33))]
    R=lcm(*range(1,K+1))
    rates=sorted({j*(R//k) for k in range(1,K+1) for j in range(k+1)})
    extras=[(j*(R//k),comb(k,j)*(s**j)*(t**(k-j))) for k in range(2,K+1) for j in range(1,k)]
    records=[]
    for number,(N,V,a,c) in enumerate(bounds):
        # Substitute s=(a+c*x)/(1+x), then multiply by (1+x)^POWER
        # and a positive factor L^POWER to clear the denominators.
        L=lcm(a.denominator,c.denominator)
        m=P([int(a*L),int(c*L)])
        w=P([L,L])
        mats=[(m**j)*(w**(POWER-j)) for j in range(POWER+1)]
        total=0
        small=None
        for r in rates:
            growth=sum((r-j)*p for j,p in extras if j<r)
            num=(r+s*growth)*H*A*V-s*A*V*R-N*(H*A*r-s*(1+b)*R)
            assert len(num)<=POWER+1 and all(type(v)==int for v in num)
            coefficients=sum(v*mats[j] for j,v in enumerate(num))
            assert len(coefficients)==POWER+1
            for j,v in enumerate(coefficients):
                assert v>0,(number,F(r,R),j,v)
                total+=1
                value=F(v,R*(L**POWER)*comb(POWER,j))
                if small is None or value<small[0]:small=value,r,j
        score,r,j=small
        records.append(dict(interval=[str(a),str(c)],results=total,
                            minimum=str(score),rate=str(F(r,R)),index=j))
    return dict(k=K,power=POWER,rate_count=len(rates),tests=records)


if __name__=='__main__':print(json.dumps(certificates(),indent=2))
