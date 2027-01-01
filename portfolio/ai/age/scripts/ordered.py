"""Exact checks of the order-statistic bounds for a fixed population.

All logs in the combinatorial check use base 2. The maximal next log for an
existing high user is an envelope. The extrema need not be attainable for a
specific Whittle list. A separate check uses the actual cost functions.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations,product
from math import prod
import json


def transitions():
    """c=0 and kappa=1 in the local algebra, with three increment bounds."""
    counts=Counter()
    n=4
    for pairs in product(product((-1,0,1,2,4),(1,2,3)),repeat=n):
        log,rates=zip(*pairs)
        adj=[max(0,v-r) for v,r in pairs]
        # If a log score exceeds c the user is high. For scores <= c, the
        # adjusted successor may be at most zero. Use the largest allowable
        # successor after addition, or the first-crossing bound.
        nxt=[max(0,v+r) for v,r in pairs]
        shifted=sorted((max(0,x-r) for x,r in zip(nxt,rates)),reverse=True)
        raw=sorted((max(0,x) for x in log),reverse=True)
        for m in range(1,n+1):
            need=sum(shifted[:m])
            via=sum(raw[:m])
            prior=sum(sorted(adj,reverse=True)[:m])
            assert need<=via
            for selected in combinations(range(n),m):
                if sum(log[i] for i in selected)!=sum(sorted(log,reverse=True)[:m]):continue
                counts["priority_sets"]+=1
                active=sum(rates[i] for i in selected if log[i]>0)
                assert sum(max(0,log[i]) for i in selected)==via<=prior+active
                assert not need or active
                counts["strict_growth"]+=int(need>prior)
                counts["tight_positive"]+=int(need>0 and need==prior+active)
                # Negative control. Even if we count every selected user's
                # rate, the raw sum can grow faster than the charged total.
                counts["raw_sum_bound_failures"]+=int(
                    sum(sorted(nxt,reverse=True)[:m])>via+sum(rates[i] for i in selected))
                counts["three_rates_present"]+=int(len(set(rates))==3)
    assert min(counts.values())>0
    return dict(counts)


def whittle(w,t):
    """Direct scores by summation. q = 2**(-w), f(j)=q**(-j)/((j+2)(j+3))."""
    q=F(1,2**w)
    p=1-q
    cumulative=sum(q**(-j)/((j+2)*(j+3)) for j in range(1,t+1))
    return p*(t*p*q**(-t-1)/(t+3)-cumulative)


def heterogeneous(horizon=10):
    """All age vectors through horizon+1 with three distinct success rates.

    Test the worst next state (all failures). The product comparisons are
    equivalent to (F2) with kappa=2. A success only lowers a next score.
    """
    rates=(1,2,3,2)
    table={r:[whittle(r,t) for t in range(1,horizon+3)] for r in set(rates)}
    threshold=F(16)
    assert max(row[0] for row in table.values())<threshold
    entry=max(next(w for w in row if w>=threshold) for row in table.values())
    scores={}
    for r,row in table.items():
        adjust=entry*2**(2*r)
        for j,(x,y) in enumerate(zip(row,row[1:])):
            assert x<y<=x*2**(2*r)
            scores[r,j]=(x,max(1,x/adjust),max(1,y/adjust))
    checks=changed=growth=0
    for state in product(range(horizon+1),repeat=len(rates)):
        raw,prior,nxt=zip(*(scores[p] for p in zip(rates,state)))
        order=sorted(range(len(raw)),key=raw.__getitem__,reverse=True)
        a=sorted(prior,reverse=True)
        b=sorted(nxt,reverse=True)
        for m in range(1,len(rates)+1):
            t=order[:m]
            weight=sum(rates[i] for i in t if raw[i]>=threshold)
            left=prod(b[:m])
            middle=prod(max(1,raw[i]/entry) for i in t)
            right=prod(a[:m])*2**(2*weight)
            assert left<=middle<=right
            checks+=1
            changed+=prod(a[:m])>prod(prior[i] for i in t)
            growth+=left>prod(a[:m])
    assert checks and changed and growth
    return {"extreme_transitions":checks,"adjustment_changes_selected_sum":changed,
            "positive_growth":growth,"entry_score":str(entry)}


def homogeneous(horizon=11):
    """Exact labelled-state laws collapsed by sorting identical-user ages."""
    n=4
    values=[F(0)]+[whittle(1,h) for h in range(1,horizon+2)]
    comparisons=equalities=0
    bounds=[]
    for m in range(1,n+1):
        law={(1,)*n:1}
        for s in range(1,horizon+1):
            new=Counter()
            for start,count in law.items():
                for row in product((0,1),repeat=m):
                    state=tuple(sorted((1 if j<m and row[j] else a+1 for j,a in enumerate(start)),
                                       reverse=True))
                    new[state]+=count
            law=new
            denominator=2**(m*s)
            assert sum(law.values())==denominator
            for k in range(1,n+1):
                dist=Counter()
                for ordered,count in law.items():
                    dist[ordered[k-1]]+=count
                r=min(k,m)
                expectation=sum((1+values[j])**r*f for j,f in dist.items())/denominator
                lower=0
                for t in range(1,s+1):
                    prob=F(sum(f for j,f in dist.items() if j>=t+1),denominator)
                    assert prob>=F(1,2**(r*t))
                    comparisons+=1
                    equalities+=prob==F(1,2**(r*t))
                    lower+=((1+values[t+1])**r-(1+values[t])**r)/2**(r*t)
                assert expectation>=lower+(1+values[1])**r
                if m==2 and k==3 and s==horizon:
                    bounds.extend([str(lower),str(expectation)])
    assert bounds and 0<equalities<comparisons
    return {"tail_comparisons":comparisons,"tail_equalities":equalities,
            "two_attempts_rank_three_slot_11_bound_and_moment":bounds}


def controls():
    return {"algebra":transitions(),"three_classes":heterogeneous(),
            "identical":homogeneous()}


if __name__=='__main__':
    if not __debug__:raise SystemExit("Run without -O")
    print(json.dumps(controls(),indent=2))
