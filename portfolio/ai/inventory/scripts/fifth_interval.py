"""Exact endpoint-price check using the bias file in FIFTH.md.

Run from the study folder with Python 3.11+. The independent verifier
fifth_check.py is needed to check the supplied closed graphs.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from math import lcm
from pathlib import Path
if __package__:
    from .fifth_check import verify_upper
    from .fifth_planes import M, check, holding
else:
    from fifth_check import verify_upper
    from fifth_planes import M, check, holding

ROOT=Path(__file__).resolve().parents[1]/"evidence"
N=64
PRICES=(F("2.48"),F("2.50"),F("2.75"))
# Anchor for choosing a feasible line, threshold, weight on high-first
# tie ordering. A convex combination of valid cuts is valid.
RULES=(
    (("-3","-3/14",0),("-1/2","1/2",0),("1/2","7/10",1),("1","7/8",0),
     ("2","1",1),("2","1",0),("6","8/5",0),(None,"49/22",0)),
    (("-3","-5/24",0),("-1/2","1/2",0),("1/2","7/10",1),("1","22/25",0),
     ("2","1",1),("2","1",0),("6","8/5",0),(None,"9/4",0)),
    (("-3","-2/13",0),("-1/2","1/2",0),("1/2","3/4",F(33,50)),("3/2","1",1),
     ("8/5","1",0),("2","20/19",0),("6","5/3",0),(None,"17/7",0)),
)


def all_cuts(p,rules):
    """Select charges of total mass p from random walks through length 64."""
    unit=lcm(*range(1,N+1))
    mass_unit=p.denominator*5**N
    compact=[]
    for z,threshold,_ in rules:
        a,r=F(z or 0),F(threshold)
        scale=lcm(a.denominator,r.denominator)
        compact.append((z is None,int(a*scale),int(r*scale),scale))
    total=[[0,0,0] for _ in rules]
    tied=[Counter() for _ in rules]
    start={(0,0):1}
    for t in range(1,N+1):
        after=defaultdict(int)
        for (s,m),count in start.items():
            after[s,m]+=count
            after[s+1,m]+=2*count
            after[s+6,m]+=count
            after[s,m+1]+=count
        start=after
        assert sum(after.values())==5**t
        multiple=p.denominator*5**(N-t)
        for (s,m),count in after.items():
            weight=count*multiple
            x,y=s*(unit//t),m*(unit//t)
            for i,(inf,atom,level,scale) in enumerate(compact):
                if inf and m:
                    continue
                sign=level*t-atom*m-scale*s
                if sign>0:
                    total[i][0]+=weight
                    total[i][1]+=weight*x
                    total[i][2]+=weight*y
                elif sign==0:
                    tied[i][y,x]+=weight
    result=[]
    for (used,X,Y),hits,(_,_,ratio) in zip(total,tied,rules,strict=True):
        assert F(0)<=ratio<=F(1)
        a,b=F(0),F(0)
        for reverse,balance in ((False,1-ratio),(True,ratio)):
            left=p.numerator*5**N-used
            assert left>=0
            c,d=X,Y
            for y,x in sorted(hits,reverse=reverse):
                w=min(hits[y,x],left)
                c+=w*x
                d+=w*y
                left-=w
            assert left==0
            a-=balance*F(c,mass_unit*unit)
            b-=balance*F(d,mass_unit*unit)
        result.append((a,b))
    return result


def val_at_two():
    a,b,r,n=check(62)
    c,d,s,m=check(63)
    assert b<F(62,87) and d>F(5,7)
    x=(c-a)/(b-d)
    y=a+b*x
    hlow,hhigh,left,right,h64=holding()
    report={"grid":M,"nodes":[n,m],"alpha":list(map(str,(a,c))),"beta":list(map(str,(b,d))),
            "R":list(map(str,(r,s))),"intersection":str(x),"truncated_holding":str(h64)}
    gaps={}
    for price in ("2.48","2.4836","2.4848","2.5"):
        p=F(price)
        lower=p*(1-x)+(1+p)*y-hhigh
        upper=p*(1-F(62,M))+(1+p)*r-hlow
        assert -F("0.002")<lower<=upper
        if p<=F("2.4836"):
            assert lower>0
        if p>=F("2.4848"):
            assert upper<0
        gaps[price]=[str(lower),str(upper)]
    report["gap_intervals"]=gaps
    return report,h64


def run(folder=ROOT):
    doc=json.loads((folder/"fifth.json").read_text())
    verified=[]
    orig=F(5,2)
    assert F(doc["price"])==orig and doc["bias_scale"]>0
    for row in doc["anchor_upper"]:
        c=verify_upper(row,doc["bias_scale"])
        z=F(row["point"])
        u=F(row["ticks"],row["grid"])+min(0,z)
        R=(c+orig*u)/(1+orig)
        verified.append((z,row["lead"],u,R))
    Z=list(map(F,(-2,0,1,"3/2",2,4,9)))
    assert sorted((z,L) for z,L,*_ in verified)==[(z,L) for z in Z for L in (1,2)]
    at_two,h64=val_at_two()
    out={}
    for p,rules in zip(PRICES,RULES,strict=True):
        lines=all_cuts(p,rules)
        assert lines[0][1]<-(p+3)/5 and lines[7][1]==0
        upper={(z,L):(1+p)*R-p*u for z,L,u,R in verified}
        compare=[]
        for i,(a,b) in enumerate(lines):
            ends=Z[max(0,i-1):i+1]
            cells=[(z,L) for z in ends for L in (1,2)]
            gaps=[a+b*z-upper[z,L] for z,L in cells]
            if p>=F("2.5"):
                assert min(gaps)>F("0.0013")
            if p<=F("2.5"):
                if i in (4,5):
                    assert a+2*b==h64-p
                for (z,L),gap in zip(cells,gaps,strict=True):
                    if not (z==2 and L==2):
                        assert gap>F("0.0025")
                    if i==4 and z==F(3,2):
                        assert gap>F("0.006")
                    if i==5 and z==4:
                        assert gap>F("0.073")
            if p==orig:
                old=doc["lines"][i]
                assert a==F(old["constant"]) and b==F(old["coefficient"])
                assert min(gaps)==F(doc["gaps"][i])
            compare.append(dict(intercept=str(a),slope=str(b),minimum=str(min(gaps))))
        out[str(p)]=compare
    return dict(at_two=at_two,endpoint_comparisons=out)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    output=run()
    assert output==json.loads((ROOT/"fifth_interval.json").read_text())
    print("PASS worst fifth value, penalty brackets and all adjacent cuts")

