"""Second check for FIFTH_PRICE.md.

Only the proposed projection planes, the interpolation recipes and the
original knot file are shared inputs. Reconstruct graph residuals using
extreme points, lower charges using binomial counts, and demand sums
at the contact law by the derivative of a polynomial power.
"""
from fractions import Fraction as F
from itertools import accumulate, product
import json
from math import comb,lcm
from pathlib import Path
if __package__:
    from .fifth_interval import RULES
    from .fifth_planes import build,propose
else:
    from fifth_interval import RULES
    from fifth_planes import build,propose

ROOT=Path(__file__).resolve().parents[1]/"evidence"


def planes(target):
    graph=build(target)
    data={tuple(row[:2]):h for row,h in zip(graph,propose(graph),strict=True)}
    assert (0,0) in data and len(data)==len(graph)
    q=2**40
    demand=[0,32,32,192,64]
    upper=[]
    intercept=[]
    slope=[]
    for (x,v),(a,b,c,e,h) in data.items():
        assert 0<=a<=b<=q
        forms=[]
        for i,j in product(demand,repeat=2):
            level=max(0,v-j,x+v-i-j)
            if level==0:
                forms.append((0,0,0))
            elif v-j==level:
                forms.append((level,0,1))
            else:
                forms.append((level,1,1))
        forecast,dx,dv=map(sum,zip(*forms,strict=True))
        z=25*target-forecast
        edges=[]
        post=0
        for d in demand:
            child_x=max(0,x-d)+v
            for order in {z//25,-(-z//25)}:
                weight=25-abs(25*order-z)
                A,B,C,E,H=data[child_x,order]
                edges.append((d,child_x,order,weight,A,B,C,E))
                post+=weight*H
        assert sum(row[3] for row in edges)==125
        upper.append(5*q*forecast+post-125*h)
        for Xdir,Vdir in ((0,0),(1,0),(0,1)):
            pair=[]
            for Z in (0,1):
                X=(128+Z)*Xdir
                V=(128+Z)*Vdir
                support=forecast+(X-x)*dx+(V-v)*dv
                val=125*q*support-3125*(a*(X-x)+b*(V-v)+c+e*(Z-target))
                for d,child_x,order,weight,A,B,C,E in edges:
                    next_x=(X-d if x>d else 0)+V
                    future=25*Z-support
                    val+=weight*(25*(C+A*(next_x-child_x)+E*(Z-target))+B*(future-25*order))
                pair.append(val)
            intercept.append(pair[0])
            slope.append(pair[1]-pair[0])
    return (len(data),F(min(intercept),3125*q*32),F(min(slope),3125*q),
            F(max(upper),125*q*32))


def contact():
    # The coefficients through degree t of P^t suffice.
    hold=left=right=F(0)
    for t in range(1,241):
        c=[1]
        for k in range(1,t+1):
            u=sum(w*(j*(t+1)-k)*c[k-j] for j,w in ((1,2),(2,1),(6,1)) if j<=k)
            value,r=divmod(u,k)
            assert not r and value>=0
            c.append(value)
        hold+=F(sum(count*(t-i) for i,count in enumerate(c)),t*5**t)
        if t<=64:
            left+=F(sum(c[:-1]),5**t)
            right+=F(sum(c),5**t)
        if t==64:
            short=hold
    rho=F(2089,2430)
    assert left<F("1.424") and F("2.713")<right<F("2.714")
    assert rho**65/(1-rho)<F("0.0004")
    return short,hold,hold+rho**241/(1-rho)


def coefficients():
    # Prefix counts and moments for (1+2x+x^6)^j.
    c=[1]
    table=[]
    for j in range(65):
        table.append((list(accumulate(c,initial=0)),
                      list(accumulate((i*w for i,w in enumerate(c)),initial=0))))
        c=[(c[k] if k<len(c) else 0)
           + (2*c[k-1] if 1<=k<=len(c) else 0)
           + (c[k-6] if k>=6 else 0) for k in range(len(c)+6)]
    return table


def cut(table,price,recipe):
    z,r,blend=recipe
    atom=F(z or 0)
    pivot=F(r)
    K=lcm(*range(1,65))
    rem=price.numerator*5**64
    tied=[]
    x=y=0
    for t in range(1,65):
        unit=K//t
        for m in range(t+1 if z is not None else 1):
            w=price.denominator*5**(64-t)*comb(t,m)
            count,moment=table[t-m]
            bound=t*pivot-m*atom
            i=min(len(count)-1,max(0,-(-bound//1)))
            rem-=w*count[i]
            x+=w*moment[i]*unit
            y+=w*count[i]*m*unit
            if i==bound and i+1<len(count):
                tied.append((m*unit,i*unit,w*(count[i+1]-count[i])))
    assert rem>=0
    X,Y=F(x),F(y)
    for high,fraction in ((True,blend),(False,1-blend)):
        left=rem
        for b,a,w in sorted(tied,reverse=high):
            take=min(left,w)
            X+=fraction*take*a
            Y+=fraction*take*b
            left-=take
        assert left==0
    unit=price.denominator*5**64*K
    return -X/unit,-Y/unit


def knot_upper(rows,p):
    highest={}
    for row in rows:
        z=F(row["point"])
        r=F(row["adjusted"])
        u=F(row["ticks"],row["grid"])+min(z,0)
        # The adjusted expression at p is affine and equals r at 5/2.
        m=(r-u)*F(2,7)
        highest[z,row["lead"]]=r+(p-F(5,2))*m
    return highest


def verify(folder=ROOT):
    record=json.loads((folder/"fifth_interval.json").read_text())
    knots=json.loads((folder/"fifth.json").read_text())["anchor_upper"]
    info=record["at_two"]
    data=[planes(u) for u in (62,63)]
    for i,(n,a,b,h) in enumerate(data):
        assert n==info["nodes"][i]
        assert [a,b,h]==[F(info[key][i]) for key in ("alpha","beta","R")]
    short,lo,hi=contact()
    assert short==F(info["truncated_holding"])
    outward={"2.48":("0.000334","0.000433"),
             "2.4836":("0.000003","0.000107"),
             "2.4848":("-0.000108","-0.000002"),
             "2.5":("-0.001506","-0.001379")}
    assert set(outward)==set(info["gap_intervals"])
    for price,interval in info["gap_intervals"].items():
        p=F(price)
        costs=[(p+(1+p)*a,(1+p)*b-p) for n,a,b,h in data]
        (a,b),(c,d)=costs
        assert b<0<d
        # At the crossing of the two price-dependent supports.
        bottom=(a*d-b*c)/(d-b)-hi
        top=p*(1-F(62,32))+(1+p)*data[0][3]-lo
        assert [bottom,top]==list(map(F,interval))
        lbound,ubound=map(F,outward[price])
        assert lbound<bottom<=top<ubound
    grid=list(map(F,(-2,0,1,"3/2",2,4,9)))
    coeff=coefficients()
    for p,rules in zip((F(62,25),F(5,2),F(11,4)),RULES,strict=True):
        highs=knot_upper(knots,p)
        for i,(recipe,row) in enumerate(zip(rules,record["endpoint_comparisons"][str(p)],strict=True)):
            a,b=cut(coeff,p,recipe)
            assert a==F(row["intercept"]) and b==F(row["slope"])
            margins=[a+b*z-h for (z,L),h in highs.items()
                     if (i==0 or z>=grid[i-1]) and (i==7 or z<=grid[i])]
            assert min(margins)==F(row["minimum"])
            if i==0:
                assert b<-(3+p)/5
            if i==7:
                assert b==0
            if p>=F(5,2):
                assert min(margins)>F("0.0013")
            if p<=F(5,2):
                for (z,lead),h in highs.items():
                    if (i and z<grid[i-1]) or (i<7 and z>grid[i]):
                        continue
                    if z!=2 or lead==1:
                        assert a+b*z-h>F("0.0025")
                    if i==4 and z==F(3,2):
                        assert a+b*z-h>F("0.006")
                    if i==5 and z==4:
                        assert a+b*z-h>F("0.073")
            if i in (4,5) and p<=F(5,2):
                assert a+2*b==short-p
    print("PASS 6,114 vertex and ray groups, 24 cuts, 240 walk levels, 4 price probes")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    verify()

