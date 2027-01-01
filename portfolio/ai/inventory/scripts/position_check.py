"""Finite falsification tests for POSITION.md. Only the Python standard library is needed.

Demand in half-unit ticks has support 0,1,6 with probabilities 1/4,1/2,1/4.
Check both forecast representations and use exact arithmetic throughout.
"""
from fractions import Fraction as R
from functools import lru_cache
from itertools import product
from math import lcm,prod
from random import Random
import json

D=(0,1,6)
W={0:1,1:2,6:1}
MEAN=2


def suffix(y):
    s=best=0
    for x in reversed(y):
        s+=x
        best=max(best,s)
    return best


def check(L,rng):
    law=[(ds,prod(W[d] for d in ds)) for ds in product(D,repeat=L)]

    @lru_cache(maxsize=8192)
    def F(s):
        unit=lcm(*(x.denominator for x in s))
        vals=[int(unit*x) for x in s]
        total=0
        for ds,mass in law:
            carry=0
            for x,d in zip(vals,ds):
                carry=max(0,carry+x-unit*d)
            total+=mass*carry
        return R(total,4**L*unit)

    def move(s,d,z):
        tmp=list(s[1:]) + [z]
        tmp[0]+=max(s[0]-d,0)
        return tuple(tmp)

    def path(s,U,ds):
        score=R(0)
        for d in ds:
            h=F(s)
            score+=h
            s=move(s,d,U-h)
        return score

    def joint(a,b,t):
        return tuple(x*t+y*(1-t) for x,y in zip(a,b))

    small=0
    strings=0
    for _ in range(120):
        a,b=(tuple(R(rng.randrange(-9,12),4) for _ in range(L)) for _ in range(2))
        t=R(rng.randrange(1,8),8)
        u,v=R(rng.randrange(-4,11),2),R(rng.randrange(-4,11),2)
        ds=tuple(rng.choice(D) for _ in range(6))
        z=R(rng.randrange(-6,8),2)
        for d in D:
            assert F(move(a,d,z))<=F(a)+max(0,z)
        for dd,mass in law:
            carry=0
            for x,d in zip(a,dd):
                carry=max(0,carry+x-d)
            assert carry==suffix([x-d for x,d in zip(a,dd)])
            small+=1
        first=path(a,u,ds)
        compare=path(b,u,ds)
        sec=path(b,v,ds)
        mid=path(joint(a,b,t),t*u+(1-t)*v,ds)
        assert mid<=t*first+(1-t)*sec
        assert first-compare<=suffix([x-y for x,y in zip(a,b)])
        assert compare-first<=suffix([y-x for x,y in zip(a,b)])
        assert 0<=path(a,u+t,ds)-first<=len(ds)*t
        strings+=1

    @lru_cache(maxsize=50000)
    def flow(s,U,n,method):
        if n==1:
            return F(s)
        z=U-F(s)
        if method=="lottery":
            a=z//1
            choices=[(a,1-(z-a)),(a+1,z-a)]
        else:
            choices=[(z,1)]
        out=F(s)
        for order,r in choices:
            if not r:
                continue
            for d in D:
                nxt=move(s,d,order)
                if method=="floor":
                    nxt=tuple(x//1 for x in nxt)
                    assert F(nxt)<=U and min(nxt)>=0
                if method=="lottery":
                    assert F(nxt)<=U+1 and min(nxt)>=-1
                out+=W[d]*r*flow(nxt,U,n-1,method)/4
        return out

    depth=6
    cases=[]
    zero=(0,)*L
    for U in (1,2,3,6):
        G=lambda n: flow(zero,U,n,"exact")
        for i in range(1,depth):
            assert 0<=G(depth)-G(i)-G(depth-i)<=U+L*MEAN
        # Use a second initial condition to ensure active coordinates.
        start=tuple([U]+[0]*(L-1))
        for s in (zero,start):
            true=flow(s,U,depth,"exact")
            floor=flow(s,U,depth,"floor")
            high=flow(s,U,depth,"lottery")
            assert G(depth)<=true<=G(depth)+U+L*MEAN
            assert 0<=true-floor<=2*depth
            assert 0<=high-true<=R(depth,4)
            cases.append((true-floor,high-true))
    # Test the simultaneous one-coordinate change used in the tuning
    # argument, and independently replay the realized-cost identity.
    paired=realized=0
    for _ in range(25):
        n=9
        ds=[rng.choice(D) for _ in range(n+L)]
        point=rng.randrange(n-1)
        low,high=list(ds),list(ds)
        low[point],high[point]=0,6
        changes=[]
        for U in (R(1,2),R(5,2),R(7),R(12)):
            delta=path(zero,U,low[:n])-path(zero,U,high[:n])
            assert 0<=delta<=U+L*MEAN
            changes.append(delta)
            pipeline=[0]*L
            carry=total=forecast=error=0
            for t,d in enumerate(ds):
                if t==L:
                    initial=carry
                x=carry+pipeline[t]
                if t<n:
                    f=F((x,*pipeline[t+1:t+L]))
                    forecast+=f
                    pipeline.append(U-f)
                carry=max(0,x-d)
                if t>=L:
                    total+=carry+5*max(0,d-x)
                    error+=x-U
            rhs=n*5*(MEAN-U)+6*forecast+error+5*(sum(ds[L:])-n*MEAN)
            rhs+=6*(carry-initial)
            assert total==rhs
            realized+=1
        for a,b in product(changes,changes):
            assert abs(a-b)<=12+L*MEAN
            paired+=1
    flow.cache_clear()
    F.cache_clear()
    return dict(lead=L,terminal_strings=small,joint_paths=strings,
                shift_checks=strings*3,window_splits=(depth-1)*4,
                rounding_cases=len(cases),placements=depth,
                paired_changes=paired,realized_costs=realized,
                max_floor_gap_in_ticks=str(max(x for x,y in cases)),
                max_lottery_gap_in_ticks=str(max(y for x,y in cases)))


def run():
    seed=439811
    rng=Random(seed)
    return dict(seed=seed,results=[check(L,rng) for L in range(1,5)])


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(run(),indent=2))
