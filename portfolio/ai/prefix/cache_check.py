"""Independent finite checks for CACHE.md, standard library only.

The small-state oracle explicitly tries prefix-closed subsets of unit tokens.
It knows neither gap packing nor the live frontier formula. The second oracle
works directly from a hierarchy and tests orders, gaps and retained paths.
"""
from functools import lru_cache
from itertools import combinations,permutations,product
import json
from random import Random


def paths(h,L):
    # Assign a distinct unit bit to each token. Intended only for tiny cases.
    live=[]
    out=[]
    parent=[]
    for i,depth in enumerate(h):
        j=max(range(i),key=lambda j:L[i][j]) if i else None
        row=live[j][:L[i][j]] if i else []
        for _ in range(depth-len(row)):
            parent.append(row[-1] if row else 0)
            row.append(1<<(len(parent)-1))
        live.append(row)
        out.append(sum(row))
    return tuple(out),tuple(parent)


def explicit(h,L,k=None,cap=None,order=None):
    """All useful rooted token sets, with no restriction on voluntary removals."""
    assert k is not None or cap is not None
    n=len(h)
    words,parent=paths(h,L)

    @lru_cache(None)
    def trim(old,current,future):
        # Only old tokens outside the active path require spare storage.
        optional=old & future & ~current
        keep=set()
        part=optional
        while True:
            together=part|current
            valid=True
            children=0
            for j,p in enumerate(parent):
                if together>>j & 1:
                    if p and not p&together:
                        valid=False
                        break
                    children|=p
            if valid:
                if cap is not None:
                    valid=together.bit_count()<=cap
                if k is not None:
                    valid=valid and 1+(part&~children).bit_count()<=k
            if valid:
                keep.add(together&future)
            if not part:
                break
            part=(part-1)&optional
        return keep

    @lru_cache(None)
    def rec(remaining,state):
        if not remaining:
            return 0,0,0
        best=(10**15,10**15)
        opt=10**15
        choices=remaining if order is None else (order[n-len(remaining)],)
        for i in choices:
            tail=tuple(j for j in remaining if j!=i)
            need=0
            for j in tail:
                need|=words[j]
            pay=(words[i]&~state).bit_count()
            charge=len(remaining)*pay
            for nxt in trim(state,words[i],need):
                w,d,o=rec(tail,nxt)
                best=min(best,(w+pay,d+charge))
                opt=min(opt,o+charge)
        return best[0],best[1],opt

    answer=rec(tuple(range(n)),0)
    trim.cache_clear()
    rec.cache_clear()
    return answer


def edges(h,L):
    # Produce compressed edge lengths and leaf sets by distinct prefix depths.
    used=set()
    rows=[]
    for i,height in enumerate(h):
        before=0
        for depth in sorted(set(L[i])-{0}):
            members=frozenset(j for j in range(len(h)) if L[i][j]>=depth)
            if members not in used:
                used.add(members)
                rows.append((depth-before,members))
            before=depth
    return rows


def slot(h,L,k):
    n=len(h)
    @lru_cache(None)
    def rec(todo,cache):
        if not todo:
            return 0
        answer=10**15
        for j in todo:
            charge=(h[j]-max([0]+[L[i][j] for i in cache]))*len(todo)
            left=tuple(i for i in todo if i!=j)
            for hold in combinations(cache,min(k-1,len(cache))):
                next_cache=tuple(sorted(hold+(j,)))
                answer=min(answer,charge+rec(left,next_cache))
        return answer
    total=rec(tuple(range(n)),())
    rec.cache_clear()
    return total


def order_score(h,rows,order,limits):
    # First-use score, resource requirements, and all token-cap latencies.
    n=len(h)
    event={i:j for j,i in enumerate(order)}
    ideal=0
    width=1
    peak=max(h)
    active=[[] for _ in order]
    gaps=[]
    for size,members in rows:
        times=sorted(event[j] for j in members)
        ideal+=size*(n-times[0])
        for a,b in zip(times,times[1:]):
            if b>a+1:
                gaps.append((b,a,size))
                for t in range(a+1,b):
                    active[t].append((size,members))
    for i,current in enumerate(order):
        partial=active[i]
        peak=max(peak,h[current]+sum(z for z,_ in partial))
        width=max(width,1+sum(not any(p<q for _,p in partial) for _,q in partial))

    # Independent interval packing by FINISH time and explicit residual resources.
    costs=[]
    for limit in limits:
        slots=[limit-h[j] for j in order]
        extra=0
        for b,a,size in sorted(gaps):
            keep=min(size,min(slots[a+1:b]))
            for t in range(a+1,b):
                slots[t]-=keep
            extra+=(n-b)*(size-keep)
        costs.append(ideal+extra)
    return ideal,width,peak,costs


