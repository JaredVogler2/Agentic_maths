"""Order-of-improvement checks. Rational algebra, no simulation or model fitting."""
import json
from math import factorial,comb
from fractions import Fraction as F
from collections import defaultdict
from decimal import Decimal as D,localcontext


def kth_positive(n,t,b):
    # Laplace transform of (Y_1+...+Y_n)^+ where Y is uniform on [-b,t].
    # Keys (j,i) represent exp(-j*s) * s^(-i). Use the Irwin-Hall CDF.
    out=defaultdict(F)
    for j in range(n+1):
        shift=n*b-j*(b+t)
        mass=F((-1)**j*comb(n,j),(t+b)**n*factorial(n))
        if shift<0:
            out[-shift,n]+=mass*factorial(n)
        else:
            for i in range(n+1):
                out[0,i]+=mass*comb(n,i)*shift**(n-i)*factorial(i)
    return {j:v for j,v in out.items() if v}


def spitzer(top,t,b):
    # Differentiate the ordinary generating identity in its power variable.
    terms=[None]+[kth_positive(n,t,b) for n in range(1,top+1)]
    maxima=[{(0,0):F(1)}]
    for n in range(1,top+1):
        out=defaultdict(F)
        for j in range(1,n+1):
            for (x,i),mass in terms[j].items():
                for (y,k),other in maxima[n-j].items():
                    out[x+y,i+k]+=mass*other/n
        maxima.append({p:v for p,v in out.items() if v})
    return maxima


def cell(table,j,n):
    # Invert the transform. Expand F_n(j+z) on 0<z<1 in powers of z.
    series=[F(0)]*(n+1)
    for (k,r),v in table.items():
        if k<=j:
            for i in range(r+1):
                series[i]+=v*(j-k)**(r-i)/factorial(i)/factorial(r-i)
    return series


def exact_cells(t=5,b=1,top=10):
    # Independent backward calculation on the killed walk.
    # F_{n+1}'(x)=(F_n(x+b)-F_n(x-t))/(t+b), x>0.
    # Start at infinity, where F_{n+1}=1. Match endpoints moving left.
    assert t>0 and b>0
    ref=spitzer(top,t,b)
    cells=[]
    counts=coefs=0
    ratios={}
    for n in range(1,top+1):
        def poly(j):
            if j<0:return [F(0)]*n
            if j>=len(cells):return [F(1)]+[F(0)]*(n-1)
            return cells[j]
        updated=[]
        endpoint=F(1)
        for j in range(t*n-1,-1,-1):
            tail=[(x-y)/(t+b)/(i+1)
                  for i,(x,y) in enumerate(zip(poly(j+b),poly(j-t)))]
            start=endpoint-sum(tail)
            assert 0<start<=endpoint
            part=[start]+tail
            assert cell(ref[n],j,n)==part
            endpoint=start
            updated.append(part)
            counts+=1
            coefs+=n+1
        assert cell(ref[n],n*t,n)==[1]+[0]*n
        cells=list(reversed(updated))
        if n in (1,5,10):ratios[str(n)]=str(cells[0][0])
    return dict(down=t,up=b,n=top,cells=counts,coefficients=coefs,
                prob_every_sum_positive=ratios)


def residual():
    # Condition on the strict reset in (S6). For X uniform on [-5,1],
    # pre-arrival policy stock y>=0 and d in [-1,1].
    def integral(y,d):
        # Integrate both regions separated at X=0 by endpoint trapezoids.
        e=y+d
        area=F(0)
        for a,b in [(-5,0),(0,1)]:
            def residual_at(x):
                return max(0,x+e)-(x+e if a==0 else 0)
            cuts=sorted({F(a),F(b),min(b,max(a,-e))})
            for u,v in zip(cuts,cuts[1:]):
                area+=(v-u)*(residual_at(u)+residual_at(v))/2
        return area/6
    checks=insufficient=0
    for j in range(73):
        y=F(j,12)
        for i in range(-20,21):
            d=F(i,20)
            e=y+d
            # Exact conditional credit A at previous reset plus new residual.
            direct=integral(y,d)
            closed=(e**2-max(F(0),e-5)**2)/12
            assert direct==closed
            assert y+direct>=d*d/24
            insufficient+=int(direct<d*d/24)
            checks+=1
    assert insufficient
    return {"conditional_cases":checks,"without_previous_payment_fails":insufficient}


def roots():
    # Decimal bisection is a numerical illustration. The proof uses
    # separate strict inequalities at rational arguments.
    with localcontext() as ctx:
        ctx.prec=55
        one=D(1)
        def solve(func,l,r):
            l,r=D(l),D(r)
            assert func(l)<0<func(r)
            for j in range(145):
                q=(l+r)/2
                if func(q)>0:r=q
                else:l=q
            return (l+r)/2
        def mgf(q):
            return (q.exp()-(-5*q).exp())/(6*q)
        xi=solve(lambda q:mgf(q)-1,2,3)
        tau=solve(lambda q:(q-1)*q.exp()+(5*q+1)*(-5*q).exp(),D('0.8'),1)
        def row(root,opt,psi,kind):
            return dict(root=f'{root:.13f}',tilt=f'{opt:.13f}',
                        earlier=f'{psi(opt):.13f}',base=f'{psi(min(root/2,opt))**2:.13f}',
                        power=kind)
        def center(q):
            return one/((one.exp()-(-one).exp())/2)
        xe=solve(lambda q:(q/2).exp()/(1+q)-1,2,3)
        return {"uniform":row(xi,tau,mgf,"3"),
                "dual":row(xi,xi-tau,lambda q:mgf(xi-q),"1/2"),
                "balanced":row(D(2),one,center,"3/2"),
                "exponential":row(xe,one,lambda q:(q/2).exp()/(1+q),"3")}


def run():
    return {"laws":roots(), "killed":[exact_cells(),exact_cells(2,3),exact_cells(1,1)],
            "reset":residual()}


if __name__=='__main__':
    if not __debug__:raise SystemExit("Run without -O")
    print(json.dumps(run(),indent=2))
