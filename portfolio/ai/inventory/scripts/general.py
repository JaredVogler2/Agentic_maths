"""Exact checks of a nonlattice unbounded example and expected order clipping."""
from fractions import Fraction as F
from collections import defaultdict
from functools import lru_cache
import json


def sign(a,b):
    """Sign of a-b*sqrt(2), for nonnegative integer b."""
    if a<0:
        return -1
    d=a*a-2*b*b
    return (d>0)-(d<0)


def prices(N=40):
    # X=1,-1,-sqrt(2) with masses 1/8,3/8,1/4.
    # Each further X=-j for j>=2 has mass 1/2^(j+1).
    # S=a-b*sqrt(2). Any negative jump greater than N in magnitude
    # precludes a nonnegative sum by horizon N.
    D=1<<(N+1)
    assert D//8+3*D//8+D//4+sum(D>>(j+1) for j in range(2,N+1))+1==D
    inc=[(1,0,D//8),(-1,0,3*D//8),(0,1,D//4)]
    inc.extend((-j,0,D>>(j+1)) for j in range(2,N+1))
    states={(0,0):1}
    left=right=F(0)
    visits=0
    for step in range(1,N+1):
        mass=defaultdict(int)
        for (a,b),p in states.items():
            for i,j,z in inc:
                if sign(a+i+N-step,b+j)>=0:
                    mass[a+i,b+j]+=p*z
        states=mass
        visits+=len(mass)
        p=sum(w for (a,b),w in mass.items() if sign(a,b)>0)
        left+=F(p,D**step)
        right+=F(p+mass.get((0,0),0),D**step)
    # E 2^X < 1/4+3/16+1/8+1/24. The last term sums all j>=2.
    psi=F(29,48)
    err=psi**(N+1)/(1-psi)
    assert left+err<F(1,4)<right
    assert F(7,8)+F(3,56)+F(1,28)+F(1,8*49)/(1-F(1,14))<1
    # At t=8 the positive atom alone contributes 1.
    def exact_interval(x):
        return [int(x*10**9),1+int((x+err)*10**9)]
    return dict(steps=N,visits=visits,
                left_billionths=exact_interval(left),
                right_billionths=exact_interval(right),
                error_upper_numerator=1+int(err*10**12),error_denominator=10**12,
                exponential_root_large_bracket=[7,8])


def clipping(M=9,horizon=5):
    # Demand support 0,1,..., P(D=i)=3^i/4^(i+1). The check allows
    # every new decision to see all previous demands and inventories.
    # For D >= original opening stock the path difference and both next
    # states are constant. Summing this tail gives an exact finite recursion.
    p_good=sum((t+1)*F(3**t,4**(t+2)) for t in range(M+1))
    actions=(0,1,max(1,M-1),M,M+1,M+3,2*M+4)
    cutoff=horizon*max(actions)
    D=4**cutoff
    weights=[3**i*4**(cutoff-i-1) for i in range(cutoff)]
    tails=[3**i*4**(cutoff-i) for i in range(cutoff+1)]
    assert all(sum(weights[:i])+tails[i]==D for i in range(cutoff+1))

    @lru_cache(None)
    def optimum(t,old,new):
        if t==0:
            return 0
        scale=D**(t-1)
        cost=[]
        for order in actions:
            a=old+order
            b=new+min(order,M)
            assert 0<=b<=a<=cutoff
            value=tails[a]*(3*(b-a)*scale+optimum(t-1,0,0))
            for demand in range(a):
                u=a-demand
                v=max(0,b-demand)
                delta=2*(u-v)-3*max(0,demand-b)
                value+=weights[demand]*(scale*delta+optimum(t-1,u,v))
            cost.append(value)
        return min(cost)

    values=[]
    for t in range(1,horizon+1):
        value=F(optimum(t,0,0),D**t)
        values.append(str(value))
        if p_good>=F(3,4):
            assert value==0
        else:
            assert M==1 and value<0
    return dict(cap=M,good_chance=str(p_good),horizon=horizon,
                states=optimum.cache_info().currsize,minimum_expected_cost_difference=values)


def run():
    return dict(example=prices(),safe=clipping(),too_small=clipping(1))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(run(), indent=2, sort_keys=True))
