"""Human-blind assignment of complete vote triples on JudgmentBench.

Only the pooled human histogram and counts of machine signatures enter
the game. There is no human-to-signature linkage. Every panel bound is
verified with integer cuts. An independent flow implementation recovers
explicit assignments on the largest panel.
"""
import csv,io,json
from collections import Counter,deque
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from layout import EVIDENCE,EDGES,JUDGES,TASKS

LABELS=tuple(range(8))
MASK=FULL=255
EARLY=96
MIDDLE=3
BIT=1<<MIDDLE


def code(values):
    return sum(bit<<j for j,bit in enumerate(values))


def blocks(data):
    # The third bit is a win for I over E.
    rows={}
    for task,who,edge,h,panel,*_ in data:
        triple=rows.setdefault((task,who),{})
        assert edge not in triple
        triple[edge]=(h,)+tuple(panel>>j&1 for j in LABELS)
    assert len(rows)==510
    for (task,who),x in rows.items():
        assert set(x)==set(EDGES)
        z=list(map(code,zip(*(x[e] for e in EDGES),strict=True)))
        yield task,z[0],tuple(z[1:])


def subset(gs,k):
    return sum(1<<a for a in {v for j,v in enumerate(gs) if k>>j&1})


def tabulate(rows):
    out=io.StringIO()
    csv.writer(out,lineterminator='\n').writerows(rows)
    return out.getvalue()


def derive(data):
    # Omit joint rows, participant names, output identifiers and text.
    hg=Counter()
    mask=Counter()
    machines=Counter()
    for t,h,gs in blocks(data):
        hg[t,h]+=1
        mask[t,subset(gs,FULL)]+=1
        machines[gs]+=1
    assert sum(hg.values())==sum(mask.values())==sum(machines.values())==510
    return {'jb_triples.csv':tabulate([(*JUDGES,'cases')]+
               [(*key,n) for key,n in sorted(machines.items())]),
            'jb_human_histograms.csv':tabulate([('task',*LABELS)]+
               [(t,*(hg[t,j] for j in LABELS)) for t in TASKS]),
            'jb_offers.csv':tabulate([('task','available_mask','cases')]+
               [(t,v,n)for (t,v),n in sorted(mask.items())])}


def read(folder=EVIDENCE):
    def table(name,header):
        with (folder/name).open(encoding='ascii',newline='') as fd:
            r=csv.reader(fd)
            assert next(r)==list(map(str,header))
            yield from (list(map(int,row)) for row in r)
    hist={t:tuple(row) for t,*row in table('jb_human_histograms.csv',('task',*LABELS))}
    offers={t:Counter() for t in TASKS}
    for t,v,n in table('jb_offers.csv',('task','available_mask','cases')):
        assert 0<v<=255 and n>=1 and not offers[t][v]
        offers[t][v]=n
    assert sorted(hist)==list(TASKS)
    for t,d in hist.items():
        assert len(d)==8 and min(d)>=0 and sum(d)==sum(offers[t].values())
    machines=Counter()
    for *gs,n in table('jb_triples.csv',(*JUDGES,'cases')):
        assert len(gs)==8 and set(gs)<=set(LABELS) and n>0 and not machines[tuple(gs)]
        machines[tuple(gs)]=n
    pooled=tuple(sum(hist[t][j] for t in TASKS) for j in LABELS)
    assert sum(pooled)==510==sum(machines.values())
    assert sum(offers.values(),Counter())==grouped(machines,FULL)
    return pooled,machines,hist,offers


def grouped(machines,k):
    out=Counter()
    for gs,n in machines.items():out[subset(gs,k)]+=n
    return out


def counts(demand,mass):
    """Return quota sums and numbers of rows with support inside a set."""
    assert sum(mass.values())==sum(demand)
    cap=[0]*256
    for s,n in mass.items():
        assert 0<=s<=255 and n>=0
        cap[s]+=n
    dem=[0]*256
    for j in LABELS:
        bit=1<<j
        for v in range(256):
            if v&bit:
                cap[v]+=cap[v^bit]
                dem[v]+=demand[j]
    return dem,cap


def deficit(demand,mass):
    a,b=counts(demand,mass)
    return max(b[v]-a[v] for v in range(256))


def constraints(demand,sizes):
    """Store the cardinality of T_B, allowance d_B and mask B."""
    N,m=sum(demand),demand[MIDDLE]
    dem,cap=counts(demand,sizes)
    result=[(N,m,256)]
    for B in range(256):
        if B&BIT:continue
        avoid=cap[MASK^B]
        both=cap[MASK^(B|BIT)]
        result.append((N-avoid+both,N-avoid-dem[B],B))
    assert all(d>=0 for _,d,_ in result)
    return result


