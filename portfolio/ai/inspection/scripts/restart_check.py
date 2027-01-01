"""Independent integer checks of deadline shifting and the price lemma.

Solve each rounded single-module window by enumerating orders, using earliest
possible placements. Check the structural lemma on the entire minimizing set.
The test uses no planner imports. It is exponential and for small inputs only.
"""
from bisect import bisect_left
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import permutations
from math import prod
from random import Random
import json


def law(p,d,types,table):
    n=len(p)
    mass=[]
    outputs=[]
    for x in range(1<<n):
        mass.append(prod(t if x>>i&1 else d-t for i,t in enumerate(p)))
        counts=tuple(sum((x>>j)&1 for j,c in enumerate(types) if c==i)
                     for i in range(max(types)+1))
        outputs.append(1<<table(counts))
    uncert=[]
    for mask in range(1<<n):
        images=defaultdict(int)
        for x,t in enumerate(outputs):
            images[x&mask]|=t
        uncert.append(sum(w for x,w in enumerate(mass) if images[x&mask]==3))
    return uncert


def instance(prices,p,d,types,table,scale=12):
    u=law(p,d,types,table)
    n=len(prices)
    assert 1<=n<=7 and scale>=12 and min(prices)>=0
    k=scale*scale
    r=Fraction(scale+1,scale)
    unit=min(x for x in prices if x)
    free=sum(1<<j for j,v in enumerate(prices) if not v)
    assert u[free]
    A,B=unit,1
    raw=sum(prices)
    t=0
    while A<B*raw:
        A*=scale+1
        B*=scale
        t+=1
    # Clear a single common denominator in the grid of prices, deadlines and
    # rounded prices. The base price at date j equals b_j/(n*scale).
    stop=t+1
    while A<B*raw*n*scale:
        A*=scale+1
        B*=scale
        stop+=1
    factor=scale**stop*n*scale
    G=[unit*(scale+1)**j*scale**(stop-j)*n*scale for j in range(stop+1)]
    C=[v*factor for v in prices]
    assert sum(C)<=G[t] and (not t or sum(C)>G[t-1])
    rounded=[0 if not z else G[bisect_left(G,z*n*scale)]//(n*scale) for z in C]
    assert all(z<=h and scale*h<=(scale+1)*z for z,h in zip(C,rounded))
    counts=Counter(instances=1,dates=t+1,can_finish_before_paying=int(u[free]<d**n),
                   multi_restart=int(t>=2*k),long_grid=int(t>=k))
    def expected(order):
        s=0
        value=0
        for i in order:
            value+=C[i]*u[s]
            s|=1<<i
        assert s==(1<<n)-1
        return value
    opt,pi=min((expected(order),order) for order in permutations(range(n)))
    pi=tuple(i for i in pi if not C[i])+tuple(i for i in pi if C[i])
    assert expected(pi)==opt
    prefix=[]
    observed=paid=0
    for i in range(t+1):
        for j in pi:
            if observed>>j&1:
                continue
            if paid+C[j]>G[i]:
                break
            paid+=C[j]
            observed|=1<<j
        prefix.append(observed)
    base=G[0]*u[free]
    reference=base+sum((G[i+1]-G[i])*u[prefix[i]] for i in range(t))
    assert opt<=reference and scale*reference<=(scale+1)*opt
    def window(a,b):
        cheap=tuple(i for i,x in enumerate(C) if x*n*scale<G[a])
        active=tuple(i for i,x in enumerate(C) if x<=G[b] and x*n*scale>=G[a])
        assert sum(C[i] for i in cheap)*scale<=G[a]
        seeds=sum(1<<i for i in cheap)
        groups=defaultdict(list)
        for i in active:
            groups[types[i],rounded[i]].append(i)
        order=[sorted(h,key=lambda i:(p[i],i)) for h in groups.values()]
        def check_word(labels):
            for members in order:
                for j,middle in enumerate(members):
                    x=labels[middle]
                    before={labels[l] for l in members[:j] if labels[l]>x}
                    if any(labels[l] in before for l in members[j+1:]):
                        return False
            return True
        # Weight total on [lo,hi). A cut after b charges an extra b_b.
        def weight(lo,hi):
            return G[min(t,hi)]-G[min(t,lo)]+G[b]*int(lo<=b<hi and b<t)
        optval=canonical=None
        for seq in permutations(active):
            counts['window_orders']+=1
            paid=val=0
            current=seeds
            start=a
            lab={i:b+1 for i in active}
            for i in seq:
                paid+=rounded[i]
                j=bisect_left(G,paid,lo=a+1,hi=b+2)-1
                if j>b:
                    break
                assert start<=j<=b
                val+=u[current]*weight(start,j)
                current|=1<<i
                lab[i]=start=j
            val+=u[current]*weight(start,b+1)
            if b==t:
                assert current==(1<<n)-1
            if optval is None or optval>val:
                optval=val
            if check_word(lab):
                result=(val,tuple(lab[i] for i in active))
                canonical=result if canonical is None else min(canonical,result)
        assert canonical[0]==optval
        labels=dict(zip(active,canonical[1]))
        chain=[seeds+sum(1<<i for i,v in labels.items() if v<=j) for j in range(a,b+1)]
        # Check that this order really has a compressed description at the
        # power-of-two guess bracketing its terminal modified price.
        U=sum(rounded[i] for i,v in labels.items() if v<=b)
        if U:
            guess=G[0]
            while guess<U:
                guess*=2
            assert U<=guess<2*U
            for (typ,h),members in groups.items():
                den=16*scale*G[b]*k*len(groups)*h
                assert guess*G[a]//den<=1
        priced=benchmark=0
        for j,z in enumerate(chain,start=a):
            ids=[i for i in range(n) if z>>i&1]
            assert scale*sum(C[i] for i in ids)<=(scale+2)*G[j]
            w=G[j+1]-G[j]+(G[j] if j==b else 0) if j<t else 0
            priced+=w*u[z]
            benchmark+=w*u[prefix[j]]
        assert priced==optval and priced<=benchmark
        counts['windows']+=1
        counts['with_cheap_positives']+=int(any(C[i] for i in cheap))
        counts['with_exclusions']+=int(len(active)+len(cheap)<n)
        return chain,priced,benchmark

    outcomes=[]
    reference_sum=0
    for offset in range(k):
        begins=0
        done=free
        printed=[i for i,x in enumerate(C) if not x]
        paid=old=0
        value=bench=base
        for end in [*range(offset,t,k),t]:
            assert end-begins+1<=k
            block,charge,comparison=window(begins,end)
            value+=charge
            bench+=comparison
            for j,s in enumerate(block,start=begins):
                for i in range(n):
                    if s>>i&1 and not done>>i&1:
                        printed.append(i)
                        paid+=C[i]
                done|=s
                assert scale*paid<=(scale+4)*(G[j]+old)
            old+=G[end]
            begins=end+1
        actual=expected(printed)
        assert opt<=actual and scale*actual<=(scale+4)*value
        outcomes.append((value,actual))
        reference_sum+=bench
    assert reference_sum==k*reference+sum(G[j]*u[prefix[j]] for j in range(t))
    smallest,actual=min(outcomes)
    assert smallest*k<=reference_sum
    bound=Fraction((scale+4)*smallest,scale*opt)
    assert bound<=(1+Fraction(4,scale))*r**3<=1+Fraction(12,scale)
    counts['offsets']+=k
    counts['worse_orders']+=sum(v>opt for _,v in outcomes)
    return counts,bound,Fraction(actual,opt)


def cases():
    # Free information, tied probabilities, unequal prices within a type,
    # nonmonotone rules and price ratios spanning several windows.
    yield [0,3],[95,7],100,[0,0],lambda z:int(z[0]>=1)
    yield [2,2,2],[1,2,2],3,[0]*3,lambda z:int(z[0]>=1)
    yield [0,1,1,3,2**40],[66,2,2,52,16],100,[0]*5,lambda z:int(1<=z[0]<=3)
    yield [1,2,2**21,2**42],[95,11,70,6],100,[0,1,0,1],lambda z:int(z[0]==1 or z[1]==0)
    yield [5,6,36,38,2**25],[2,7,1,6,1],10,[1,0,0,0,1],lambda z:int(z[0]+2*z[1]>=3)
    rng=Random(42405)
    for i in range(17):
        n=4+i%3
        prices=[rng.randint(1,20) for _ in range(n)]
        if i%3==1:
            prices[-1]=0
        p=[rng.randint(1,18) for _ in range(n)]
        if i%3==2:
            p[-1]=p[0]
        code=rng.randint(1,2**(n+1)-2)
        yield prices,p,19,[0]*n,lambda z,k=code:(k>>z[0])&1


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    counts=Counter()
    costly=boundary=Fraction()
    for data in cases():
        record,b,a=instance(*data)
        counts.update(record)
        costly=max(costly,a)
        boundary=max(boundary,b)
    def ppm(q):
        return -(-(q.numerator*10**6)//q.denominator)
    counts["max_actual_ratio_ppm_up"]=ppm(costly)
    counts["max_upper_ratio_ppm_up"]=ppm(boundary)
    return dict(counts)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
