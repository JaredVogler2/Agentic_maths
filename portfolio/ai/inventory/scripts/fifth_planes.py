"""Two lower supports and rounded upper bounds at the fifth value 2.

For the positive-lead and PIL notation see FIFTH_PRICE.md and PRICE_TURNS.md.
The construction works in ticks. Quantities with denominator 25 concern
the forecasts, 125 concerns a label followed by a rounding lottery, and
3125 is the product of these two denominators. No floating-point input.
"""
from fractions import Fraction as F
from functools import lru_cache

M=32
Q=1<<40
POINTS=(0,M,2*M,6*M)
MULT=(1,2,1,1)


def build(u):
    """Closed rounded graph. Slope choices at ties use zero."""
    nodes=[(0,0)]
    index={(0,0):0}
    graph=[]

    @lru_cache(None)
    def g(x):
        return sum(w*max(0,x-t) for t,w in zip(POINTS,MULT))

    @lru_cache(None)
    def deriv(x):
        return sum(w for t,w in zip(POINTS,MULT) if x>t)

    for x,v in nodes:
        children=[]
        f=dx=dv=0
        for t,w in zip(POINTS,MULT):
            y=max(x-t,0)+v
            f+=w*g(y)
            dv+=w*deriv(y)
            dx+=w*int(x>t)*deriv(y)
        q=25*u-f
        lo,frac=divmod(q,25)
        assert lo>=-1 and 0<=dx<=dv<=25
        for t,w in zip(POINTS,MULT):
            high=int(x>t)
            y=max(x-t,0)+v
            for k,num in ((lo,25-frac),(lo+1,frac)):
                if not num:
                    continue
                child=(y,k)
                if child not in index:
                    index[child]=len(nodes)
                    nodes.append(child)
                children.append((index[child],w*num,high,t,q-25*k))
        assert sum(a[1] for a in children)==125
        assert sum(a[1]*a[4] for a in children)==0
        graph.append((x,v,f,dx,dv,children))
    return graph


def propose(graph):
    """Generate coefficients at anchor states. No convergence assumption."""
    labels=[(0,0,0,0,0)]*len(graph)
    for _ in range(44):
        proposals=[]
        for x,v,f,dx,dv,ch in graph:
            a=b=e=0
            c=125*f*Q
            h=5*f*Q
            m=125*Q
            for n,w,high,t,diff in ch:
                A,B,C,E,H=labels[n]
                a+=w*high*A
                b+=w*A
                e+=w*(E+B)
                c+=w*(25*C+B*diff)
                h+=w*H
                m-=w*B
            a=25*a+m*dx
            b=25*b+m*dv
            e*=25
            proposals.append(((a+1562)//3125,(b+1562)//3125,(c+1562)//3125,
                              (e+1562)//3125,(h+62)//125))
        labels=proposals
    return labels


def check(u):
    """Exact residuals in global coordinates, also checked at every anchor."""
    graph=build(u)
    labels=propose(graph)
    raw=[]
    for (x,v,*_),(a,b,c,e,h) in zip(graph,labels,strict=True):
        assert 0<=a<=b<=Q
        raw.append((a,b,c-a*x-b*v-e*u,e,h))
    intercept=[]
    slope=[]
    upper=[]
    for i,(x,v,f,dx,dv,ch) in enumerate(graph):
        a,b,c,e,h=raw[i]
        gx,gv,gz=-3125*a,-3125*b,-3125*e
        offset=-3125*c
        rem=125*Q
        anchor=125*f*Q-3125*labels[i][2]
        bias=5*f*Q-125*h
        for n,w,high,t,diff in ch:
            A,B,C,E,H=raw[n]
            rem-=w*B
            gx+=25*w*high*A
            gv+=25*w*A
            gz+=25*w*(B+E)
            offset+=25*w*(C-high*t*A)
            bias+=w*H
            anchor+=w*(25*labels[n][2]+B*diff)
        assert rem>=0
        gx+=rem*dx
        gv+=rem*dv
        offset+=rem*(f-dx*x-dv*v)
        assert anchor==offset+gx*x+gv*v+gz*u
        loss=min(0,gx,gv)
        intercept.append(offset+4*M*loss)
        slope.append(gz+loss)
        upper.append(bias)
    a=F(min(intercept),3125*Q*M)
    b=F(min(slope),3125*Q)
    c=F(max(upper),125*Q*M)
    assert a+b*F(u,M)<=c
    return a,b,c,len(graph)


def holding():
    """Truncated expected running maximum at constant rate 1."""
    rho=F(2089,2430)
    assert sum(w*F(3,2)**(1-d//M) for d,w in zip(POINTS,MULT))/5==rho<1
    h=tleft=tright=F(0)
    hist=[1]
    for t in range(1,241):
        nxt=[0]*(len(hist)+6)
        for i,k in enumerate(hist):
            nxt[i]+=k
            nxt[i+1]+=2*k
            nxt[i+2]+=k
            nxt[i+6]+=k
        hist=nxt
        h+=F(sum((t-i)*hist[i] for i in range(t)),t*5**t)
        if t==64:
            h64=h
        if t<=64:
            tleft+=F(sum(hist[:t]),5**t)
            tright+=F(sum(hist[:t+1]),5**t)
    eps=rho**65/(1-rho)
    assert tleft<F("1.424") and F("2.713")<tright<F("2.714")
    assert tleft+eps<F("2.48") and tright>F("2.5")
    assert eps<F(1,2500) and F(2,5)-(tright-F("2.48"))>eps
    return h,h+rho**241/(1-rho),tleft,tright,h64