def in_set(B,s):
    return int(B==256 or bool(s&B) or not bool(s&BIT))


def certify(demand,sizes):
    """Either a cut showing infeasibility or two compatible witnesses."""
    N,m=sum(demand),demand[MIDDLE]
    failure=deficit(demand,sizes)
    if failure:return dict(deficit=failure)
    if not deficit(demand,{MASK^s:n for s,n in sizes.items()}):
        return dict(deficit=0,value='0',kind='avoid')
    lines=constraints(demand,sizes)
    cuts={}
    for t,d,B in lines:
        if t not in cuts or d<cuts[t][1]:cuts[t]=(t,d,B)
    pairs=[]
    for (a,c,u),(b,d,v) in combinations(sorted(cuts.values()),2):
        if a<=m<=b and 0<=d-c<=b-a:
            z=F(d-c,b-a)
            value=c+(m-a)*z
            pairs.append((value,z,a,c,u,b,d,v))
    for value,z,a,c,u,b,d,v in sorted(pairs):
        if not all(cost+(m-t)*z>=value for t,cost,_ in lines):
            continue
        w=F(b-m,b-a)
        # Reserve the focal symbol using two sets. Fill the remaining
        # human quotas exclusively from patterns outside each offer.
        remaining={}
        scale=w.denominator
        for s,n in sizes.items():
            take=w.numerator*in_set(u,s)+(scale-w.numerator)*in_set(v,s)
            remaining[MASK^s]=n*(scale-take)
        quotas=[scale*x if j!=MIDDLE else 0 for j,x in enumerate(demand)]
        if deficit(quotas,remaining):continue
        assert value==w*c+(1-w)*d and value>0
        return dict(deficit=0,value=str(value),kind='two cuts',threshold=str(z),
                    first=[a,c,u],second=[b,d,v],weight=str(w))
    raise ValueError('The focal-label bound alone did not certify this panel.')


class Flow:
    def __init__(self):
        self.arcs={}
    def edge(self,u,v,n):
        assert n>=0 and v not in self.arcs.get(u,{})
        self.arcs.setdefault(u,{})[v]=n
        self.arcs.setdefault(v,{})[u]=0
    def run(self,source,sink):
        total=0
        while True:
            layers={source:0}
            q=deque([source])
            while q:
                u=q.popleft()
                for v,n in self.arcs[u].items():
                    if n and v not in layers:
                        layers[v]=layers[u]+1
                        q.append(v)
            if sink not in layers:return total
            order={u:iter(row) for u,row in self.arcs.items()}
            ptr={}
            def push(u,amount):
                if u==sink:return amount
                while True:
                    if u not in ptr:ptr[u]=next(order[u],None)
                    v=ptr[u]
                    if v is None:return 0
                    av=self.arcs[u][v]
                    if av and layers.get(v)==1+layers[u]:
                        f=push(v,min(av,amount))
                        if f:
                            self.arcs[u][v]-=f
                            self.arcs[v][u]+=f
                            return f
                    del ptr[u]
            while (add:=push(source,10**9)):total+=add


def assignment(supply,target,caps):
    n=len(supply)
    assert len(caps)==n and sum(supply)==sum(target)
    net=Flow()
    for i,m in enumerate(supply):
        net.edge(-2,i,m)
        for j in LABELS:
            if caps[i][j]:net.edge(i,n+j,caps[i][j])
    for j,m in enumerate(target):net.edge(n+j,-1,m)
    value=net.run(-2,-1)
    if value!=sum(target):return None
    rows=[[net.arcs[n+j].get(i,0) for j in LABELS] for i in range(n)]
    assert list(map(sum,rows))==list(supply)
    assert list(map(sum,zip(*rows)))==list(target)
    assert all(0<=a<=b for x,y in zip(rows,caps,strict=True) for a,b in zip(x,y,strict=True))
    return rows


def decompose(rows,quota,k):
    """Return k schedules each satisfying every column quota exactly."""
    n=len(rows)
    rem=[list(r) for r in rows]
    plans=[]
    for _ in range(k):
        r=assignment([1]*n,quota,[[int(x>0) for x in row] for row in rem])
        assert r is not None
        col=[x.index(1) for x in r]
        assert tuple(col.count(j) for j in LABELS)==tuple(quota)
        for i,j in enumerate(col):
            rem[i][j]-=1
            assert rem[i][j]>=0
        plans.append(tuple(col))
    assert not any(any(row) for row in rem)
    return plans


