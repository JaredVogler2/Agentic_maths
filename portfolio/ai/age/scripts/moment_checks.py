"""Independent exact tests of fixed-population Whittle moments.
Run Python 3.10+ with assertions enabled. No network or supporting scripts.
"""
from fractions import Fraction as F
from itertools import product, combinations
from math import prod
from collections import defaultdict
from functools import lru_cache
import json


# The q_i are fourth powers, so exp((1-delta)*R) stays rational at delta=1/4.
r=(F(4,5),F(1,2),F(3,4),F(2,3))
q=tuple(v**4 for v in r)
p=tuple(1-v for v in q)
N=len(p)


@lru_cache(None)
def critical(i,n):
    # A shift in the denominator preserves monotonicity for this population.
    # B(n)=p_i q_i^(-n)/(n+8) by telescoping.
    tot=sum(q[i]**(-k)/((k+8)*(k+9)) for k in range(1,n+1))
    return p[i]*(n*p[i]*q[i]**(-n-1)/(n+9)-tot)


@lru_cache(None)
def score(i,n):
    return critical(i,n)/critical(i,5)


def adjusted_product(ages,m):
    # b=c=0, high ages >=5, kappa=2. This returns exp(L).
    return prod(sorted((max(1,score(i,n)*q[i]**2)
                        for i,n in enumerate(ages)),reverse=True)[:m])


def check_states():
    # Since increasing the next score of any user can only increase L,
    # all failures give the hardest successor. Also check each success
    # pattern separately for a smaller cube.
    comparisons=ties=success_patterns=naive_mismatches=wrong_choices=0
    for i in range(N):
        for n in range(1,24):
            assert 0<score(i,n)<score(i,n+1)<=score(i,n)*(n+1)/(n*q[i])
            if n>=5:
                assert score(i,n+1)<=score(i,n)/q[i]**2
        assert q[i]+p[i]/64<=r[i]**3
    for ages in product(range(1,10),repeat=N):
        w=tuple(score(i,ages[i]) for i in range(N))
        all_failed=tuple(n+1 for n in ages)
        for m in range(1,N+1):
            threshold=sorted(w,reverse=True)[m-1]
            essential=set(i for i in range(N) if w[i]>threshold)
            equal=[i for i in range(N) if w[i]==threshold]
            L=adjusted_product(ages,m)
            next_L=adjusted_product(all_failed,m)
            naive=prod(sorted(map(lambda z:max(z,1),w),reverse=True)[:m])
            next_naive=prod(sorted((max(1,score(i,n)) for i,n in enumerate(all_failed)),reverse=True)[:m])
            if m<N:
                wrong=[i for i in sorted(range(N),key=w.__getitem__)[:m] if ages[i]>=5]
                wrong_choices+=int(next_L>L*prod(q[i]**-2 for i in wrong))
            for subset in combinations(equal,m-len(essential)):
                active=sorted(essential.union(subset))
                rate=prod(q[i]**-2 for i in active if ages[i]>=5)
                assert next_L<=naive<=L*rate
                assert next_L==1 or rate>1
                comparisons+=1
                ties+=int(len(equal)>len(subset))
                naive_mismatches+=int(next_naive>naive*rate)
                if max(ages)<=6:
                    for bits in product((0,1),repeat=m):
                        nxt=list(all_failed)
                        for i,d in zip(active,bits):
                            if d: nxt[i]=1
                        assert adjusted_product(nxt,m)<=L*rate
                        success_patterns+=1
    assert ties>0 and naive_mismatches>0 and wrong_choices>0
    return dict(comparisons=comparisons,tied_cutoffs=ties,mark_patterns=success_patterns,
                omit_adjustment_failures=naive_mismatches,
                invert_priority_failures=wrong_choices)


