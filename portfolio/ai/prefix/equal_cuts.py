"""Independent equal-depth cut checks on rational unit-height trees.

This test checks intermediate claims by counting crossings in arbitrary cut layers.
It uses integral heights scaled to 1 and a separate subset solver for latency.
"""
from fractions import Fraction as Q
from itertools import combinations
from functools import lru_cache
from collections import Counter
from random import Random
from math import gcd
import json

def one(n,H,trial,rng):
    units=[]
    def leaf(a,top,below,group):
        low=rng.randint(top+1,H) if len(group)==1 else rng.randint(top+1,H-1)
        if len(group)==1 and (low==H or rng.randrange(4)):
            low=H
        if len(group)>1 and top==H-1:
            raise ValueError
        v=len(units)
        units.append(dict(parent=a,top=top,low=low,g=group,x=len(group),children=[]))
        if low==H:
            assert len(group)==1
            return v
        groups=divide(group,low)
        children=[leaf(v,low,below,part) for part in groups]
        units[v]['children']=children
        return v
    def divide(group,top):
        if top>=H-1 or trial==0:return [[a] for a in group]
        if trial==1 and top==0:return [group]
        if len(group)==1:return [group]
        if trial==2: return [[group[0]], group[1:]] if len(group)>2 else [[a] for a in group]
        k=rng.randint(1,len(group))
        splits=sorted([0,*rng.sample(range(1,len(group)),k-1),len(group)])
        return [group[i:j] for i,j in zip(splits,splits[1:])]
    groups=divide(list(range(n)),0)
    roots=[leaf(-1,0,0,g) for g in groups]
    for row in reversed(units):
        row['work']=row['low']-row['top']+sum(units[j]['work'] for j in row['children'])
    W=sum(units[v]['work'] for v in roots)
    assert sum((u['low']-u['top'])*u['x'] for u in units)==n*H
    siblings=[roots]+[u['children'] for u in units]
    def cross(i,j):return units[i]['x']*units[j]['work']
    imbalance=sum(abs(cross(i,j)-cross(j,i)) for sib in siblings for i,j in combinations(sib,2))
    D=n*H+sum(min(cross(i,j),cross(j,i)) for sib in siblings for i,j in combinations(sib,2))
    assert 2*D==n*H+n*W-imbalance
    s=Q(imbalance,n*W)
    is_small=[u['x']**2*W < H*n*n for u in units]
    starts=[v for v,u in enumerate(units)
            if is_small[v] and (u['parent']==-1 or not is_small[u['parent']])]
    small=sum(units[v]['work'] for v in starts)
    assert small==sum((u['low']-u['top']) for j,u in enumerate(units) if is_small[j])
    assert (W-small)**2<=H*W
    pending=Q(0)
    k2=0
    rank_bound=0
    counts=Counter(trees=1)
    for t in range(H):
        cut=[v for v,u in enumerate(units) if u['top']<=t<u['low']]
        cut.sort(key=lambda v:-units[v]['x'])
        xs=[units[v]['x'] for v in cut]
        assert sum(xs)==n
        # Upper end of layer from below. This maximizes the left side of P1.
        ys=[units[v]['work']-(t+1-units[v]['top']) for v in cut]
        q=0
        ps=[0]*len(cut)
        for j in starts:
            if units[j]['top']>t:
                q+=units[j]['work']
                owners=[i for i,v in enumerate(cut) if units[j]['g'][0] in units[v]['g']]
                assert len(owners)==1
                ps[owners[0]]+=units[j]['work']
        assert sum(ps)==q
        assert all(p<=y for y,p in zip(ys,ps))
        first=sum(Q(x,n)*(Q(x,n)-Q(y,W)) for x,y in zip(xs,ys))
        assert first<=s+Q(H,W)
        third=sum((Q(x,n)-Q(p,2*W))**2 for x,p in zip(xs,ps))
        gap=third-s-Q(H,W)-Q(q,2*W)**2
        assert gap<=0 or gap**2*W<=4*H
        if q:
            assert t+1<H
            pending+=Q(q*q*H,(H-t-1)*(H-t))
            counts['layers_with_pending']+=1
        k=len(cut)
        k2+=k*k
        rank_bound+=sum(i*x for i,x in enumerate(xs,1))
        for a in range(6):
            target=1+sum(Q(x*min(i,a),n) for i,x in enumerate(xs))
            top=2*(1+a-target)-Q(a*q,W)
            if a and top>0:
                B=a*(a+1)*(2*a+1)//6
                x=(top**2/B-Q(q*q,W*W))/4-s-Q(H,W)
                assert x<=0 or x**2*W<=4*H
            # Separate the integer rank payment for one leaf per branch.
            extra=sum((i-min(i,a))*x for i,x in enumerate(xs))
            assert extra>=k*(k-1)//2-5*k
            counts['truncated_ranks']+=1
        counts['layers']+=1
    assert H*k2>=small*small+pending
    assert H*k2>=W*W
    if n<=9:
        # Independent backward recursion over arbitrary next leaves.
        transitions=[[H for _ in range(n)] for _ in range(n)]
        for u in units:
            for i,j in combinations(u['g'],2):
                transitions[i][j]=transitions[j][i]=min(transitions[i][j],H-u['low'])
        @lru_cache(None)
        def opt(last,mask):
            if not mask:return 0
            return min((H if last==-1 else transitions[last][i])*mask.bit_count()+opt(i,mask^(1<<i))
                       for i in range(n) if mask&(1<<i))
        O=opt(-1,(1<<n)-1)
        assert O>=rank_bound and D>=O
        counts['subset_optima']+=1
        counts['optimal_latency_strictly_below_contiguous']+=int(D>O)
    return counts

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Checks require assertions')
    r=Random(193)
    out=Counter()
    for n in (*range(1,10),16,33,64):
        for h in (2,4,7,13):
            for i in range(14):
                out.update(one(n,h,i,r))
    print(json.dumps(out,indent=2,sort_keys=True))