def menu(demand,sizes,k,adversary=False):
    # One entry per case, ordered by mask. Use one judge per triple.
    offers=sorted(sizes.elements())
    target=[k*v for v in demand]
    supply=[]
    caps=[]
    floor=[]
    for s in offers:
        optional=(s&BIT and s!=BIT)
        if adversary:
            assert k==157
            low=high=(62 if optional else 0 if s==BIT else k)
            s^=MASK
        elif not optional:
            low=high=(k if s==BIT else 0)
        else:
            low,high={1:(0,1),2:(0,1),3:(1,3),157:(57,57)}[k]
        floor.append(low)
        target[MIDDLE]-=low
        cap=[k*int(bool(s>>j&1)) for j in LABELS]
        cap[MIDDLE]=high-low
        caps.append(cap)
        supply.append(k-low)
    rows=assignment(supply,target,caps)
    assert rows
    for r,lo in zip(rows,floor,strict=True):r[MIDDLE]+=lo
    lists=decompose(rows,demand,k)
    for a in lists:
        if not adversary:
            assert all(s>>j&1 for s,j in zip(offers,a,strict=True))
            continue
        assert all((not s&BIT and j==MIDDLE) or
                   (s&BIT and s!=BIT and j==MIDDLE) or
                   (s&BIT and j!=MIDDLE and not (s>>j&1))
                   for s,j in zip(offers,a,strict=True))
    if not adversary:
        guarantee=F(sum(sorted(r[MIDDLE] for r in rows)[:demand[MIDDLE]]),k)
        assert guarantee=={1:0,2:F(57,2),3:62,157:F(10602,157)}[k]
    return [''.join(map(str,a)) for a in lists]


def verify_small(demand,sizes):
    # After any placement of label 3, complete the other seven columns
    # avoiding all recommendations of a lottery over at most 3 schedules.
    m=demand[MIDDLE]
    spare=sum(demand)-m
    slacks={}
    for B in range(1,256):
        if B&BIT:continue
        need=sum(demand[j] for j in LABELS if B>>j&1)
        bad=sum(v for s,v in sizes.items() if s&B==B)
        if B.bit_count()==1:bad=min(bad,3*need)
        assert spare-bad>=need
        l=str(B.bit_count())
        slacks[l]=min(slacks.get(l,spare),spare-bad-need)
    assert sizes[BIT]==27 and sum(n for s,n in sizes.items() if s&BIT)==498
    # With three plans, each covers 171 of the 471 optional rows.
    # The adversary allocates 186 further copies across those rows.
    for e in range(301):
        if e<=67:assert 171-(42+e)>=62
        elif e<186:assert F(171*(186-e),471-e)<=62
    return slacks


# A nonuniform distribution supported on ten complete assignments.
WEIGHTS=(1,1,1,6,11,17,23,26,31,40)
PATTERNS=(120,183,203,205,206,303,327,384,536,544)
MULTIPLICITIES=(36,48,15,15,15,3,90,78,87,84)


def compact(demand,sizes):
    from random import Random
    offers=sorted(sizes.elements())
    cases=[i for i,s in enumerate(offers) if s!=BIT and s&BIT]
    rows=[k for k,n in zip(PATTERNS,MULTIPLICITIES,strict=True) for _ in range(n)]
    assert len(rows)==len(cases)==471 and sum(WEIGHTS)==157
    Random(1234).shuffle(rows)
    lookup=dict(zip(cases,rows,strict=True))
    assert all(sum(w for j,w in enumerate(WEIGHTS) if k>>j&1)==57 for k in rows)
    menus=[]
    for j in range(10):
        assert sum(m>>j&1 for m in rows)==171
        caps=[]
        for i,s in enumerate(offers):
            if s==BIT or lookup.get(i,0)>>j&1:
                caps.append([int(b==MIDDLE) for b in LABELS])
            else:caps.append([int(bool(s>>b&1) and b!=MIDDLE) for b in LABELS])
        table=assignment([1]*len(offers),demand,caps)
        assert table
        schedule=[r.index(1) for r in table]
        assert tuple(schedule.count(y) for y in LABELS)==demand
        assert all(s>>a&1 for s,a in zip(offers,schedule,strict=True))
        menus.append(''.join(map(str,schedule)))
    assert len(set(menus))==10
    nums=[sum(w for w,p in zip(WEIGHTS,menus,strict=True) if p[i]=='3')
          for i in range(510)]
    assert Counter(nums)=={157:27,57:471,0:12}
    assert sum(sorted(nums)[:198])==10602
    return menus


