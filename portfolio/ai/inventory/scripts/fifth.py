"""Certificate generator for the fifth-observation theorem in FIFTH.md.

Integer computations only. A feasible fixed projection upper bound for
each lead at the interpolation endpoints and one constant-policy lower
bound on each interval suffice. No fitted optimum is rounded.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import accumulate
import json
from math import comb,lcm
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'evidence'
PRICE=F(5,2)
STEPS=45
Q=1<<40
DEPTH=64
MARGIN=F(13,10000)
# z, grid resolution, target in grid units at lead 1, target at lead 2
ANCHORS=((-2,4,15,15),(0,8,11,10),(1,8,10,11),(F(3,2),8,12,13),
         (2,16,30,31),(4,4,13,13),(9,4,20,18))
# Auxiliary atom, price threshold, prefer larger numbers of fifth entries per step at ties.
CUTS=((-3,F(-5,24),False),(F(-1,2),F(1,2),False),
      (F(1,2),F(7,10),True),(1,F(22,25),False),
      (2,1,True),(2,1,False),(6,F(8,5),False),(None,F(9,4),False))


def grid(z,lead,M,u):
    d=[(F(a)-min(0,z))*M for a in (0,1,1,6,z)]
    assert all(x==int(x) and x>=0 for x in d)
    freq=Counter(map(int,d))
    @lru_cache(None)
    def excess(x):
        return sum(w*(x-v) for v,w in freq.items() if v<x)
    nodes=[(0,0)]
    index={nodes[0]:0}
    graph=[]
    for x,v in nodes:
        y=[(max(x-d,0)+v,w) for d,w in freq.items()]
        f=5*excess(x) if lead==1 else sum(w*excess(t) for t,w in y)
        q=25*u-f
        lo,part=divmod(q,25)
        assert lo>=-1
        out=Counter()
        for t,w in y:
            for k,p in ((lo,25-part),(lo+1,part)):
                if not p:continue
                xy=(t+k,0) if lead==1 else (t,k)
                if xy not in index:
                    index[xy]=len(nodes)
                    nodes.append(xy)
                out[index[xy]]+=p*w
        assert sum(out.values())==125
        graph.append((5*Q*f,tuple(out.items())))
    return nodes,graph


def upper(z,L,M,u):
    nodes,G=grid(z,L,M,u)
    h=[0]*len(G)
    for _ in range(STEPS):
        h=[(a+sum(w*h[i] for i,w in row)+62)//125 for a,row in G]
    res=[a+sum(w*h[j] for j,w in row)-125*h[i] for i,(a,row) in enumerate(G)]
    # Subtract p times the unshifted mean. The actual law at this anchor
    # has the minimum subtracted from all five entries.
    cost=(1+PRICE)*F(max(res),125*Q*M)-PRICE*(F(u,M)+min(0,z))
    rows=sorted([x,v,y] for (x,v),y in zip(nodes,h,strict=True))
    return cost,dict(point=str(z),lead=L,grid=M,ticks=u,adjusted=str(cost),bias=rows)


@lru_cache(None)
def coefficients(N):
    # Coefficient and first moment prefixes of (1+2x+x^6)^i.
    probs=[1]
    levels=[]
    for j in range(N+1):
        levels.append((list(accumulate(probs,initial=0)),
                       list(accumulate((a*b for a,b in enumerate(probs)),initial=0))))
        out=[0]*(len(probs)+6)
        for i,n in enumerate(probs):
            out[i]+=n
            out[i+1]+=2*n
            out[i+6]+=n
        probs=out
    return levels


def lower(atom,pivot,descending):
    # Ignore paths using the last outcome on the final unbounded interval.
    N=DEPTH
    inf=atom is None
    z=F(0 if inf else atom)
    levels=coefficients(N)
    unit=2*5**N
    goal=5*5**N
    scale=lcm(*range(1,N+1))
    intercept=slope=used=0
    ties=[]
    for t in range(1,N+1):
        factor=2*5**(N-t)
        for m in range(1 if inf else t+1):
            w=factor*comb(t,m)
            n,s=levels[t-m]
            edge=pivot*t-z*m
            j=max(0,min(len(n)-1,-(-edge//1)))
            intercept-=w*(scale//t)*s[j]
            slope-=w*(scale//t)*m*n[j]
            used+=w*n[j]
            if edge==j<len(n)-1 and n[j+1]>n[j]:
                ties.append((m*(scale//t),j*(scale//t),w*(n[j+1]-n[j])))
    assert used<=goal
    rem=goal-used
    for col,val,w in sorted(ties,reverse=descending):
        portion=min(w,rem)
        intercept-=portion*val
        slope-=portion*col
        rem-=portion
    assert rem==0
    a,b=F(intercept,unit*scale),F(slope,unit*scale)
    return a,b,dict(atom=str(atom),threshold=str(pivot),high_first=descending,
                    constant=str(a),coefficient=str(b))


def run():
    at={}
    upper_rows=[]
    for z,M,u,v in ANCHORS:
        a,X=upper(z,1,M,u)
        b,Y=upper(z,2,M,v)
        upper_rows.extend([X,Y])
        at[z]=max(a,b)
    k=list(at)
    lower_rows=[]
    gaps=[]
    for j,rule in enumerate(CUTS):
        a,b,row=lower(*rule)
        lower_rows.append(row)
        ends=k[max(0,j-1):j+1]
        gap=min(a+b*t-at[t] for t in ends)
        if j==0:assert b<=F(-11,10)
        if j==len(k):assert b==0
        assert gap>MARGIN
        gaps.append(str(gap))
    return dict(anchor_upper=upper_rows,lines=lower_rows,gaps=gaps,
                price=str(PRICE),bias_scale=Q,terms=DEPTH,iterations=STEPS,
                claimed_margin=str(MARGIN))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    result=run()
    assert result==json.loads((ROOT/'fifth.json').read_text())
    print('PASS eight intervals for any fifth observation')
