"""Reproducible geometric controls for the four-dimensional construction."""
from itertools import combinations
from math import comb
import json


def bipartite(n,E,k):
    q=comb(k,2)
    K=k+q
    return K,2*q,[(i,j) for j,e in enumerate(E) for i in e]


def incidence_max(n,E,k):
    K,Q,F=bipartite(n,E,k)
    # Enumerate the vertices on the left. On the right take a full
    # complement of highest residual degrees (there are also isolates).
    best=-1
    for mask in range(1<<n):
        v=K-mask.bit_count()
        if v<0:continue
        scores=[sum((mask>>i)&1 for i in e) for e in E]
        best=max(best,sum(sorted(scores,reverse=True)[:v]))
    return best


def fixture(n,E,k):
    K,Q,F=bipartite(n,E,k)
    d=len(F)+Q+2
    # Extra isolated vertices lie on the left. The padding also
    # makes the baseline retention condition exactly one half.
    left=n+K
    right=len(E)
    N=left+right
    A0=d*K-Q+1
    h=d*K
    m=d*N
    top=max(0,2*h-m)
    paid=m+top-2*h
    z=[(-1,-1,-1,-1)]*paid+[(0,0,0,0)]*(paid+A0)
    l=lambda i:(1+i,left-i)
    r=lambda j:(1+j,right-j)
    L=[(*l(i),0,0) for i in range(left)]
    R=[(0,0,*r(j)) for j in range(right)]
    first=len(z)
    z.extend(t for t in L+R for _ in range(d))
    start=len(z)
    z.extend((*l(i),*r(j)) for i,j in F)
    z.extend([(N+2,)*4]*top)
    xy=[[0]*4 for _ in z]
    for axis in range(4):
        for rank,i in enumerate(sorted(range(len(z)),key=lambda j:(z[j][axis],j)),1):
            xy[i][axis]=rank
    assert m+top+paid==2*(h+paid)
    assert A0+len(F)+paid<m+top+paid
    def below(i,j):
        return all(a<=b for a,b in zip(xy[i],xy[j]))
    for j,(u,v) in enumerate(F,start):
        # The last element of each endpoint is required. The first
        # of each nonendpoint is incomparable. Each block is a chain.
        for t in range(N):
            a,b=first+t*d,first+(t+1)*d-1
            assert below(a,j)==below(b,j)==(t==u or t==left+v)
        assert below(first-1,j)
        if top:assert below(j,len(z)-top)
    for v in range(N):
        a=first+v*d
        assert all(below(i,i+1) for i in range(a,a+d-1))
    return len(z)


def check():
    outcome={'graphs':0,'positive':0,'geometry':0,'coordinates':0}
    for n,k in ((4,4),(5,4),(5,5)):
        universe=list(combinations(range(n),2))
        for mask in range(1<<len(universe)):
            E=[e for i,e in enumerate(universe) if mask>>i&1]
            K,Q,F=bipartite(n,E,k)
            hit=any(all(e in E for e in combinations(v,2)) for v in combinations(range(n),k))
            q=incidence_max(n,E,k)
            assert hit==(q>=Q)
            outcome['graphs']+=1
            outcome['positive']+=hit
            if n==4 or (mask%17==0 or mask+1==1<<len(universe)):
                outcome['geometry']+=1
                outcome['coordinates']+=4*fixture(n,E,k)
    return outcome


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    print(json.dumps(check(),indent=2,sort_keys=True))
