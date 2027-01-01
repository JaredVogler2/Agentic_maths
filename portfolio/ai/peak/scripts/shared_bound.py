"""Exact challenges for the two-deadline sharing thresholds in SHARED.md."""
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parents[1]/'evidence/sharing'


def minimum(k,D=1,q=1):
    """Smallest m for loss at least k. Sum the positive progression."""
    assert min(k,D,q)>=1
    if k==1:return 2
    n=1+(k-2)//D
    return (q+1)*k+n*((q+1)*(k-1)-q)-(q+1)*D*n*(n-1)//2


def loss(m,D=1,q=1):
    a,b=0,m+1
    while b-a>1:
        j=(a+b)//2
        if minimum(j,D,q)<=m:a=j
        else:b=j
    return a


def pages(path):
    return set(path[:j+1] for j in range(len(path)))


def trial(p,v,d,B,q,upper=1):
    """p[i] is a tuple of static branch labels, v[i] a remainder.
    Use models fully outside the threshold argument, checking every tick.
    """
    n=len(p)
    blocks=[pages(x) for x in p]
    pop=Counter(x for row in blocks for x in row)
    D=max(pop.values(),default=1)
    def cost(active,t):
        static=set().union(*(blocks[i] for i in active))
        return len(static)+sum(q-1+(v[i]+t+B-1)//B for i in active)
    ticks=range(1,max(d)+upper+1)
    cap=max(max(cost([i for i in range(n) if d[i]>=t],t) for t in ticks),
            max(cost([i],d[i]+upper) for i in range(n)))
    def feasible(retained):
        # A witness overrun on one retained job may keep it alive for one tick.
        for j in retained:
            t=d[j]+upper
            active=[i for i in retained if i==j or d[i]>=t]
            if cost(active,t)>cap:return False
        return True
    k=next(j for j in range(n) if any(feasible(t) for t in combinations(range(n),n-j)))
    latest=sorted(range(n),key=lambda i:-d[i])
    assert feasible(latest[(n+q)//(q+1):])
    if len(set(d))<=2:
        assert k<=loss(n,D,q),(p,v,d,B,q,cap,k)
    return k,D,cap


def exhaustive():
    # Full census of multisets from a small alphabet of jobs. Some static
    # pages have users of both deadlines, and omitting a long job can
    # alter the exclusive part of a surviving short job's branch.
    laws=[((),1),((0,),0),((0,1),1),((0,2),0),((1,3,2),1),((1,3,4),1)]
    labels=[(p,v,d) for p,v in laws for d in (1,2)]
    counts=Counter()
    tested=0
    for n in range(1,6):
        for family in combinations_with_replacement(labels,n):
            p,v,d=zip(*family)
            for q in (1,2):
                k,D,_=trial(p,v,d,2,q)
                counts[k]+=1
                tested+=1
    assert tested==2*sum(comb(len(labels)+n-1,n) for n in range(1,6))
    return {'cases':tested,'loss_counts':{str(i):counts[i] for i in sorted(counts)}}


def construct(m,D,q,B,common=0):
    k=loss(m,D,q)
    assert B>=2 and k>0 and (common==0 or D>=m)
    def height(group):
        return max(0,(q+1)*(k-1-group*D)-q)
    a,b=k,m-k
    assert b>=1
    base=(0,)*common
    early=[base+(1+i//D,)*height(i//D) for i in range(k)]
    long=[base]*b
    n=sum(height(i) for i in range(1+(k-1)//D))
    loads=[common+q*m+n,common+(q+1)*b]
    cap=max(loads)
    assert all(len(path)+q+1<=cap for path in early+long)
    assert k==1 or loads[0]<=loads[1]
    if m<=12:
        worst,degree,actual=trial(early+long,[B-1]*m,[1]*a+[2]*b,B,q)
        assert worst==k and degree<=D and cap==actual
    return early,long,loads


def profile(m,D,q,B,common=0):
    # Enumerate *all* possible choices among early jobs. Symmetric late
    # jobs are counted, not distinguished. Enumerate their counts too.
    early,long,loads=construct(m,D,q,B,common)
    peak=max(loads)
    a,b=len(early),len(long)
    closest=[None]*(a+1)
    tested=0
    st=[pages(p) for p in early]
    late=pages(long[0])
    g=q-1+(B-1+2+B-1)//B
    for j in range(a+1):
        for retained in combinations(range(a),a-j):
            for kept in range(b+1):
                drop=j+b-kept
                charge=len(late)*(kept>0)+g*kept
                for i in retained:
                    weight=len(st[i]|late) if kept else len(st[i])
                    charge=max(charge,weight+g*(kept+1))
                tested+=1
                if drop<=a:
                    excess=max(0,charge-peak)
                    if closest[drop] is None or excess<closest[drop]:closest[drop]=excess
    assert closest[-1]==0 and min(closest[:-1])>0
    return dict(m=m,degree_cap=D,private_floor=q,page_tokens=B,common_pages=common,
                nominal=loads,minimum_excess=closest,subsets_by_count=tested)


def run():
    verify=exhaustive()
    counts=Counter()
    for D in range(1,18):
        for k in range(1,71):
            for q in (1,2,3,15,30,101):
                explicit=2 if k==1 else (q+1)*k+sum(max(0,(q+1)*(k-1-j*D)-q) for j in range(k))
                assert minimum(k,D,q)==explicit
                assert loss(explicit-1,D,q)==k-1 and loss(explicit,D,q)==k
                if q==1 and D==1:assert explicit==k*k+1
                if k>=2 and D>=k-1:assert explicit==2*(q+1)*(k-1)+1
                counts['thresholds']+=1
    for m in range(2,13):
        for D in range(1,m+1):
            for B in (2,3,16):
                for q in (1,2,5):
                    construct(m,D,q,B)
                    counts['small_witnesses']+=1
    rng=Random(12019)
    for i in range(1500):
        B=rng.randrange(2,9)
        q=rng.randrange(1,5)
        n=rng.randrange(2,10)
        p=[tuple(rng.randrange(3) for _ in range(rng.randrange(1,7))) for _ in range(n)]
        v=[rng.randrange(B) for _ in p]
        if i%2:
            d=[rng.randrange(1,15) for _ in p]
        else:
            times=rng.sample(range(1,15),2)
            d=[rng.choice(times) for _ in p]
        trial(p,v,d,B,q)
        counts['general_cases' if i%2 else 'two_deadline_cases']+=1
    data=[profile(32,D,1,16) for D in (1,2,3,4,5,32)]
    data.append(profile(32,32,1,16,30))
    return dict(census=verify,comparisons=dict(counts),batch32=data)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    r=run()
    assert r==json.loads((HERE/'bounds.json').read_text())
    print('PASS two-deadline thresholds',r['census']['cases'],'small instances')
