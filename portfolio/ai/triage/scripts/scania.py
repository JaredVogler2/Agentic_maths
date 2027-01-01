"""Exact capacity and disclosure checks for SCANIA Component X.

Only Python's standard library is used for the finite audit. The input
consists of aggregate tables and grade schedules, without truck identifiers.

The main entry is study(). Functions are grouped in the order below.
  summarize, audit          tables, loss ranges and shuffling benchmarks
  areas, design             fixed-ranking partition optimization
  matched_score, precision  exact and rounded display projections
  robust_grid               minimax choice on an arbitrary reporting grid
  coherent, coupled         joint order feasibility and pruning
  closed_design             uniform integer grid and sharp report counts
  paired_floors             linked witnesses under all eighty loss ceilings
  tradebook, ambiguity      sharp unconstrained equal-total differences

Half-percent steps are encoded by 1,...,40, plus 41 for the alert tail.
The letters G and U refer to the estimated-gain and urgent-risk queues.
"""
from bisect import bisect_left
from collections import Counter,defaultdict,deque
from fractions import Fraction as F
from itertools import accumulate, combinations, permutations
from math import comb
from pathlib import Path
from random import Random
import json

ROOT=Path(__file__).resolve().parents[1]
C=((0,7,8,9,10),(200,0,7,8,9),(300,200,0,7,8),
   (400,300,200,0,7),(500,400,300,200,0))
V=range(5)
A=range(1,5)
BENEFIT={a:tuple(C[y][0]-C[y][a] for y in V) for a in A}
URGENT={a:(0,0,0,0,1) for a in A}
STEPS=40
END=STEPS+1
CHECK=(2,4,10,20,40)
def cut(n,j):
    return (n*j+199)//200

def matrix(items):
    cnt=Counter(items)
    return [[cnt[a,y] for y in V] for a in V]

def columns(rows):
    return list(map(sum,zip(*rows)))

def totals(v):
    cm=v["grade_by_label"]
    hist=columns(cm)
    return {"n":sum(hist),"labels":hist,
            "nominal_cost":sum(C[y][a]*cm[a][y] for a in V for y in V),
            "routine_cost":sum(C[y][0]*hist[y] for y in V),
            "nominal_correct":sum(cm[y][y] for y in V),
            "positive":sum(map(sum,cm[1:])),"immediate_urgent":cm[4][4]}

# --- Nominal grades, priority queues and release tables ---


def summarize(y,posterior):
    """Aggregate before publishing. No raw labels, scores or IDs are returned."""
    n=len(y)
    assert len(posterior)==n and all(sum(p)==10**9 for p in posterior)
    tie=list(range(n))
    Random(20260619).shuffle(tie)
    nominal=[]
    benefit=[]
    for p in posterior:
        e=[sum(p[t]*C[t][a] for t in V) for a in V]
        b=min(e)
        a=e.index(b)
        nominal.append(a)
        benefit.append(e[0]-b)
    eligible=[i for i,a in enumerate(nominal) if a]
    assert all(benefit[i]>0 for i in eligible)
    G=sorted(eligible,key=lambda i:(-benefit[i],tie[i]))
    U=sorted(eligible,key=lambda i:(-posterior[i][4],tie[i]))
    v={"grade_by_label":matrix(zip(nominal,y))}
    grid=[cut(n,i) for i in range(1,STEPS+1)]
    band={}
    for name,seq in (("G",G),("U",U)):
        band[name]={i:bisect_left(grid,j)+1 for j,i in enumerate(seq,1)}
        table=Counter((band[name][i],nominal[i],y[i]) for i in seq)
        v[name]={"grades":"".join(str(nominal[i]) for i in seq),
                 "counts":[[*key,z] for key,z in sorted(table.items())]}
    pairs=Counter((band["G"][i],band["U"][i],nominal[i]) for i in G)
    v["paired_bands"]=[[*key,z] for key,z in sorted(pairs.items())]
    # Summary over all integral capacities. Exact individual outcomes stay local.
    extra={"eligible":len(G),"benefit_tie_excess":len(G)-len(set(benefit[i] for i in G)),
           "urgent_tie_excess":len(U)-len(set(posterior[i][4] for i in U))}
    perf=Counter()
    delta=urgent=0
    for i in range(grid[-1]):
        if i<len(G):
            a,b=G[i],U[i]
            delta+=BENEFIT[nominal[a]][y[a]]-BENEFIT[nominal[b]][y[b]]
            urgent+=int(y[a]==4)-int(y[b]==4)
        perf["cost_"+("G" if delta>0 else "U" if delta<0 else "tie")]+=1
        perf["urgent_"+("G" if urgent>0 else "U" if urgent<0 else "tie")]+=1
        perf["opposite_order"]+=int(delta*urgent<0)
        perf["G_cost_and_U_urgent"]+=int(delta>0 and urgent<0)
        perf["max_G_benefit"] = max(perf["max_G_benefit"],delta)
        perf["max_U_benefit"] = max(perf["max_U_benefit"],-delta)
        perf["max_G_capture"] = max(perf["max_G_capture"],urgent)
        perf["max_U_capture"] = max(perf["max_U_capture"],-urgent)
    extra["all_integer_caps"]=dict(perf)
    return v,extra


