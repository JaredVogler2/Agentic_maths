"""Independent checks of constructive orders and two distinct token price rises."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
from random import Random
import json
from cache_check import edges,order_score,random_tree,tree
from cache_boundaries import pool
from cache_retest import token


def judge(h,L,order):
    return order_score(h,edges(h,L),order,[])[:3]


def charges(h,L,order):
    cumulative=0
    when={}
    for t,i in enumerate(order):
        prior=max([0]+[L[i][j] for j in order[:t]])
        cumulative+=h[i]-prior
        when[i]=(cumulative,prior)
    return when


def protected(h,L,reference,k):
    """Use marked paths to the last k-1 leaves, then cluster by first visit."""
    chosen=reference[len(h)-k+1:]
    groups=[]
    for v,g in edges(h,L):
        if any(j in g for j in chosen):
            continue
        if not any(g<a and not any(j in a for j in chosen) for _,a in edges(h,L)):
            groups.append(g)
    groups.extend(frozenset([j]) for j in chosen)
    groups.sort(key=lambda g:min(reference.index(i) for i in g))
    # Generator guarantees that input leaf indices are a depth-first order.
    return tuple(i for g in groups for i in sorted(g))


def clipped(h,L,reference,k):
    n=len(h)
    a=F(n,k)
    depth=min(h)
    refs=charges([depth]*n,[[min(d,depth) for d in line] for line in L],reference)
    groups=[]
    row=edges(h,L)
    for _,g in row:
        if len(g)>a or any(g<q and len(q)<=a for _,q in row):
            continue
        u=min(g)
        split=min(depth,max([0]+[L[u][j] for j in range(n) if j not in g]))
        seq=[j for j in reference if j in g]
        pay=[depth-max(split,refs[j][1]) for j in seq]
        W=sum(pay)
        length=depth-split
        light=k*W*W<=4*n*length*length
        if light:
            # Square the nonnegative key to avoid floating comparisons.
            key=4*a*refs[seq[0]][0]**2
        else:
            pos=next(q for q in range(1,len(seq)+1) if 2*sum(pay[:q])>=W)
            key=4*refs[seq[pos-1]][0]**2
        groups.append((key,u,g,light))
    output=tuple(i for _,_,g,_ in sorted(groups) for i in sorted(g))
    assert len(set(output))==len(output)==n
    return output,sum(not e for _,_,_,e in groups)


def intersection(h,L,reference,k,b):
    """Construct the first simultaneous plan of (J1), including the active path."""
    kept=reference[len(h)-k+1:]
    when=charges(h,L,reference)
    initial=[i for i in reference if when[i][0]<=b]
    row=edges(h,L)
    marked={a for v,a in row if a.intersection(kept) and a.intersection(initial)}
    components=[]
    for v,g in row:
        if g in marked:
            if len(g)==1:
                components.append(g)
        elif not any(g<q and q not in marked for _,q in row):
            components.append(g)
    components.sort(key=lambda c:(not c.intersection(initial),min(reference.index(i) for i in c)))
    order=tuple(i for c in components for i in sorted(c))
    assert len(set(order))==len(order)==len(h)
    extra=sum(v for v,a in row if a not in marked and any(a<=g and g.intersection(initial)
              and g not in marked for g in components))
    return order,len(h)-len(initial),extra


def two_rises():
    H=2400
    h=[H]*10
    clusters=[]
    for j,p in enumerate([840,720]):
        i=5*j
        u=2*(H-p-12)-H
        v=2*(H-p-6)-H
        clusters.extend([(p,[i,i+1,i+4]),(H-u,[i,i+1]),(H-v,[i+2,i+3])])
    h,L=tree(h,clusters)
    ideal,_=pool(h,L)
    # Use 11 integer capacities around both distinct price rises.
    extra=[0,708,709,714,719,720,800,838,839,840,900]
    caps=[H+b for b in extra]
    from cache_boundaries import first_dp
    r,d=first_dp(h,L,caps=caps)
    assert ideal==r[0]
    visits=Counter()
    unrestricted=token(h,L,caps,d,ideal,visits)
    for b,x,y in zip(extra,d,unrestricted):
        assert x==ideal+12*(int(b<720)+int(b<840))
        assert y==ideal+min(12,6*max(0,840-b))+min(12,max(0,720-b))
    return dict(height=H,ideal=ideal,extra=extra,locked=d,unrestricted=unrestricted)


def run():
    seed=93842
    rng=Random(seed)
    stats=Counter()
    for n in [4,7,11,15,19,27]:
        for repeat in range(8):
            h,L=random_tree(n,rng,repeat%2==0)
            if repeat in (0,4):
                # Generate large unmarked subtrees containing many separate
                # terminals with short shared lengths.
                h=[1000]*n
                for i in range(n):
                    L[i][i]=1000
            ideal,reference=pool(h,L)
            stats['trees']+=1
            H=max(h)
            for k in sorted(set([1,2,3,max(1,n//3),n])):
                a=F(n,k)
                first=protected(h,L,reference,k)
                delay,width,_=judge(h,L,first)
                assert width<=k and delay<=ideal*(1+a)
                stats['last_paths']+=1
                new,heavy=clipped(h,L,reference,k)
                delay,width,_=judge(h,L,new)
                assert width<=k
                # Check the exact clipped-part bound and the actual tail work.
                depth=min(h)
                L0=[[min(d,depth) for d in row] for row in L]
                stock=sum(z for z,c in edges(h,L))
                upperwork=sum(z for z,c in edges([depth]*n,L0))
                tail=stock-upperwork
                # Degenerate all-zero lower portions need no division.
                assert max(0,delay-n*tail)**2<=36*a*ideal**2
                if H>depth:
                    assert 2*(H-depth)*(ideal-n*depth)>=tail**2
                stats['clipped_paths']+=1
                stats['heavy_components']+=heavy
                for b in (0,H//2,H,2*H,4*H):
                    plan,N,V=intersection(h,L,reference,k,b)
                    delay,width,peak=judge(h,L,plan)
                    assert width<=k and peak<=H+b
                    assert delay<=ideal+n*V+N*stock
                    assert ideal>=k*V and ideal>=N*b
                    stats['joint_plans']+=1
            for b in (1,H//2,H,2*H,5*H):
                visits=charges(h,L,reference)
                prefix=[i for i in reference if visits[i][0]<=b]
                rest=[i for i in range(n) if i not in prefix]
                planned=prefix+rest
                delay,_,peak=judge(h,L,planned)
                assert peak<=H+b and (delay-ideal)**2*b<=2*n*H*ideal**2
                stats['token_plans']+=1
    assert stats['heavy_components']>0
    return dict(seed=seed,checks=dict(stats),two_rises=two_rises())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
