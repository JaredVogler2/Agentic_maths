"""Arithmetic checks for the training-size theorem. No simulated store data."""
from fractions import Fraction as F
from itertools import product
from math import gcd
import json


def phases(limit=24):
    """The floor-increment convolution plus the mass row has full column rank."""
    n=0
    for b in range(2,limit+1):
        for a in range(1,b):
            if gcd(a,b)!=1:continue
            rows=[[F((((k-j+1)*a)//b)-(((k-j)*a)//b))-F(a,b) for j in range(b)] for k in range(b)]
            assert all(sum(row)==0 for row in rows)
            rows.append([F(1)]*b)
            for i in range(b):
                p=next(j for j in range(i,b+1) if rows[j][i])
                rows[p],rows[i]=rows[i],rows[p]
                den=rows[i][i]
                rows[i]=[v/den for v in rows[i]]
                for j in range(i+1,b+1):
                    mult=rows[j][i]
                    if mult:rows[j]=[v-mult*u for u,v in zip(rows[i],rows[j],strict=True)]
            assert not any(rows[b])
            n+=1
    return dict(coprime_pairs=n,largest_denominator=limit)


def tail(n,r,a):
    """Exact binomial upper tail over a strict threshold."""
    start=(n*a.numerator)//a.denominator+1
    p=r.numerator
    q=r.denominator-p
    mass=q**n
    total=0
    for k in range(n+1):
        if k>=start:total+=mass
        mass,rem=divmod(mass*(n-k)*p,(k+1)*q)
        assert not rem
    return F(total,r.denominator**n)


def ratios():
    tests=0
    results=[]
    for a,r in ((F(1,2),F(1,4)),(F(2,5),F(1,4)),(F(5,7),F(1,3))):
        hi=(1-r)/(1-a)
        lo=r/a
        b=a.denominator
        first=(1800//b)*b
        values=[tail(i,r,a) for i in range(first-b,first+2*b+1)]
        worst=0
        for j in range(b,len(values)-1):
            n=first+j-b
            q=values[j+1]/values[j]
            base=lo if int((n+1)*a)>int(n*a) else hi
            assert (q>1)==(base>1)
            worst=max(worst,abs(q/base-1))
            window=sum(values[j-b+1:j+1])
            after=sum(values[j-b+2:j+2])
            assert after<window and after-window==values[j+1]-values[j+1-b]
            tests+=1
        assert worst<F(1,100)
        results.append(dict(alpha=str(a),r=str(r),first=first,expected=[str(lo),str(hi)],
                            error_in_millionths_ceil=1+int(10**6*worst)))
    return dict(pairs=tests,table=results)


def boundary():
    """Exact target at the no-overflow edge. Check every possible forecast word."""
    words=0
    paths=0
    limits=[]
    for L in range(1,6):
        for a in (F(1,4),F(1,2),F(3,4)):
            r=a/2
            b=1-a
            u=b**L
            for prefix in product((0,1),repeat=5):
                q=[F(0)]*L
                j=0
                for t,d in enumerate(prefix):
                    w=j+q[t]
                    order=u-b**L*w-sum(b**(L-i)*q[t+i] for i in range(1,L))
                    assert 0<=w<=1 and 0<=order<=u
                    q.append(order)
                    expected=0
                    for forecast in product((0,1),repeat=L):
                        stock=w
                        for i,y in enumerate(forecast):
                            stock=max(0,stock-y)+q[t+i+1]
                            assert 0<=stock<=1
                        expected+=stock*a**sum(forecast)*b**(L-sum(forecast))
                        words+=1
                    assert u==expected
                    j=max(0,w-d)
                paths+=1
            predicted=u/(u+r*(1-u)/a)
            q=[F(0)]*L
            carry=0
            total=0
            n=600
            for t in range(n):
                w=carry+q[t]
                q.append(u-b**L*w-sum(b**(L-i)*q[t+i] for i in range(1,L)))
                assert 0<=q[-1]<=u and 0<=w<=1
                carry=(1-r)*w
                total+=w
            assert abs(total/n-predicted)<F(1,50)
            limits.append(dict(alpha=str(a),r=str(r),lead=L,mean=str(predicted),
                               constant=str((1-r/a)*predicted)))
    return dict(forecast_words=words,paths=paths,limits=limits)


def run():return dict(phases=phases(),binomial=ratios(),deployment=boundary())


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    print(json.dumps(run(),sort_keys=True,indent=2))
