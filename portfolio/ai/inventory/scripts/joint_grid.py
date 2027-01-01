"""Exact path checks for the joint order-grid argument, Python >=3.10."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb
from pathlib import Path
import json


def history(L,g,T,kind,paths):
    s0 = T-1
    classes = defaultdict(Counter)
    clears = 0
    counts = [0,0,0,0]
    for D in paths:
        arrived = [0]*(T+L)
        w = 0
        code = seen = 0
        position = []
        units = []
        readings = []
        harmful = overflow = zero = 0
        for t in range(T):
            w += arrived[t]
            units.append(min(g,w))
            units_held=w+sum(arrived[t+1:t+L])
            # Adversarial rules include occasional positions above capacity.
            if kind==0:
                q = int(units_held<g)
            elif kind==1:
                q = (code+3*seen+t*t+units_held+1)%(g+2)
            else:
                q = max(g-units_held,0) if (t+code)%3 else 0
            if t>=T-L:
                q=0
            arrived[t+L]=q
            position.append(units_held+q)
            if t<T-L:
                overflow+=int(position[-1]>g)
            harmful+=int(w>g)
            if t<s0:
                readings.append(D[t] if w else -1)
                if 0<t and arrived[t]==0:
                    zero+=1
            if w:
                seen+=1
                code=2*code+D[t]
            w=max(0,w-g*D[t])
        h=readings.count(-1)
        key=(tuple(readings),D[s0:])
        concealed=sum(D[i] for i,z in enumerate(readings) if z==-1)
        classes[key][concealed]+=1
        after=sum(D[t-1] for t in range(1,s0) if not arrived[t])
        assert after<=h+harmful
        counts[0]+=after
        counts[1]+=harmful
        for k in range(1,5):
            hits=sum(position[t]>g-k and not any(D[t:t+k])
                     for t in range(s0-k-L))
            assert hits<=k*zero+overflow
            counts[2]+=hits
            counts[3]+=1
        # Exact pathwise position decomposition into stock and sales.
        stock=0
        for t in range(T):
            stock+=arrived[t]
            if t>=L:
                assert position[t-L]==stock+sum(D[j]*units[j] for j in range(t-L,t))
                clears+=1
            stock=max(0,stock-g*D[t])
    # Conditional on early readings and even the entire later demand string,
    # the hidden outcomes are unconstrained Bernoulli trials. Check every count.
    for (obs,_),v in classes.items():
        h=obs.count(-1)
        assert v=={j:comb(h,j) for j in range(h+1)}
    return dict(classes=len(classes),positions=clears,zero_after_unit=counts[0],
                overflow_dates=counts[1],qualifying_runs=counts[2],run_tests=counts[3])


def quota(L,k,T,paths):
    # alpha = 1/2 and g = 2^k, with an empty main account to stress the reserve.
    g=1<<k
    R=L+k
    assert R<=g
    rows=[]
    table=[]
    for D in paths:
        arrivals=[0]*(T+L)
        y=0
        reads=0
        runs=0
        for t in range(T):
            y+=arrivals[t]
            arrivals[t+L]=int(y+sum(arrivals[t+1:t+L])<R)
            if t>=L:
                run=t>=L+k and not any(D[t-L-k:t-L])
                runs+=int(run)
                assert y>0 or run
            reads+=int(y>0)
            if D[t]:
                y=0
        assert T-reads<=L+runs
        request=max(0,(g-4)*T//g-L)
        gap=max(0,request-reads)
        assert gap<=max(0,Q(g*runs-4*T,g))
        table.append((sum(D),runs,gap))
    for a in (9,11):
        r=Q(a,20)
        t=1-r
        count=T-L-k
        mean=count*t**k
        var=count*t**k*(1-t**k)+2*sum(
            (count-j)*(t**(k+j)-t**(2*k)) for j in range(1,min(k,count)))
        s1=s2=lost=0
        for m,runs,gap in table:
            mass=a**m*(20-a)**(T-m)
            s1+=mass*runs
            s2+=mass*runs*runs
            lost+=mass*gap
        assert Q(s1,20**T)==mean
        assert Q(s2,20**T)-mean**2==var
        assert mean<=Q(2*T,g)
        assert Q(lost,20**T)<=var/(Q(4*T,g)-mean)
        rows.append(dict(L=L,g=g,r=str(r),mean=str(mean),variance=str(var),
                         deficit=str(Q(lost,20**T))))
    return rows


def long_quota(L,k,T,a):
    """Exact mass recurrence at horizons with a nonzero shortage probability."""
    b=20
    g=1<<k
    R=L+k
    target=max(0,(g-4)*T//g-L)
    masses={((0,)*L,0):1}
    visited=0
    for _ in range(T):
        nxt=defaultdict(int)
        visited+=len(masses)
        for (state,read),num in masses.items():
            w=state[0]
            n=read+int(w>0)
            arrivals=state[1:]+(int(sum(state)<R),)
            nxt[(arrivals,n)]+=a*num
            carry=(w+arrivals[0],)+arrivals[1:]
            nxt[(carry,n)]+=(b-a)*num
        masses=nxt
    assert sum(masses.values())==b**T
    deficit=Q(sum(max(0,target-read)*m for (_,read),m in masses.items()),b**T)
    t=1-Q(a,b)
    n=T-L-k
    mean=n*t**k
    variance=n*t**k*(1-t**k)+2*sum(
        (n-j)*(t**(k+j)-t**(2*k)) for j in range(1,min(k,n)))
    assert mean<=Q(2*T,g)
    bound=variance/(Q(4*T,g)-mean)
    assert 0<deficit<=bound
    return dict(g=g,L=L,T=T,r=str(Q(a,b)),states=visited,
                deficit=str(deficit),bound=str(bound))


def late_test(d,j,h):
    """Bayes error with m future readings and h concealed early outcomes.

    Symmetric local alternatives N=d^2, alpha=1/2, x=1.
    The observed early imbalance is j more ones than zeros.
    """
    a,b=d-1,d+1
    def error(m):
        total=sum(comb(m,k)*min(b**(k+j)*a**(m-k),a**(k+j)*b**(m-k))
                  for k in range(m+1))
        return Q(total,(a**j+b**j)*(a+b)**m)
    N=d*d
    m=N//4
    extra=error(m)-error(m+h)
    assert extra>=0
    if h==1:
        # A single extra observation need not change the optimal error.
        assert (extra==0)==bool((m+j)%2)
    else:
        assert extra>0
    return N*extra/h


def late_checks():
    rows=[]
    for d in (8,12,16,24,32):
        N=d*d
        trials=[]
        tied=0
        for j in range(d//2+1):
            for h in sorted({1,2,4,d,N//8}):
                v=late_test(d,j,h)
                if h==1:
                    tied+=int(v==0)
                else:
                    trials.append(v)
        rows.append(dict(N=N,tests=len(trials)+d//2+1,ties_h1=tied,
                         h2_or_larger_min_scaled_floor_e6=int(min(trials)*10**6),
                         h2_or_larger_max_scaled_floor_e6=int(max(trials)*10**6)))
    return rows


def run():
    T=11
    paths=list(product((0,1),repeat=T))
    totals=Counter()
    jobs=0
    for L,g,kind in product((1,2,3),(1,2,4),range(3)):
        totals.update(history(L,g,T,kind,paths))
        jobs+=1
    reserve=[]
    for L,k in product((1,2,3),(3,4,5)):
        reserve.extend(quota(L,k,T,paths))
    long=[long_quota(L,k,T0,a) for L in (1,3)
          for k,T0 in ((6,64),(8,128),(10,160)) for a in (10,11)]
    return dict(late=late_checks(),horizon=T,history_models=jobs,history_paths=jobs*len(paths),long=long,
                history_totals=dict(totals),weighted_quota_paths=len(reserve)*len(paths),
                reserve=reserve)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base=Path(__file__).resolve().parents[1]/'evidence'
    assert run()==json.loads((base/"joint_grid.json").read_text())
    print("PASS hidden outcome classes, run counts, reading deficits and late tests")
