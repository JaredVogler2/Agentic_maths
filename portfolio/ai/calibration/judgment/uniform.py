"""Exact certificates for uniform lists of every length. Python 3.11+.

Run as python3 -B judgment/uniform.py. Supply the path to the evidence
folder as an optional argument. Only the Python standard library is used.
"""
from collections import Counter
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sys


def read(directory):
    with (directory / "jb_human_histograms.csv").open(encoding="ascii") as f:
        lines=csv.reader(f)
        assert next(lines)==["task"]+list("01234567")
        hs=[tuple(map(int,row[1:])) for row in lines]
        demand=tuple(map(sum,zip(*hs,strict=True)))
    with (directory / "jb_triples.csv").open(encoding="ascii") as f:
        lines=csv.reader(f)
        assert next(lines)[-1]=="cases"
        masks=[]
        for row in lines:
            mask=sum(1<<j for j in set(map(int,row[:-1])))
            masks.extend([mask]*int(row[-1]))
    assert demand==(28,62,64,198,44,53,26,35)
    assert len(masks)==510 and masks.count(2)==1 and masks.count(10)==71
    return demand, sorted(masks)


def even(cells,mass):
    n=len(cells)
    return {i: ((j+1)*mass)//n-(j*mass)//n for j,i in enumerate(cells)}


def value(k):
    f,r=divmod(171*k,471)
    gain=max(0,r-285,min(r,306)-250)
    return 186*f+{7:0,10:26}.get(k,gain)


def legal_cuts(demand,masks):
    avail=Counter(s for s in masks if s&8)
    assert avail[8]==27 and sum(avail.values())==498
    assert sum(n for s,n in avail.items() if s&2)==306
    for b in range(1,256):
        if b&8 or b==2:
            continue
        need=sum(x for j,x in enumerate(demand) if b>>j&1)
        bad=sum(n for s,n in avail.items() if b&s==b)
        assert bad+need<=312


def upper(k):
    """Integer thresholds. Maximize the exceptional loss bounds directly."""
    f,r=divmod(171*k,471)
    same=max(min(186*t,171*k-285*t) for t in range(k+1))
    assert same==186*f+max(0,r-285)
    assert same>F(10602*k-2*10180,157)
    other=same
    for t in range(1,k+1):
        first,second=186*t-130,171*k-285*t+35
        if t!=f+1:
            assert min(first,second)<=same
            continue
        # h counts optional cases predicting label 1 at least once.
        # z counts excess focal votes above f+1 on mask 10.
        # At each h the upper estimate decreases in z, so try its
        # minimum nonnegative candidate after label 1 capacity.
        for h in range(251,307):
            z=max(0,h-71*(f+2)+10*k)
            other=max(other,min(first-(306-h),second-z))
    assert other==value(k)
    return other-same


def hall(demand,capacities,complement=False):
    """Verify nonfocal quotas by all cuts and return smallest proper slack."""
    assert sum(demand)==sum(capacities.values())
    assert min(demand)>=0 and min(capacities.values())>=0 and demand[3]==0
    slacks=[]
    for b in range(1,256):
        if b&8:
            continue
        need=sum(x for j,x in enumerate(demand) if b>>j&1)
        avail=sum(n for s,n in capacities.items() if b&(~s if complement else s))
        assert avail>=need
        if b!=247:
            slacks.append(avail-need)
    return min(slacks)


def construct(demand,masks,k):
    """Produce integer focal counts and any extra required label-1 incidences."""
    f,r=divmod(171*k,471)
    O=[i for i,s in enumerate(masks) if s&8 and s!=8]
    H=[i for i in O if masks[i]&2]
    L=[i for i in O if not masks[i]&2]
    A=[i for i in H if masks[i]==10]
    R=[i for i in H if masks[i]!=10]
    assert tuple(map(len,(O,H,L,A,R)))==(471,306,165,71,235)
    p={i:(k if s==8 else 0) for i,s in enumerate(masks)}
    G=set()
    if not (250<r<341) or k==7:
        p.update(even(O,171*k))
    elif k==10:
        G=set(A+R[:205])
        p.update(even(A,71*(f+1)+21))
        p.update(even(R[:205],205*(f+1)))
        p.update(even(L+R[205:],(471-276)*f))
    elif k==13:
        G=set(H)
        p.update(even(A,71*(f+1)+10))
        p.update(even(R,235*(f+1)))
        p.update(even(L,165*f+23))
    else:
        G=set(H)
        p.update(even(H,306*f+min(306,r)))
        p.update(even(L,165*f+max(0,r-306)))
    counts=list(p.values())
    assert sum(counts)==198*k and len(counts)==len(masks)
    assert all(0<=p[i]<=k-(i in G) for i in p)
    assert not G-set(H)
    return counts,G


def lower(demand,masks,k):
    p,G=construct(demand,masks,k)
    left=[k*x for x in demand]
    left[1]-=len(G)
    left[3]=0
    caps=Counter()
    for i,s in enumerate(masks):
        caps[s]+=k-p[i]-(i in G)
    slack=hall(left,caps)
    if G:
        f=(171*k)//471
        deficit=sum(max(0,f+(i in G)-p[i]) for i,s in enumerate(masks) if s&8)
        score=186*f+len(G)-250-deficit
    else:
        score=sum(sorted(p)[:198])
    assert score==value(k)
    return len(G),slack


def distinct(demand,masks,human=False):
    """Systematic samples at 157 equal weights, including complementary fills."""
    num=62 if human else 57
    O=[i for i,s in enumerate(masks) if s&8 and s!=8]
    certain={i for i,s in enumerate(masks) if ((s&8)==0 if human else s==8)}
    hits=Counter()
    unique=set()
    slacks=[]
    for j in range(157):
        focal=frozenset(certain | {i for t,i in enumerate(O) if (num*t+j)%157>=157-num})
        assert len(focal)==198
        unique.add(focal)
        hits.update(focal)
        caps=Counter(s for i,s in enumerate(masks) if i not in focal)
        d=list(demand)
        d[3]=0
        slacks.append(hall(d,caps,human))
    assert len(unique)==157
    assert all(hits[i]==num for i in O)
    return {"distinct":len(unique),"minimum_proper_slack":min(slacks)}


def run(directory):
    demand,masks=read(directory)
    legal_cuts(demand,masks)
    tested=[]
    for k in range(1,168):
        gain=upper(k)
        h,slack=lower(demand,masks,k)
        tested.append([k,value(k),gain,h,slack])
        if k>10:
            assert value(k+157)==value(k)+10602
    return dict(columns=["tickets","numerator","gain_over_focal","reserved_label_one","minimum_proper_slack"],
                checks=tested,systematic_machine=distinct(demand,masks),
                systematic_human=distinct(demand,masks,True))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"evidence"
    result=run(folder)
    assert result==json.loads((folder/"jb_uniform.json").read_text())
    print("PASS equal-weight lists, exact histogram checks and two exceptional lengths")

