"""Exact integer tests for the exponentially many strict memory intervals.

The formulas are evaluated from actual tree geometry, independently of the
subset comparison. The small instances also use an exhaustive optimizer.
"""
from collections import Counter
from itertools import combinations
from math import lcm
import json

from cache_check import tree,edges,order_score
from cache_boundaries import first_dp
from cache_retest import token


def family(m,equal,pad):
    q=8*(m+1)
    N=q**m
    H=2*lcm(*range(1,m+pad+1))*4000*m*m*N*N
    stem=H//10 if equal else 0
    p=[(N+q**i)*(H//(40*m*N)) for i in range(m)]
    delta=[v//(100*m*N) for v in p]
    assert all(100*m*N*d==v for v,d in zip(p,delta))
    height=[]
    branches=[]
    initial=[]
    final=[]
    if equal:
        height.extend([H,H])
        branches.append((99*H//100,[0,1]))
    for i in range(m):
        j=len(height)
        if equal:
            height.extend([H,H,H])
            branches.append((stem+p[i],[j,j+1,j+2]))
            branches.append((7*H//10+2*delta[i],[j,j+1]))
            initial.append((j,j+1))
            final.append(j+2)
        else:
            height.extend([3*H//5-delta[i],4*H//5+p[i]])
            branches.append((p[i],[j,j+1]))
            initial.append((j,))
            final.append(j+1)
    if equal:
        branches.append((stem,range(len(height))))
    j=len(height)
    branches.append((4*H//5,[j,j+1]))
    height.extend([H]*(2+pad))
    h,L=tree(height,branches)
    return H,h,L,stem,p,delta,initial,final,(j,j+1)


def test(m,equal,pad,stats):
    H,h,L,stem,p,delta,initial,final,barrier=family(m,equal,pad)
    rows=edges(h,L)
    n=len(h)
    gains=[]
    levels=[]
    weights=[]
    s=1+int(equal)
    U=set(range(m))
    for t in range(m+1):
        for selected in sorted(combinations(range(m),t),key=lambda x:sum(p[i] for i in x)):
            A=set(selected)
            bulk=sorted(U-A,reverse=True)
            delayed=sorted(A,reverse=True)
            if equal:
                last=sorted(U,reverse=True)
            else:
                last=delayed+bulk
            order=([0,1] if equal else [])
            order+=sum((list(initial[i]) for i in bulk),[])
            order+=list(barrier)
            order+=sum((list(initial[i]) for i in delayed),[])
            order+=[final[i] for i in last]
            order+=list(range(n-pad,n))
            charge,_,peak,_=order_score(h,rows,order,[])
            assert peak==H+stem+sum(p[i] for i in bulk)
            penalty=2*s*sum(delta[i] for i in delayed)
            penalty+=s*s*sum(delta[i]-delta[j] for i in delayed for j in bulk if i>j)
            if gains:
                assert charge==gains[0]+penalty
                assert charge>gains[-1] and peak<levels[-1]
            gains.append(charge)
            levels.append(peak)
            weights.append(1+pad+(min(bulk) if equal and bulk else 0))
    assert len(gains)==2**m
    assert gains[-1]-gains[0]<H//(40*m*(8*(m+1))**m)
    stats['subset_levels']+=len(gains)
    if m>3:
        return None
    known={levels[-1]:(gains[-1],gains[-1])}
    intervals=[]
    for j,w in enumerate(weights[:-1]):
        gain=gains[j+1]-gains[j]
        assert gain%(2*w)==0
        right=levels[j]
        left=right-gain//w
        middle=(left+right)//2
        assert levels[j+1]<left<middle<right
        intervals.append((left,right))
        known[left]=(gains[j+1],gains[j+1])
        known[middle]=(gains[j+1],gains[j]+gain//2)
        known[right]=(gains[j],gains[j])
    caps=sorted(known)
    result,d=first_dp(h,L,caps=caps)
    assert result[0]==gains[0]
    assert d==[known[x][0] for x in caps]
    best=token(h,L,caps,d,result[0],stats)
    assert best==[known[x][1] for x in caps]
    stats['exact_budgets']+=len(caps)
    stats['exact_gaps']+=len(intervals)
    return dict(n=n,m=m,padding=pad,equal_height=equal,H=H,
                level_costs=gains,open_extra_intervals=[[x-H,y-H] for x,y in intervals])


def run():
    stats=Counter()
    examples=[]
    for eq in [False,True]:
        for m in [1,2,3,5,8]:
            for pad in ([0,1+int(eq)] if m<=2 else [0]):
                result=test(m,eq,pad,stats)
                if result:
                    examples.append(result)
    return dict(checks=dict(stats),examples=examples)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