def check_view(v):
    t=totals(v)
    n,m=t["n"],t["positive"]
    for name in ("G","U"):
        seq=v[name]["grades"]
        assert len(seq)==m and all(z in "1234" for z in seq)
        targets=matrix((a,y) for _,a,y,z in v[name]["counts"] for _ in range(z))
        assert targets[1:]==v["grade_by_label"][1:]
        grid=[cut(n,j)for j in range(1,STEPS+1)]
        sched=Counter((bisect_left(grid,j)+1,int(z)) for j,z in enumerate(seq,1))
        observed=Counter()
        for b,a,y,z in v[name]["counts"]:
            assert z>0 and a in A and y in V
            observed[b,a]+=z
        joint=Counter()
        for b,d,a,z in v["paired_bands"]:
            assert z>0 and 1<=b<=END and 1<=d<=END and a in A
            joint[b if name=="G" else d,a]+=z
        assert sched==observed==joint


# --- Sharp endpoints conditional on cells and within-cell randomization ---


def extremes(cnt,values,num):
    """Lower and upper total over num assigned labels, and exact mean."""
    assert 0<=num<=sum(cnt)
    def smallest(direction):
        left=num
        value=0
        for y in sorted(V,key=lambda i:direction*values[i]):
            q=min(left,cnt[y])
            value+=q*values[y]
            left-=q
        return value
    mean=F(sum(x*y for x,y in zip(cnt,values))*num,max(sum(cnt),1))
    return smallest(1),smallest(-1),mean


def law(cnt,z):
    N=sum(cnt)
    H=cnt[4]
    if z==0 or H==0:
        return {0:1}
    if z==N:
        return {H:1}
    return {k:comb(H,k)*comb(N-H,z-k)
            for k in range(max(0,z-N+H),min(z,H)+1)}


def convolve(a,b):
    out=Counter()
    for i,z in a.items():
        for j,w in b.items():
            out[i+j]+=z*w
    return dict(out)


def partition(v,cuts):
    cells=defaultdict(lambda:[0]*5)
    for b,a,y,z in v["G"]["counts"]:
        cells[bisect_left(cuts,b),a][y]+=z
    return dict(cells)


def loss(p):
    return str(p) if not isinstance(p,int) else str(F(p))


