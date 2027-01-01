"""Uniform rank marginals. Exact scores and explicit finite lotteries.

The first rank is represented by 0 internally. The empty root is free.
None of the formulas depend on floating-point arithmetic.
"""
from fractions import Fraction as F
from itertools import product
from collections import defaultdict


def counts(k,h):
    assert k>=2 and h>=0
    return k*(k**h-1)//(k-1)


def feasible_target(k,d,b,epsilon,x,hidden):
    assert k>=2 and d>=1 and b>=1 and epsilon>=0 and x>=0
    if x>d:return False
    r=F(x) if hidden else F(-(-F(x)*k//1),k)
    h=r.numerator//r.denominator
    whole=counts(k,h)+(r-h)*k**(h+1)
    extra=whole-k*r
    return whole<=b and extra<=b-min(b,d)+k*epsilon


def optimum(k,d,b,epsilon=F(0),hidden=False):
    """Return the guaranteed matched length under a nonnegative loss tolerance."""
    assert k>=2 and d>=1 and b>=1 and epsilon>=0
    h=0
    while h<d and feasible_target(k,d,b,epsilon,h+1,True):
        h+=1
    if h==d:return F(h)
    m=k**(h+1)
    n=counts(k,h)
    t=min(F(1),F(b-n,m))
    if h:
        t=min(t,(b-min(b,d)+k*F(epsilon)-n+k*h)/(m-k))
    if not hidden:t=F(k*t//1,k)
    assert 0<=t<1
    ans=F(h)+t
    assert feasible_target(k,d,b,epsilon,ans,hidden)
    return ans


def complete(k,h):
    return frozenset(w for i in range(1,h+1) for w in product(range(k),repeat=i))


def extend(tree,b,d):
    """Spend spare nodes on the first-rank path while possible."""
    tree=set(tree)
    assert len(tree)<=b
    for j in range(1,min(b,d)+1):
        if len(tree)==b:break
        tree.add((0,)*j)
    return frozenset(tree)


def deterministic(k,d,b,x):
    """Construct a deterministic optimum at a grid value of step 1/k."""
    assert F(x)*k==int(F(x)*k)
    h=int(x)
    l=int((x-h)*k)
    tree=complete(k,h)|frozenset((i,)+u for i in range(l)
                              for u in product(range(k),repeat=h))
    return extend(tree,b,d)


def construct(k,d,b,epsilon=F(0),hidden=False):
    """Return the guarantee and a dictionary of trees with rational probabilities."""
    x=optimum(k,d,b,epsilon,hidden)
    h=int(x)
    if not hidden or not h or h==x:
        y=F(-(-x*k//1),k)
        return x,{deterministic(k,d,b,y):F(1)}
    core=complete(k,h)
    parents=sorted(w for w in core if len(w)==h)
    n=len(parents)
    z=(x-h)*k*n
    low=int(z)
    mix=defaultdict(F)
    for count,p in [(low,1+low-z),(low+1,z-low)]:
        if not p:continue
        m,r=divmod(count,n)
        assert m<k or m==k and not r
        all_groups=core|frozenset(w+(j,) for w in parents for j in range(m))
        for step in range(n if r else 1):
            boundary={parents[(step+i)%n]+(m,) for i in range(r)}
            tree=extend(all_groups|boundary,b,d)
            mix[tree]+=p/(n if r else 1)
    assert sum(mix.values())==1
    return x,dict(mix)


def points():
    rows=[]
    k,d=2,6
    for b in (4,6,8,10,12):
        for eps in (F(0),F(1,4),F(1,2),F(1),F(d)):
            x,first=construct(k,d,b,eps,False)
            y,mix=construct(k,d,b,eps,True)
            assert x<=y and x==F(k*y//1,k)
            rows.append([b,str(eps),str(x),str(y),len(mix)])
    return rows


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    print('budget loss deterministic hidden number_of_trees_in_construction')
    for row in points():print(*row)