def weighted_paths(m,steps=12):
    # Use the first three users. The current tie order depends on parity
    # of past successes. Track the ordinary law at each slot and launch
    # a separate tilted calculation from each deterministic suffix start.
    idx=tuple(range(3))
    cache={}
    def trans(key):
        if key not in cache:
            ages,parity=key
            chosen=sorted(idx,key=lambda i:(score(i,ages[i]),(-1)**parity*i),
                          reverse=True)[:m]
            marks=[]
            rn=prod(r[i]**-3 for i in chosen if ages[i]>=5)
            for bits in product((0,1),repeat=m):
                mass=F(1)
                nxt=[n+1 for n in ages]
                high=0
                for i,d in zip(chosen,bits):
                    if d:
                        mass*=p[i]
                        nxt[i]=1
                        high+=int(ages[i]>=5)
                    else:
                        mass*=q[i]
                state=tuple(nxt),(parity+sum(bits))%2
                marks.append((state,mass,mass*rn/64**high,mass*rn))
            assert sum(v[1] for v in marks)==1
            assert sum(v[2] for v in marks)<=1
            cache[key]=marks
        return cache[key]
    def step(law,index):
        out=defaultdict(F)
        for key,mass in law.items():
            for row in trans(key):
                out[row[0]]+=mass*row[index]
        return out
    current={((1,1,1),0):F(1)}
    checks=nontrivial=failures=0
    for start in range(steps):
        assert sum(current.values())==1
        tilted=bad=current
        for j in range(start,steps):
            tilted=step(tilted,2)
            bad=step(bad,3)
            mgf=sum(tilted.values())
            assert mgf<=1
            checks+=1
            nontrivial+=int(mgf<1)
            failures+=int(sum(bad.values())>1)
        current=step(current,1)
    assert failures==nontrivial>0
    return dict(attempts=m,steps=steps,states=len(cache),
                suffix_checks=checks,strict=nontrivial,
                omit_success_penalty_failures=failures)


def sharpness(steps=128):
    # Witness p=q=1/2, f(n)=2^n/((n+2)(n+3)).
    # Check W/2^n, sorted-level lower sums and endpoint divergence rates.
    total=F(0)
    ws=[None]
    for n in range(1,steps+2):
        total+=F(2**n,(n+2)*(n+3))
        ws.append((F(n*2**n,n+3)-total)/2)
        if n>1:
            assert ws[-1]>ws[-2]
        assert ws[-1]/2**n < F(1,2)
    vals={}
    for m in (1,2,3,4):
        ans=F(0)
        out=[]
        for t in range(1,steps+1):
            ans+=((1+ws[t+1])**m-(1+ws[t])**m)/2**(t*m)
            if t in (8,16,32,64,128):
                out.append([t,int(10**6*ans/t)])
        assert all(a[1]<b[1] for a,b in zip(out,out[1:]))
        vals[str(m)]=out
    return dict(endpoint_sum_per_slot_scaled_floor=vals,scale=10**6)


def exponential_scores():
    # Denote the exponential base by a and its coefficient by b.
    # Check the general score against Chang et al. equation (29).
    count=0
    for pi,a,b in product((F(1,2),F(2,3),F(3,5),F(5,6)),
                          (F(6,5),F(3,2),F(7,4),F(5,2),F(3)),
                          (F(1,7),F(2),F(9,4))):
        qi=1-pi
        if qi*a>=1:
            continue
        aggregate=0
        for n in range(1,65):
            aggregate+=b*a**n
            general=pi*(n*pi*b*a**(n+1)/(1-qi*a)-aggregate)
            special=b*pi*a**(n+1)*(pi*n/(1+a*pi-a)-1/(a-1))+b*pi*a/(a-1)
            assert general==special>0
            if n>1: assert special>prev
            prev=special
            count+=1
    # Heterogeneous two-user example, M=1.
    setup=((F(1,2),F(3,2)),(F(2,3),F(2)))
    weighted=sum((1-1/a)/pi for pi,a in setup)
    assert weighted>1 and all((1-pi)*a<1 for pi,a in setup)
    return dict(equation_checks=count,aggregate=str(weighted),
                individual=[str((1-pi)*a) for pi,a in setup])


def run():
    return dict(states=check_states(),tilted=[weighted_paths(m) for m in (1,2,3)],
                endpoint=sharpness(),exponential=exponential_scores())


if __name__=="__main__":
    if not __debug__: raise SystemExit("Enable assertions.")
    print(json.dumps(run(),indent=2))
