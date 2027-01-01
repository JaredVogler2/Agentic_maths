"""Independent finite-state and binomial checks of the synchronized transient."""
from collections import defaultdict
from itertools import product,groupby
from math import comb,fsum,erf,sqrt,log
from fractions import Fraction as F
from functools import lru_cache
import json


def fluid():
    """Compare direct cohort sorting with the alternating solution."""
    from .model import Model,Cut,serve_cohorts
    tests=0
    for p,p2 in product((F(3,4),F(4,5),F(9,10),F(19,20),F(99,100),F(1)),repeat=2):
        if p2<p:
            continue
        q=Model((F(1,5),F(4,5)),(p,p2),F(7,10),(1,2))
        cut=Cut(q)
        assert cut.G==(1,0) and cut.H==(1,1) and cut.interior
        assert cut.mu[0]==F(1,5)/(1+p)
        hist=[[v] for v in q.gamma]
        for t in range(64):
            action,hist=serve_cohorts(q,hist)
            assert action[0]==cut.mu[0]*(1-(-p)**t)
            tests+=1
    return tests


def grouped_schedule(state,p,r):
    """Serve seven of ten users after collapsing identity within each age."""
    row=[]
    for k in range(2):
        for age,rep in groupby(state[k]):
            # Scores scaled by 16. Break ties in favor of class zero.
            score=(1+k)*age*(16+(p,r)[k]*(age-1))
            row.append((score,-k,age,len(list(rep))))
    remaining=7
    groups=[]
    for _,minus,d,n in sorted(row,reverse=True):
        take=min(remaining,n)
        groups.append((-minus,d,n,take))
        remaining-=take
    return groups


@lru_cache(maxsize=80)
def amounts(n,p):
    return [(k,comb(n,k)*p**k*(8-p)**(n-k)) for k in range(n+1) if k==n or p<8]


def finite(p,r,horizon):
    law={((1,1),(1,)*8):1}
    hist=branches=0
    tv=[]
    den=1
    for t in range(horizon+1):
        hist+=len(law)
        count=[0]*3
        step=defaultdict(int)
        for state,mass in law.items():
            groups=grouped_schedule(state,p,r)
            count[sum(h for k,d,n,h in groups if k==0)]+=mass
            if t==horizon:
                continue
            choices=[amounts(h,(p,r)[k]) for k,d,n,h in groups]
            for v in product(*choices):
                nxt=[[],[]]
                weight=mass
                for (k,d,n,h),(wins,w) in zip(groups,v):
                    nxt[k].extend([1]*wins+[d+1]*(n-wins))
                    weight*=w
                step[tuple(tuple(sorted(x)) for x in nxt)]+=weight
                branches+=1
        assert sum(count)==den
        b=(1-(-F(p,8))**t)/(1+F(p,8))
        dist=sum(abs(F(v,den)-comb(2,j)*b**j*(1-b)**(2-j))
                 for j,v in enumerate(count))/2
        assert dist<=F(1,2) and (p<8 or dist==0)
        tv.append(dist)
        law=step
        den*=8**7
    return hist,branches,tv


def binomial(n,p):
    """Build a normalized distribution from its mode, avoiding huge coefficients."""
    if p<=0:
        return [1]+[0]*n
    if p>=1:
        return [0]*n+[1]
    k=int((n+1)*p)
    v=[0.]*(n+1)
    v[k]=1.
    for i in range(k,0,-1):
        v[i-1]=v[i]*(i/(n-i+1))*((1-p)/p)
    for i in range(k,n):
        v[i+1]=v[i]*((n-i)/(i+1))*(p/(1-p))
    total=fsum(v)
    return [z/total for z in v]


def distance(n,p,t):
    m=n//5
    a=binomial(m,(1-(-p)**t)/(1+p))
    b=binomial(m,1/(1+p))
    value=fsum(abs(u-v) for u,v in zip(a,b))/2
    z=extreme=0.
    for u,v in zip(a,b):
        z+=u-v
        extreme=max(extreme,abs(z))
    assert abs(value-extreme)<1.e-11
    return value


def audit():
    checks=fluid()
    n=z=cases=positive=0
    largest=F(0)
    for p,r in ((6,6),(6,7),(7,7),(7,8),(8,8)):
        states,trials,tv=finite(p,r,4)
        n+=states
        z+=trials
        cases+=len(tv)
        positive+=sum(x>0 for x in tv)
        largest=max(largest,max(tv))
    assert 0<largest<F(1,2)
    overload=0
    for n10 in range(1,31):
        size=7*n10
        for q in (F(0),F(1,4),F(1,8),F(1,16)):
            exact=sum((j-4*n10)*comb(size,j)*q**j*(1-q)**(size-j)
                      for j in range(4*n10+1,size+1))
            assert exact<=q*F(1,2)**n10
            overload+=1
    p=.95
    visible={}
    for N in (100,1000,10000,100000):
        t=round(log((N/5)/p)/(-2*log(p)))
        exact=distance(N,p,t)
        profile=erf(sqrt((N/5)/p)*p**t/sqrt(8))
        visible[str(N)]=[t,round(exact,7),round(profile,7)]
        assert abs(exact-profile)<.03
    return dict(fluid_steps=checks,finite_states=n,age_transitions=z,
                finite_slot_laws=cases,visible_difference=positive,
                max_tv=str(largest),overload_bounds=overload,profile=visible)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run without -O")
    print(json.dumps(audit(),sort_keys=True,indent=2))
