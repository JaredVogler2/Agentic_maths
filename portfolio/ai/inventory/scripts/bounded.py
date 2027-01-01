"""Exact checks for Theorem 6b. Only the labeled shift diagnostics use floats."""
import json
from collections import Counter
from functools import lru_cache, reduce
from fractions import Fraction as F
from itertools import product
from math import comb, gcd, log, sqrt, pi


# x + y sqrt(2) in half-units for exact stock and tie computations.
ZERO=(0,0)


@lru_cache(None)
def pos(z):
    x,y=z
    if not x:
        return y>0
    if not y:
        return x>0
    if x*y>0:
        return x>0
    return x*x>2*y*y if x>0 else x*x<2*y*y


def plus(x,y):
    return x[0]+y[0],x[1]+y[1]


def neg(x):
    return -x[0],-x[1]


def vmax(a,b):
    return a if pos(plus(a,neg(b))) else b


def after(b,x):
    y=plus(b,x)
    return y if pos(y) else ZERO


def terminal(start,w):
    for x in w:
        start=after(start,x)
    return start


def exhaustive(label,d,jumps,patterns):
    c=Counter()
    req=Counter()
    bvals=(ZERO,(1,0),(2,0),(4,0),(6,0),(8,0),(0,2),(4,-2))
    M=reduce(vmax,jumps)
    m=reduce(vmax,map(neg,jumps))
    lengths=set()
    for n in range(1,10):
        k=n-1
        for word in product(jumps,repeat=n):
            full=(sum(x for x,y in word),sum(y for x,y in word))
            empty=terminal(ZERO,word)
            if full==ZERO:
                lengths.add(n)
            for b in bvals:
                stock=[b]
                for x in word:
                    stock.append(after(stock[-1],x))
                c['suffix']+=1
                assert stock[-1]==vmax(empty,plus(b,full))
                if plus(stock[-2],word[-1])==ZERO:
                    c['terminal_ties']+=1
                    raw=ZERO not in stock[1:n]
                    shifted=ZERO not in stock[1+k%d:n]
                    assert raw==shifted
                    c['true_first_ties']+=int(raw)
                    bad=ZERO not in stock[1+k%(d+1):n]
                    c['incorrect_period_mismatches']+=int(raw!=bad)
                    # Even words sharing the final increment cannot use
                    # the same residual if each starts from zero.
                    hits=0
                    for pattern in patterns:
                        e=len(pattern)
                        if n>=e and word[-e:]==pattern and stock[-e-1]==ZERO:
                            assert ZERO not in stock[-e:-1]
                            hits+=1
                            req[e]+=1
                    assert hits<=1
                if n<=5:
                    for prep in jumps:
                        pre=terminal(after(b,prep),word)
                        assert pre==vmax(empty,plus(plus(b,prep),full))
                        v=plus(b,full)
                        if pos(neg(plus(v,M))) or pos(plus(v,neg(plus(m,m)))):
                            c['outside_strip']+=1
                            for jump in jumps:
                                assert pos(plus(pre,jump))==pos(plus(stock[-1],jump))
    assert gcd(*lengths)==d and c['incorrect_period_mismatches']>0
    assert all(req[len(p)]>0 for p in patterns)
    return dict(law=label,period=d,return_lengths=sorted(lengths),
                pattern_hits={str(k):v for k,v in req.items()},checks=dict(c))


