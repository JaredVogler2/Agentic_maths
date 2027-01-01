"""Exact service costs after fitting a fifth observation on an iid sample.

The true and forecast laws need not agree. All optimization bounds are certified
by affine inequalities. Rounded graphs propose lower planes. Only the upper
certificate for a correctly fitted law relies on the rounding comparison.
"""
from fractions import Fraction as F
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"evidence"
M=16
Q=1<<40
K=50000
BASE=(0,M,6*M)
P=F(5,2)
ANCHORS=((0,27),(0,28),(1,22),(1,23),(6,21),(6,22),(0,22),(6,52))
FITTED=((0,22),(6,58),(6,61))


def candidates(z,u,nominal):
    """Return states, local supports and affine coefficients in global ticks."""
    fitted=(1+(z==0),2+(z==1),1+(z==6))
    actual=fitted if nominal else (1,2,1)
    den=25*sum(actual)
    idx={(0,0):0}
    states=[(0,0)]
    nodes=[]
    for x,v in states:
        raw=0
        fp=[0,0,0]
        fq=[0,0,0]
        for i,p,q in zip(BASE,actual,fitted):
            high=int(i==0 or x>i)
            for j,a,b in zip(BASE,actual,fitted):
                raw+=q*b*max(0,max(0,x-i)+v-j)
                if not nominal and z==6 and i==j==6*M:
                    continue
                if j==0 or high*(x-i)+v>j:
                    for k,c in enumerate((high,1,-high*i-j)):
                        fp[k]+=p*a*c
                        fq[k]+=q*b*c
        low,r=divmod(25*u-raw,25)
        edges=[]
        for i,p in zip(BASE,actual):
            y=max(0,x-i)+v
            for k,num in ((low,25-r),(low+1,r)):
                if num==0:
                    continue
                if (y,k) not in idx:
                    idx[y,k]=len(states)
                    states.append((y,k))
                edges.append((idx[y,k],num*p,int(i==0 or x>i),i))
        assert sum(w for _,w,*_ in edges)==den
        nodes.append((raw,fp,fq,edges))

    labels=[(0,0,0,0,0)]*len(states)
    for _ in range(40):
        new=[]
        for raw,fp,fq,edges in nodes:
            A,B,C,E,_,H=update(raw,fp,fq,edges,labels,den)
            new.append(((A+K//2)//K,(B+K//2)//K,(C+K//2)//K,(E+K//2)//K,
                        (H+den//2)//den))
        labels=new
    return states,nodes,labels


def update(raw,fp,fq,edges,labels,den):
    """Linear coefficients before subtracting the current plane, and upper bias."""
    a=c=e=0
    b=tau=0
    h=raw*Q*(den//25)
    for j,w,high,t in edges:
        A,B,C,E,H=labels[j]
        a+=w*high*A
        b+=w*A
        c+=w*(C-high*t*A)
        e+=w*(E+B)
        tau+=w*B
        h+=w*H
    fac=K//den
    pterm=K*Q//((den//25)**2)
    qterm=(K//10)*Q-(K//(25*den))*tau
    return (fac*a+fp[0]*pterm+fq[0]*qterm,
            fac*b+fp[1]*pterm+fq[1]*qterm,
            fac*c+fp[2]*pterm+fq[2]*qterm,
            fac*e,tau,h)


def support(z,u,nominal):
    states,nodes,labels=candidates(z,u,nominal)
    actual=(1+(z==0),2+(z==1),1+(z==6)) if nominal else (1,2,1)
    n=sum(actual)
    den=25*n
    assert K%(25*den)==K%(n*n)==0
    assert min(a for a,*_ in labels)>=0
    if not nominal and (z,u) in ((0,22),(1,22),(1,23),(6,52)):
        assert 2*max(a for a,*_ in labels)<=7*Q
    intercept=[]
    slope=[]
    upper=[]
    peak=[]
    for node,(a,b,c,e,h) in zip(nodes,labels,strict=True):
        A,B,C,E,tau,H=update(*node,labels,den)
        C-=K*c
        E-=K*e
        loss=min(0,A-K*a,B-K*b)
        intercept.append(5*C+2*M*(8+z)*loss)
        slope.append(E+loss)
        peak.append(tau)
        upper.append(H-den*h)
    eta=F(max(peak),Q*den)
    if nominal:
        assert eta<=1+P
    elif z==1:
        assert eta-P<F(25,36)
    else:
        assert eta-P<F(25,32)
    mu=F(8+z,5) if nominal else F(2)
    a=P*mu+F(min(intercept),5*K*Q*M)
    b=F(min(slope),K*Q)-P
    row=dict(z=z,ticks=u,nominal=nominal,states=len(states),
             intercept=str(a),slope=str(b),max_mean_pipeline_slope=str(eta))
    if nominal:
        cap=P*(mu-F(u,M))+(1+P)*F(max(upper),den*Q*M)
        assert a+b*F(u,M)<=cap
        row["upper"]=str(cap)
    return row


def run(folder=ROOT):
    prices=json.loads((folder/"price_turns.json").read_text())
    price=prices["price_comparisons"]["2"]["2.50"]
    before=F(5,2)+2*F(prices["constants"]["stocks"]["1/2"][1])
    assert before==F("3.535252161620")
    assert 2*F(price["difference"][1])<F("0.028574")
    after=json.loads((folder/"fifth.json").read_text())
    orig=next(x for x in after["anchor_upper"] if x["lead"]==2 and F(x["point"])==0)
    zero_upper=F(orig["adjusted"])+4
    rows=[support(z,u,False) for z,u in ANCHORS]
    rows.extend(support(z,u,True) for z,u in FITTED)
    data={(r["z"],r["ticks"],r["nominal"]):r for r in rows}

    def line(z,u,nominal=False):
        info=data[z,u,nominal]
        return F(info["intercept"]),F(info["slope"])

    universal={}
    for z,u,bound in ((0,27,"0.04003"),(1,22,"0.02937"),(6,21,"0.01187")):
        a,b=line(z,u)
        c,d=line(z,u+1)
        assert b<0<d
        gap=(a*d-b*c)/(d-b)-before
        assert F(bound)<gap<4-before
        universal[str(z)]=str(gap)

    # Bound near-minimizers from a feasible upper and a lower support.
    tol=F(1,1000)
    a,b=line(0,22,True)
    hi=F("1.38")
    assert b>0 and a+b*hi>zero_upper+tol
    fit_upper=F(data[6,58,True]["upper"])
    a,b=line(6,58,True)
    lo=F("3.56")
    assert b<0 and a+b*lo>fit_upper+tol
    a,b=line(6,61,True)
    assert b>0 and a+6*b>fit_upper+tol
    tuned={"1":universal["1"]}
    for z,u,edge,bound in ((0,22,hi,"0.12"),(6,52,lo,"0.54")):
        a,b=line(z,u)
        assert (b<0 if z==0 else b>0)
        gap=a+b*edge-before
        assert gap>F(bound)
        tuned[str(z)]=str(gap)
    avg=(F(tuned["0"])+2*F(tuned["1"])+F(tuned["6"]))/4
    assert avg>F("0.1795")>before/20
    for e in map(F,("0.005","0.025")):
        lo=F("0.029")+F("0.602")*(F(1,4)-e)-F(11,2)*e
        assert lo==F("0.1795")-F("6.102")*e>=F("0.02695")
        if e==F("0.005"):
            assert F("0.029")-F(11,2)*e>0 and 25*lo>before+P*e
    return dict(scale=Q,grid=M,rows=rows,before_upper=str(before),
                zero_upper=str(zero_upper),universal=universal,near_optimal=tuned,
                conditional_mean=str(avg))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    doc=run()
    assert doc==json.loads((ROOT/"fifth_service.json").read_text())
    print("PASS 11 supports, fitted targets and deployment inequalities")
