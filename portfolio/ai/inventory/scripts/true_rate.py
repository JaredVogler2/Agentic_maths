"""Offline checks for the gap between constant and adaptive ordering.

All branch probabilities, costs and thresholds are compared as scaled integers.
Only the standard library is required. Counterfactual order decisions in the
dynamic program are chosen before the demand, using the pipeline as state.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json


def fixed_thresholds(max_lead=64):
    """Bracket the exact marginal survival values, then compute f_L.

    Iterating with a killed chain for future survival and a reflected chain
    for the lead-time forecast are two distinct operations. We keep lower
    and upper arrays with denominator 37*40**steps. The two starting arrays
    are zero and the linear supersolution from the fixed-law proof.
    """
    duration = 2*max_lead
    grid = 64*(max_lead+1)+2 + duration + max_lead
    lower = [0]*(grid+1)
    upper = list(range(1,grid+2))
    den = 37
    for _ in range(duration):
        def survive(a):
            # First step must leave strictly positive stock. In particular
            # the zero increment kills the process if initial stock is zero.
            d = den
            return [a[1]+d]+[a[b+1]+a[b]+2*d+
                    (38*(d+a[b-64]) if b>64 else 0) for b in range(1,len(a)-1)]
        lower,upper = survive(lower),survive(upper)
        den *= 40
    assert all(0<=x<=y and y*37<=(b+1)*den
               for b,(x,y) in enumerate(zip(lower,upper)))

    # In parallel, survival without any *strictly negative* prefix tests the
    # event b+S_L >= B_L^0. Here a visit to zero is allowed.
    no_negative = [den]*len(upper)
    results,thresholds,bridges = [],[],0
    for lead in range(1,max_lead+1):
        def reflect(a):
            return [a[b+1]+a[b]+38*a[max(0,b-64)] for b in range(len(a)-1)]
        lower,upper = reflect(lower),reflect(upper)
        no_negative = [no_negative[b+1]+no_negative[b]+
                       (38*no_negative[b-64] if b>=64 else 0)
                       for b in range(len(no_negative)-1)]
        den *= 40
        # The exact cutoff is certified by strictly separated bounds.
        b0 = next(b for b,x in enumerate(lower) if 25*x>den)
        assert 0 < b0 <= 64*lead+1 and 25*upper[b0-1]<=den
        assert all(x<=y for a in (lower,upper) for x,y in zip(a,a[1:]))
        thresholds.append(b0)
        for b in range(max(0,b0-16),min(len(lower)-65,b0+17)):
            assert lower[b+65]-upper[b] >= no_negative[b]
            bridges += 1
        if lead in (1,2,3,4,8,16,32,64,128,max_lead):
            results.append(dict(lead=lead,b=b0))
    return dict(thresholds=thresholds,leads=len(thresholds),first_b=thresholds[0],last_b=thresholds[-1],
                killed_steps=duration,nonnegative_prefix_checks=bridges,
                selected=results)


# Alternative law with a closed-form survival function. Order 2, h=4, p=1.
# D in {1,2,3}, weights (1,3,8)/12. Thus rho=1/8 and c=7/12.
LAW = ((1,1),(2,3),(3,8))


def seven_u(b):
    # Starting at b>=1, the first nonpositive visit hits zero exactly.
    # Its expected duration is b/c. At zero the survival includes only
    # an initial +1 increment followed by the remaining run from one.
    assert b>=0
    return 1 if b==0 else 12*b-7


def exact_values(cap,lead):
    # All arrays share the denominator scale. Division below is exact.
    scale = 49*12**lead
    values = [[seven_u(b)*(scale//7) for b in range(cap+lead+1)]]
    for _ in range(lead):
        a=values[-1]
        raw=[a[b+1]+3*a[b]+8*a[max(0,b-1)] for b in range(len(a)-1)]
        assert all(x%12==0 for x in raw)
        values.append([x//12 for x in raw])
    return scale,values


def simple_law():
    rho=F(1,8)
    c=F(7,12)
    assert sum(w*rho**(d-2) for d,w in LAW)==12
    # u(b)=b/c-1 except for b=0, where a correction of 8/7 is needed.
    mean_u=rho/(1-rho)/c-1+(1-rho)*F(8,7)
    assert mean_u==F(12,49)<F(1,4)<F(1,3)
    for b in range(500):
        rhs=sum(w*(7+seven_u(b+2-d)) for d,w in LAW if b+2-d>0)
        assert rhs==12*seven_u(b)
        assert seven_u(b+2)>=seven_u(b)+7
    scale=7
    a=[seven_u(i) for i in range(1026)]
    selected=[]
    thresholds=[]
    for lead in range(1,513):
        a=[a[b+1]+3*a[b]+8*a[max(0,b-1)] for b in range(len(a)-1)]
        scale*=12
        b0=next(b for b,x in enumerate(a) if 4*x>scale)
        thresholds.append(b0)
        assert 0<b0<=lead+1 and 4*a[b0-1]<=scale<4*a[b0]
        if lead in (1,2,3,4,8,16,32,64,128,256,512):
            selected.append(dict(lead=lead,b=b0))
    return dict(thresholds=thresholds,leads=512,selected=selected,recurrence_checks=500,
                mean_marginal=str(mean_u))


def dynamic_check(lead,n=8):
    """Find the least slack over every adaptive rule on a finite action grid.

    Quantities j and q are doubled to include half-unit decisions. The
    baseline b is in units. We include both endpoint potentials. For a new
    action we subtract its conditional forecast charge at placement, using
    f_L(b). Arrivals already in the pipeline use shorter forecasts. The
    countercheck replaces f_L by an unconditional mean for new decisions.
    """
    options=(0,2,4,5,8)  # doubled
    scale,v=exact_values(n+10,lead)

    def charge(i,b,q,wrong=False):
        # Doubled conditional charge (h beta-p)Delta+ + (p-h f_i)Delta-.
        f = 12*(scale//49) if wrong else v[i][b]
        return (scale//3)*max(q-4,0)+(scale-4*f)*max(4-q,0)

    @lru_cache(None)
    def least(t,j,b,pipe,wrong):
        # At t remaining slots the objective has denominator 2*scale*12**t.
        if t==0:
            return -4*v[0][b]*max(2*b-j,0)
        q=pipe[0]
        def choose(next_q):
            score=0
            tail=pipe[1:]+(next_q,)
            for d,w in LAW:
                j1,b1=max(0,j+q-2*d),max(0,b+2-d)
                stage=(4*(j1-2*b1)-(q-4))*scale
                score+=w*(stage*12**(t-1)+least(t-1,j1,b1,tail,wrong))
            if t>lead:
                score-=12**t*charge(lead,b,next_q,wrong)
            return score
        return min(choose(x) for x in (options if t>lead else (4,)))

    count=zero=0
    for b,j,pipe in product((0,1,4),(0,1,2,6,8),product((0,4,5),repeat=lead)):
        terminal=4*v[0][b]*max(2*b-j,0)
        prefix=sum(charge(i,b,q) for i,q in enumerate(pipe))
        slack=least(n,j,b,pipe,False)+12**n*(terminal-prefix)
        assert slack>=0
        count+=1
        zero+=slack==0
    start=(4,)*lead
    assert least(n,0,0,start,False)==0
    bad=F(least(n,0,0,start,True),2*scale*12**n)
    assert bad<0
    states=least.cache_info().currsize
    least.cache_clear()
    return dict(lead=lead,periods=n,initial_states=count,zero_slack=zero,
                action_values=len(options),dp_states=states,
                wrong_forecast_minimum=str(bad))


def threshold_policy(lead,n=20):
    """Replay a lockout policy from the first active arrival on all branches.

    Exact weighted state aggregation includes pending orders, cooldown,
    baseline stock and actual stock. The cutoff is independent of the replay.
    """
    scale,v=exact_values(lead+5,lead)
    b0=next(i for i,x in enumerate(v[lead]) if 4*x>scale)
    threshold=b0+2
    # An independent two-phase recursion computes the immediate reward
    # credited to one reduction, truncating the survival sum after L slots.
    arr=[0]*(threshold+2*lead+1)
    for t in range(lead):
        arr=[sum(w*(12**t+arr[b+2-d]) for d,w in LAW if b+2-d>0)
             for b in range(len(arr)-1)]
    for _ in range(lead):
        arr=[sum(w*arr[max(0,b+2-d)] for d,w in LAW) for b in range(len(arr)-1)]
    credit=F(arr[threshold],12**(2*lead))
    assert 4*credit>1

    dist={(0,0,0,(2,)*lead):1}
    saved=placed=mature=received=high=benefit=states=0
    for t in range(n):
        nxt=defaultdict(int)
        states+=len(dist)
        saved*=12
        placed*=12
        mature*=12
        received*=12
        high*=12
        benefit*=12
        for (b,j,lock,pipe),mass in dist.items():
            assert 0<=j<=b
            trigger=j>=threshold and lock==0
            order=1 if trigger else 2
            high+=12*mass*(b>=threshold)
            placed+=12*mass*trigger
            mature+=12*mass*(trigger and t+2*lead<=n)
            received+=12*mass*(2-pipe[0])
            next_lock=2*lead if trigger else max(lock-1,0)
            for d,w in LAW:
                x,y=b+2-d,j+pipe[0]-d
                b1,j1=max(0,x),max(0,y)
                saved+=mass*w*(b1-j1)
                benefit+=mass*w*(4*(b1-j1)+max(-x,0)-max(-y,0))
                nxt[b1,j1,next_lock,pipe[1:]+(order,)]+=mass*w
        dist=nxt
        assert sum(dist.values())==12**(t+1)
    final=sum((b-j)*mass for (b,j,_,_),mass in dist.items())
    assert benefit==4*saved-received+final and benefit>0
    assert saved>=mature*credit>0
    assert high<=saved+(2*lead+1)*placed and high>=placed
    return dict(lead=lead,slots=n,cutoff=b0,trigger_at=threshold,
                future_stock_credit=str(credit),visited_states=states,
                cumulative_expected_improvement=str(F(benefit,12**n)))


def run():
    return dict(fixed=fixed_thresholds(),alternative=simple_law(),
                dynamic=[dynamic_check(L) for L in (1,2,3)],
                replay=[threshold_policy(L) for L in (1,2,3,4,5,6)])


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O to keep assertions active.")
    print(json.dumps(run(),indent=2,sort_keys=True))
