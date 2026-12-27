"""Exact integer feasibility under unadjusted ROR and PRR rounding.
Input as in margins.py. N is the grand total, D the first-row total,
a the top-left cell, c the lower-left cell. Exact rational arithmetic."""
from math import ceil,floor
from fractions import Fraction as F
import csv,sys,itertools

h=F(1,200)


def interval(a,D,N,r,p):
    b=D-a; M=N-D
    lo=max(1,ceil(a*M/((r+h)*b+a)),ceil(a*M/((p+h)*D)))
    hi=min(M-1,floor(a*M/((r-h)*b+a)),floor(a*M/((p-h)*D)))
    return lo,hi


def fits(a,D,N,c,r,p):
    return abs(F(a*(N-D-c),c*(D-a))-r)<=h and abs(F(a*(N-D),c*D)-p)<=h


def controls():
    total=0
    for a,b,c,d in itertools.product(range(1,9),repeat=4):
        D=a+b; N=D+c+d
        r=round(F(a*d,b*c),2); p=round(F(a*(c+d),c*D),2)
        lo,hi=interval(a,D,N,r,p)
        assert lo<=c<=hi
        assert list(range(lo,hi+1))==[j for j in range(1,c+d) if fits(a,D,N,j,r,p)]
        total+=1
    print("Exhaustive synthetic tables matched",total)


def solve(rows,N):
    assert all(r-h>p+h>1 for a,r,p in rows)
    left=max(ceil(a*(r+h-1)/(r-p+2*h)) for a,r,p in rows)
    right=min(floor(a*(r-h-1)/(r-p-2*h)) for a,r,p in rows)
    ok={}
    for D in range(left,right+1):
        bounds=[interval(a,D,N,r,p) for a,r,p in rows]
        if all(lo<=hi for lo,hi in bounds):
            witness=[lo for lo,hi in bounds]
            assert all(fits(a,D,N,c,r,p) for (a,r,p),c in zip(rows,witness))
            ok[D]=witness
    print("N",N,"possible D count",len(ok),"range before integer check",left,right)
    if ok:
        print("min/max",min(ok),max(ok),"missing within range",sorted(set(range(min(ok),max(ok)+1))-ok.keys()))
        D=3744 if 3744 in ok else min(ok)
        print("example D",D,"c",ok[D])


controls()
with open(sys.argv[1],newline="") as f:
    data=list(csv.DictReader(f))
for pmid,totals in [("40773444",[12000000,17000000,22000000,60000000]),("40008128",[7037004])]:
    print("PMID",pmid)
    rows=[(int(x['a_paper']),F(x['ror_paper']),F(x['prr_paper'])) for x in data if x['pmid']==pmid]
    assert len(rows)==5
    for N in totals: solve(rows,N)

# Localize incompatibility and test dependence on extraction precision.
N=7037004
for h in (F(1,200),F(1,100)):
    sets=[]
    for a,r,p in rows:
        left=ceil(a*(r+h-1)/(r-p+2*h))
        right=floor(a*(r-h-1)/(r-p-2*h))
        sets.append({D for D in range(left,right+1) if (v:=interval(a,D,N,r,p))[0]<=v[1]})
    print("half width",float(h),"single row counts",list(map(len,sets)),
          "all rows",len(set.intersection(*sets)))
    print("incompatible pairs (1-based)",[(i+1,j+1) for i,j in itertools.combinations(range(5),2)
                                             if not sets[i]&sets[j]])

# Search for an illustrative compatible grand total at D=3744 without
# claiming to infer the paper's unknown N. Start at the first scenario.
h=F(1,200)
rows=[(int(x['a_paper']),F(x['ror_paper']),F(x['prr_paper'])) for x in data if x['pmid']=="40773444"]
D=3744
for N in range(12000000,12010000):
    w=[interval(a,D,N,r,p)[0] for a,r,p in rows]
    if all(fits(a,D,N,c,r,p) for (a,r,p),c in zip(rows,w)):
        print("Example for 40773444, D",D,"N",N,"c",w)
        break
