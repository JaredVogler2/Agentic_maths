"""Check every lead-one vertex by direct policy evaluation, Python 3.10+.

No potential formulas are used in the linear solves. For each policy we
recover its exact observation and stock averages, solve two systems for
the corresponding biases, then find all prices satisfying Bellman inequalities.
"""
from fractions import Fraction as F
import json
from pathlib import Path


def evaluate(actions,a):
    g=len(actions)-1
    rows=[]
    # Unknowns are gain and biases h(1),...,h(g), with h(0)=0.
    for w,q in enumerate(actions):
        row=[F(1)]+[F(0)]*g+[F(w>0),F(w)]
        if w:
            row[w]+=1
        if q:
            row[q]-=a
        if q+w:
            row[q+w]-=1-a
        rows.append(row)
    for j in range(g+1):
        i=next(i for i in range(j,g+1) if rows[i][j])
        rows[i],rows[j]=rows[j],rows[i]
        d=rows[j][j]
        rows[j]=[z/d for z in rows[j]]
        for i,v in enumerate(rows):
            if i!=j and v[j]:
                rows[i]=[p-v[j]*q for p,q in zip(v,rows[j])]
    c,m=rows[0][-2:]
    H=[(F(0),F(0))]+[v[-2:] for v in rows[1:]]
    lo=F(0)
    hi=None
    comparisons=0
    for w,order in enumerate(actions):
        for q in range(g-w+1):
            if order==q:
                continue
            diff=[]
            for j in range(2):
                diff.append(a*(H[order][j]-H[q][j])+
                            (1-a)*(H[order+w][j]-H[q+w][j]))
            b,d=diff
            comparisons+=1
            if d>0:
                lo=max(lo,-b/d)
            elif d<0:
                hi=-b/d if hi is None else min(hi,-b/d)
            else:
                assert b>0
    assert hi is None or hi>lo
    return c,m,lo,hi,comparisons


def verify(g,a):
    t=1-a
    last=F(0)
    stock=F(1)/(1+a)
    points=[['0','0'],[str(stock),str(F(1,g))]]
    tests=0
    for k in range(1,g):
        n=g-k
        e=a*t**(n-1)
        s=sum(t**j for j in range(n))
        for j in (0,1):
            policy=[k+j]+[max(1,k+1-w) for w in range(1,g)]+[0]
            c,m,lo,hi,count=evaluate(policy,a)
            tests+=count
            z=1+t*e if j==0 else 1-a*e
            assert c==1-t*e/z
            assert m==1+(k-1)/(1+a)+t*(s-e)/z
            assert m>stock and lo==last
            stock=m
            last=hi
            if j==0:
                assert hi==e/(s-e)
            elif n>1:
                assert hi==(1+a)*e/((1+a)*s-1-e)
            else:
                assert hi is None
            points.append([str(c),str(m*(1+a)/g)])
    assert last is None and points[-1]==[str(1/(1+a)),'1']
    return points,tests


def run():
    base=Path(__file__).resolve().parents[1]/"evidence"
    prior=json.loads((base/"feedback.json").read_text())["records"]
    hull={(r["g"],F(r["alpha"])):r["polygon"] for r in prior if r["L"]==1}
    trials=policies=matches=conditions=0
    examples=[]
    for g in list(range(2,11))+[16,24]:
        for a in (F(1,20),F(1,5),F(1,3),F(1,2),F(2,3),F(4,5),F(19,20)):
            pts,n=verify(g,a)
            assert len(pts)==2*g and len(set(map(tuple,pts)))==2*g
            trials+=1
            policies+=2*g-2
            conditions+=n
            if (g,a) in hull:
                assert pts==hull[g,a]
                matches+=1
            if g==5 and a==F(1,2):
                examples=pts
    return dict(models=trials,policies=policies,comparison_inequalities=conditions,
                prior_hull_matches=matches,lead_one_grid_5_half_probability=examples)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base=Path(__file__).resolve().parents[1]/"evidence"
    assert run()==json.loads((base/"one_grid.json").read_text())
    print("PASS exact one-lead frontier and Bellman price intervals")
