"""Independent nonuniform-grid integral check. Only integer operations except display."""
from math import isqrt
from fractions import Fraction as Q
from decimal import Decimal, getcontext
from itertools import accumulate
import json

def certificate(nu, nz, nq, scale):
    # Units are scale^-1. Use general dimensions and precision unrelated to one another.
    rank = [scale] * (nu*nq)
    den=2*nu*nq
    b=0
    for a in range(1,6):
        b+=a*a
        for j in range(1,nq+1):
            top=scale*(den*(1+a) - a*j*nu)
            for i in range(1,nu+1):
                sq=scale**2*b*((2*i*nq)**2+(nu*j)**2)
                z=isqrt(sq)
                if z*z!=sq:z+=1
                assert (z-1)**2 < sq <= z**2
                k=(i-1)*nq+j-1
                rank[k]=max(rank[k],(top-z)//den)
    # Include the unrestricted cap as an additional allowed q=1 choice at rank zero.
    scores=[0]*nu
    for h in range(1,nz+1):
        price=[(scale*(nz*j)**2)//(2*(nq*h)**2) for j in range(nq+1)]
        for i in range(nu):
            options=rank[i*nq:(i+1)*nq] + [0]
            scores[i]+=min(map(int.__add__, options, price))
    margins=[Q(total,scale*nz)+Q(1,2)-Q(8*(nu*nu-i*i),3*nu*nu) for i,total in enumerate(scores)]
    gap=min(margins)
    assert gap >0
    return dict(axes=[nu,nz,nq],scale=scale,cell=margins.index(gap),margin=str(gap),decimal=float(gap))

def lower():
    p=[Q(y,1000) for y in [369,285,200,115,31]]
    assert sum(p)==1 and min(p)>0
    R=sum(i*v for i,v in enumerate(p,1))
    ratio2=(1-sum(v*v for v in p))**2/(8*R)
    assert ratio2>Q(17547,100000)**2
    getcontext().prec=35
    g=(3-Decimal(3).sqrt())/15
    v=(Decimal('0.8')-10*g*g)/(2*(2*(3-10*g)).sqrt())
    assert v.quantize(Decimal('0.0000000001'))==Decimal('0.1754765351')
    for k in range(2,10001):
        M=Q(k*(k*k-1),12)
        left,right=Q(k+1,3),Q(k+2,3)
        def sign(r):
            g0=(Q(k+1,2)-r)/M
            return 4*r*g0-1+Q(1,k)+M*g0*g0
        assert sign(left)==Q(-k*k+5*k+2,k*(k-1))
        assert sign(right)==Q(-(k+1)**2+5*(k+1)+2,(k+1)*k)
        assert sign(left)>sign(right)
    return dict(fixed_numerator=str(ratio2),minimum_fixed=float(ratio2)**.5,optimum=str(v))
if __name__=='__main__':
    assert __debug__
    out=[certificate(256,256,256,2**24),certificate(224,320,288,1000003)]
    assert out[0]['cell']==128 and out[0]['margin']=='38721309/4294967296'
    print(json.dumps(dict(grids=out,lower=lower()),indent=2))