def thresholds(max_L=1024):
    # X=+3,+5,-1 with masses 1,1,14 over 16. Downward skip-free.
    # The endpoint derivative law is derived from first and second balance.
    c=F(3,8)
    EX2=F(3)
    var=EX2-c*c
    pi0=c/F(14,16)
    EB=(EX2-c)/(2*c)
    u0=F(4,3)
    bar=EB/c-1+pi0*(1+u0)
    right=EB/c+1/c-1
    assert (pi0,EB,bar,right)==(F(3,7),F(7,2),F(28,3),F(11))
    u=lambda b: 8*b-3 if b else 4  # units of 1/3
    for b in range(200):
        assert 16*u(b)==sum(w*(3+u(b+x)) for x,w in [(3,1),(5,1),(-1,14)] if b+x>0)
    X=[(3,1),(5,1),(-1,14)]
    exact_paths=0
    recorded=[]
    thresholds_by_lead=[]
    vals=[u(i) for i in range(21)]
    den=1
    for L in range(1,max_L+1):
        # For b>L, f_L(b)=u(b)-L follows by the minimum step -1.
        row=[vals[b+3]+vals[b+5]+14*vals[max(b-1,0)] for b in range(L+1)]
        den*=16
        row.extend((u(b)-3*L)*den for b in range(L+1,L+15))
        assert all(y<=z for y,z in zip(row,row[1:]))
        if L<=7:
            for b in range(12):
                num=0
                for w in product(X,repeat=L):
                    stock=b
                    mass=1
                    for x,p in w:
                        stock=max(0,stock+x)
                        mass*=p
                    num+=mass*u(stock)
                    exact_paths+=1
                assert num==row[b]
        vals=row
        b=next(i for i,z in enumerate(row) if z>30*den)
        assert b>0 and row[b-1]<=30*den<row[b]
        thresholds_by_lead.append(b)
        if L in (1,2,4,8,16,32,64,128,256,512,1024):
            shift=None
            if L>=16:
                x=(float(c)*L-b)/sqrt(float(var)*L)
                shift=format(x*x-log(L)+2*log(log(L)),'.8f')
            recorded.append([L,b,shift])
    return dict(forecast_horizons=max_L,forecast_paths=exact_paths,
                drift=str(c),variance=str(var),stationary_zero=str(pi0),
                left=str(bar),right=str(right),price=10,
                thresholds_by_lead=thresholds_by_lead,
                squared_threshold_limit=format(log(float(var)/(2*pi*float(c*(10-bar))**2)),'.8f'),
                lead_threshold_shift=recorded)