def strict_slack(demand,sizes):
    # With target-3 probability 62/157 on each optional case under the
    # adversary, transport all remaining labels to unavailable cells.
    # Check both directions of the perturbation argument.
    remaining={MASK^s:(157 if s==BIT else 95 if s&BIT else 0)*n
               for s,n in sizes.items()}
    quota=[0 if j==MIDDLE else 157*b for j,b in enumerate(demand)]
    assert all(s&(MASK^BIT) for s,n in remaining.items() if n)
    floor=sum(quota)
    for j in range(1,256):
        if j&BIT:continue
        excess=sum(n for s,n in remaining.items() if s&j)-sum(
               n for i,n in enumerate(quota) if j>>i&1)
        if j==MASK^BIT:assert excess==0
        else:floor=min(floor,excess)
    assert floor>0
    return floor


def templates():
    demand,machines,hist,offers=read()
    assert demand==(28,62,64,198,44,53,26,35)
    table={}
    numbers=Counter()
    best={}
    for k in range(1,256):
        sizes=grouped(machines,k)
        r=certify(demand,sizes)
        table[str(k)]=r
        if r['deficit']:
            numbers['infeasible']+=1
            continue
        assert (F(r['value'])==0)==(k==EARLY)
        numbers[r['kind']]+=1
        count=str(k.bit_count())
        if count not in best or F(r['value'])>F(table[str(best[count][0])]['value']):
            best[count]=[k]
        elif F(r['value'])==F(table[str(best[count][0])]['value']):
            best[count].append(k)
    sizes=grouped(machines,FULL)
    assert numbers==dict(infeasible=97,avoid=1,**{'two cuts':157})
    assert (table['255']['threshold'],table['255']['value'])==('57/157','10602/157')
    task=[deficit(hist[t],offers[t]) for t in TASKS]
    assert task.count(0)==16 and sum(task)==41
    menus={str(k):menu(demand,sizes,k) for k in (1,2,3,157)}
    menus['10']=compact(demand,sizes)
    menus['adversary']=menu(demand,sizes,157,True)
    # Payoffs of all pairs of the exhibited 157 schedules on each side.
    # Every intersection uses only the focal pattern. The column averages
    # and row averages are the value, without rounding.
    left=menus['157']
    right=menus['adversary']
    def bits(Y):return [sum(1<<i for i,x in enumerate(a) if x=='3') for a in Y]
    L,R=bits(left),bits(right)
    assert all(sum((a&b).bit_count() for a in L)==10602 for b in R)
    assert all(sum((a&b).bit_count() for b in R)==10602 for a in L)
    result=dict(demand=list(demand),panel_counts=dict(numbers),best_masks=best,
                human_offer_deficits_by_task=task,min_slacks=verify_small(demand,sizes),
                offers=dict((str(s),n) for s,n in sorted(sizes.items())),panels=table)
    result.update(weights=list(WEIGHTS),minimum_slack_scaled=strict_slack(demand,sizes))
    return result,menus


def check():
    if not __debug__:raise SystemExit('Enable assertions.')
    for key,result in zip(['jb_panel_game','jb_lotteries'],templates(),strict=True):
        assert result==json.loads((EVIDENCE/(key+'.json')).read_text())
    print('PASS complete triples, all 255 panels, upper and lower assignment lists')


def rescore(data,menus):
    """Optional check on the real alignments with the already fixed schedules.

    Break ties by public task and participant labels, never by a vote.
    No IDs or case-level outcomes are saved by this step.
    """
    cases=sorted(blocks(sorted(data,key=lambda r:r[:2])),
                 key=lambda x:subset(x[2],FULL))
    result={}
    for k in ('1','2','3','10','157'):
        plans=menus[k]
        exact=pairs=0
        counts=WEIGHTS if k=='10' else [1]*len(plans)
        for s,w in zip(plans,counts,strict=True):
            for j,(t,h,g) in zip(s,cases,strict=True):
                assert int(j) in g
                exact+=w*int(int(j)==h)
                pairs+=w*(3-(int(j)^h).bit_count())
        result[k]=[str(F(x,sum(counts))) for x in (exact,pairs)]
    return result


if __name__=='__main__':check()
