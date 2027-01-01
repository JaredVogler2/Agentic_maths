"""Rebuild lower residuals at the domain vertices and independently test cost accounting.

Only the proposed planes, state lists and upper biases are shared with the
main program. Transition probabilities, slopes and inequalities are rebuilt.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
if __package__:
    from .fifth_service import candidates
else:
    from fifth_service import candidates

ROOT=Path(__file__).resolve().parents[1]/"evidence"


def audit(row):
    z,u,nominal=row["z"],row["ticks"],row["nominal"]
    states,_,values=candidates(z,u,nominal)
    lookup=dict(zip(states,values,strict=True))
    assert len(lookup)==len(states)==row["states"] and (0,0) in lookup
    Q=2**40
    K=50000
    M=16
    forecast=[0,M,M,6*M,z*M]
    actual=forecast if nominal else forecast[:4]
    n=len(actual)
    den=n*25
    p,q=Counter(actual),Counter(forecast)
    low_x=[]
    low_slope=[]
    upper=[]
    peak=[]
    exceptional=0
    for (x,v),(a,b,c,e,h) in lookup.items():
        assert a>=0
        if not nominal and (z,u) in {(0,22),(1,22),(1,23),(6,52)}:
            assert 2*a<=7*Q
        f=sum(max(0,v-j,x+v-i-j) for i,j in product(forecast,repeat=2))
        order=25*u-f
        pay=0
        edges=[]
        for i in actual:
            next_x=v+max(0,x-i)
            for k in {order//25,-(-order//25)}:
                w=25-abs(25*k-order)
                A,B,C,E,H=lookup[next_x,k]
                pay+=w*H
                edges.append((i,w,A,B,C,E))
        assert sum(w for i,w,*_ in edges)==den
        upper.append(n*Q*f+pay-den*h)
        tau=sum(w*B for i,w,A,B,C,E in edges)
        peak.append(tau)
        pieces=[]
        for i,j in product(q,repeat=2):
            both=50*den*Q*p[i]*p[j]+(5*den*Q-2*tau)*n*n*q[i]*q[j]
            if both<0:
                assert i==j==0 or (not nominal and z==6 and i==j==6*M)
                exceptional+=1
            if not nominal and z==6 and i==j==6*M:
                continue
            # Select the same suffix among tied values as a zero first or last draw.
            go=(i==0 or x>i)
            if j==0 or max(v-j,x+v-i-j)>0:
                # For a signed anchor at i=0 the comparison is against
                # the affine extension x+v-j, including when x<0.
                if i==0 and j>0 and x+v<=j:
                    continue
                pieces.append((i,j,go,p[i]*p[j],q[i]*q[j]))
        for xdir,vdir in ((0,0),(1,0),(0,1)):
            vals=[]
            for Z in (0,1):
                size=5*Z+2*M*(8+z)
                X=xdir*size
                V=vdir*size
                fp=fq=0
                for i,j,go,t,s in pieces:
                    term=go*(X-5*i)+V-5*j
                    fp+=t*term
                    fq+=s*term
                score=K*Q*fp//(n*n)+K*Q*fq//10-K*(a*X+b*V+5*(c+e*Z))
                order5=125*Z-fq
                for i,w,A,B,C,E in edges:
                    child=V+(X-5*i if i==0 or x>i else 0)
                    score+=w*K//(25*den)*(25*(A*child+5*C+5*E*Z)+B*order5)
                vals.append(score)
            low_x.append(vals[0])
            low_slope.append(vals[1]-vals[0])
    mu=F(sum(actual),n*M)
    alpha=F(5,2)*mu+F(min(low_x),5*K*Q*M)
    beta=F(min(low_slope),5*K*Q)-F(5,2)
    assert F(row["intercept"])==alpha and F(row["slope"])==beta
    assert F(row["max_mean_pipeline_slope"])==F(max(peak),den*Q)
    if nominal:
        cap=F(5,2)*(mu-F(u,M))+F(7,2)*F(max(upper),Q*den*M)
        assert cap==F(row["upper"])
    return alpha,beta,exceptional


def identities():
    labels=[0,1,1,6]
    def carry(x,v,D):
        return F(sum(max(0,max(0,x-i)+v-j) for i,j in product(D,repeat=2)),len(D)**2)

    price=F(5,2)
    total_paths=0
    for z in (0,1,6):
        law=labels+[z]
        for u in map(F,("0","27/16","11/8","357/100","7")):
            n=4
            population=[(F(0),F(0),1)]
            payment=F(0)
            for t in range(n+2):
                after=[]
                for x,v,weight in population:
                    f=carry(x,v,law)
                    assert f<=u and x+v<=u+F(2*(8+z),5)
                    if t<n:
                        payment-=F(weight,4**t)*(price*(2-u+f)+carry(x,v,labels))
                    for d,w in Counter(labels).items():
                        stock=max(F(0),x-d)
                        if t>=2:
                            payment+=F(w*weight,4**(t+1))*(stock+price*max(0,d-x))
                        if t==1:
                            assert stock==0
                        if t==n+1:
                            payment-=F(w*weight,4**(t+1))*(1+price)*stock
                        after.append((stock+v,u-f,w*weight))
                population=after
            assert payment==0
            total_paths+=len(population)
    return total_paths


def verify(folder=ROOT):
    data=json.loads((folder/"fifth_service.json").read_text())
    comp={}
    count=0
    exc=0
    for row in data["rows"]:
        a,b,e=audit(row)
        key=(row["z"],row["ticks"],row["nominal"])
        comp[key]=(a,b,F(row.get("upper","0")))
        count+=row["states"]
        exc+=e
    assert len(comp)==11
    old=F("3.535252161620")
    for z,u,min_gap in ((0,27,F("0.04003")),(1,22,F("0.02937")),(6,21,F("0.01187"))):
        a,b,_=comp[z,u,False]
        c,d,_=comp[z,u+1,False]
        crossing=(a-c)/(d-b)
        assert crossing>0 and b<0<d
        assert a+b*crossing==c+d*crossing
        assert a+b*crossing-old==F(data["universal"][str(z)])>min_gap
        assert 4-old>min_gap
    a,b,_=comp[0,22,True]
    assert F(data["zero_upper"])<F("3.206634")
    assert b>0 and a+b*F("1.38")>F("3.206634")+F("0.001")
    a,b,U=comp[6,58,True]
    assert b<0 and U<F("4.378861")
    assert a+F("3.56")*b>F("4.378861")+F("0.001")
    a,b,_=comp[6,61,True]
    assert b>0 and a+6*b>U+F("0.001")
    tuned=[]
    for z,k,t,m in ((0,22,"1.38","0.12"),(6,52,"3.56","0.54")):
        a,b,_=comp[z,k,False]
        assert (b<0 if z==0 else b>0)
        gap=a+b*F(t)-old
        assert gap==F(data["near_optimal"][str(z)])>F(m)
        tuned.append(gap)
    average=(sum(tuned)+2*F(data["universal"]["1"]))/4
    assert average==F(data["conditional_mean"])>F("0.1795")>old/20
    # Transfer at the two outer radii. Use a distribution with the
    # smallest permitted two endpoint masses for the weighted lower bound.
    for err in (F(1,200),F(1,40)):
        r=F(1,4)-err
        bounds=[F(t)-F(11,2)*err for t in ("0.12","0.029","0.54")]
        lo=r*(bounds[0]+bounds[2])+(1-2*r)*bounds[1]
        assert lo==F("0.1795")-F("6.102")*err>=F("0.02695")
        if err==F(1,200):
            assert min(bounds)>0 and lo>(old+F(5,2)*err)/25
    paths=identities()
    print("PASS",count,"states,",3*count,"vertices and rays,",exc,
          "exceptional affine terms,",paths,"service paths")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    verify()
