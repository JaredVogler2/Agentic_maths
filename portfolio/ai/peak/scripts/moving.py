"""A direct exact implementation and stress test of the moving-growth theorem.

Jobs are (prompt,deadline,cap) tuples. This is standalone, stdlib only.
For exact-threshold tests run with assertions enabled.
"""
from collections import Counter
from fractions import Fraction as F
from math import ceil, isqrt
import json
import random


def smallest_k(y):
    k=1
    while k**10<y**3:
        k+=1
    return k


def solve(jobs,B,G,cap=None,Kstar=None,full=False):
    # A supplied Kstar can be any valid upper bound for the realized factor.
    m=len(jobs)
    assert m>=16*G>0
    all_jobs=list(range(m))
    p,d,u=zip(*jobs)
    assert all(p[i]>=1 and 1<=d[i]<=u[i] for i in all_jobs)
    c=[(pi+B)//B for pi in p]
    endpoints=sorted(set(d+u))
    rows=list(range(1,endpoints[-1]+1)) if full else endpoints
    counts=Counter(instances=1)
    if Kstar is None:
        # A single candidate per endpoint pair suffices for each job.
        Kstar=max([F(1)]+[
            F((pi+min(uj,ui)+B-1)//B,(pi+di+B-1)//B)
            for di,ui in set(zip(d,u)) for pi,uj in zip(p,u) if min(uj,ui)>di])
    assert Kstar>=1
    eta=1-F(1,Kstar)
    x=F(m,G)
    y=x*eta
    k=smallest_k(y)
    J=G*k
    g={t:[(pi+t+B-1)//B for pi in p] for t in rows}
    peak_nominal=peak_tail=0
    for t in rows:
        gt=g[t]
        peak_nominal=max(peak_nominal,sum(gt[i] for i in all_jobs if d[i]>=t))
        peak_tail=max(peak_tail,sum(sorted((gt[i] for i in all_jobs if u[i]>=t),
                                          reverse=True)[:G]))
    C=max(peak_nominal,peak_tail) if cap is None else cap
    assert C>=max(peak_nominal,peak_tail)
    Y=eta*C
    beta=F(G*m,C)
    P2=Y/(G*k*k)
    P1=k*P2
    latest=sorted(all_jobs,key=lambda i:(-d[i],i))
    keep=set(all_jobs)

    def drop(keys):
        assert keep.issuperset(keys)
        keep.difference_update(keys)

    def violations(P=None):
        events={}
        for t in rows:
            gt=g[t]
            active=[i for i in keep if d[i]>=t]
            A=sum(gt[i] for i in active)
            extra=sorted((i for i in keep if d[i]<t<=u[i]),
                         key=lambda i:(-gt[i],i))
            E=extra[:G]
            if A+sum(gt[i] for i in E)<=C:
                continue
            assert extra and eta>0
            counts['violation_scans']+=1
            counts['distinct_deadlines']+=int(len({d[i] for i in extra})>1)
            if P is not None:
                assert all(c[i]<=P for i in extra)
            s=min(d[i] for i in extra)
            S=set(active+E)
            assert all(d[i]>=s and gt[i]<=Kstar*g[s][i] for i in S)
            assert sum(c[i] for i in all_jobs if d[i]>=s and i not in S)<Y
            events[t]=(set(extra),set(E))
        return events

    before=violations()
    counts['initially_unsafe']+=bool(before)
    if not eta:
        assert not before
        counts['zero_growth']+=1
        return 0,y,counts
    for index,P in enumerate((P1,P2),1):
        keys=[i for i in latest if i in keep and c[i]>P]
        removed=keys[:J]
        counts[f'pass{index}_nonempty']+=bool(removed)
        counts[f'pass{index}_retained_high']+=len(keys)>J
        drop(removed)
        if index==1:
            current=violations(P1)
            assert current.keys()<=before.keys()
        else:
            earlier=current
            current=violations(P1)
            assert current.keys()<=earlier.keys()
            if len(keys)>J:
                assert all(t>d[removed[-1]] for t in current)
    if current:
        v=min(current)
        extra,E=current[v]
        H={i for i in extra if c[i]>P2}
        assert all({i for i in possible if c[i]>P2}<=H
                   for possible,_ in current.values())
    else:
        E=H=set()
    drop(H&E)
    counts['high_witness']+=bool(H&E)
    risk=sorted(H-E,key=lambda i:(-c[i],i))
    counts['risk_nonempty']+=bool(risk)
    assert sum(c[i] for i in risk)<Y
    opt,h,w=min((h+beta*max(P2,z),h,max(P2,z)) for h,z in
                enumerate([c[i] for i in risk]+[0]))
    assert opt**2<=(2*y+y**2/k**4)*G*G<=3*y*G*G
    counts['nonzero_trim']+=int(h>0)
    counts['floor_binding']+=int(h>0 and w==P2)
    drop(risk[:h])
    designated=violations(w)
    assert designated.keys()<=current.keys()

    q=F(G*w,C)+F(1,m)
    assert q<=F(1,2)
    L=int(1/q)
    K=ceil(F((G+1)*L,L-1))
    assert K<=2*G+2
    assert F(m,L)<=beta*w+6*G+3
    drop([i for i in latest if i in keep][:K])
    high=[i for i in latest if i in keep and c[i]>G*w]
    drop(high[:1])
    counts['high_bin_deletion']+=bool(high)
    if high:
        assert all(t>d[high[0]] for t in violations())
    bins=Counter()
    for i in latest:
        if i not in keep or m*c[i]<=C or c[i]>G*w:
            continue
        j=0
        while 2**(j+1)*C<m*c[i]:
            j+=1
        assert 2**j*C<m*c[i]<=2**(j+1)*C
        if bins[j]<4:
            bins[j]+=1
            keep.remove(i)
    counts['bins_used']+=bool(bins)
    rest=[i for i in latest if i in keep]
    for j in range(0,len(rest)-L+1,L):
        keep.remove(max(rest[j:j+L],key=lambda i:p[i]))
    assert not violations()
    n=m-len(keep)
    # Compare with the finite upper bound without approximating radicals.
    lg=0
    while 4**lg<3*y*G*G:
        lg+=1
    assert len(bins)<=lg
    residual=max(0,n-(2*J+9*G+6+4*lg))
    assert residual**2<=G*G*(2*y+y**2/k**4)
    counts['repaired_batches']+=1
    return n,y,counts


def triangular(m,G,B,a,delta):
    r=ceil(F(delta,B))
    L=a+r
    prompt=B*a-1
    h=max(0,isqrt(2*G*m*r//L)-2*G)
    jobs=[(prompt,1+delta,1+delta)]*(m-h)
    jobs+=[(prompt+B*ceil(F((h-j)*L,G)),1,1+delta) for j in range(1,h+1)]
    return jobs,(m-h)*L,h,F(L,a)


def stress(seed=167521):
    rng=random.Random(seed)
    counts=Counter()
    large=[]
    for trial in range(1100):
        B=rng.choice((1,2,4,16))
        G=rng.choice((1,1,1,2,4))
        m=rng.randint(16*G,100*G)
        root=rng.choice((1,2,3,7,11,64,512,10**6))
        horizon=rng.randint(2,16)
        jobs=[]
        for i in range(m):
            heavy=rng.random()<0.06
            extra=rng.randrange(m) if heavy else rng.randrange(3)
            p=B*(root+extra)+rng.randrange(B)
            d=rng.choice((horizon,horizon,rng.randint(1,horizon)))
            u=rng.choice((d,horizon,rng.randint(d,horizon)))
            jobs.append((p,d,u))
        _,_,n=solve(jobs,B,G,full=True)
        counts+=n
    random_counts=dict(counts)
    counts.clear()
    tested=0
    for m in (64,256,1024,4096,16384):
        for G in (1,3):
            for B in (1,16):
                for a in (max(1,ceil(F(2,B))),4,64,1024,10**16):
                    for delta in (1,2*B+1):
                        jobs,C,h,K=triangular(m,G,B,a,delta)
                        n,y,z=solve(jobs,B,G,C,K)
                        assert h<=n
                        counts+=z
                        tested+=1
                        if m>=4096 and B==16 and delta==1 and G==1:
                            large.append(dict(m=m,a=a,lower=h,repair=n,y=str(y)))
    assert counts['nonzero_trim']>0 and counts['risk_nonempty']>0
    return dict(seed=seed,random_batches=random_counts,triangular=dict(counts),
                two_cohort_count=tested,examples=large)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Enable assertions for this check.")
    print(json.dumps(stress(),indent=2,sort_keys=True))
