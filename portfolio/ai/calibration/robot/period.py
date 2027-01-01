"""Shortest-path periods checked against direct value-table convolution."""
from itertools import product
from heapq import heappop,heappush
from math import ceil,gcd
from fractions import Fraction as F
from fixed import pure_curve,read


def periods(D,a,b,k):
    m=len(D)-1
    w,r=b-a,k-a
    s=D[b]-D[a]
    h=[(D[a]-D[j])*w+s*(j-a) for j in range(m+1)]
    assert min(h)>=0 and 0<r<w
    # Scale all distances by w. Short paths are enough because costs
    # are nonnegative. The step set contains every residue.
    g=[None]*w
    queue=[(0,0)]
    while queue:
        d,u=heappop(queue)
        if g[u] is not None:
            continue
        g[u]=d
        for j,c in enumerate(h):
            v=(u+j-a)%w
            if g[v] is None:
                heappush(queue,(d+c,v))
    start=max(ceil(F((w-1)*(m-a),r)),ceil(F((w-1)*b,w-r)))
    assert start<=m*(m-1)
    return g,start,w//gcd(r,w)


def cases():
    checked=0
    tables=0
    for m in range(2,7):
        for slopes in product((0,1),repeat=m):
            D=[0]
            for s in slopes:
                D.append(D[-1]+s)
            tables+=1
            rec=[]
            for k in range(1,m):
                high,a,b=max((F((j-k)*D[i]+(k-i)*D[j],j-i),i,j)
                             for i in range(k+1) for j in range(k,m+1) if i<j)
                if high==D[k]:
                    continue
                g,start,p=periods(D,a,b,k)
                rec.append((k,high,a,b,g,start,p))
            best=[0]
            for i in range(1,m*m+m+1):
                new=[-1]*(i*m+1)
                for j,x in enumerate(best):
                    for n,v in enumerate(D):
                        new[j+n]=max(new[j+n],x+v)
                best=new
                for k,h,a,b,g,start,p in rec:
                    gap=i*h-best[i*k]
                    z=F(g[(i*(k-a))%(b-a)],b-a)
                    assert z<=gap<=F(m,4)
                    if i>=start:
                        assert gap==z
                        checked+=1
    assert tables==124
    for q in range(2,100):
        last=2*(q*q-q-1)
        can={0}
        for n in range(1,last+4*q+6):
            if n-2*q in can or n-2*(q+1) in can:
                can.add(n)
        assert last not in can and all(i in can for i in range(last+2,last+4*q+6,2))
    return tables,checked


def observed():
    vals=pure_curve(read(),'task')
    D=[vals[j][0] for j in range(390)]
    g,start,p=periods(D,15,81,39)
    assert [j for j in range(390) if 66*(D[j]-11)==31*(j-15)]==[15,81]
    assert p==11
    residues=[F(g[i*24%66],66) for i in range(p)]
    assert [i for i,v in enumerate(residues) if v==0]==[0]
    return start,residues


if __name__=='__main__':
    print('All binary increment tables, exact checks',*cases())
    n,d=observed()
    print('Task reports, sufficient denominator and scaled gaps',n,*d)
