"""Exact demand-law perturbation checks for Theorem 15. No random draws."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
import json

@lru_cache(None)
def law(a,b=None,r=F(1,2)):
    if b is None:return ((F(a),F(1)),)
    assert 0<r<1 and 0<=a<b
    return ((F(a),F(r)),(F(b),1-F(r)))

LAWS=(law(0),law(1),law(0,1,F(1,4)),law(0,1),
      law(F(1,2),F(3,2),F(3,4)),law(0,2,F(3,4)))
TARGETS=(F(0),F(1,2),F(1),F(5,4))
PRICES=((1,4),(2,1),(3,3))
LEADS=(1,2,3)
N=4


def mean(P):
    return sum(x*w for x,w in P)


@lru_cache(None)
def errors(P,Q):
    # Integrate the difference of cumulative functions on their support.
    z=sorted(set(x for x,w in P+Q))
    a=b=F(0)
    for left,right in zip(z,z[1:]):
        total=lambda t:sum(w for x,w in t if x<=left)
        gap=(right-left)*(total(Q)-total(P))
        a+=max(0,gap)
        b+=max(0,-gap)
    assert a-b==mean(P)-mean(Q)
    return a,b


@lru_cache(None)
def paths(P,n):
    if not n:return (((),F(1)),)
    return tuple((prefix+(z,),w*v) for prefix,w in paths(P,n-1) for z,v in P)


@lru_cache(None)
def forecast(Q,stock,orders):
    # Direct forward expectation under the forecast law. Also check
    # unrolled reflection on every path, even for signed hybrid orders.
    value=F(0)
    for xs,w in paths(Q,len(orders)):
        amounts=[v-d for v,d in zip(orders,xs,strict=True)]
        amounts[0]+=stock
        z=F(0)
        for v in amounts:z=max(F(0),z+v)
        assert z==max(sum(amounts[j:]) for j in range(len(amounts)+1))
        value+=z*w
    return value


def aligned(P,Q,U,L):
    # Compare aligned physical costs and forecasts without using any
    # transition formula for the projected state from the other scripts.
    data=dict.fromkeys(('carry','lost','y','yhat','received','boundary'),F(0))
    for xs,w in paths(P,N+L):
        stock=F(0)
        orders=[F(0)]*L
        start=None
        for t,d in enumerate(xs):
            if t<N:
                v=forecast(Q,stock,tuple(orders[t:t+L]))
                data['yhat']+=w*v
                data['y']+=w*forecast(P,stock,tuple(orders[t:t+L]))
                assert 0<=v<=U
                orders.append(U-v)
            if t==L:start=stock
            x=stock+orders[t]
            stock=max(F(0),x-d)
            if t>=L:
                data['carry']+=w*stock
                data['lost']+=w*max(0,d-x)
                data['received']+=w*orders[t]
        data['boundary']+=w*(stock-start)
    for k in data:data[k]/=N
    assert data['received']==U-data['yhat']
    assert data['carry']==data['y']+data['boundary']
    assert data['lost']==mean(P)-U+data['yhat']+data['boundary']
    return data


def switch(xs,U,L,rules):
    stock=F(0)
    orders=[F(0)]*L
    total=F(0)
    for t,(d,model) in enumerate(zip(xs,rules,strict=True)):
        f=forecast(model,stock,tuple(orders[t:t+L]))
        orders.append(U-f)
        stock=max(F(0),stock+orders[t]-d)
        total+=f
    return total


def pairs():
    table={}
    totals=dict.fromkeys(('paths','pairs','cost_windows','model_switches',
                          'single_demand_changes','target_comparisons'),0)
    for L,U,P,Q in product(LEADS,TARGETS,LAWS,LAWS):
        val=aligned(P,Q,U,L)
        table[L,U,P,Q]=val
        totals['paths']+=len(paths(P,N+L))
        totals['pairs']+=1
        a,b=errors(P,Q)
        for xs,_ in paths(P,N):
            orig=switch(xs,U,L,[Q]*N)
            prev=orig
            for i in range(N):
                alt=switch(xs,U,L,[P]*(i+1)+[Q]*(N-i-1))
                assert -L*a<=alt-prev<=L*b
                prev=alt
                totals['model_switches']+=1
                new=switch(xs[:i]+(xs[i]+F(3,8),)+xs[i+1:],U,L,[Q]*N)
                assert 0<=orig-new<=F(3,8)
                totals['single_demand_changes']+=1
    for (L,U,P,Q),z in table.items():
        a,b=errors(P,Q)
        base=table[L,U,Q,Q]
        other=table[L,U,P,P]
        assert -a<=z['yhat']-base['yhat']<=b
        assert -L*a<=z['y']-z['yhat']<=L*b
        assert -L*a<=other['yhat']-z['yhat']<=L*b
        for h,p in PRICES:
            def value(y):
                return h*y['carry']+p*y['lost']-(p+h)*y['boundary']
            gap=value(z)-value(base)
            assert -h*(L+1)*a-p*b<=gap<=p*a+h*(L+1)*b
            totals['cost_windows']+=1
    for L,P,Q,(h,p) in product(LEADS,LAWS,LAWS,PRICES):
        def cost(R,S,u):
            r=table[L,u,R,S]
            return h*r['y']+p*(mean(R)-r['received'])
        a,b=errors(P,Q)
        best=min(cost(P,P,u) for u in TARGETS)
        for u in TARGETS:
            if cost(Q,Q,u)==min(cost(Q,Q,v) for v in TARGETS):
                assert cost(P,Q,u)-best<=(h+p)*(L+1)*a+(p+h*(L+1))*b
                totals['target_comparisons']+=1
    totals['distinct_forecast_arguments']=forecast.cache_info().currsize
    forecast.cache_clear()
    return totals


def deterministic():
    # Constant-demand forecasts evaluated by rolling the entire lead out.
    # No use of the scalar position recursion or its steady-state formula.
    count=0
    for L,m,f,r in product((1,2,3,5,8,12,19), (F(1),F(7,3)),
                           (F(1),F(3,4),F(1,2)),
                           (F(0),F(1,2),F(19,20),F(99,100),F(1),F(2))):
        u=m*f
        d=u*r
        j=F(0)
        sched=[F(0)]*L
        horizon=4*L+8
        if u>d:horizon+=int(L*(m-u)/(u-d))
        for step in range(horizon):
            x=j
            for q in sched:x=max(0,x+q-m)
            arrival=sched.pop(0)
            sched.append(u-x)
            assert 0<=sched[-1]<=u
            after=j+arrival-d
            j=max(0,after)
            if step>=horizon-3:
                assert j==(u+L*m-(L+1)*d if d<u else 0)
                assert max(0,-after)==max(0,d-u)
        count+=1
    return count


def correlated():
    # Direct finite joint laws, plus convergence of first moments.
    Nmark=10
    checked=0
    for persist in (F(1,4),F(1,2),F(3,4)):
        total=F(0)
        mass=F(0)
        for xs in product((0,1),repeat=Nmark+1):
            x=F(0)
            prob=F(1,2)
            sequence=[]
            for i,d in enumerate(xs):
                if i:
                    prob*=persist if d==xs[i-1] else (1-persist)
                j=max(F(0),x-d)
                sequence.append((j,max(d-x,F(0))))
                x=j+F(1,2)-x/2
            # Prices h=1, p=2. First scored cost at j=1.
            v=sum(a+2*b for a,b in sequence[1:])-3*(sequence[-1][0]-sequence[0][0])
            total+=v*prob/Nmark
            mass+=prob
        assert mass==1
        if persist==F(1,2):nom=total
        x=y=F(0)
        for i in range(45):
            x,y=(F(1,2)+(persist*x-(1-persist)*y)/2,
                 F(1,2)+((1-persist)*x-persist*y)/2)
        if persist==F(3,4):
            assert max(abs(x-F(5,7)),abs(y-F(3,7)))<=F(1,2**45)
            assert total>nom
            assert total-nom<=2*abs(persist-F(1,2))
        checked+=2**(Nmark+1)
    return checked


def run():
    return {'general':pairs(),'constant_paths':deterministic(),
            'markov_paths':correlated()}


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
