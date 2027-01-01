"""Exact lead-one reanalysis of the three-point setting in Yuan, Guan and Jiang.

Only synthetic probabilities in the paper enter the calculation. No simulated
paths are imported. All signs and reported enclosures use integer arithmetic.
"""
from bisect import bisect_right
from fractions import Fraction as F
from itertools import accumulate,product
from math import factorial
import json

H=F(1,2)
DEMAND=(F(0),H,F(3))
WEIGHT=(1,2,1)
R=F(37,60)


def bracket(low,high,places=10):
    q=10**places
    lo=int(low*q//1)
    hi=int(-(-high*q//1))
    assert F(lo,q)<=low<=high<=F(hi,q)
    def show(x):
        y=abs(x)
        return ('-' if x<0 else '')+str(y//q)+'.'+str(y%q).zfill(places)
    return [show(lo),show(hi)]


def constants(N=1600):
    """Strict/weak derivatives of the running-maximum series and stock bounds."""
    def epos(x):
        s=sum(x**i/factorial(i) for i in range(14))
        return s,s+x**14/factorial(14)/(1-x/15)
    rate=F(972,1000)
    t=F(1,4)
    cap=F(73,100)
    assert epos(cap*t)[1]*(1+2/epos(t/2)[0]+1/epos(3*t)[0])/4<rate
    tail=rate**(N+1)/(1-rate)
    assert tail<F(1,10**17)
    roots={H:(F('0.32057830000'),F('0.32057830002')),
           F(5,2):(F('0.72998412179'),F('0.72998412182')),
           1:(F('0.49466859026'),F('0.49466859028')),
           2:(F('0.67443364457'),F('0.67443364460'))}
    rr=[R]+[r for lo,hi in roots.values() for r in (lo,hi)]
    assert max(rr)<cap
    mean={r:F(0) for r in rr}
    left=right=F(0)
    mass=[1]
    for i in range(1,N+1):
        # Double all demands, with weights 1,2,1 at 0,1,6.
        # The truncation is safe at all times because demand is nonnegative.
        new=[0]*min(len(mass)+6,2*N+2)
        for j,k in enumerate(mass):
            new[j]+=k
            if j+1<len(new):
                new[j+1]+=2*k
            if j+6<len(new):
                new[j+6]+=k
        mass=new
        den=4**i
        B=list(accumulate(mass))
        C=list(accumulate(j*k for j,k in enumerate(mass)))
        for r in rr:
            j=(2*i*r)//1
            assert j<len(mass)
            mean[r]+=(r*B[j]-F(C[j],2*i))/den
        j=(2*i*R)//1
        right+=F(B[j],den)
        left+=F(B[j-int(j==2*i*R)],den)
    assert left+tail<5<right
    stock=mean[R]
    best=(stock+5*(1-R),stock+cap*tail+5*(1-R))
    rec={'series_terms':N,'slope_left':bracket(left,left+tail),
         'slope_right':bracket(right,right+tail),'best_cost':bracket(*best)}
    matched={}
    for target,(lo,hi) in roots.items():
        assert lo+mean[lo]+cap*tail<target<hi+mean[hi]
        # Exact cost at a matched constant is U+5-6r.
        matched[target]=(target+5-6*hi,target+5-6*lo)
        rec['order_target_'+str(target)]=bracket(lo,hi,11)
        rec['cost_target_'+str(target)]=bracket(*matched[target])
    return rec,best,matched


def carry(x):
    return sum((w*max(0,x-d) for d,w in zip(DEMAND,WEIGHT)),F(0))/4


def step(x,u,d):
    return u+max(0,x-d)-carry(x)


def cost(x):
    return 6*carry(x)+5*(1-x)


def segments(u):
    top=F(1) if u==H else F(5,3) if u==1 else u+1
    assert top>=u and carry(top)==u
    grid=sorted({F(0),H,top,min(top,F(3))})
    seg=[]
    for x,y in zip(grid,grid[1:]):
        # On each piece return f_D(z)=(a*z+b)/4.
        lines=[]
        for d in DEMAND:
            m=4*(step(y,u,d)-step(x,u,d))/(y-x)
            c=4*step(x,u,d)-m*x
            assert int(m)==m and int(c)==c
            assert all(0<=step(q,u,d)<=top for q in [x,y])
            lines.append((int(m),int(c)))
        seg.append((x,y,lines))
    return grid,seg


def cost_range(u,depth=32):
    """Pull each kink backwards and keep exact affine coefficients."""
    grid,seg=segments(u)
    den=4
    lines=[]
    for a,b in zip(grid,grid[1:]):
        slope=den*(cost(b)-cost(a))/(b-a)
        base=den*cost(a)-slope*a
        assert slope==int(slope) and base==int(base)
        lines.append((int(slope),int(base)))
    pulls=0
    for _ in range(depth):
        new=[]
        knots=[]
        for a,b,branches in seg:
            sub={a,b}
            for m,c in branches:
                if m:
                    low,high=sorted(((m*a+c)/4,(m*b+c)/4))
                    for v in grid[bisect_right(grid,low):bisect_right(grid,high)]:
                        sub.add((4*v-c)/m)
            sub=sorted(sub)
            for x,y in zip(sub,sub[1:]):
                assert a<=x<y<=b
                r=s=0
                for w,(m,c) in zip(WEIGHT,branches):
                    v=(m*(x+y)+2*c)/8
                    j=min(bisect_right(grid,v)-1,len(lines)-1)
                    assert 0<=j and all(grid[j]<=(m*z+c)/4<=grid[j+1] for z in (x,y))
                    g,h=lines[j]
                    r+=w*g*m
                    s+=w*(g*c+4*h)
                    pulls+=1
                if new:
                    v0,v1=new[-1]
                    assert (v0-r)*x==s-v1
                    if new[-1]==(r,s):
                        continue
                knots.append(x)
                new.append((r,s))
        grid=knots+[grid[-1]]
        den*=16
        lines=new
    values=[(m*z+c)/den for i,(m,c) in enumerate(lines) for z in grid[i:i+2]]
    lo,hi=min(values),max(values)
    assert hi-lo<=5*grid[-1]/2**depth
    return (lo,hi),dict(depth=depth,segments=len(lines),pulls=pulls,cost=bracket(lo,hi))


def exact_small(u):
    if u==H:
        nodes=(F(0),H,F(1))
        heights=(F(0),-F(3,2),-F(5,3))
        price=F(7,2)
    else:
        nodes=(F(0),H,F(1),F(5,3))
        heights=(F(0),-F(389,230),-F(221,115),-F(125,69))
        price=F(354,115)
    def value(y):
        j=min(len(nodes)-2,bisect_right(nodes,y)-1)
        assert nodes[j]<=y<=nodes[j+1]
        t=(y-nodes[j])/(nodes[j+1]-nodes[j])
        return heights[j]*(1-t)+heights[j+1]*t
    for x,y in zip(nodes,nodes[1:]):
        for d in DEMAND:
            lo,hi=sorted((step(x,u,d),step(y,u,d)))
            assert not any(lo<k<hi for k in nodes)
    for x in nodes:
        total=cost(x)+sum(w*value(step(x,u,d)) for w,d in zip(WEIGHT,DEMAND))/4-value(x)
        assert isinstance(total,F) and total==price
    return str(total)


def derivative_checks():
    """Direct finite differences at every tested path, including atoms."""
    u=F(5,2)
    counts={-1:0,1:0}
    stats=[]
    for side in (-1,1):
        h=side*F(1,10**9)
        live={(u, F(1)): 1}
        for t in range(1,10):
            total=4**(t-1)
            grad=0
            nxt={}
            for (x,v),mult in live.items():
                assert H<=x<=F(7,2)
                if side==1:
                    assert 0<=v<=F(4,3)
                else:
                    assert -F(5,16)<=v<=F(7,4)
                    if x==H:
                        assert v<=1
                    if x>3:
                        assert v<=F(23,16)
                q=x+v*h
                assert F(0)<=q
                grad+=mult*(cost(q)-cost(x))/h
                for w,d in zip(WEIGHT,DEMAND):
                    y=step(x,u,d)
                    z=step(q,u+h,d)
                    vp=(z-y)/h
                    assert (step(x+v*h/2,u+h/2,d)-y)*2==h*vp
                    key=(y,vp)
                    nxt[key]=nxt.get(key,0)+mult*w
                    counts[side]+=1
            assert sum(live.values())==total
            assert sum(mult*v for (_,v),mult in live.items())==total
            grad/=total
            if t>=4:
                if side<0:
                    assert grad<=-F(1,2)+F(3,2)*F(23,16)*F(13,64)
                else:
                    assert grad>=-F(1,2)+F(3,2)*F(3,8)*(1-F(1,2)**(t-2))
            if t==9:
                stats.append(str(grad))
            live=nxt
    return {'transitions':sum(counts.values()),'period_nine_slopes':stats}


def relative(x,y):
    return bracket(100*(x[0]/y[1]-1),100*(x[1]/y[0]-1),7)


def run():
    check,best,matched=constants()
    data={}
    for u in [H,F(1),F(2),F(5,2)]:
        bounds,row=cost_range(u)
        if u<=1:
            exact=exact_small(u)
            assert bounds[0]<=F(exact)<=bounds[1]
            row["exact"]=exact
        row['relative_to_best_pct']=relative(bounds,best)
        if u in matched:
            row['relative_to_matched_pct']=relative(bounds,matched[u])
            if u==1:
                assert bounds[0]>matched[u][1]
            if u>=2:
                assert bounds[1]<best[0]
        if u==F(5,2):
            assert bounds[1]<F(83,100)*best[0]
        data[str(u)]=row
    return dict(cop=check,projections=data,derivatives=derivative_checks())


if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),indent=2))
