"""Exhaustive positive unit-edge tries, with unary vertices permitted.

All trees up to child reordering with 2..5 requests of depth at most four,
and all balanced-depth trees with 6..8 requests at depth four. Each longer
integer edge is a string of unit edges. No software beyond Python is needed.
"""
from collections import Counter
from functools import lru_cache
from itertools import permutations
import json

from cache_check import edges,tree,order_score
from cache_boundaries import first_dp,pool
from cache_joint import joint


@lru_cache(None)
def tries(depth,n,equal):
    if depth==0:
        return ((),) if n==1 else ()
    candidates=[(m,t) for m in range(1,n+1) for t in tries(depth-1,m,equal)]
    out=[()] if (not equal and n==1) else []

    def select(first,left,t):
        if left==0:
            out.append(t)
            return
        for j in range(first,len(candidates)):
            m,v=candidates[j]
            if m>left:
                break
            select(j,left-m,t+(v,))
    select(0,n,())
    return tuple(out)


def geometry(root):
    h=[]
    groups=[]
    def visit(t,d):
        if t==():
            h.append(d)
            return
        i=len(h)
        for u in t:
            visit(u,d+1)
        if d:
            groups.append((d,range(i,len(h))))
    visit(root,0)
    return tree(h,groups)


def run():
    counts=Counter()
    by_size={}
    for n in range(2,9):
        balanced=n>=6
        forest=tries(4,n,balanced)
        by_size[str(n)]=len(forest)
        for t in forest:
            h,L=geometry(t)
            assert len(h)==n and max(h)<=4 and (not balanced or min(h)==4)
            (value,lo,hi,bmin,bmax,order),_=first_dp(h,L)
            assert pool(h,L)[0]==value
            counts['bounded_depth' if not balanced else 'fixed_depth']+=1
            if hi>lo:
                counts['slot_spread']+=1
            if bmax>bmin:
                counts['token_spread']+=1
            if hi>lo and bmax>bmin:
                _,_,peaks=joint(h,L,2,[],True)
                assert peaks[lo-1]>=bmin
                counts['both_spreads']+=1
                if peaks[lo-1]>bmin:
                    assert n>=6 and (min(h)<max(h) or n>=8)
                    counts['incompatible_minima']+=1
            if n%2==1 and hi==(n+1)//2:
                # A violating optimum at n=2k+1 must have a token peak at
                # least as large as that of every other optimum.
                counts['width_violations']+=1
                rows=edges(h,L)
                for seq in permutations(range(n)):
                    cost,w,b,_=order_score(h,rows,seq,[])
                    assert cost>=value
                    if w==hi and cost==value:
                        assert b==bmax
                        counts['violating_optimal_orders']+=1
                    counts['cross_checked_orders']+=1
    assert list(by_size.values())==[20,89,388,1600,206,518,1344]
    return dict(depth=4,counts=dict(counts),trees_by_n=by_size)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