def exhaustive(h,L,ks,caps):
    n=len(h)
    rows=edges(h,L)
    stock=sum(v for v,_ in rows)
    d={key:10**15 for key in ks}
    t={key:[10**15,10**15] for key in caps}
    optimum=10**15
    maximum_slot=1
    maximum_token=0
    for order in permutations(range(n)):
        ideal,width,peak,cost=order_score(h,rows,order,caps)
        if ideal<optimum:
            optimum=ideal
            maximum_slot=1
            maximum_token=0
        if ideal==optimum:
            maximum_slot=max(maximum_slot,width)
            maximum_token=max(maximum_token,peak)
        for k in ks:
            if width<=k:
                d[k]=min(d[k],ideal)
        for cap,z in zip(caps,cost):
            if peak<=cap:
                t[cap][0]=min(t[cap][0],ideal)
            t[cap][1]=min(t[cap][1],z)
    H=max(h)
    assert maximum_slot<=max(1,(n+1)//2)
    assert 2*maximum_token<=H*(2+max(0,(n-2)//2))
    if min(h)==H:
        assert maximum_slot<=max(1,(n+1)//3)
        assert 6*maximum_token<=H*(6+max(0,n-2))
    return stock,optimum,d,t


def tree(h,branches):
    n=len(h)
    l=[[h[i] if i==j else 0 for j in range(n)] for i in range(n)]
    for depth,group in branches:
        for i,j in combinations(group,2):
            l[i][j]=l[j][i]=max(l[i][j],depth)
    return h,l


def random_tree(n,rng,equal):
    groups=[]
    h=[0]*n
    def make(ids,depth):
        if len(ids)==1:
            h[ids[0]]=n+1 if equal else depth+rng.randrange(1,4)
            return
        if depth:
            groups.append((depth,ids))
        p=rng.randrange(1,len(ids))
        for side in (ids[:p],ids[p:]):
            make(side,depth+int(len(side)>1))
    make(list(range(n)),rng.randrange(2))
    return tree(h,groups)


def instance_gadget(p,u,v,H):
    return tree([H]*5,[(p,[0,1,4]),(H-u,[0,1]),(H-v,[2,3])])


def run():
    seed=462822
    rng=Random(seed)
    groups=orders=token_tests=slot_tests=fixed=0
    for n in range(2,7):
        for j in range(14):
            h,L=random_tree(n,rng,j%2)
            ks=range(1,min(3,n)+1)
            caps=range(max(h),2*max(h)+1,2)
            w,ideal,d,t=exhaustive(h,L,ks,caps)
            for k in ks:
                o=slot(h,L,k)
                assert ideal<=o<=d[k]
                assert explicit(h,L,k=k)==(w,d[k],o)
                slot_tests+=1
            for cap in caps:
                assert explicit(h,L,cap=cap)==(w,*t[cap])
                token_tests+=1
            rows=edges(h,L)
            for _ in range(4):
                order=rng.sample(range(n),n)
                _,_,_,values=order_score(h,rows,order,caps)
                for cap,z in zip(caps,values):
                    assert z==explicit(h,L,cap=cap,order=order)[2]
                    fixed+=1
            groups+=1
            count=1
            for i in range(1,n+1):
                count*=i
            orders+=count

    # Nonmonotone slot price in the smallest possible batch.
    h,L=tree([2,17,19,40,14],[(1,[0,1]),(8,[2,3,4]),(13,[3,4])])
    w,opt,d,_=exhaustive(h,L,range(1,4),[])
    change=[[d[k],slot(h,L,k)] for k in range(1,4)]
    assert change==[[170,170],[163,160],[158,158]] and opt==158

    # One-family switch. H=100, epsilon=1/100, r=7/10.
    h,L=instance_gadget(30,36,38,100)
    caps=range(100,141)
    _,opt,_,tb=exhaustive(h,L,[],caps)
    for limit,(locked,unrestricted) in tb.items():
        assert locked==opt+2*(limit<130)
        assert unrestricted==opt+min(2,max(0,130-limit))

    return dict(seed=seed,trees=groups,permutations=orders,
                explicit_slot_optima=slot_tests,explicit_token_optima=token_tests,
                fixed_order_token_checks=fixed,slot_example=change,
                token_example=dict(ideal=opt,capacities=len(caps),
                                   at_128=tb[128],at_129=tb[129],at_130=tb[130]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
