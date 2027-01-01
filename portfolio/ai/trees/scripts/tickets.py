"""Certificate for a specified number of equally likely choices.
A zero list length asks for the unrestricted mixed optimum.
"""
from fractions import Fraction as F
from itertools import product,combinations_with_replacement
from math import comb
from pathlib import Path
import json
import numpy as np
try:
    from . import protection as p
    from .protection_test import extreme,payoffs,legal,constant_coverage
except ImportError:
    import protection as p
    from protection_test import extreme,payoffs,legal,constant_coverage


def ticket_rule(k,d,b,eps,count):
    x=p.optimum(k,d,b,eps,True)
    if count==0:count=(k*x).denominator
    assert count>0
    x=F(x*k*count//1,k*count)
    h=int(x)
    if h==d or h==0:
        y=F(-(-x*k//1),k)
        return x,[p.deterministic(k,d,b,y)]*count
    l=int((x-h)*k*count)
    m,extra=divmod(l,count)
    core=p.complete(k,h)
    prefix=sorted(w for w in core if len(w)==h)
    common=core|frozenset(w+(j,) for w in prefix for j in range(m))
    cards=[set(common) for _ in range(count)]
    for i,w in enumerate(prefix):
        for a in range(extra):
            cards[(extra*i+a)%count].add(w+(m,))
    assert max(map(len,cards))<=b and max(map(len,cards))-min(map(len,cards))<=1
    result=[p.extend(t,b,d) for t in cards]
    assert all(legal(t) and len(t)<=b for t in result)
    return x,result


def exact_menus(k,d,limit):
    words=list(product(range(k),repeat=d))
    laws=extreme(k,d,words)
    n,ix,w,sizes,obey=payoffs(k,d,limit,laws,words)
    total=tests=unique=0
    for b in range(1,limit+1):
        ref=ix[frozenset((0,)*t for t in range(1,min(b,d)+1))]
        for count in (1,2,3,4):
            for ok in [sizes<=b,(sizes<=b)&obey]:
                ids=np.flatnonzero(ok)
                idx=np.array(list(combinations_with_replacement(ids,count)))
                assert idx.shape==(comb(len(ids)+count-1,count),count)
                a=w[:,idx].sum(axis=2)
                lower=a.min(axis=0)
                loss=(count*w[:,ref,None]-a).max(axis=0)
                total+=len(idx)
                # Best oracle on the same distribution, computed using all trees.
                oracle=w[:,sizes<=b].max(axis=1)
                regret=(count*oracle[:,None]-a).max(axis=0)
                for step in range(2*d+1):
                    eps=F(step,2*k)
                    take=loss*eps.denominator<=eps.numerator*n*count
                    top=F(int(lower[take].max()),n*count)
                    value,cards=ticket_rule(k,d,b,eps,count)
                    assert top==value
                    achieved=w[:,[ix[t] for t in cards]].sum(axis=1)
                    assert int(achieved.min())==top*n*count
                    assert int((count*w[:,ref]-achieved).max())<=eps*n*count
                    assert F(int(regret[take].min()),n*count)==min(F(b,k),d)-top
                    tests+=1
            unique+=1
    return dict(k=k,d=d,limit=limit,menus=total,tests=tests,designs=unique)


def orbit_checks(k,d,maximum):
    words=list(product(range(k),repeat=d))
    laws=constant_coverage(k,d,words)
    assert len(laws)==k**(d-1)
    tests=total=0
    for b in range(1,maximum+1):
        chain=frozenset((0,)*j for j in range(1,min(b,d)+1))
        for eps in [F(0),F(1,k),F(1,3),F(1,7),F(2,7),F(1),F(d)]:
            x=p.optimum(k,d,b,eps,True)
            n=(k*x).denominator
            for count in sorted(set([0,1,2,3,4,7,n,max(1,n-1)])):
                y,cards=ticket_rule(k,d,b,eps,count)
                length=len(cards)
                assert length==(count or n)
                assert (y==x)==(length%n==0)
                small=chain|set().union(*cards)
                assert all(legal(t) and len(t)<=b for t in cards)
                scores={w:sum(w in t for t in cards) for w in small}
                diff={w:scores[w]-length*int(w in chain) for w in small}
                def amounts(word):
                    gain=adv=0
                    for j in range(1,d+1):
                        u=word[:j]
                        gain+=scores.get(u,0)
                        adv+=diff.get(u,0)
                    return gain,adv
                hits=[amounts(w) for w in words]
                low=min(sum(h[0] for h,z in zip(hits,l) if z) for l in laws)
                gap=min(sum(h[1] for h,z in zip(hits,l) if z) for l in laws)
                assert F(low,length*k)==y and F(gap,length*k)>=-eps
                tests+=1
                total+=length
    return dict(k=k,d=d,limit=maximum,tests=tests,entries=total)


def run():
    exact=[exact_menus(2,2,6),exact_menus(3,1,3)]
    orbits=[orbit_checks(2,6,16),orbit_checks(3,4,20),orbit_checks(4,3,20),
            orbit_checks(5,2,30)]
    return dict(exhaustive=exact,orbits=orbits,
            menus=sum(a['menus'] for a in exact),questions=sum(a['tests'] for a in exact),
            constructions=sum(a['tests'] for a in orbits))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    ans=run()
    assert ans==json.loads((Path(__file__).resolve().parents[1]/'evidence/tickets.json').read_text())
    print('PASS',ans['menus'],ans['constructions'])
