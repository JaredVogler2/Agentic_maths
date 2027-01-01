"""Small lotteries with exact quotas. See SUPPORT.md for the proof.

The game uses counts of judge offers, never the observed human links.
This implementation generates plans and checks the determinant bounds.
The finite rank checks use nine.py and a separate search in small.cpp.
"""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
from random import Random
import json
from blocks import (BIT, MASK, LABELS, MIDDLE, FULL, EVIDENCE, read,
                    grouped, assignment, WEIGHTS)

VALUE={1:F(0),2:F(57,2),3:F(62),4:F(62),5:F(513,8),6:F(741,11),
       7:F(741,11),8:F(741,11),9:F(4929,73),10:F(10602,157)}

# For each optional case, the bit mask indicates plans prescribing pattern 3.
WITNESSES={
    5:([1,1,1,2,3],{7:129,8:45,9:42,10:42,12:42,16:171}),
    6:([1,1,1,1,3,4],{15:129,16:3,17:42,18:42,20:42,24:42,32:171}),
    9:([1,3,6,14,17,21,22,30,32],{57:12,88:72,103:45,142:78,148:36,
                                   149:3,193:54,269:9,275:48,288:114})}


def complete(k,demand,offers):
    w,patterns=WITNESSES[k]
    optional=[i for i,v in enumerate(offers) if v&BIT and v!=BIT]
    masks=[a for a,n in patterns.items() for _ in range(n)]
    assert len(optional)==len(masks)==471 and all(a in range(1<<k) for a in masks)
    assert all(sum(a>>j&1 for a in masks)==171 for j in range(k))
    Random(1234).shuffle(masks)
    lookup=dict(zip(optional,masks,strict=True))
    plans=[]
    for j in range(k):
        caps=[]
        for i,v in enumerate(offers):
            focal=(v==BIT) or (lookup.get(i,0)>>j&1)
            caps.append([int((v>>b&1) and (b==MIDDLE)==bool(focal)) for b in LABELS])
        rows=assignment([1]*510,demand,caps)
        assert rows
        plans.append(''.join(str(r.index(1)) for r in rows))
    return plans


def verify(k,plans,demand,offers):
    w=(WEIGHTS if k==10 else WITNESSES[k][0] if k in WITNESSES else [1]*k)
    assert len(plans)==len(w)==k and min(w)>0
    for plan in plans:
        assert tuple(plan.count(str(j)) for j in LABELS)==demand
        assert all(s>>int(j)&1 for s,j in zip(offers,plan,strict=True))
    focal=sorted(sum(a*(s=='3') for s,a in zip(row,w,strict=True))
                 for row in zip(*plans,strict=True))
    assert F(sum(focal[:198]),sum(w))>=VALUE[min(k,10)]
    return dict(weights=list(w),denominator=sum(w),focal_mass_counts=dict(
        (str(a),b) for a,b in sorted(Counter(focal).items())))


def adversary(demand,sizes):
    # The sole exceptional nonfocal Hall cut consists of label 1.
    # Spend at least 56 focal placements on its optional neighborhood.
    a=1<<1
    no3=sum(n for s,n in sizes.items() if not s&BIT)
    high=sum(n for s,n in sizes.items() if s&a and s&BIT)
    low=sum(n for s,n in sizes.items() if not (s&a) and s&BIT and s!=BIT)
    assert (no3,high,low,sizes[BIT])==(12,306,165,27)
    slacks={}
    for B in range(1,MASK+1):
        if B&BIT:continue
        need=sum(demand[j] for j in LABELS if B>>j&1)
        bad=sum(n for s,n in sizes.items() if s&BIT and s&B==B)
        if B==a:
            assert bad==306 and need==62 and 312-(bad-56)==need
            bad-=56
        assert 312-bad>=need
        slacks[str(B)]=312-bad-need
    return slacks


def bounds():
    target=VALUE[10]
    penalty=130-F(186*165,471)
    out={}
    for k in range(1,10):
        cost=max(F(62),VALUE[k])
        # Denominator for the two distinct thresholds.
        upper=isqrt(k*(k+2)**(k+1))//(1<<k)
        # Only denominators near the upper endpoint can survive S2.
        # If delta >= 2/d, S2 alone also suffices. Test all remaining
        # integer threshold numerators when delta=1/d.
        check_d=[]
        for den in range(1,upper+1):
            if target-penalty/den<cost:continue
            assert target-2*penalty/den<cost
            test=max(min(F(186*j-130,den),171+F(35-285*j,den))
                     for j in range(den+1))
            check_d.append([den,str(test)])
            assert test<cost
        # Every equality case t=m/d has d-2m <= diff. If the common
        # threshold beats the claim, d/m > 285/109 > 5/2, hence m<2*diff.
        diff=isqrt(k**k)//(1<<(k-1))
        check=[]
        for m in range(1,2*diff+1):
            for d in range(2*m+1,2*m+diff+1):
                if min(F(186*m,d),171-F(285*m,d))<=cost:continue
                assert 2*(d-2*m)>diff
                check.append((m,d))
        out[str(k)]=dict(denominator_bound=upper,exceptional=check_d,signed_bound=diff,
                         to_exclude=[list(v) for v in check])
    assert [v['to_exclude'] for v in out.values()]==[
        [],[],[],[[3,8]],[[4,11]],[],[],[[25,69],[29,80],[33,91],[37,102],[41,113]],[[57,157]]]
    return out


def build():
    demand,machines,_,_=read()
    sizes=grouped(machines,FULL)
    offers=sorted(sizes.elements())
    plans={str(k):complete(k,demand,offers) for k in WITNESSES}
    old=json.loads((EVIDENCE/'jb_lotteries.json').read_text())
    runs={**plans,**{k:v for k,v in old.items() if k!='adversary'}}
    tests={k:verify(int(k),p,demand,offers) for k,p in runs.items()}
    results=dict(values={str(k):str(v) for k,v in VALUE.items()},
                 adversary_slacks=adversary(demand,sizes),thresholds=bounds(),
                 policies=tests,new_plans=plans)
    return results


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    out=build()
    assert out==json.loads((EVIDENCE/'jb_support.json').read_text())
    print('PASS sharp support witnesses and cut inequalities for every lottery size')
