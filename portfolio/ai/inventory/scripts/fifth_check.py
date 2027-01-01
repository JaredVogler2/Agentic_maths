"""Independent verifier for the five-observation bounds.

Rebuild the walk by extending words one letter at a time. Check a stored
inequality on an arbitrary finite closed set, without rerunning the search
for its bias or requiring a proposed origin-to-node path.
"""
import json
from math import lcm
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'evidence'
P=F(5,2)
Z=[F(i) for i in (-2,0,1,'3/2',2,4,9)]


def verify_upper(entry,Q):
    z=F(entry['point'])
    L,m,u=entry['lead'],entry['grid'],entry['ticks']
    assert z in Z and L in (1,2) and m>0 and u>=0
    d=[F(m)*(a-min(0,z)) for a in (0,1,1,6,z)]
    assert all(v.denominator==1 for v in d)
    d=list(map(int,d))
    h={(x,v):b for x,v,b in entry['bias']}
    assert (0,0) in h and len(h)==len(entry['bias'])
    assert L==2 or all(v==0 for x,v in h)
    worst=None
    for (x,v),b in h.items():
        # Five possible first labels. For lead two, use the maximum of
        # suffix sums on the 25 pairs directly, including signed pipeline.
        if L==1:
            phi=F(sum(max(x-i,0) for i in d),5)
        else:
            phi=F(sum(max(x+v-i-j,v-j,0) for i in d for j in d),25)
        order=u-phi
        a=order//1
        assert a>=-1
        post=F(0)
        for i in d:
            mass=F(0)
            for q in {a,-(-order//1)}:
                weight=(1-abs(q-order))/5
                assert weight>0
                first=max(0,x-i)
                state=(first+q,0) if L==1 else (first+v,q)
                mass+=5*weight*q
                post+=weight*h[state]
            assert mass==order
        residual=phi+(post-b)/Q
        if worst is None or residual>worst:worst=residual
    value=(1+P)*worst/m-P*(F(u,m)+min(0,z))
    assert value==F(entry['adjusted'])
    return value


def lower_forms(lines):
    # The tuple (s,m) records the sum ignoring the last type and the
    # number of that type. All words at a depth carry the same mass.
    N=64
    capacity=2*5**N
    scale=lcm(*range(1,N+1))
    compact=[]
    for line in lines:
        infinite=line['atom']=='None'
        a=F(0) if infinite else F(line['atom'])
        b=F(line['threshold'])
        unit=lcm(a.denominator,b.denominator)
        compact.append((infinite,int(unit*a),int(unit*b),unit))
    total=[0]*8
    intercept=[0]*8
    coefficient=[0]*8
    ties=[Counter() for _ in range(8)]
    history={(0,0):1}
    states=0
    for t in range(1,N+1):
        nxt=defaultdict(int)
        for (s,m),count in history.items():
            for x,y in [(0,0),(1,0),(1,0),(6,0),(0,1)]:
                nxt[s+x,m+y]+=count
        history=nxt
        assert sum(history.values())==5**t
        states+=len(history)
        factor=2*5**(N-t)
        for (s,m),n in history.items():
            a,b=s*(scale//t),m*(scale//t)
            mass=factor*n
            for i,(inf,alpha,beta,unit) in enumerate(compact):
                if inf and m:continue
                gap=t*beta-s*unit-m*alpha
                if gap>0:
                    total[i]+=mass
                    intercept[i]+=mass*a
                    coefficient[i]+=mass*b
                elif gap==0:
                    ties[i][b,a]+=mass
    for i,line in enumerate(lines):
        rem=5*5**N-total[i]
        assert 0<=rem<=sum(ties[i].values())
        for b,a in sorted(ties[i],reverse=line['high_first']):
            used=min(ties[i][b,a],rem)
            intercept[i]+=used*a
            coefficient[i]+=used*b
            rem-=used
        assert rem==0
        assert -F(intercept[i],scale*capacity)==F(line['constant'])
        assert -F(coefficient[i],scale*capacity)==F(line['coefficient'])
    return states


def verify(folder=ROOT):
    rows=json.loads((folder/'fifth.json').read_text())
    assert len(rows['anchor_upper'])==14
    assert len(rows['lines'])==8==len(rows['gaps'])
    assert rows['terms']==64 and rows['bias_scale']>0
    assert F(rows['claimed_margin'])==F(13,10000) and F(rows['price'])==P
    bounds={(F(x['point']),x['lead']):verify_upper(x,rows['bias_scale'])
            for x in rows['anchor_upper']}
    n=lower_forms(rows['lines'])
    gaps=[]
    for i,line in enumerate(rows['lines']):
        a,b=map(F,(line['constant'],line['coefficient']))
        if i==0:assert -b>=P/5+F(3,5)
        if i==7:assert b==0
        minima=[]
        for z in Z:
            if i>0 and z<Z[i-1]:continue
            if i<7 and z>Z[i]:continue
            for j in (1,2):
                minima.append(a+b*z-bounds[z,j])
        assert len(minima)==(2 if i in (0,7) else 4)
        assert min(minima)==F(rows['gaps'][i])
        gaps.extend(minima)
    assert min(gaps)>F(13,10000)
    print('PASS',n,'walk states,',sum(len(x['bias']) for x in rows['anchor_upper']),
          'potential inequalities,',len(gaps),'endpoint comparisons and both rays')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Use assertions.')
    verify()
