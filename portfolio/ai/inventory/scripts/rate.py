"""Cyclic proof and tilted walk checks for the fixed distribution in Theorem 4."""
from decimal import Decimal as D,localcontext
from itertools import product
from math import comb


def record(word):
    # Height of the final point above all previous points, clipped to zero.
    h=m=0
    for x in word:
        m=max(m,h)
        h+=x
    return max(0,h-m)


def cycle():
    count=0
    for support in ((-64,0,1),(-2,0,3)):
        for n in range(1,10):
            for w in product(support,repeat=n):
                assert sum(record(w[i:]+w[:i]) for i in range(n))==max(0,sum(w))
                count+=1
    return count


def positive(n):
    """40^n E[S_n^+]. Condition on the count of demands equal to 66."""
    total=0
    for high in range((n-1)//65+1):
        m=n-high
        k=64*high
        # For t unit gains among m nonhigh demands, only t>k contributes.
        # Sum C(m,t) over the shorter tail and use a truncated first moment.
        if k<m//2:
            v=1
            left=v
            for t in range(k):
                v=v*(m-t)//(t+1)
                left+=v
            upper=2**m-left
        else:
            v=1
            upper=0
            for t in range(m,k,-1):
                upper+=v
                v=v*t//(m-t+1)
        # v=C(m,k). The identity follows from t C(m,t)=m C(m-1,t-1).
        w=(m-2*k)*upper+(m-k)*v
        assert w>0 and w%2==0
        total+=comb(n,high)*38**high*(w//2)
    return total


def forward():
    """An independent recursion for the reflected stock after n arrivals."""
    law=[1]
    prev=0
    change=0
    for n in range(1,513):
        new=[0]*(n+1)
        for j,count in enumerate(law):
            new[j+1]+=count
            new[j]+=count
            new[max(0,j-64)]+=38*count
        assert sum(new)==40**n
        val=sum(k*w for k,w in enumerate(new))
        diff=val-40*prev
        assert positive(n)==n*diff
        if n<=65:
            assert diff==2**(n-1)
        else:
            assert diff>2**(n-1)
            if n==66:
                change=diff-2**(n-1)
                assert change==38
        prev,law=val,new
    return {'steps':n,'first_extra_n':66,'extra_in_40_power_units':change}


def scaled():
    """Numerical illustrations. They do not certify an asymptotic limit."""
    with localcontext() as ctx:
        ctx.prec=60
        u=D(2432)**(D(1)/65)
        rate=(1+65*u/64)/40
        var=65*u/(40*rate)
        pi=D("3.141592653589793238462643383279502884197169399375105820975")
        lead=u/((u-1)**2*(2*pi*var).sqrt())
        tilt={x:D(w)*u**x/(40*rate) for x,w in ((-64,38),(0,1),(1,1))}
        assert abs(sum(tilt.values())-1)<D('1e-40')
        assert abs(sum(x*w for x,w in tilt.items()))<D('1e-40')
        assert abs(sum(x*x*w for x,w in tilt.items())-var)<D('1e-40')
        assert D('0.053626')<rate<D('0.053627')
        out={'rate':format(rate,'.13f'),'tail_factor':format(lead/(1-rate),'.9f')}
        # The finite increment divided by its leading asymptotic approximation.
        for n in (16,64,128,256,512,1024,2048,4096,8192):
            value=D(positive(n))*D(n).sqrt()/((40*rate)**n*lead)
            out[str(n)]=format(value,'.8f')
        return out


def audit():
    return {'rotations':cycle(),'increments':forward(),'scaled_increments':scaled()}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    print(audit())
