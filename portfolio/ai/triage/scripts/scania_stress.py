"""Independent exact checks of finite release, cost and design arguments."""
from itertools import product, combinations, permutations, accumulate
from collections import Counter, defaultdict
from random import Random
from fractions import Fraction as F
import json
from scania import (A,V,C,END,ROOT,parts_cost,areas,design,audit,law,partition,cut,
                    URGENT,BENEFIT,robust_grid,worst,check_view,matched_score,
                    overlap,prune,states,candidates,closed_design,attainable_peak,tradebook,bounds_curve,score_window,totals)


def spacing():
    """Exhaust all class-count compositions up to 16 vehicles."""
    gaps=[]
    count=0
    for h in range(1,17):
        by=[]
        for a in range(h+1):
            for b in range(h+1-a):
                for c in range(h+1-a-b):
                    for u in range(h+1-a-b-c):
                        # Direct total grade-4 loss relative to routine, not
                        # the algebraic coin representation in the proof.
                        pop=[h-a-b-c-u,a,b,c,u]
                        change=sum(pop[y]*(C[y][4]-C[y][0]) for y in V)
                        by.append((change,u))
                        count+=1
        by.sort()
        gap=min(x[0]-y[0] for y,x in zip(by,by[1:]) if x[1]!=y[1])
        assert gap==(107 if h==1 else max(0,7-h//2))
        gaps.append(gap)
    return {"histograms":count,"gaps":gaps}


def release(grades,truth,other):
    n=200
    cm=[[0]*5 for _ in V]
    cm[0][0]=n-len(truth)
    for a,y in zip(grades,truth):
        cm[a][y]+=1
    def make(order):
        return {"grades":"".join(str(grades[i]) for i in order),
                "counts":[[j,grades[i],truth[i],1] for j,i in enumerate(order,1)]}
    v={"grade_by_label":cm,"G":make(range(len(truth))),"U":make(other),
       "paired_bands":[[i+1,other.index(i)+1,grades[i],1]for i in range(len(truth))]}
    check_view(v)
    return v


def assignments(grades,truth,cuts):
    cells=defaultdict(list)
    for i,a in enumerate(grades):
        cells[a,sum(j<=i for j in cuts)].append(i)
    opts=[sorted(set(permutations(truth[k] for k in group)))for group in cells.values()]
    for picked in product(*opts):
        row=[None]*len(grades)
        for group,vals in zip(cells.values(),picked):
            for i,t in zip(group,vals):
                row[i]=t
        yield tuple(row)


def direct_metrics(seq,g,U,k):
    def outcome(order):
        served=set(order[:k])
        cost=sum(C[y][g[i] if i in served else 0] for i,y in enumerate(seq))
        count=sum(seq[i]==4 for i in served)
        return cost,count
    x,y=outcome(list(range(len(seq))))
    z,t=outcome(U)
    return x,y,z,t,z-x,y-t


def finite():
    rng=Random(194)
    info=Counter()
    for n in (3,4,5,6):
        for j in range(9):
            grades=[4]*n if j<2 else [rng.randint(1,4)for _ in range(n)]
            truth=[rng.randint(0,4) for _ in range(n)]
            truth[0]=4
            truth[-1]=0
            other=list(range(n))
            rng.shuffle(other)
            v=release(grades,truth,other)
            g=areas(v,BENEFIT)
            u=areas(v,URGENT)
            for w in (u,g):
                design(w,3)
            for B in range(min(n,3)):
                for cuts in combinations(range(1,n),B):
                    rows=list(assignments(grades,truth,cuts))
                    assert tuple(truth) in rows
                    info["partitions"]+=1
                    cm=v["grade_by_label"]
                    sumcost=sumurgent=0
                    for k in range(1,n+1):
                        res=audit(v,cuts,k)
                        direct=list(zip(*(direct_metrics(x,grades,other,k) for x in rows)))
                        info["order_label_cases"]+=len(rows)
                        for label,p,q in (("G",0,1),("U",2,3)):
                            for h,key in ((p,"cost"),(q,"capture")):
                                assert res[label][key+"_range"]==[min(direct[h]),max(direct[h])]
                                assert F(res[label]["quota_mean_"+key])==F(sum(direct[h]),len(rows))
                            floor=max(t for t in set(direct[q])
                                      if 20*sum(c>=t for c in direct[q])>=19*len(rows))
                            assert floor==res[label]["quota_floor95"]
                            info["lottery_checks"]+=1
                        for h,key in ((4,"gain"),(5,"capture")):
                            lo,_,hi=res["G_minus_U_"+key]
                            assert (lo,hi)==(min(direct[h]),max(direct[h]))
                            info["difference_checks"]+=1
                        if not cuts:
                            q=Counter(grades[:k])
                            routine=sum(C[y][0] for y in truth)
                            table=defaultdict(set)
                            for x,y in zip(*direct[:2]):
                                table[routine-x].add(y)
                            for val,ys in table.items():
                                assert matched_score(cm,q,val)==sorted(ys)
                                info["matched_score_queries"]+=1
                        sumcost+=max(direct[0])-min(direct[0])
                        sumurgent+=max(direct[1])-min(direct[1])
                    assert parts_cost(g,cuts)==sumcost
                    assert parts_cost(u,cuts)==sumurgent
    return dict(info)


def path_checks():
    """Direct assignments versus the projection of all monotone paths."""
    rng=Random(1906)
    info=Counter()
    for n in (4,5,6):
        for _ in range(8):
            labels=tuple(rng.choice((0,1,2,3,4)) for _ in range(n-1))+(4,)
            pool=sorted(set(permutations(labels)))
            m=tuple(labels.count(y) for y in V)
            v=release([4]*n,labels,list(range(n)))
            k1,k2=2,3
            for overlap_size in range(max(0,k1+k2-n),min(k1,k2)+1):
                a=[0,1]
                b=list(range(overlap_size))+list(range(2,2+k2-overlap_size))
                def counts(row,idx):
                    return tuple(sum(row[i]==y for i in idx) for y in V)
                pairs={(counts(r,a),counts(r,b)) for r in pool}
                possible=product(set(x for x,y in pairs),set(y for x,y in pairs))
                for x,y in possible:
                    assert overlap(x,y,m,overlap_size)==((x,y) in pairs)
                    info["intersections"]+=1
            n0=5045
            ks=(2,3,n-1)
            def loss(row,k):
                return sum(C[y][4 if i<k else 0] for i,y in enumerate(row))
            base=sum(C[y][0] for y in labels)
            for digits in (None,1,2,3):
                def report(z):
                    if digits is None:
                        return z
                    # Half up using exact fractions.
                    return (F(z*10**digits,n0)+F(1,2))//1
                matches=[r for r in pool if all(report(loss(r,k))==report(loss(labels,k))
                                                  for k in ks)]
                levels=[]
                for k in ks:
                    z=loss(labels,k)
                    lo,hi=score_window(z,n0,digits)
                    scores=[y for y in range(max(0,z-1010),z+1011) if report(y)==report(z)]
                    assert scores==list(range(max(0,lo),hi+1))
                    levels.append(list(states(m,k,base+10*k-hi,base+10*k-lo)))
                filtered=prune(levels)
                for k,L in zip(ks,filtered):
                    assert set(L)=={tuple(r[:k].count(z) for z in V) for r in matches}
                    info["projections"]+=1
                info["permutations"]+=len(pool)
    return dict(info)


def robust():
    """Exhaustive disclosure designs and urgent placements for nonuniform weights."""
    rng=Random(3498)
    info=Counter()
    for m in range(3,11):
        for trial in range(6):
            W=[rng.choice((0,0,1,2,5))for _ in range(m)]
            W[-1]=0
            pos=(list(range(m+1)) if trial%2==0 else
                 [0]+sorted(rng.sample(range(1,m),min(m-1,4)))+[m])
            U=rng.randint(0,m//2)
            h=min(len(pos)-1,1+trial%4)
            result=robust_grid(pos,[0]+list(accumulate(W)),U,h)
            best=None
            for cuts in combinations(range(1,len(pos)-1),h-1):
                largest=0
                ends=(0,)+cuts+(len(pos)-1,)
                for placement in combinations(range(m),U):
                    hits=set(placement)
                    total=0
                    for a,b in zip(ends,ends[1:]):
                        x,y=pos[a],pos[b]
                        p=len(hits.intersection(range(x,y)))
                        for k in range(x+1,y+1):
                            upper=min(p,k-x)
                            lower=max(0,p-(y-k))
                            total+=W[k-1]*(upper-lower)
                    largest=max(largest,total)
                    info["assignments"]+=1
                score,allocation=worst(pos,[0]+list(accumulate(W)),U,cuts)
                assert largest==score and sum(allocation)==U
                if best is None or score<best:
                    best=score
                info["partitions"]+=1
            assert best==result["width_sum"]
            info["instances"]+=1
    return dict(info)


def actual(v):
    """Rebuild score supports by indexing every possible eligible histogram."""
    n=totals(v)["n"]
    m=v["grade_by_label"][4]
    d=defaultdict(list)
    for counts in product(*(range(q+1)for q in m[1:])):
        # Recover directly from the challenge cost matrix.
        vals=(0,)+counts
        benefit=sum(vals[i]*(C[i][0]-C[i][4]+10) for i in range(1,5))
        d[benefit].append(counts)
    queries=0
    for name in ("G","U"):
        for j in range(1,41):
            k=cut(n,j)
            row=candidates(v,name,j,3)[1]
            total=totals(v)["routine_cost"]-sum(row[y]*(C[y][0]-C[y][4]) for y in V)
            for digits in (None,3,2):
                lo,hi=score_window(total,n,digits)
                expected=set()
                for value in range(lo,hi+1):
                    for positives in d.get(totals(v)["routine_cost"]+10*k-value,()):
                        rest=k-sum(positives)
                        if 0<=rest<=m[0]:
                            expected.add((rest,)+positives)
                found,_=candidates(v,name,j,digits)
                assert expected==set(found)
                queries+=1
    return {"queries":queries,"histograms":sum(map(len,d.values()))}


def extrema_tests():
    """Compare simultaneous lower curves against every permutation."""
    cases=checks=infeasible=0
    rng=Random(2990)
    for n in range(4,8):
        for _ in range(5):
            labels=[rng.choice(tuple(V))for _ in range(n-1)]+[4]
            rows=sorted(set(permutations(labels)))
            m=tuple(labels.count(y)for y in V)
            slots=sorted(rng.sample(range(1,n),3))
            def valuation(x,k):
                return sum(C[y][0]-C[y][4] for y in x[:k])
            for pad in (0,1,1000):
                req=[valuation(labels,k)+pad for k in slots]
                count=[tuple(row[:k].count(4)for k in slots)for row in rows
                       if all(valuation(row,k)>=g for k,g in zip(slots,req))]
                b=bounds_curve(m,slots,req)
                cases+=1
                checks+=len(rows)
                if not count:
                    assert b is None
                    infeasible+=1
                    continue
                p,q=b
                assert tuple(p) in count and tuple(q) in count
                assert all(a<=x<=b for u in count for x,a,b in zip(u,p,q))
    return {"cases":cases,"permutations":checks,"infeasible":infeasible}


def trade_tests(m):
    """Exhaust nonurgent differences with direct evaluation of the cost table."""
    cnt=0
    feasible={}
    value=[C[y][4]-C[y][0] for y in V]
    for b,c,f in product(*(range(-q,q+1) for q in m[1:4])):
        cnt+=1
        change=sum(z*(value[y]-value[0])for y,z in enumerate((0,b,c,f)))
        d,rem=divmod(change,value[4]-value[0])
        if rem or d<=0 or d>m[4]:
            continue
        diff=(d-b-c-f,b,c,f,-d)
        if abs(diff[0])>m[0]:
            continue
        length=sum(abs(x) for x in diff)//2
        assert sum(diff)==0 and sum(i*j for i,j in zip(diff,value))==0
        feasible[d]=min(feasible.get(d,length),length)
    assert tradebook(m)==feasible
    return {"vectors":cnt,"urgent_gaps":sorted(feasible)}


def direct_grid(v):
    """Try all 9,880 three-cut plans, using direct single-bin enumerations.

    Evaluate each plan's worst urgent allocation by an ordinary resource DP.
    Neither the marginal price enumeration nor the Monge property is used.
    """
    m=v["grade_by_label"][4]
    n=totals(v)["n"]
    U=m[4]
    K=cut(n,40)
    pos=[cut(n,j)for j in range(41)]+[sum(m)]
    by=Counter()
    for b,a,y,z in v["G"]["counts"]:
        if y==4:
            by[b]+=z
    cum=list(accumulate([0]+[by[j]for j in range(1,42)]))
    w={}
    for i in range(len(pos)-1):
        for j in range(i+1,len(pos)):
            m0=pos[j]-pos[i]
            c=min(pos[j],K)-pos[i]
            def total(q):
                # Sum of [min(z,q) - max(0,z-m+q)] over z=1,...,c.
                h=max(0,c-q)
                a=max(0,c+q-m0)
                return c*(c+1)//2-h*(h+1)//2-a*(a+1)//2
            w[i,j]=[total(q)for q in range(min(U,m0)+1)]
    # Split each plan at its middle cut and cache both two-bin frontiers.
    def join(f,g):
        r=[-1]*(U+1)
        for a,x in enumerate(f):
            for b,y in enumerate(g[:U+1-a]):
                if x+y>r[a+b]:
                    r[a+b]=x+y
        return r
    first={(i,j):join(w[0,i],w[i,j])for i,j in combinations(range(1,41),2)}
    last={(j,k):join(w[j,k],w[k,41])for j,k in combinations(range(1,41),2)}
    minima=[]
    for i,j,k in combinations(range(1,41),3):
        a=first[i,j]
        b=last[j,k]
        opt=max(x+y for x,y in zip(a,reversed(b)) if x>=0 and y>=0)
        actual=sum(w[r,s][cum[s]-cum[r]]for r,s in zip((0,i,j,k),(i,j,k,41)))
        assert opt>=actual
        minima.append((opt,actual,i,j,k))
    robust=min(p[0]for p in minima)
    realized=min(p[1]for p in minima)
    ref=robust_grid(pos,[min(i,K)for i in range(sum(m)+1)],U,4)
    assert robust==ref["width_sum"]
    assert realized==design(areas(v,URGENT),4)[4][0]
    return {"plans":len(minima),"worst_optimum":robust,"realized_optimum":realized,
            "robust_optimal_plans":sum(p[0]==robust for p in minima),
            "actual_optimal_plans":sum(p[1]==realized for p in minima)}


def all_unweighted():
    """Every placement and all integer partitions for M up to eight."""
    tests=patterns=instances=0
    for M in range(2,9):
        for K in range(1,M+1):
            positions=tuple(range(1,min(K+1,M)))
            for U in range(M//2+1):
                options=list(combinations(range(1,M+1),U))
                for h in range(1,len(positions)+2):
                    best=10**9
                    peak=10**9
                    for cuts in combinations(positions,h-1):
                        edges=(0,)+cuts+(M,)
                        worst_sum=worst_peak=0
                        for S in options:
                            area=0
                            width=0
                            for x,y in zip(edges,edges[1:]):
                                z=sum(x<i<=y for i in S)
                                for t in range(x+1,min(y,K)+1):
                                    diff=min(t-x,z)-max(0,t-y+z)
                                    area+=diff
                                    width=max(width,diff)
                            worst_sum=max(worst_sum,area)
                            worst_peak=max(worst_peak,width)
                            tests+=1
                        best=min(best,worst_sum)
                        peak=min(peak,worst_peak)
                        patterns+=1
                    assert closed_design(M,K,U,h)["sum"]==best
                    assert attainable_peak(M,K,U,h,peak)
                    if peak:
                        assert not attainable_peak(M,K,U,h,peak-1)
                    instances+=1
    return {"cases":instances,"partitions":patterns,"placements":tests}


def run(public):
    return {"uniform":all_unweighted(),"floor_curves":extrema_tests(),
            "trades":[trade_tests(m)for m in ([2151,13,10,23,37],[2928,22,12,39,51])],
            "grid":direct_grid(public["profiles"]["with_change"]["test"]),
            "spacing":spacing(),"lottery":finite(),"paths":path_checks(),"robust":robust(),
            "field":{name:actual(q["test"])for name,q in public["profiles"].items()}}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization")
    p=json.loads((ROOT/"evidence"/"scania_profiles.json").read_text())
    r=run(p)
    assert r==json.loads((ROOT/"evidence"/"scania_stress.json").read_text())
    print("PASS field checks, reporter spacing, joint labels, lottery and minimax design")
