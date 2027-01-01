"""Supported deterministic review lists and the exact randomized frontier."""
from fractions import Fraction as F
from collections import defaultdict
from bounds import groups,read,LEVELS,optimum,dot,bound


def merge(rows,level):
    # Identical reports, verdicts and stratum on all parallel edges.
    out=[]
    for g,block in groups(rows,level).items():
        d=defaultdict(lambda:[0,0])
        for i,u,v,n,h in block:
            d[u,v][0]+=n
            d[u,v][1]+=h
        for (u,v),(n,h) in sorted(d.items()):
            out.append((g[0] if g else '',g[1] if len(g)>1 else 0,
                        u[1],u[2] or F(0),v[1],v[2] or F(0),n,h))
    return out


def oracle(rows,level,t):
    """Given t, expose a maximizing deterministic list and a minimizing flow."""
    p,q=t.numerator,t.denominator
    assert 0<=p<=q
    yes=[0]*len(rows)
    least=[F(0)]*len(rows)
    value=0
    for block in groups(rows,level).values():
        pieces=[]
        cost={}
        for i,u,v,n,h in block:
            free=(p if rows[i][2] else q)*n
            z=min(h*q,free)
            for flag,cap,fail in [(0,free,z),(1,n*q-free,h*q-z)]:
                if cap:
                    cost[i,flag]=flag
                    pieces.append(((i,flag),u,v,cap,fail))
        f,d=optimum(pieces,cost)
        for (i,z),w in f.items():
            least[i]+=F(w,q)
            value+=w*z
        for i,u,v,n,h in block:
            yes[i]=int(rows[i][2] and d[v]>d[u])
    n=[x[-2] for x in rows]
    assert F(value,q)==sum(max(0,r-t*w)*x[2] for x,w,r in zip(rows,n,least))
    size=dot(yes,n)
    height=F(value,q)+t*size
    assert height.denominator==1
    assert bound(rows,level,yes)[0]==height
    return (size,int(height)),yes,least


def frontier(raw,level):
    rows=merge(raw,level)
    endpoint=(sum(x[-2]*x[2] for x in rows),sum(x[-1]*x[2] for x in rows))
    lists={(0,0):[0]*len(rows),endpoint:[x[2] for x in rows]}
    adversaries={}
    def divide(a,b):
        x,y=a
        u,v=b
        t=F(v-y,u-x)
        mid,L,r=oracle(rows,level,t)
        m,h=mid
        gap=h-y-t*(m-x)
        assert gap>=0
        if gap>0:
            assert x<m<u
            lists[mid]=L
            divide(a,mid)
            divide(mid,b)
        else:
            adversaries[a,b]=r
    divide((0,0),endpoint)
    return rows,lists,adversaries


def evaluate(rows,lists,flows,k,verify=True):
    (a,b),y=next(((i,j),f) for (i,j),f in flows.items() if i[0]<=k<=j[0])
    x,z=a
    u,v=b
    alpha=F(k-x,u-x)
    target=z+alpha*(v-z)
    q=[(1-alpha)*l+alpha*r for l,r in zip(lists[a],lists[b],strict=True)]
    if verify:
        n=[x[-2] for x in rows]
        assert dot(q,n)==k
        upper=sorted([w/x[-2] for x,w in zip(rows,y) if x[2] for _ in range(x[-2])],
                     reverse=True)
        assert sum(upper[:k])==target==bound(rows,'run',q)[0]
    return target,(a,b),alpha,q


if __name__=='__main__':
    for level in LEVELS:
        rows,lists,flows=frontier(read(),level)
        print(level,len(rows),sorted(lists))
        for k in [39]:
            print(level,k,*evaluate(rows,lists,flows,k)[:-1])
        print('reviews for expected 28',next(k for k in range(390)
                                            if evaluate(rows,lists,flows,k,False)[0]>=28))