def audit(v,cuts,step):
    """G, U and G-U, with one unknown label per vehicle."""
    t=totals(v)
    n=t["n"]
    cells=partition(v,cuts)
    count=defaultdict(Counter)
    for g,u,a,z in v["paired_bands"]:
        count[bisect_left(cuts,g),a][int(g<=step),int(u<=step)]+=z
    out={"slots":cut(n,step)}
    for name in ("G","U"):
        lo=urgent=severe=0
        dist={0:1}
        expected=F(0)
        for b,a,y,z in v[name]["counts"]:
            if b<=step:
                lo+=z*BENEFIT[a][y]
                urgent+=z*(y==4)
                severe+=z*(y==a==4)
        actual=t["routine_cost"]-lo
        floor=ceiling=0
        for key,cnt in cells.items():
            z=sum(f for pair,f in count[key].items() if pair[0 if name=="G" else 1])
            low,high,avg=extremes(cnt,BENEFIT[key[1]],z)
            floor+=low
            ceiling+=high
            expected+=avg
            dist=convolve(dist,law(cnt,z))
        total=sum(dist.values())
        support=sorted(dist)
        # Largest h with P(captures >= h) >= 0.95.
        h=max(i for i in support if 20*sum(w for j,w in dist.items() if j>=i)>=19*total)
        out[name]={"cost":actual,"captured":urgent,"immediate":severe,
                   "cost_range":[t["routine_cost"]-ceiling,t["routine_cost"]-floor],
                   "capture_range":[support[0],support[-1]],
                   "quota_mean_cost":loss(t["routine_cost"]-expected),
                   "quota_mean_capture":loss(F(sum(w*i for i,w in dist.items()),total)),
                   "quota_floor95":h,
                   "quota_tail_ppm_up":-(-sum(w for i,w in dist.items() if i>=urgent)*10**6//total)}
        for nm,truth in (("capture_range",urgent),("cost_range",actual)):
            low,high=out[name][nm]
            assert low<=truth<=high
    for name,values,real in (
        ("G_minus_U_gain",BENEFIT,out["U"]["cost"]-out["G"]["cost"]),
        ("G_minus_U_capture",URGENT,out["G"]["captured"]-out["U"]["captured"])):
        mn=mx=0
        for key,cnt in cells.items():
            plus,minus=count[key][1,0],count[key][0,1]
            a=key[1]
            low,high,_=extremes(cnt,values[a],plus)
            l,h,_=extremes(cnt,values[a],minus)
            mn+=low-h
            mx+=high-l
        assert mn<=real<=mx
        out[name]=[mn,real,mx]
    return out


# --- Reporting design with observed band margins ---


def thresholds(v):
    levels=sorted(set(v))
    return [(b-a,tuple(i for i,w in enumerate(v) if w>=b)) for a,b in zip(levels,levels[1:])]


def hinges(grades,K):
    """H_a(t)=sum_{k=1}^K (number of grade a through k - t)_+."""
    out={}
    for a in A:
        m=grades.count(str(a))
        hist=[0]*(m+1)
        z=0
        for i in range(K):
            z+=int(i<len(grades) and int(grades[i])==a)
            hist[z]+=1
        current=0
        h=[0]*(m+1)
        for i in range(m-1,-1,-1):
            current+=hist[i+1]
            h[i]=h[i+1]+current
        out[a]=h
    return out


def areas(v,values):
    """Exact width sums at every integral cap for all candidate intervals."""
    n=totals(v)["n"]
    H=hinges(v["G"]["grades"],cut(n,STEPS))
    weights={a:thresholds(values[a]) for a in A}
    cells=defaultdict(lambda:[0]*5)
    for b,a,y,z in v["G"]["counts"]:
        cells[b,a][y]+=z
    w={}
    start={a:0 for a in A}
    for left in range(END):
        counter={a:[0]*5 for a in A}
        for right in range(left+1,END+1):
            value=0
            for a in A:
                t=counter[a]
                t[:]=[i+j for i,j in zip(t,cells[right,a])]
                m=sum(t)
                h=H[a]
                b=start[a]
                for gap,idx in weights[a]:
                    q=sum(t[i] for i in idx)
                    value+=gap*(h[b]-h[b+q]-h[b+m-q]+h[b+m])
            w[left,right]=value
        for a in A:
            start[a]+=sum(cells[left+1,a])
    return w


def parts_cost(w,cuts):
    return sum(w[i,j] for i,j in zip((0,)+tuple(cuts),tuple(cuts)+(END,)))


def design(w,max_bands=8):
    """DP and a separate monotone-minimizer recursion. Ties use smallest split."""
    for i in range(END-1):
        for j in range(i+2,END):
            assert w[i,j]+w[i+1,j+1]<=w[i,j+1]+w[i+1,j]
    best={j:(w[0,j],()) for j in range(1,END+1)}
    ans={1:best[END]}
    for h in range(2,max_bands+1):
        def opt(j,lo,hi):
            return min((best[i][0]+w[i,j],i) for i in range(lo,min(hi+1,j)))
        table={}
        def divide(l,r,lo,hi):
            if l>r:
                return
            mid=(l+r)//2
            val,split=opt(mid,lo,hi)
            table[mid]=(val,split)
            divide(l,mid-1,lo,split)
            divide(mid+1,r,split,hi)
        divide(h,END,h-1,END-1)
        choices={j:opt(j,h-1,j-1) for j in range(h,END+1)}
        assert choices==table
        best={j:(v,best[i][1]+(i,)) for j,(v,i) in table.items()}
        ans[h]=best[END]
        assert parts_cost(w,ans[h][1])==ans[h][0]
    return ans


def benchmark(profiles):
    out={}
    test=profiles["test"]
    val=profiles["validation"]
    check_view(test)
    check_view(val)
    out["ordinary"]=totals(test)
    out["development"]=totals(val)
    out["base"]={str(i):audit(test,(),i) for i in CHECK}
    out["curves"]={}
    costs={k:areas(test,v) for k,v in (("gain",BENEFIT),("urgent",URGENT))}
    for goal,values in (("gain",BENEFIT),("urgent",URGENT)):
        initial=design(areas(val,values))
        best=design(costs[goal])
        out["curves"][goal]={}
        for h in (1,2,4,8):
            options=(("transferred",initial[h][1]),("equal",tuple(i*STEPS//h for i in range(1,h))),
                     ("hindsight",best[h][1]))
            by={}
            for name,cuts in options:
                by[name]={"steps":list(cuts),
                          **{key:parts_cost(w,cuts) for key,w in costs.items()}}
                assert by[name][goal]>=best[h][0]
            out["curves"][goal][str(h)]=by
        learned=tuple(initial[4][1])
        out[goal+"_four"]={str(i):audit(test,learned,i) for i in CHECK}
    return out


# --- Discrete score reports on the same physical vehicles ---


def matched_score(cm,quota,gain):
    """All feasible numbers of urgent recipients under one exact cost.

    Bit index combines the gain relative to filling with routine vehicles
    and the number of class-4 totals, with no carry into the gain part.
    """
    base=1+sum(t[4] for t in cm)
    target=gain-sum(BENEFIT[a][0]*quota[a] for a in A)
    if target<0:
        return []
    mask=(1<<((target+1)*base))-1
    reachable=1
    for a in A:
        cnt=cm[a]
        z=quota[a]
        lo=max(0,z-cnt[0])
        hi=min(z,sum(cnt[1:]))
        bins=[]
        for y in range(1,5):
            left=cnt[y]
            step=1
            w=(BENEFIT[a][y]-BENEFIT[a][0])*base+int(y==4)
            assert w>0
            while left:
                use=min(left,step)
                if use<=hi:
                    bins.append((use,use*w))
                left-=use
                step*=2
        if lo==0 and hi==sum(cnt[1:]):
            for _,cost in bins:
                reachable |= (reachable<<cost)&mask
        elif hi:
            dp=[reachable]+[0]*hi
            for size,cost in bins:
                for k in range(hi,size-1,-1):
                    dp[k]|=(dp[k-size]<<cost)&mask
            reachable=0
            for k in range(lo,hi+1):
                reachable|=dp[k]
            del dp
    row=reachable>>(base*target)
    return [i for i in range(base) if row>>i&1]


def fixed_report(v,steps=CHECK):
    cm=v["grade_by_label"]
    n=totals(v)["n"]
    out={}
    for j in steps:
        result={}
        for name in ("G","U"):
            selected=Counter(int(a)for a in v[name]["grades"][:cut(n,j)])
            gain=sum(BENEFIT[a][y]*f for b,a,y,f in v[name]["counts"] if b<=j)
            real=sum(f for b,a,y,f in v[name]["counts"] if b<=j and y==4)
            feasible=matched_score(cm,selected,gain)
            assert real in feasible
            result[name]={"urgent":real,"feasible":feasible,
                          "quotas":[selected[a] for a in A]}
        out[str(j)]=result
    return out


COIN=(201,302,403,510)


def score_window(total,n,digits):
    if digits is None:
        return total,total
    scale=10**digits
    display=(2*total*scale+n)//(2*n)
    return (((2*display-1)*n+2*scale-1)//(2*scale),
            ((2*display+1)*n+2*scale-1)//(2*scale)-1)


def states(m,k,lo,hi):
    """All cumulative counts at one capacity under integral gain bounds."""
    for i in range(min(k,m[1])+1):
        for j in range(min(k-i,m[2])+1):
            for l in range(min(k-i-j,m[3])+1):
                residual=k-i-j-l
                value=201*i+302*j+403*l
                start=max(0,residual-m[0],(lo-value+509)//510)
                end=min(residual,m[4],(hi-value)//510)
                for u in range(start,end+1):
                    yield (residual-u,i,j,l,u)


def below(a,b):
    return all(x<=y for x,y in zip(a,b))


def prune(lists):
    f=[lists[0]]
    for levels in lists[1:]:
        f.append([x for x in levels if any(below(prev,x) for prev in f[-1])])
    out=[f[-1]]
    for levels in reversed(f[:-1]):
        out.append([x for x in levels if any(below(x,nxt) for nxt in out[-1])])
    return out[::-1]


def candidates(v,name,j,d):
    assert set(v[name]["grades"])=={"4"}
    meta=totals(v)
    n=meta["n"]
    k=min(cut(n,j),meta["positive"])
    real=tuple(sum(f for b,a,z,f in v[name]["counts"] if z==y and b<=j)
               for y in V)
    assert sum(real)==k
    m=v["grade_by_label"][4]
    const=meta["routine_cost"]+10*k
    value=const-sum(x*w for x,w in zip(real[1:],COIN))
    lo,hi=score_window(value,n,d)
    pool=list(states(m,k,const-hi,const-lo))
    assert real in pool
    return pool,real


def overlap(a,b,m,o):
    lo=sum(max(0,i+j-z) for i,j,z in zip(a,b,m))
    hi=sum(min(i,j)for i,j in zip(a,b))
    return lo<=o<=hi


def paths(v,steps,d):
    m=v["grade_by_label"][4]
    rec={}
    all_states={}
    for name in ("G","U"):
        levels,obs=zip(*(candidates(v,name,j,d) for j in steps))
        all_states[name]=levels
        fixed=prune(levels)
        assert all(z in f for z,f in zip(obs,fixed))
        rec[name]=[{"observed":z[4],"states":len(p),"linked_states":len(f),
                    "alone":sorted(set(x[4] for x in p)),
                    "linked":sorted(set(x[4] for x in f))}
                   for p,f,z in zip(levels,fixed,obs)]
    if len(steps)==5 and (d is None or d>=3):
        rec["between"]=[]
        for k,p,q in zip(steps,all_states["G"],all_states["U"]):
            o=sum(z for b,c,a,z in v["paired_bands"] if b<=k and c<=k)
            rec["between"].append(sorted(set(x[4]-y[4] for x in p for y in q
                                                if overlap(x,y,m,o))))
    return rec


def precision(v):
    out={}
    for d in (None,3,2):
        key="exact" if d is None else "d"+str(d)
        out[key]=paths(v,CHECK,d)
        out[key+"_all"]={}
        many=paths(v,tuple(range(1,STEPS+1)),d)
        for name in ("G","U"):
            rows=many[name]
            out[key+"_all"][name]={}
            for how in ("alone","linked"):
                out[key+"_all"][name][how]={
                    "unique":sum(len(t[how])==1 for t in rows),
                    "widths":[max(t[how])-min(t[how]) for t in rows],
                    "sum_candidates":sum(len(t[how]) for t in rows)}
    return out


# --- Minimax design on a candidate grid, with placement adversarial ---


def robust_width(v,transferred=None):
    """Minimize worst-case integrated urgent ambiguity, one active grade.

    Prior information is only the original nominal confusion matrix. Use
    nonnegative unit weights through the twentieth-percentile capacity.
    """
    h=4
    meta=totals(v)
    m=meta["positive"]
    U=v["grade_by_label"][4][4]
    assert set(v["G"]["grades"])=={"4"} and U<=m//2
    K=cut(meta["n"],STEPS)
    pos=[0]+[min(m,cut(meta["n"],j)) for j in range(1,STEPS+1)]+[m]
    weights=[min(i,K) for i in range(m+1)]
    opt=robust_grid(pos,weights,U,h)
    cuts=opt["cuts"]
    assert worst(pos,weights,U,cuts)[0]==opt["width_sum"]
    real=areas(v,URGENT)
    for name,c in (("equal",[10,20,30]),("endpoint",[13,27,40]),("planned",[10,20,40]),
                   ("transferred",transferred or cuts),("minimax",cuts),("hindsight",list(design(real,h)[h][1]))):
        score=parts_cost(real,c)
        bound,allocation=worst(pos,weights,U,c)
        assert score<=bound and opt["width_sum"]<=bound
        opt[name]={"steps":c,"observed_sum":score,"worst_sum":bound,
                   "adversarial_urgent":allocation}
    return opt


def marginal(pos,W,left,right,q):
    """Decreasing nonnegative part of the integrated width increments."""
    a,b=pos[left],pos[right]
    return [W[b-r]-W[a+r-1] for r in range(1,min(q,(b-a)//2)+1)]


def worst(pos,W,U,cuts):
    edges=list(zip([0]+list(cuts),list(cuts)+[len(pos)-1]))
    # Include the middle zero for odd lengths, for feasible allocations.
    options=[]
    for j,(a,b) in enumerate(edges):
        options.extend((v,j) for v in marginal(pos,W,a,b,U))
        if (pos[b]-pos[a])%2:
            options.append((0,j))
    chosen=sorted(options,reverse=True)[:U]
    assert len(chosen)==U
    allocation=Counter(i for v,i in chosen)
    return sum(v for v,i in chosen),[allocation[j] for j in range(len(edges))]


def robust_grid(pos,W,U,h):
    """Enumeration of possible shadow prices and Monge minima."""
    assert 0<=U<=pos[-1]//2
    last=len(pos)-1
    curves={}
    slopes={0}
    for i in range(last):
        for j in range(i+1,last+1):
            values=marginal(pos,W,i,j,U)
            slopes.update(values)
            # No single bin can receive more than U urgent vehicles.
            curves[i,j]=([-x for x in values],[0]+list(accumulate(values)))
    def edge(i,j,penalty):
        arr,s=curves[i,j]
        at=bisect_left(arr,-penalty)
        return s[at]-at*penalty
    optimum=None
    for penalty in sorted(slopes):
        dist={j:(edge(0,j,penalty),()) for j in range(1,last+1)}
        for count in range(2,h+1):
            table={}
            def visit(l,r,low,high):
                if l>r:
                    return
                mid=(l+r)//2
                value,split=min((dist[k][0]+edge(k,mid,penalty),k)
                                for k in range(low,min(high+1,mid)))
                table[mid]=(value,dist[split][1]+(split,))
                visit(l,mid-1,low,split)
                visit(mid+1,r,split,high)
            visit(count,last,count-1,last-1)
            dist=table
        item=dist[last][0]+U*penalty,dist[last][1],penalty
        if optimum is None or item<optimum:
            optimum=item
    val,cuts,penalty=optimum
    return {"width_sum":val,"cuts":list(cuts),"lambda":penalty,"prices":len(slopes)}


# --- Feasibility witnesses and consistency checks across priority queues ---


def capacity_data(v,order):
    """Band-label marginals in the all-grade-four archive."""
    return Counter({(b,y):z for b,a,y,z in v[order]["counts"]})


def transport(cap,l,r):
    """A small integer augmenting-path calculation for a feasibility witness."""
    assert sum(l.values())==sum(r.values())
    src,sink=0,2*END+1
    g=defaultdict(dict)
    def add(i,j,w):
        if w:
            g[i][j]=w
            g[j][i]=0
    for i,z in l.items():
        add(src,i,z)
    for i,z in r.items():
        add(END+i,sink,z)
    for (i,j),z in cap.items():
        add(i,END+j,z)
    target=sum(l.values())
    while target:
        back={src:-1}
        todo=deque([src])
        while todo and sink not in back:
            i=todo.popleft()
            for j,w in g[i].items():
                if w and j not in back:
                    back[j]=i
                    todo.append(j)
        if sink not in back:
            return None
        k=sink
        step=target
        while k!=src:
            i=back[k]
            step=min(step,g[i][k])
            k=i
        k=sink
        while k!=src:
            i=back[k]
            g[i][k]-=step
            g[k][i]+=step
            k=i
        target-=step
    return {(i,j):g[END+j].get(i,0) for i,j in cap}


def coherent(v):
    """Construct at least one complete joint assignment from the public tables.

    Trying label orders is a witness search only. Failure would not prove
    infeasibility of a different instance.
    """
    assert set(v["G"]["grades"])==set(v["U"]["grades"])=={"4"}
    R,C0=capacity_data(v,"G"),capacity_data(v,"U")
    total=Counter({(i,j):z for i,j,a,z in v["paired_bands"]})
    for order in permutations((4,3,2,1)):
        cap=total.copy()
        feasible=True
        for y in order+(0,):
            left=Counter({i:R[i,y] for i in range(1,END+1)})
            right=Counter({j:C0[j,y] for j in range(1,END+1)})
            if y:
                alloc=transport(cap,left,right)
                if alloc is None:
                    feasible=False
                    break
            else:
                alloc=dict(cap)
            assert all(0<=z<=cap[i,j]for (i,j),z in alloc.items())
            assert all(sum(z for (i,j),z in alloc.items() if i==k)==left[k]
                       for k in range(1,END+1))
            assert all(sum(z for (i,j),z in alloc.items() if j==k)==right[k]
                       for k in range(1,END+1))
            cap.subtract(alloc)
        if feasible:
            assert all(z==0 for z in cap.values())
            return list(order)
    raise AssertionError("No witness found by the bounded search")


def coupled(v):
    """All forty three-decimal endpoints, sharing the same outcomes."""
    m=v["grade_by_label"][4]
    steps=range(1,STEPS+1)
    pools={}
    actual={}
    for q in ("G","U"):
        cand,obs=zip(*(candidates(v,q,j,3) for j in steps))
        pools[q]=prune(cand)
        actual[q]=obs
    G,U=pools["G"],pools["U"]
    before=[sum(map(len,row)) for row in (G,U)]
    size=lambda row:[k+1 for k,p in enumerate(row) if len({x[4]for x in p})>1]
    unresolved=[size(row) for row in (G,U)]
    for i,p in enumerate(G,1):
        for j,t in enumerate(U,1):
            o=sum(z for b,c,a,z in v["paired_bands"] if b<=i and c<=j)
            p[:]=[x for x in p if any(overlap(x,y,m,o) for y in t)]
            t[:]=[y for y in t if any(overlap(x,y,m,o) for x in p)]
    G,U=prune(G),prune(U)
    for name,S in (("G",G),("U",U)):
        assert all(z in s for z,s in zip(actual[name],S))
        assert not size(S)
    return {"states_before":before,"states_after":[sum(map(len,row))for row in (G,U)],
            "ambiguous_before":unresolved,"ambiguous_after":[size(G),size(U)]}


def minimal(v):
    """Enumerate zero, one and two extra mean-loss reports for queue G."""
    steps=range(1,STEPS+1)
    L={j:candidates(v,"G",j,3)[0]for j in steps}
    controls=[j for j in steps if j not in CHECK]
    trials=[]
    for n in range(3):
        good=[]
        count=0
        for extra in combinations(controls,n):
            count+=1
            requested=sorted(CHECK+extra)
            q=prune([L[t]for t in requested])
            if all(len({x[4] for x in q[requested.index(j)]})==1 for j in CHECK):
                good.append(list(extra))
        trials.append({"extra":n,"tried":count,"sufficient":len(good)})
        if good:
            return {"trials":trials,"successful":good}
    return {"trials":trials,"successful":[]}


def cadence(v):
    """Sharp display spacing on the all-positive-grade-four queue."""
    meta=totals(v)
    m=v["grade_by_label"][4]
    assert meta["n"]==5045 and m==[2151,13,10,23,37]
    pairs=[]
    for digits,h,offset,a,b in (
        (1,1,0,(3,4),(4,3)),
        (2,2,0,(1,1,2,4,3,3,0,3),(0,3,3,3,2,4,1,1)),
        (3,2,40,(1,1,2,4,3,3,0,3),(0,3,3,3,2,4,1,1)),
        (None,14,0,(1,)*12+(2,4)+(3,)*8+(0,)*6,
         (3,)*8+(0,)*6+(1,)*12+(2,4))):
        assert Counter(a)==Counter(b)
        left=Counter(dict(enumerate(m)))
        left.subtract((0,)*offset+a)
        assert min(left.values())>=0
        suffix=tuple(left.elements())
        def history(local):
            seq=(0,)*offset+local+suffix
            total=meta["routine_cost"]
            urgent=0
            scores=[]
            display=[]
            captures=[]
            for k,y in enumerate(seq,1):
                total-=BENEFIT[4][y]
                urgent+=int(y==4)
                if k%h==0 or k==len(seq):
                    scores.append(total)
                    display.append(total if digits is None else
                                   (2*total*10**digits+meta["n"])//(2*meta["n"]))
                    captures.append(urgent)
            return scores,display,captures
        a0,d0,u0=history(a)
        a1,d1,u1=history(b)
        assert d0==d1
        changes=[i for i,(j,k) in enumerate(zip(u0,u1)) if j!=k]
        assert len(changes)==1
        idx=changes[0]
        pairs.append({"decimals":digits,"step":h,"capacity":(idx+1)*h,
                      "totals":[a0[idx],a1[idx]],"counts":[u0[idx],u1[idx]],
                      "display_digits":d0[idx]})
    return pairs


# --- Closed formula on an integer grid, with unit weights up to K ---


def closed_design(M,K,U,h):
    """Closed expression and attaining cuts on the full, uniform integer grid.

    U is the minority count. The final band contains M-K fixed tail slots.
    """
    D=M-K
    assert 0<K<=M and 0<=U<=M//2 and 1<=h<=K+int(D>0)
    free=h-1+int(D==0)
    def equal_groups(r,b):
        q,t=divmod(r,b)
        return b*q*(q+1)//2+t*(q+1)
    def cost(lam):
        r=max(0,K-h*lam-free)
        levels=max(D-1,0)
        n=min(r,(2*h-1)*levels)
        return (lam*U+equal_groups(n,2*h-1)+
                (r-n)*levels+equal_groups(r-n,2*h))
    a,b=0,K
    while a<b:
        mid=(a+b)//2
        if cost(mid+1)>=cost(mid):
            b=mid
        else:
            a=mid+1
    penalty=a
    exact=cost(penalty)
    counts=[1]*(h-1)+[int(D==0)]
    left=K-free
    for i in range(h):
        extra=min(penalty,left)
        counts[i]+=extra
        left-=extra
    price=1
    while left:
        for i in range(h):
            limit=2 if i<h-1 or price>=D else 1
            extra=min(limit,left)
            counts[i]+=extra
            left-=extra
        price+=1
    assert sum(counts)==K and counts[-1]+D>0 and all(q>0 for q in counts[:-1])
    cuts=list(accumulate(counts[:-1]))
    realised,placement=worst(list(range(M+1)),[min(i,K) for i in range(M+1)],U,cuts)
    assert realised==exact
    return {"sum":exact,"cuts":cuts,"penalty":penalty,"allocation":placement}


def attainable_peak(M,K,U,h,q):
    D=M-K
    return U<=q or K<=(h-1)*(2*q+1)+max(q,2*q+1-D)


def free_grid(v):
    m=grades4(v)
    U=m[4]
    M=sum(m)
    K=cut(totals(v)["n"],STEPS)
    records={str(h):closed_design(M,K,U,h) for h in (1,2,3,4,6,7,8,36)}
    reference=5
    bands=next(h for h in range(1,K+1) if attainable_peak(M,K,U,h,reference))
    return {"designs":records,"max_width":reference,"peak_minimum_bands":bands}


# --- Linked loss ceilings ---


def grades4(v):
    assert set(v["G"]["grades"])==set(v["U"]["grades"])=={"4"}
    return v["grade_by_label"][4]


def bounds_curve(m,slots,gains):
    """Sharp lower and upper count curves under cumulative gain floors."""
    M=sum(m)
    U=m[4]
    assert len(slots)==len(gains) and all(0<k<M for k in slots)
    best=[0]+list(accumulate(BENEFIT[4][y] for y in (3,2,1,0)for _ in range(m[y])))
    req={}
    for k,g in zip(slots,gains):
        for q in range(max(0,k-M+U),min(U,k)+1):
            if 500*q+best[k-q]>=g:
                req[k]=q
                break
        else:
            return None
    req[0]=0
    req[M]=U
    lower=[max(z-max(0,k-t) for k,z in req.items()) for t in slots]
    return lower,[min(k,U) for k in slots]


def paired_floors(v):
    """Two fixed alert queues sharing one vector of outcomes.

    Check simultaneous extrema of all eighty urgent counts and the
    entire two-dimensional projection at the five percent staffing case.
    """
    m=grades4(v)
    n=totals(v)["n"]
    slots=[cut(n,j)for j in range(1,STEPS+1)]
    cap={(g,u):z for g,u,a,z in v["paired_bands"]}
    required=[]
    actual=[]
    lows=[]
    highs=[]
    for q in ("G","U"):
        bands=v[q]["counts"]
        targets=[sum(BENEFIT[a][y]*f for b,a,y,f in bands if b<=j)
                 for j in range(1,STEPS+1)]
        observed=[sum(f for b,a,y,f in bands if b<=j and y==4)
                  for j in range(1,STEPS+1)]
        lo,hi=bounds_curve(m,slots,targets)
        lows.append(lo)
        highs.append(hi)
        required.append(targets)
        actual.append(observed)
    common=sorted(cap,key=lambda t:(max(t),min(t),t))
    def check(plan):
        left=cap.copy()
        hist=m[:]
        increments=[[0]*END for _ in range(2)]
        urgency=[[0]*END for _ in range(2)]
        def place(y,needed,group):
            for x in group:
                if not needed:
                    break
                z=min(left.get(x,0),needed)
                assert z>=0
                if z:
                    left[x]-=z
                    hist[y]-=z
                    needed-=z
                    for i,b in enumerate(x):
                        increments[i][b-1]+=z*(BENEFIT[4][y]+10)
                        urgency[i][b-1]+=z*int(y==4)
            assert needed==0 and hist[y]>=0
        for z,group in plan:
            place(4,z,group)
        for y in (3,2,1):
            place(y,hist[y],common)
        assert not any(hist[1:]) and sum(left.values())==hist[0]
        slack=[]
        for i in range(2):
            gain=list(accumulate(increments[i]))
            differences=[a-10*k-b for a,k,b in zip(gain,slots,required[i])]
            assert min(differences)>=0
            slack.append(min(differences))
        return [list(accumulate(row))[:-1]for row in urgency],slack
    U=m[4]
    lowplan=[]
    if U==37:
        lowplan=[(1,[(39,39)]),(1,[(41,40)])]
    lowplan+=[(U-len(lowplan),[(41,41)])]
    low,lo_slack=check(lowplan)
    union=sum(z for x,z in cap.items() if min(x)==1)
    high,hi_slack=check([(union,[x for x in cap if min(x)==1]),
                         (U-union,[(2,2)])])
    assert low==lows and high==highs
    regions={i:[x for x in common if tuple(j<=10 for j in x)==i]
             for i in ((1,1),(1,0),(0,1),(0,0))}
    gap=sum(cap[x] for x in regions[1,0])
    assert gap==sum(cap[x]for x in regions[0,1])
    count=0
    slack=10**9
    for g in range(U+1):
        for u in range(U+1):
            if abs(g-u)>gap:
                continue
            z=min(g,u)
            counts=(z,g-z,u-z,U-max(g,u))
            observed,excess=check([(t,regions[i])for t,i in zip(counts,regions)])
            assert [q[9]for q in observed]==[g,u]
            slack=min(slack,*excess)
            count+=1
    return {"observed":actual,"low":low,"high":high,
            "minimum_gain_slack_low":lo_slack,"minimum_gain_slack_high":hi_slack,
            "one_sided_difference":gap,"five_percent_pairs":count,
            "minimum_gain_slack_pairs":slack}


def shared_trade(v,trades):
    """Place every nonzero label of each trade history on diagonal overlaps.

    The two queues then have identical cumulative loss and urgent coverage
    within a history. Across histories only their losses agree.
    """
    m=grades4(v)
    cap={(g,u):z for g,u,a,z in v["paired_bands"]}
    by=[cap.get((j,j),0)for j in range(1,END+1)]
    for side in (0,1):
        used=[0]*5
        cost=totals(v)["routine_cost"]
        last=0
        for j,(k,target,a,b) in enumerate(trades["witness"]):
            if j==0:
                extra=[0,1,1,19,0] if side==0 else [0,0,0,0,16]
            elif j<=21:
                extra=[0,0,0,0,1]
            elif j<=25:
                extra=[0,0,0,1,0]
            elif j<=34:
                extra=[0,0,1,0,0]
            else:
                extra=[0,2,0,0,0]
            assert sum(extra)<=by[j]
            cost+=10*(k-last)-sum(x*w for x,w in zip(extra[1:],COIN))
            used=[x+y for x,y in zip(used,extra)]
            assert cost==target and used[4]==(a,b)[side]
            last=k
        assert below(used,m)
        rest=sum(m[1:])-sum(used)
        assert rest<=by[-1]
    return {"within_band_intersection":by,"covered_checkpoints_per_history":2*STEPS}


# --- Sharp limits for equal exact totals ---


def tradebook(m):
    """Minimum altered prefix length for every possible urgent gap.

    Two equal-total histories use the same multiset of grade-4 truths m.
    The output ignores all numerical observed capacity scores.
    """
    R=(3*m[1]+4*m[2]+5*m[3])//102
    feasible={}
    for d in range(1,m[4]+1):
        for r in range(-R,R+1):
            for b in range(-m[1],m[1]+1):
                alt=(6*d-101*r,b,403*r-25*d-2*b,b+20*d-302*r,-d)
                if all(abs(x)<=z for x,z in zip(alt,m)):
                    assert sum(alt)==0 and sum(x*g for x,g in zip(alt,BENEFIT[4]))==0
                    slots=sum(max(x,0) for x in alt)
                    feasible[d]=min(slots,feasible.get(d,slots))
    return feasible


def ambiguity(m,N,L0,repetitions):
    """Sharp ambiguity at all forty checkpoints, with strictly falling loss.

    The two synthetic histories are not measured outcomes of either model.
    """
    minimum=tradebook(m)
    M=sum(m)
    rows=[]
    # Reserve one or two trades, then distribute the common nonroutine labels.
    remaining=[z-repetitions*b for z,b in zip(m,(5,1,1,19,16))]
    bundles=[(y,1) for y in (4,3,2) for _ in range(remaining[y])]
    bundles+=[(1,2)]*(remaining[1]//2)
    cum=[[0]*5 for _ in range(2)]
    cost=L0
    prev=0
    for j in range(1,STEPS+1):
        k=cut(N,j)
        h=k-prev
        if j<=repetitions:
            lo=[h-21,1,1,19,0]
            hi=[h-16,0,0,0,16]
        else:
            y,z=bundles[j-repetitions-1]
            lo=hi=[h-z,0,0,0,0]
            lo[y]=z
        vals=[]
        for cnt,inc in zip(cum,(lo,hi)):
            assert min(inc)>=0 and sum(inc)==h
            cnt[:]=[x+y for x,y in zip(cnt,inc)]
            assert below(cnt,m) and sum(cnt)==k
            vals.append(L0+sum(cnt[y]*(C[y][4]-C[y][0])for y in V))
        assert vals[0]==vals[1]<cost
        cost=vals[0]
        ceiling=max([0]+[d for d,s in minimum.items()if s<=min(k,M-k)])
        assert cum[1][4]-cum[0][4]==ceiling
        rows.append([k,cost,cum[0][4],cum[1][4]])
        prev=k
    return {"eligible_grade4":m,"minimum_swap":{str(i):v for i,v in minimum.items()},
            "witness":[list(x) for x in rows],"gap_sum":sum(t-s for _,_,s,t in rows)}


def third_party(primary):
    """Numerical facts from Dimidov, Jafarnejad and Frank (2026).

    arXiv:2606.12486v1, Tables III, VI and VII. Only the last predicted
    column is needed for the capacity experiment. No prediction list is assumed.
    """
    base=totals(primary)
    m=[2928,22,12,39,51]
    n=base["n"]
    L0=base["routine_cost"]
    assert base["labels"]==[4903,26,15,41,60] and below(m,base["labels"])
    report={"nominal_total":37733,"grade4_count":sum(m),"checkpoints":{}}
    for j in CHECK:
        k=cut(n,j)
        a,b,x=extremes(m,BENEFIT[4],k)
        p,q,y=extremes(m,URGENT[4],k)
        report["checkpoints"][str(j)]={
            "slots":k,"loss_range":[L0-b,L0-a],"captured_range":[p,q],
            "shuffle_mean_loss":str(L0-x),"shuffle_mean_captured":str(y)}
    report["ambiguity"]=ambiguity(m,n,L0,2)
    return report


def examples(v):
    """Three possible selected histograms behind one reported mean."""
    pool,truth=candidates(v,"G",40,3)
    profiles=[(963,13,8,23,2),(972,5,4,11,17),(967,13,9,2,18)]
    assert truth==profiles[1] and all(x in pool for x in profiles)
    assert {x[4] for x in pool}=={x[4] for x in profiles}
    L0=totals(v)["routine_cost"]
    return [{"counts":list(p),"score":L0-sum(x*y for x,y in zip(p,BENEFIT[4]))}
            for p in profiles]


def study(public):
    out={}
    for model,p in public["profiles"].items():
        report=benchmark(p)
        test=p["test"]
        report["supporting_flow"]={k:coherent(z)for k,z in p.items()}
        report["exact"]=fixed_report(test)
        report["precision"]=precision(test)
        report["paired"]=coupled(test)
        report["floors"]=paired_floors(test)
        report["robust"]=robust_width(test,report["curves"]["urgent"]["4"]["transferred"]["steps"])
        if model=="with_change":
            report["minimal"]=minimal(test)
            report["cadence"]=cadence(test)
            report["examples"]=examples(test)
            info=totals(test)
            report["ambiguity"]=ambiguity(test["grade_by_label"][4],
                                         info["n"],info["routine_cost"],1)
            report["third_party"]=third_party(test)
            report["shared_trade"]=shared_trade(test,report["ambiguity"])
            report["uniform"]=free_grid(test)
        out[model]=report
    return out


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without optimization")
    p=json.loads((ROOT/"evidence"/"scania_profiles.json").read_text())
    result=study(p)
    assert result==json.loads((ROOT/"evidence"/"scania_results.json").read_text())
    print("PASS SCANIA capacity, precision, joint feasibility, sharp trades and designs")
