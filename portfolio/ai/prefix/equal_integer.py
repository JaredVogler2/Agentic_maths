"""Integer lower integral certificate for the equal-height 3/16 bound."""
from fractions import Fraction as F
from math import isqrt
import json


def certify(d=256):
    N=2**24
    assert N%(2*d)==0
    step=N//(2*d)
    B=[sum(j*j for j in range(a+1)) for a in range(6)]

    def ceil_root(n):
        return isqrt(n-1)+1 if n else 0

    # Right endpoints z=k/d, left endpoints q=(j-1)/d.
    penalties=[([N*(j-1)**2//(2*k*k) for j in range(1,d+1)],N*d*d//(2*k*k))
               for k in range(1,d+1)]
    bounds=[]
    for i in range(1,d+1):
        # Right endpoints u=i/d and q=j/d in the decreasing rank lower bound.
        rank=[]
        for j in range(1,d+1):
            x=(4*i*i+j*j)*step**2
            rank.append(max(N*(1+a)-a*j*step-ceil_root(b*x) for a,b in enumerate(B)))
        # t in [1,infinity) contributes 1/2 exactly, here scaled by d*N.
        integral=d*N//2
        for costs,cap in penalties:
            integral+=min(cap,min(a+v for a,v in zip(rank,costs)))
        # Integral at right u vs 8/3*(1-u^2) at left u.
        margin=3*d*integral-8*N*(d*d-(i-1)**2)
        assert margin>0
        bounds.append(F(margin,3*N*d*d))
    gap=min(bounds)
    assert gap>F(1,200)
    return dict(cells=d**3,resolution=d,denominator=N,squared_norms=B,
                smallest_margin_u_cell=bounds.index(gap),minimum_margin=str(gap),
                minimum_margin_rounded_down_millionths=int(gap*10**6))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Enable assertions for this certificate.")
    print(json.dumps(certify(),indent=2,sort_keys=True))
