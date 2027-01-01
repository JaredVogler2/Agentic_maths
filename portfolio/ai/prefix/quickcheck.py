"""Exact finite price and a seven-request near extremizer. Standard library only."""
from fractions import Fraction as F
from itertools import permutations, product
from math import isqrt


def value(a):
    n=sum(a)
    cross=(n*n-sum(x*x for x in a))//2
    return F(n+cross,sum(i*x for i,x in enumerate(a,1)))


def price(n):
    """At most three candidate triples when n >= 5. Handles large integers."""
    if type(n) is not int or n<=0:
        raise ValueError('n must be a positive integer')
    if n<=4:
        a={1:(1,),2:(2,),3:(2,1),4:(3,1)}[n]
        return value(a),a
    k=6*n*n-9*n
    r=isqrt(k)
    s=r+int(r*r!=k)
    lo=[(4*n-s)//3,n//3,(r-2*n)//3]
    hi=[(4*n-r+2)//3,(n+2)//3,(s-2*n+2)//3]
    choices=[a for a in product(*(range(x,y+1) for x,y in zip(lo,hi)))
             if sum(a)==n and a[0]>=a[1]>=a[2]>=0]
    assert 1<=len(choices)<=3
    return max((value(a),tuple(x for x in a if x)) for a in choices)


def instance(a,scale):
    lengths=[]
    group=[]
    for j,v in enumerate(a):
        # Each branch has one opening block, one long tail and v-1 unit tails.
        lengths.extend([scale*v+1]+[2]*(v-1))
        group.extend([j]*v)
    return lengths,group


def enumerate_cost():
    ratio,a=price(7)
    assert a==(4,2,1) and ratio==F(21,11)
    h,g=instance(a,10_000)
    best=None
    latency=10**20
    for order in permutations(range(7)):
        work=delay=0
        prev=-1
        for j in order:
            work+=h[j]-int(g[j]==prev)
            prev=g[j]
            delay+=work
        if best is None or (work,delay)<best:
            best=work,delay
        latency=min(latency,delay)
    assert F(1908,1000)<F(best[1],latency)<ratio
    print('All 5,040 orders. Minimum work:',best[0])
    print('Best delay at minimum work:',best[1], 'Unrestricted:',latency)
    print('Finite example ratio:',round(best[1]/latency,6),'Sharp supremum:',ratio)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    enumerate_cost()
    for n in [8,16,32,64,128,1024,10**18]:
        bound,groups=price(n)
        print('Requests:',n,'groups:',groups,'ratio:',bound)
