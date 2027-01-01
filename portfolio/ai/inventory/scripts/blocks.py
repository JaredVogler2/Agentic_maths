"""Exact checks for a walk without zero increments in the interior-kink proof.

X=1,-1 with probabilities 1/4,3/4. Take r=2, p/h=3/2, theta=1/2.
All growing powers and comparisons below use integers.
"""
from fractions import Fraction as F
from itertools import product
import json


def w(b):
    return 2*b-F(1,7) if b else F(5,7)


def poisson(b):
    return b-F(15,28)+(-1)**b*F(1,14)


def check_base():
    # Stationary mass at zero is 2/3, mean is 1/2, mean parity is 1/2.
    bar=2*F(1,2)-F(1,7)+F(2,3)*F(6,7)
    assert bar==F(10,7)
    assert F(1,2)-F(15,28)+F(1,2)*F(1,14)==0
    assert (F(3,2)-bar)/2==F(1,28) < F(3,32)*F(2,3)
    checks=0
    for theta,const in ((0,-1),(F(1,2),-F(1,7)),(1,1)):
        def expected(b):
            return 2*b+const if b else F(3+const,4)
        mean=1+const+F(2,3)*(expected(0)-const)
        assert mean=={0:1,F(1,2):bar,1:2}[theta]
        for b in range(2049):
            assert expected(b)==sum(
                prob*(theta if b+x==0 else int(b+x>0))*(1+expected(max(0,b+x)))
                for x,prob in ((-1,F(3,4)),(1,F(1,4))))
            if theta==F(1,2):
                assert w(b)==expected(b)
                assert poisson(b)+(3*poisson(max(0,b-1))+poisson(b+1))/4==w(b)-bar
            checks+=1
    return checks


def step(v):
    # 4 P on the half line, losing one upper boundary point each step.
    return [3*v[max(i-1,0)]+v[i+1] for i in range(len(v)-1)]


def exact_blocks(maxlead=1024):
    # Use a fixed initial test range B = maxlead/2. Track power numerators.
    n=maxlead//2+maxlead+5
    g=[int(28*poisson(b)) for b in range(n)]
    W=[int(28*w(b)) for b in range(n)]
    Z=[1]+[0]*(n-1)
    rows=[]
    failures=[]
    direct_violations=0
    sum_above=checks=0
    for L in range(1,maxlead+1):
        g=step(g)
        W=step(W)
        scale=4**L
        denom=224*scale
        if L>=2:
            # F_L in denominator 224*4**L and tau*P^(L-1)1_0.
            raw=[8*(scale-v) for v in g]
            low=[min(max(u,0),84*v) for u,v in zip(raw,Z)]
            # Exact residual of P^L w + (I+P)f - p/h in denominator 4*denom.
            residual=[4*(8*w0+f0-3*denom//2)+Pf0
                      for w0,f0,Pf0 in zip(W,low,step(low))]
            raw_residual=[4*(8*w0+u-3*denom//2)+Pu
                          for w0,u,Pu in zip(W,raw,step(raw))]
            assert not any(raw_residual)
            # Constant f=alpha over the whole state space does not in general cancel.
            direct=8*W[0]+16*scale-3*denom//2
            assert direct<0
            direct_violations+=1
            stop=L//4+1
            checks+=len(residual)
            if any(residual[:stop]):
                failures.append(L)
            sum_above+=sum(bool(v) for v in residual[stop:])
            if L>=256:
                assert not any(residual[:stop])
            if L in (2,4,8,16,32,64,128,256,512,1024):
                rows.append(dict(lead=L,cutoff=L//4,
                                 first_state_with_nonzero_residual=next(
                                     (i for i,v in enumerate(residual) if v),None),
                                 lower_state_coefficients_canceled=not any(residual[:stop])))
        Z=step(Z)
    return dict(maxlead=maxlead,exact_state_lead_checks=checks,
                last_failure_at_floor_L_over_4=max(failures,default=None),
                constant_alpha_errors_at_state_zero=direct_violations,
                nonzero_above_cutoff=sum_above,rows=rows)


def ties():
    # Doubled inventories and deviations. Each block is +1^d followed by -d.
    # A reference chain from zero ties at the last update. Comparison starts
    # from arbitrary nonnegative inventory; in doubled units, no rounding.
    checks=0
    for d in range(1,5):
        for start in (0,1,4,9):
            for dev in product((-4,-2,-1,0,1,2,4),repeat=d+1):
                inventory=start
                for x,delta in zip((1,)*d,dev):
                    inventory=max(0,inventory+2*x+delta)
                change=inventory-2*d+dev[-1]
                assert change>=sum(dev)
                for theta_fourths in range(5):
                    remainder=4*max(0,change)-theta_fourths*change
                    assert remainder>=(4-theta_fourths)*max(0,sum(dev))
                    checks+=1
    return checks


def clipped():
    # Demand 1 or 3. p/h=3/2, k=2. Doubled orders.
    checks=0
    for pairs in product(tuple(product((0,1,6,12,13,19),(2,6))),repeat=5):
        old=new=old_cost=new_cost=0
        for order,demand in pairs:
            excess=old+order-demand
            old=max(0,excess)
            old_cost+=2*old+3*max(0,-excess)
            excess=new+min(12,order)-demand
            new=max(0,excess)
            new_cost+=2*new+3*max(0,-excess)
            assert old_cost>=new_cost
            checks+=1
    return checks


def run():
    return dict(base_checks=check_base(),powers=exact_blocks(),
                pathwise_tie_checks=ties(),finite_horizon_clips=clipped())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep verification active.")
    print(json.dumps(run(), indent=2, sort_keys=True))
