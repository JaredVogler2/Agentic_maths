"""Stress the resource thresholds by a different rooted-tree implementation.

All generated edge lengths are integers. Only the standard library is used.
Use cache_check.py for a direct prefix-closed state search with recomputation.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import prod
from random import Random
from cache_check import edges, tree, random_tree


def threshold(n):
    return max(F(0),F((n-2)//3,2),F(2*((n-3)//4),3),F(2*((n-5)//4),3)+F(2,9))


def compress(h,L):
    return [(z,sum(1<<i for i in members)) for z,members in edges(h,L)]


def resources(rows,served,i,total,h):
    future=total^served^(1<<i)
    active=[(cost,a) for cost,a in rows if a&served and a&future and not (a>>i&1)]
    token=h[i]+sum(v for v,a in active)
    num=1+sum(not any(b!=a and b&a==b for z,b in active) for v,a in active)
    return num,token


def first_dp(h,L,ks=(),caps=()):
    """Forward subset search. Check both the least and greatest peak among optima."""
    n=len(h)
    allbits=(1<<n)-1
    rows=compress(h,L)
    paid=[sum(w for w,g in rows if g&s) for s in range(allbits+1)]
    big=10**20
    record=[None]*(allbits+1)
    locked=[[big]*(len(ks)+len(caps)) for _ in record]
    record[0]=(0,0,0,0,0,())
    locked[0]=[0]*len(locked[0])
    for s in range(allbits):
        cost,kmin,kmax,bmin,bmax,order=record[s]
        for i in range(n):
            if s>>i&1:
                continue
            nxt=s|1<<i
            add=(paid[nxt]-paid[s])*(n-s.bit_count())
            width,need=resources(rows,s,i,allbits,h)
            new=(cost+add,max(kmin,width),max(kmax,width),
                 max(bmin,need),max(bmax,need),order+(i,))
            old=record[nxt]
            if old is None or old[0]>new[0]:
                record[nxt]=new
            elif new[0]==old[0]:
                record[nxt]=(new[0],min(old[1],new[1]),max(old[2],new[2]),
                             min(old[3],new[3]),max(old[4],new[4]),
                             new[5] if new[4]>old[4] else old[5])
            for j,ok in enumerate([width<=k for k in ks]+[need<=b for b in caps]):
                if ok:
                    locked[nxt][j]=min(locked[nxt][j],add+locked[s][j])
    optimum=record[-1]
    assert 2*optimum[2]<=n+1
    assert 2*optimum[4]<=max(h)*(2+max(0,(n-2)//2))
    if min(h)==max(h):
        assert 3*optimum[2]<=max(3,n+1)
        assert optimum[4]<=max(h)*(1+threshold(n))
    return optimum,locked[-1]


def first_cost(h,L,order):
    return sum((len(h)-t)*(h[i]-max([0]+[L[i][j] for j in order[:t]]))
               for t,i in enumerate(order))


def pool(h,L):
    """Canonical first-use schedule by merging independent lists and pooling
    the initial blocks if an entering setup inverts their mean densities.
    This is a separate check. The threshold proofs do not need this scheduler.
    """
    rows={a:z for z,a in edges(h,L)}
    allset=frozenset(range(len(h)))
    rows.setdefault(allset,0)
    for i in allset:
        rows.setdefault(frozenset([i]),0)
    def visit(group):
        if len(group)==1:
            return [(rows[group],tuple(group))]
        children=[a for a in rows if a<group and not any(a<b<group for b in rows)]
        assert sum(map(len,children))==len(group)
        merged=[piece for a in sorted(children,key=min) for piece in visit(a)]
        merged.sort(key=lambda piece:F(piece[0],len(piece[1])))
        w,seq=merged.pop(0)
        w+=rows[group]
        while merged and w*len(merged[0][1])>len(seq)*merged[0][0]:
            cost,extra=merged.pop(0)
            w+=cost
            seq+=extra
        return [(w,seq)]+merged
    order=sum((s for _,s in visit(allset)),())
    return first_cost(h,L,order),order


def inequalities(h,L,sigma,stats):
    """Test (C2), (C7), (C8), (E2), (E3) and the gap lemma directly."""
    rows=edges(h,L)
    n=len(h)
    H=max(h)
    eq=min(h)==H
    pos={i:j for j,i in enumerate(sigma)}
    peak=H
    for t,i in enumerate(sigma):
        prior=set(sigma[:t])
        later=set(sigma[t+1:])
        live={a:z for z,a in rows if i not in a and a&prior and a&later}
        if not live:
            continue
        end=[a for a in live if not any(b<a for b in live)]
        sectors=[a for a in live if not any(a<b for b in live)]
        attach={a:L[i][min(a)] for a in sectors}
        d=max(attach.values())
        m=sum(a>d for a in L[i])
        depth={e:sum(z for z,a in rows if e<=a) for e in end}
        c={e:H-depth[e] for e in end}
        assert h[i]-d<=m*min(c.values())
        assert all(len(e)>=2 and (not eq or len(e&prior)>=2) for e in end)
        if eq:
            assert m>=2
        peak=max(peak,h[i]+sum(live.values()))
        averages={}
        for A in live:
            w=sum(z for z,a in rows if a<=A and a&prior)
            live_charge=sum(z for a,z in live.items() if a<=A)
            terms=[e for e in end if e<=A]
            y=sum(z for z,a in rows if A<a)
            p=len(A&prior)
            q=len(terms)
            averages[A]=F(w,p)
            assert averages[A]<=min(c[e] for e in terms)
            assert live_charge*(p+q)<=p*q*(H-y)
            assert live_charge<=w-(sum(c[e] for e in terms) if eq else 0)
            stats['subtree_bounds']+=1
        C=max(averages.values())
        for a in sectors:
            prior_ids=sorted(a&prior)
            terms=[e for e in end if e<=a]
            choices=[]
            for j in prior_ids:
                levels=[max(L[j][k] for k in e) for e in terms]
                choices.append([e for e,x in zip(terms,levels) if x==max(levels)])
            if prod(map(len,choices))>64:
                choices=[[v[0]] for v in choices]
            for allocation in product(*choices):
                counts=Counter(allocation)
                assert len(counts)==len(terms)
                result=sum((F(r-1,r) if eq else F(r,r+1)) for r in counts.values())
                assert sum(z for b,z in live.items() if b<=a)<=(H-attach[a])*result
                stats['integer_charges']+=1
        if not eq:
            continue
        # The independent assignments can be minimized separately by sector.
        rhs=F()
        for a in sectors:
            terms=[e for e in end if e<=a]
            choices=[]
            for j in sorted(a&prior):
                scores=[max(L[j][k] for k in e) for e in terms]
                choices.append([e for e,r in zip(terms,scores) if r==max(scores)])
            if prod(map(len,choices))>64:
                choices=[[v[0]] for v in choices]
            rhs+=min(sum(min((r-1)*C,H-C) for r in Counter(z).values())
                     for z in product(*choices))
        assert sum(live.values())<=rhs
        stats['common_rate_checks']+=1
        for A,r in averages.items():
            if r!=C:
                continue
            last=max(pos[j] for j in A&prior)
            G=sigma[last+1:t]
            charged=set(sigma[:last+1])
            unbuilt=[(z,b) for z,b in rows if not b&charged]
            if len(G)<=10:
                for cardinality in range(1,len(G)+1):
                    for sub in combinations(G,cardinality):
                        X=set(sub)
                        assert sum(z for z,b in unbuilt if b&X)>=cardinality*C
                        stats['gap_subsets']+=1
            short=[e for e in end if c[e]<C]
            for e in short:
                assert e&prior<=set(G)
                assert not any(e<=a and A<=a for a in sectors)
            marked=[a for a in sectors if any(e<=a for e in short)]
            for d0 in set(attach[a] for a in marked):
                selected=[a for a in marked if attach[a]<=d0]
                claim=sum(len(a&set(G))*(C-min(c[e] for e in end if e<=a)) for a in selected)
                assert claim<=d0
                stats['short_sector_inequalities']+=1
    if eq:
        assert peak<=H*(1+threshold(n))
    return peak


def shell(k,eq,H=300000):
    epsilon=1
    heights=[]
    branches=[]
    for _ in range(k):
        i=len(heights)
        if eq:
            heights.extend([H,H,H])
            branches.extend([(epsilon,[i,i+1,i+2]),(H-epsilon,[i,i+1])])
        else:
            heights.extend([2*epsilon,H+epsilon])
            branches.append((epsilon,[i,i+1]))
    if eq:
        i=len(heights)
        heights.extend([H,H])
        branches.append((2*H//3,[i,i+1]))
    else:
        heights.append(H//2)
    return tree(heights,branches)


def five(h,H=90000,gap=300):
    """Four-leaf outer branches followed by the scaled five-job example."""
    heights=[H]*(4*h+5)
    edges=[]
    for j in range(h):
        i=4*j
        edges.extend([(2*H//3-gap,range(i,i+4)),(H-gap//10,range(i,i+3))])
    d=5*H//9
    i=4*h
    edges.extend([(d,range(i,i+5)),(d+2*H//9-gap,[i,i+1,i+4]),
                  (H-gap//2,[i,i+1]),(H-gap,[i+2,i+3])])
    return tree(heights,edges)


def run():
    total=Counter()
    seed=723001
    random=Random(seed)
    for n in range(3,10):
        for j in range(40):
            h,L=random_tree(n,random,j%2==0)
            if j%4==0:
                # Branches very near the terminal make cheap groups.
                H=2**(n+1)
                L=[[H-2**(n+1-d) if d else 0 for d in row] for row in L]
                h=[H]*n
                for id_ in range(n): L[id_][id_]=H
            (ideal,_,_,_,peak,order),_=first_dp(h,L)
            value,other=pool(h,L)
            assert ideal==value==first_cost(h,L,order)
            assert inequalities(h,L,order,total)==peak
            inequalities(h,L,other,total)
            total['generated_trees']+=1

    near=[]
    for eq,ks in [(False,range(1,6)),(True,range(1,4))]:
        for k in ks:
            h,L=shell(k,eq)
            (ideal,_,_,_,_,order),(restricted,)=first_dp(h,L,[k])
            target=1+(F(4,(k+1)*(15*k+14)) if eq else F(1,(k+1)**2))
            # A single saved path suffices for this comparison order.
            one=sum((len(h)-j)*(h[i]-(L[i][order[j-1]] if j else 0))
                    for j,i in enumerate(order))
            assert target-F(1,10000)<=F(restricted,one)<=F(restricted,ideal)<=target
            near.append(dict(equal=eq,k=k,leaves=len(h),ideal=ideal,one_slot=one,
                             locked=restricted,target=str(target)))

    cases=[]
    for groups in [2,5,8]:
        h,L=five(groups)
        ideal,order=pool(h,L)
        peak=inequalities(h,L,order,total)
        cap=F(peak-h[0],h[0])
        assert cap==threshold(len(h))-F((groups+1)*300,h[0])
        if groups==2:
            r,d=first_dp(h,L,caps=[peak-1,peak])
            assert r[0]==ideal and r[3]==r[4]==peak
            assert d[0]>ideal+len(h) and d[1]==ideal
        cases.append(dict(groups=groups,n=len(h),ideal=ideal,peak=peak,
                          extra=str(cap),threshold=str(threshold(len(h)))))
    assert total['short_sector_inequalities']>0
    anchors=[]
    for N in range(3,20):
        top=max([F()]+[F(min(N-2*q,q*(j-1)),j) for j in range(4,N)
                        for q in range(1,N//3+1)])
        assert top<=F(N//3,2) or N==5
        anchors.append(str(top))
    return dict(seed=seed,checks=dict(total),first_losses=near,
                five_job_family=cases,integer_envelope=anchors)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
