"""One-sided stationary slopes at U=5/2 for the three-point law.

Exact rational computations. Iterate a joint kernel on stock and its tangent.
A separate forward enumeration checks both sides, including exact hits.
"""
from bisect import bisect_right
from fractions import Fraction as F
import json

LOW,ONE,HIGH,TOP=F(1,2),F(1),F(3),F(7,2)
DEMAND=(F(0),LOW,HIGH)
WEIGHT=(1,2,1)
U=F(5,2)


def bounds(a,b,n=11):
    base=10**n
    assert 0<=a<=b
    def show(i):
        return str(i//base)+'.'+str(i%base).zfill(n)
    return [show((base*a)//1),show(-(-base*b//1))]


def region(x,side):
    # 4*g(x)=k*x-m. Branch 4*x'=a*x+b gives 4*v'=4+a*v.
    below=[int(x>d or (side>0 and x==d)) for d in DEMAND]
    k=sum(v*w for v,w in zip(below,WEIGHT))
    m=below[1]+3*below[2]
    # The high-demand atom contributes 3, and the middle one 2*(1/2).
    aff=[(4*v-k,10-int(4*d)*v+m) for v,d in zip(below,DEMAND)]
    return k,m,aff


def states(grid):
    return [(x+y)/2 for x,y in zip(grid,grid[1:])]+[LOW,HIGH]


def which(y,grid):
    if y==LOW:
        return len(grid)-1
    if y==HIGH:
        return len(grid)
    assert LOW<y<=TOP and y!=ONE
    return min(len(grid)-2,bisect_right(grid,y)-1)


def pull(n,side):
    # Four integers per cell represent A+B*x and C+D*v over one denominator.
    grid=[LOW,ONE,HIGH,TOP]
    values=[]
    for x in states(grid):
        k,m,_=region(x,side)
        values.append((-m,k,0,k))
    den=4
    steps=0
    for _ in range(n):
        cuts={LOW,ONE,HIGH,TOP}
        for r in grid:
            for y in [4*r-11,4*r-9,(11-4*r)/3]:
                if LOW<y<HIGH:
                    assert y==ONE or y.denominator%3==0
                    cuts.add(y)
        new=sorted(cuts)
        updated=[]
        for j,x in enumerate(states(new)):
            total=[0]*4
            for (a,b),w in zip(region(x,side)[2],WEIGHT):
                y=(a*x+b)/4
                index=which(y,grid)
                if j<len(new)-1:
                    for z in (new[j],new[j+1]):
                        dest=(a*z+b)/4
                        if index<len(grid)-1:
                            assert grid[index]<=dest<=grid[index+1]
                        else:
                            assert dest==y and y in (LOW,HIGH)
                A,B,C,D=values[index]
                total[0]+=w*(4*A+b*B)
                total[1]+=w*a*B
                total[2]+=4*w*(C+D)
                total[3]+=w*a*D
                steps+=1
            updated.append(tuple(total))
        grid,values=new,updated
        den*=16
    levels,slopes=[],[]
    for j,(x,(A,B,C,D)) in enumerate(zip(states(grid),values)):
        coords=(grid[j],grid[j+1]) if j<len(grid)-1 else (x,)
        for z in coords:
            levels.append((A+B*z)/den)
        # An input tangent at a tie is nonnegative. The uniform bound
        # follows by geometric contraction. Wider intervals are harmless.
        for v in ([0,4] if x in (LOW,HIGH) else [-4,4]):
            slopes.append(F(C+D*v,den))
    lo,hi=min(slopes),max(slopes)
    price=lo/(1-lo),hi/(1-hi)
    assert 0<lo<=hi<1
    if side<0:
        assert F('3.5925793418')<price[0]<=price[1]<F('3.5925793420')
    else:
        assert F('6.0247645130')<price[0]<=price[1]<F('6.0247645132')
    cost=(6*min(levels)-F(15,2),6*max(levels)-F(15,2))
    return dict(depth=n,intervals=len(grid)-1,atom_cells=2,pulls=steps,
                carry_slope=bounds(lo,hi,12),price=bounds(*price),cost_at_five=bounds(*cost))


def forward(depth):
    # Direct positive parts and small perturbations. Compare against the
    # tangent dynamics on all distinct forward states.
    def g(x):
        return sum(w*max(0,x-d) for w,d in zip(WEIGHT,DEMAND))/4
    tests=ties=0
    for side in (-1,1):
        tiny=side*F(1,1<<45)
        live={(U,F(1))}
        for _ in range(depth):
            nxt=set()
            for x,v in live:
                assert LOW<=x<=TOP and x!=1 and abs(v)<=4
                if x in (LOW,HIGH):
                    assert v>=0
                    ties+=1
                k,m,aff=region(x,side)
                h=g(x)
                pert=x+tiny*v
                hp=g(pert)
                assert 4*h==k*x-m and 4*(hp-h)==k*tiny*v
                for (a,b),d in zip(aff,DEMAND):
                    y=U+max(0,x-d)-h
                    z=U+tiny+max(0,pert-d)-hp
                    assert 4*y==a*x+b and 4*(z-y)==tiny*(4+a*v)
                    nxt.add((y,(z-y)/tiny))
                    tests+=1
            live=nxt
    return dict(periods=depth,distinct_transition_checks=tests,tie_states=ties)


def run():
    return dict(left=pull(43,-1),right=pull(43,1),forward=forward(10))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(run(),indent=2))
