"""Proof checker for the optimized policy switches in PRICE_TURNS.md.

No simulation or external files. Generate planes by rounded iteration, then
verify the Bellman inequalities directly in unshifted coordinates. All
quantities used for decisions and all reported intervals are exact rationals.
"""
from fractions import Fraction as F
from itertools import combinations
import json


Q=1<<40
WEIGHTS=(1,2,1)
# (lead, ticks/unit, anchor in ticks, right supporting slope at a kink)
SEEDS=(
    (1,512,320,0),(1,512,320,1),(1,256,520,0),(1,256,528,1),
    (2,98,70,0),(2,64,46,1),(2,48,83,0),(2,64,112,1),
    (2,64,32,0),(2,64,64,0),(2,32,64,0),
    (2,64,138,0),(2,64,138,1),
)


def digits(x,up=False,places=10):
    n=10**places
    v=-(-n*x//1) if up else n*x//1
    return ('-' if v<0 else '')+str(abs(v)//n)+'.'+str(abs(v)%n).zfill(places)


def bounds(lo,hi,places=10):
    assert lo<=hi
    return [digits(lo,False,places),digits(hi,True,places)]


def constant_orders(N=920):
    """Independent coefficient recurrence, avoiding convolution between dates."""
    z=F(6,5)
    rho=F(24,25)
    assert ((1+2/z+1/z**6)/4)**20*z**27<rho**20
    tail=rho**(N+1)/(1-rho)
    assert tail<F(1,10**14)
    matched={
        F(1,2):(F("0.32057830000"),F("0.32057830002")),
        F(1):(F("0.49466859026"),F("0.49466859028")),
        F(2):(F("0.67443364457"),F("0.67443364460")),
    }
    half=F(1,2)
    kink=F(37,60)
    rates=[half,kink]+[a for t in matched.values() for a in t]
    assert max(rates)<=F(27,40)
    stocks={r:F(0) for r in rates}
    sides={r:[F(0),F(0)] for r in (half,kink)}
    for i in range(1,N+1):
        mass=4**i
        # (1+2z+z^6)^i. P A'=i P' A gives successive coefficients of A.
        c=[1]
        for k in range(1,27*i//20+1):
            a=2*(i-k+1)*c[k-1]
            if k>=6:
                a+=(6*i-k+6)*c[k-6]
            nxt,rem=divmod(a,k)
            assert rem==0 and nxt>=0
            c.append(nxt)
        acc,tot,mom=[],0,0
        for k,v in enumerate(c):
            tot+=v
            mom+=v*k
            acc.append((tot,mom))
        assert tot<=mass
        for r in rates:
            j=(2*i*r)//1
            a,b=acc[j]
            stocks[r]+=(r*a-F(b,2*i))/mass
            if r in sides:
                left=a-c[j] if j==2*i*r else a
                sides[r][0]+=F(left,mass)
                sides[r][1]+=F(a,mass)
    assert sides[half][0]+tail<F('2.31')<F('3.53')<sides[half][1]
    assert sides[kink][0]+tail<5<sides[kink][1]
    record={'terms':N,'stocks':{},'prices':{},'matched_costs':{}}
    for r,pair in sides.items():
        record['stocks'][str(r)]=bounds(stocks[r],stocks[r]+tail,12)
        record['prices'][str(r)]=[bounds(a,a+tail,12) for a in pair]
    optimal_5=stocks[kink]+5*(1-kink)
    record['optimal_constant_price_5']=bounds(optimal_5,optimal_5+tail,12)
    costs={}
    for u,(a,b) in matched.items():
        assert a+stocks[a]+tail<u<b+stocks[b]
        costs[u]=(u+5-6*b,u+5-6*a)
        record["matched_costs"][str(u)]=bounds(*costs[u])
    return (stocks[half],stocks[half]+tail),(optimal_5,optimal_5+tail),costs,record


def graph(lead,M,u,right):
    """Enumerate all reachable grid nodes, including any signed auxiliary ones."""
    assert lead in (1,2) and M%2==0 and right in (0,1)
    demand=(0,M//2,3*M)
    def g(x):
        return max(0,x)+2*max(0,x-M//2)+max(0,x-3*M)
    def active(x,t):
        return int(x>t or right and x==t)
    def slope(x):
        return sum(w*active(x,t) for w,t in zip(WEIGHTS,demand))
    nodes=[(0,0)]
    index={nodes[0]:0}
    info=[]
    for x,v in nodes:
        # f, dx, dv are respectively 16 times the forecast (in ticks)
        # and the two components of a supporting slope.
        y=[max(0,x-d)+v for d in demand]
        if lead==2:
            f=sum(g(t)*w for t,w in zip(y,WEIGHTS))
            dx=sum(w*active(x,d)*slope(t) for w,d,t in zip(WEIGHTS,demand,y))
            dv=sum(w*slope(t) for w,t in zip(WEIGHTS,y))
        else:
            f=4*g(x)
            dx=4*slope(x)
            dv=0
        order=16*u-f
        lo,part=divmod(order,16)
        assert lo>=-1 and f<=16*(u+1)
        ptr=[]
        for d,t,w in zip(demand,y,WEIGHTS):
            for last,z in ((lo,16-part),(lo+1,part)):
                if not z:
                    continue
                child=(t,last) if lead==2 else (t+last,0)
                if child not in index:
                    index[child]=len(nodes)
                    nodes.append(child)
                ptr.append((index[child],w*z,active(x,d),d,order-16*last))
        assert sum(w for _,w,_,_,_ in ptr)==64
        assert sum(w*err for _,w,_,_,err in ptr)==0
        info.append((x,v,f,dx,dv,ptr))
    return info


def propose(info,lead,steps):
    """Parameters of a lower plane and an independent upper bias at every node."""
    labels=[(0,0,0,0,0)]*len(info)
    for _ in range(steps):
        updated=[]
        for x,v,f,dx,dv,ptr in info:
            ia=pa=pb=base=target=upper=0
            for k,w,i,d,err in ptr:
                a,b,c,e,h=labels[k]
                last=a if lead==1 else b
                ia+=w*i*a
                pa+=w*a
                pb+=w*last
                base+=w*(16*c+err*last)
                target+=w*(last+e)
                upper+=w*h
            a=(16*ia+(64*Q-pb)*dx+512)//1024
            b=(16*pa+(64*Q-pb)*dv+512)//1024 if lead==2 else 0
            c=(base+64*f*Q+512)//1024
            e=(target+32)//64
            h=(upper+4*f*Q+32)//64
            updated.append((a,b,c,e,h))
        labels=updated
    return labels

def verify(lead,M,u,right,steps):
    rows=graph(lead,M,u,right)
    labels=propose(rows,lead,steps)
    # Eliminate anchor offsets. Each lower plane is now
    # (a*X+b*V+c+e*Z)/Q in ticks, with tick target Z.
    planes=[]
    for (x,v,*_),(a,b,c,e,h) in zip(rows,labels):
        assert 0<=a<=Q and ((a<=b<=Q) if lead==2 else b==0)
        planes.append((a,b,c-a*x-b*v-e*u,e,h))
    alpha=[]
    beta=[]
    gamma=[]
    for row,(a,b,c,e,h) in zip(rows,planes):
        x,v,f,dx,dv,ptr=row
        # The lower residual carries denominator 1024*Q.
        intercept=-1024*c
        gx,gv,gz=-1024*a,-1024*b,-1024*e
        coeff=64*Q
        up=4*Q*f-64*h
        for k,w,i,d,err in ptr:
            A,B,C,E,H=planes[k]
            z=A if lead==1 else B
            intercept+=16*w*(C-i*d*A)
            gx+=16*w*i*A
            if lead==2:
                gv+=16*w*A
            gz+=16*w*(z+E)
            coeff-=w*z
            up+=w*H
        assert coeff>=0
        intercept+=coeff*(f-dx*x-dv*v)
        gx+=coeff*dx
        gv+=coeff*dv
        # Genuine states satisfy X,V >= 0 and X+V <= Z+lead*M.
        worst=min(0,gx,gv)
        alpha.append(intercept+worst*lead*M)
        beta.append(gz+worst)
        gamma.append(up)
    intercept=F(min(alpha),1024*Q*M)
    slope=F(min(beta),1024*Q)
    upper=F(max(gamma),64*Q*M)
    anchor=F(u,M)
    assert intercept+slope*anchor<=upper
    report={'lead':lead,'grid':M,'ticks':u,'right':right,'nodes':len(rows),
            'alpha':str(intercept),'beta':str(slope),'upper':str(upper),
            'carry_at_anchor':bounds(intercept+slope*anchor,upper)}
    return (anchor,intercept,slope,upper),report


def optimize(lines,p):
    # The maximum of two cost supports is minimized where they cross if
    # the slopes straddle zero. This gives a lower bound on all targets.
    costs=[(p+(1+p)*a,(1+p)*b-p) for _,a,b,_ in lines]
    hi,U=min((p*(1-z)+(1+p)*c,z) for z,_,_,c in lines)
    options=[F(0)]+[a for a,b in costs if b>=0]
    for (a,b),(x,y) in combinations(costs,2):
        if b*y<=0 and b!=y:
            options.append((b*x-y*a)/(b-y))
    lo=max(options)
    assert lo<=hi
    left=max([F(0)]+[(hi-a)/b for a,b in costs if b<0])
    right=min([hi+1]+[(hi-a)/b for a,b in costs if b>0])
    assert left<=U<=right
    return (lo,hi),(left,right),U


def relative(cost,other):
    return bounds(100*(cost[0]/other[1]-1),100*(cost[1]/other[0]-1),7)


def run():
    half,optimal,matched,base=constant_orders()
    iterations=50
    records=[]
    lines={1:[],2:[]}
    for case in SEEDS:
        row,record=verify(*case,iterations)
        lines[case[0]].append(row)
        records.append(record)
    # Two strict price changes per lead on the half-unit constant plateau.
    checks={1:['2.629','2.630','3.109','3.111'],2:['2.341','2.345','3.205','3.207']}
    turns={}
    for lead,entries in lines.items():
        table={}
        for s in checks[lead]+['2.50','2.80','3.00']:
            p=F(s)
            pair,target,witness=optimize(entries,p)
            cop=half[0]+p/2,half[1]+p/2
            favor=(s in (checks[lead][0],checks[lead][-1]) or (s=='2.50' and lead==1))
            if favor:
                assert pair[1]<cop[0]
            else:
                assert pair[0]>cop[1]
            if s=='2.80' and lead==2:
                assert 100*pair[0]>102*cop[1]
            table[s]=dict(projection=bounds(*pair),constant=bounds(*cop),
                          difference=bounds(pair[0]-cop[1],pair[1]-cop[0]),
                          upper_target=str(witness),relative_pct=relative(pair,cop))
        turns[str(lead)]=table
    results={}
    for U,cop in matched.items():
        pair=(max(a+b*U for _,a,b,_ in lines[2]),min(t for u,_,_,t in lines[2] if u==U))
        cost=(6*pair[0]+5*(1-U),6*pair[1]+5*(1-U))
        assert (cost[0]>cop[1]) if U==1 else (cost[1]<cop[0])
        if U==1:
            assert cost[0]>F(354,115)
            assert 100*(cost[1]/cop[0]-1)<F('2.09')
        results[str(U)]={'cost':bounds(*cost),'relative_pct':relative(cost,cop)}
    # Independent (deliberately coarser) recheck of the matched signs in
    # REVISIT.md with lead one. The crossing calculations above do not
    # depend on these extra labels or on the separate lead-one proof.
    retest={}
    for U,cop in matched.items():
        (anchor,a,b,t),record=verify(1,128,int(128*U),0,iterations)
        assert anchor==U
        cost=(6*(a+b*U)+5*(1-U),6*t+5*(1-U))
        assert (cost[0]>cop[1]) if U==1 else (cost[1]<cop[0])
        if U==1:
            assert cost[0]<=F(354,115)<=cost[1]
            assert F(results['1']['cost'][0])>cost[1]
        if U==F(1,2):
            assert cost[0]<=F(7,2)<=cost[1]
        retest[str(U)]={'cost':bounds(*cost),'relative_pct':relative(cost,cop),
                        'plane':record}
    costs,bracket,choice=optimize(lines[2],F(5))
    assert F('2.60398')<costs[0]<=costs[1]<F('2.60415')
    assert F('2.1519')<bracket[0]<=bracket[1]<F('2.1573')
    minimum={'cost':bounds(*costs),'target':bounds(*bracket),'upper_target':str(choice),
             'difference_pct':relative(costs,optimal)}
    return dict(constants=base,scale=Q,passes=iterations,planes=records,
                price_comparisons=turns,lead_two_at_five=results,lead_two_optimum=minimum,
                lead_one_independent_retest=retest)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(run(),indent=2))