def irrational(nmax=180):
    # Law X=2,-3,-sqrt(2) with masses 1,2,3 over six.
    left=right=0
    for n in range(1,nmax+1):
        left*=6
        right*=6
        for i in range(n+1):
            for j in range(n-i+1):
                k=n-i-j
                x=2*i-3*j
                if x<0 or x*x<2*k*k:
                    continue
                mass=comb(n,i)*comb(n-i,j)*2**j*3**k
                right+=mass
                left+=mass*int(x*x>2*k*k)
    left,right=F(left,6**nmax),F(right,6**nmax)
    psi=F(9,4*6)+F(8,27*3)+F(2,3*2)
    assert psi<1
    tail=psi**(nmax+1)/(1-psi)
    assert left+tail<right
    ratio=F(131,200)
    assert left+tail<ratio<right
    scale=10**12
    def bracket(x):
        return [(scale*x)//1,-((-scale*(x+tail))//1)]
    assert tail<F(739,10**19)
    assert bracket(left)[1]<ratio*scale<bracket(right)[0]
    return dict(horizon=nmax,psi_upper=str(psi),tail_below="7.39e-17",
                scale=scale,left=bracket(left),right=bracket(right),price=str(ratio))


def adversarial_clip(cap,steps=5):
    # True demand geometric with Pr(D=j)=2^(-j-1). Order units of 1/2.
    # Dynamic program chooses each new pair of orders before today's demand
    # to minimize original minus clipped cost. h=2 and p=5.
    orders=(0,1,2,5,7,10,11,21,26)
    bits=13*steps+1
    den=2**bits
    @lru_cache(None)
    def optimum(a,b,t):
        if not t:
            return 0
        best=None
        unit=den**(t-1)
        for twice in orders:
            z=a+twice
            y=b+min(twice,cap)
            assert z>=y
            value=0
            last=(z+1)//2
            for d in range(last+1):
                mult=(den>>d if d==last else den>>(d+1))
                left,right=max(0,z-2*d),max(0,y-2*d)
                charge=2*(left-right)+5*(max(0,2*d-z)-max(0,2*d-y))
                value+=mult*(unit*charge+optimum(left,right,t-1))
            if best is None or value<best:
                best=value
        return best
    costs=[F(optimum(0,0,j),2*den**j) for j in range(1,steps+1)]
    good=sum(F(comb(d+2,2),2**(d+3)) for d in range(1+cap//2))
    if cap==10:
        assert good>=F(5,6) and all(x==0 for x in costs)
    else:
        assert costs[0]<0
    return dict(cap=str(F(cap,2)),state_count=optimum.cache_info().currsize,
                horizons=steps,good=str(good),minima=[str(x) for x in costs])


def projection():
    # X=+3,+5,-1, d=2, excursion lengths 4 and 6.
    # Directly multiply polynomial combinations on the transition kernel.
    def push(fn):
        return [fn[b+3]+fn[b+5]+14*fn[max(0,b-1)] for b in range(len(fn)-5)]
    rows=[[((b+7)*(b-13)+b%3)**2-37*b for b in range(450)]]
    for k in range(60):
        rows.append(push(rows[-1]))
    count=wrong=0
    for horizon in range(1,50):
        for b in range(120):
            # Clear denominators by 12*16^10.
            f=lambda i:rows[horizon+i][b]*16**(10-i)
            r4=lambda j:5*f(j)-7*f(j+2)+5*f(j+4)
            r6=lambda j:7*f(j)-5*f(j+2)
            s=sum(r4(j) for j in range(4))+sum(r6(j) for j in range(6))
            assert s==12*(f(0)+f(1))
            count+=1
            wrong+=int(s!=12*f(0))
    assert wrong>0
    return dict(checked=count,omit_span_factor_failures=wrong)


def delayed_credit():
    # Direct conditional word probabilities versus projected credits versus
    # a deliberately mistimed projection. Same terminal jump for two words.
    steps=((3,1),(5,1),(-1,14))
    @lru_cache(None)
    def dist(b,n):
        if not n:
            return {b:1}
        out=Counter()
        for y,s in dist(b,n-1).items():
            for x,w in steps:
                out[max(0,y+x)]+=w*s
        return out
    total=wrong=positive=0
    for e in (4,6):
        p=F(14**(e-1),16**e)
        for L in range(6,16):
            for b in range(14):
                for j in range(e):
                    n=L-e+1
                    direct=p*F(dist(b,n+j).get(0,0),16**(n+j))
                    shifted=lambda h:sum(F(w,16**j)*p*F(dist(y,h).get(0,0),16**h)
                                         for y,w in dist(b,j).items())
                    assert direct==shifted(n)
                    total+=1
                    positive+=int(direct>0)
                    wrong+=int(direct!=shifted(n-1))
    return dict(checked=total,positive=positive,off_by_one_detected=wrong)


def run():
    integer=((6,0),(10,0),(-2,0))
    int_words=((integer[0],)+(integer[2],)*3,(integer[1],)+(integer[2],)*5)
    irrational_steps=((4,0),(-6,0),(0,-2))
    irr_word=(irrational_steps[0],)*3+(irrational_steps[1],)*2
    orig=((2,0),(-4,0))
    orig_word=(orig[0],orig[0],orig[1])
    return dict(integer_paths=exhaustive('3,5,-1',2,integer,int_words),
                irrational_paths=exhaustive('2,-3,-sqrt(2)',5,irrational_steps,(irr_word,)),
                original_paths=exhaustive('1,-2',3,orig,(orig_word,)),
                irrational_derivatives=irrational(),integer_thresholds=thresholds(),
                clipping=adversarial_clip(10),bad_cap=adversarial_clip(1),
                span_coefficients=projection(),credit_lag=delayed_credit())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O to keep verification active.')
    print(json.dumps(run(),indent=2))
