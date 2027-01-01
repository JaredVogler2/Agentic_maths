"""Exact worst transient checks. Place beside cyclic.py."""
from itertools import product,accumulate
from math import gcd
from collections import Counter
from cyclic import powers,residue_costs
import json


def bound(m):
    return max(0,(m-2)*(m//2-1)-m)


def certificate(D,a,b,h,d):
    m=len(D)-1
    w=b-a
    u=w//2
    for r,(cost,L,path) in d.items():
        p=[]
        for j in path:
            s=(j-a)%w
            if s==1: p.append(a+1)
            elif s==w-1: p.append(b-1)
            else:p.append(j)
        assert sum(h[j] for j in p)==cost
        z=sum(j-a for j in p)
        assert z%w==r and len(p)==L<=u
        assert max(z,L*w-z)-w<=bound(m),(D,a,b,h,r,L,path,p,z)


def exhaust(M=10):
    c=Counter()
    last=[]
    for m in range(2,M+1):
        nmax=bound(m)+m
        worst=0
        for bits in product(range(2),repeat=m):
            c['tables']+=1
            D=(0,)+tuple(accumulate(bits))
            dp=powers(D,nmax)
            for a in range(m-1):
                for b in range(a+2,m+1):
                    h,d=residue_costs(D,a,b)
                    if h is None:continue
                    c['segments']+=1
                    w=b-a
                    c['path_certificates']+=w
                    certificate(D,a,b,h,d)
                    for k in range(a+1,b):
                        p=w//gcd(k-a,w)
                        c['capacities']+=1
                        for n,v in enumerate(dp[k],1):
                            delta=n*(w*D[a]+(k-a)*(D[b]-D[a]))-w*v
                            sol=d[(n*(k-a))%w][0]
                            assert sol<=delta
                            c['direct_denominators']+=1
                            if sol<delta:
                                assert n<=bound(m),(D,a,b,k,n)
                                worst=max(worst,n)
                            if n>bound(m):
                                c['eventual_checks']+=1
                                assert sol==delta
                        assert nmax>=bound(m)+p
        assert worst==bound(m),(m,worst)
        last.append([m,worst])
    return dict(c,last=last)


def witness(m):
    # Independently enumerate the two feasible margins, against every
    # possible split of each deterministic list.
    t=m//2
    D=[]
    for j in range(m+1):
        D.append(max(min(max(0,j-v+t-z-(m-2))+max(0,v+z-2) for z in (0,1))
                     for v in range(max(0,j-(m-2)),min(2,j)+1)))
    assert D==[max(0,j-(m-t),min(j,m-2)-(m-t-1)) for j in range(m+1)]
    h,d=residue_costs(D,0,m)
    certificate(D,0,m,h,d)
    B=bound(m)
    expected=t-1 if m%2 else 0
    assert d[B%m][0]==expected and min(h[1:m-2]+h[m-1:m])>=t
    # k=1. Size-zero padding makes cardinality constraint redundant.
    # Unbounded knapsack in denominator n reconstructs exact total catch.
    opt=[0]
    for n in range(1,B+m+1):
        best=max(D[j]+opt[n-j] for j in range(1,min(n,m)+1))
        opt.append(best)
        loss=t*n-m*best
        if n==B:assert loss>expected
        if n>B:assert loss==d[n%m][0]
    return B+m


def check():
    return dict(exhaustive=exhaust(),witnesses=59,
                witness_denominators=sum(witness(m) for m in range(6,65)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    print(json.dumps(check(),indent=2,sort_keys=True))
