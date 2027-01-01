"""Theorem 3 by independent support-line enumeration and reachability bitsets."""
from itertools import product,accumulate
from math import gcd,ceil
import json


def powers(D,steps):
    # Characteristic polynomial of reachable pairs (total size,total catch).
    # One bit per pair. OR is addition and shifts multiply monomials.
    m=len(D)-1
    stride=steps*m+1
    mask=(1<<stride)-1
    shifts=[j*stride+d for j,d in enumerate(D)]
    reachable=1
    ans=[[] for k in range(m+1)]
    for n in range(1,steps+1):
        last=reachable
        for step in shifts[1:]:
            reachable |= last<<step
        for k in range(m+1):
            ans[k].append(((reachable>>(n*k*stride))&mask).bit_length()-1)
    return ans


def residue_costs(D,a,b):
    # Integer costs scaled by b-a. Repeated bounded relaxations, retaining
    # representatives. Tie-break with fewer steps and then lexicographically.
    w=b-a
    h=[w*(D[a]-d)+(j-a)*(D[b]-D[a]) for j,d in enumerate(D)]
    if min(h)<0:
        return None,None
    d={0:(0,0,())}
    for L in range(1,w):
        temp=dict(d)
        for p,(cost,num,path) in d.items():
            for j,t in enumerate(h):
                s=(p+j-a)%w
                cand=(cost+t,num+1,path+(j,))
                if s not in temp or temp[s]>cand:
                    temp[s]=cand
        if d==temp:
            break
        d=temp
    assert len(d)==w
    assert all(d[(p+j-a)%w][0]<=d[p][0]+t for p in d for j,t in enumerate(h))
    return h,d


def challenge(M=8):
    from collections import Counter
    c=Counter(); worst=[]
    for m in range(2,M+1):
        steps=m*m+m
        last_m=0
        for signs in product(range(2),repeat=m):
            D=(0,)+tuple(accumulate(signs))
            c['tables']+=1
            dp=powers(D,steps)
            for a in range(m-1):
                for b in range(a+2,m+1):
                    w=b-a
                    h,d=residue_costs(D,a,b)
                    if h is None:
                        continue
                    c['segments']+=1
                    for k in range(a+1,b):
                        c['support_capacities']+=1
                        r=k-a
                        period=w//gcd(r,w)
                        onset=max(ceil((w-1)*(m-a)/r),ceil((w-1)*b/(w-r)))
                        assert onset<=m*(m-1)
                        for n,v in enumerate(dp[k],1):
                            delta=n*(w*D[a]+r*(D[b]-D[a]))-w*v
                            gs,L,path=d[(n*r)%w]
                            z=(n*r)%w
                            assert 0<=gs<=delta<=h[a+z]<=z*(w-z)
                            assert 4*delta<=m*w
                            c['loss_checks']+=1
                            if n>=onset:
                                c['period_checks']+=1
                                assert gs==delta==((n+period)*(w*D[a]+r*(D[b]-D[a]))-w*dp[k][n+period-1] if n+period<=steps else gs)
                            s=sum(j-a for j in path)
                            if 0<=n*r-s<=(n-L)*w:
                                assert gs==delta
                                c['path_checks']+=1
                            if delta>gs:
                                c['too_early']+=1
                                last_m=max(last_m,n)
        worst.append([m,last_m])
    return dict(c,latest_exception=worst)


def gaps(Q=80):
    # Generate denominators represented by complete groups using unbounded
    # knapsack. No use of the Frobenius formula to compute representations.
    checks=0
    for q in range(2,Q+1):
        m=4*q+2
        nmax=m*m
        sizes=(2*q,2*(q+1),m)
        hit=[True]
        for n in range(1,nmax+1):
            hit.append(any(n>=a and hit[n-a] for a in sizes))
        assert not any(hit[1::2])
        assert max(i for i in range(2,nmax+1,2) if not hit[i])==2*(q*q-q-1)
        checks+=nmax
    return dict(cases=Q-1,capacities=checks)


def check():
    return dict(exhaust=challenge(),quadratic=gaps())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization.')
    print(json.dumps(check(),indent=2,sort_keys=True))
