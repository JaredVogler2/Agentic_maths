"""Double-check the forecast square and two-walk transform for Exp(1) demand.

The survival calculation uses a Poisson branching representation. The
stationary calculation uses the workload transform and Taylor coefficients.
Only Python's standard library is required. All reported values are diagnostics.
"""
from decimal import Decimal as D, localcontext
from math import factorial
import json


def positive_root(r):
    lo,hi=D("0.00001"),D(10)
    for _ in range(570):
        mid=(lo+hi)/2
        if (mid*r).exp()>1+mid:
            hi=mid
        else:
            lo=mid
    return (lo+hi)/2


def tilted_moments(r,s,degree):
    # phi(s-z)=(1-r)/(1-int_0^r exp(-(s-z)y)dy).
    # The nonnegative series bypasses the removable singularity at z=s.
    a=[]
    x=r*s
    head=(-x).exp()*r
    for k in range(degree+1):
        # a_k=int_0^r exp(-sy)y^k dy/k!
        v=z=head
        j=k+2
        while True:
            z*=x/j
            j+=1
            if v+z==v:
                break
            v+=z
        a.append(v)
        head*=r/(k+2)
    ordinary=[(1-r)/(1-a[0])]
    for k in range(1,degree+1):
        ordinary.append(sum(a[j]*ordinary[k-j] for j in range(1,k+1))/(1-a[0]))
    return [z*factorial(n) for n,z in enumerate(ordinary)]


def survival_polynomials(r,leads):
    # F_n(b)=1-exp(-b) H_n(b) for b>0. Use mixed Poisson total
    # progeny probabilities with mean b+r at the root, r thereafter.
    h=[]
    for n in range(1,max(leads)+1):
        h.append(D(0))
        if n==1:
            h[0]=(-r).exp()
        else:
            # P(T=n)=exp(-b-nr)(b+r)(b+nr)^(n-2)/(n-1)!
            y=n*r
            coeff=(-y).exp()*y**(n-2)/factorial(n-1)
            for k in range(n-1):
                h[k]+=r*coeff
                h[k+1]+=coeff
                coeff*=(n-2-k)/((k+1)*y)
        if n in leads:
            # P^n b=b-n(1-r)+exp(-b) p_n(b); p_n-p_n'=H_n.
            p=h.copy()
            for k in range(n-2,-1,-1):
                p[k]+=(k+1)*p[k+1]
            yield n,p,h.copy()


def square(a):
    ans=[D(0)]*(2*len(a)-1)
    for k,x in enumerate(a):
        ans[2*k]+=x*x
        for j in range(k):
            ans[k+j]+=2*x*a[j]
    return ans


def constants(r,t,xi):
    # gamma^(-L) L^(3/2) F_L(b) -> C(b+r) exp(t b) at b>0.
    pi=D("3.14159265358979323846264338327950288419716939937510")
    c=1-r
    gamma=r*c.exp()
    C=gamma/((1-gamma)*(2*pi).sqrt()*r**2)
    a=xi-2*t
    Mstar=xi*C**2*(2/a**3+2*r/a**2+r**2/a)
    def mgf(x):
        y=(r*x).exp()
        d=1+x-y
        dp=1-r*y
        dpp=-r*r*y
        return (c*x/d,c*(d-x*dp)/d**2,
                c*(-x*dpp*d-2*(d-x*dp)*dp)/d**3)
    b=r/t-1/t**2
    m,m1,_=mgf(t)
    n,n1,n2=mgf(2*t)
    variance=n2/t**2+2*b*n1/t+b*b*n-(m1/t+b*m)**2
    Gstar=(C/c)**2*variance
    return dict(M_limit=f"{Mstar:.8f}",second_limit=f"{Gstar:.8f}",
                ratio_limit=f"{Gstar/Mstar:.8f}")


def condition(r,leads):
    c=1-r
    H=r*r/(2*c)
    var=r**3/(3*c)+r**4/(4*c*c)
    t=1/r-1
    xi=positive_root(r)
    assert 2*t<xi
    rho=(r*c.exp())**2
    m1=tilted_moments(r,D(1),max(leads)+1)
    m2=tilted_moments(r,D(2),2*max(leads))
    assert abs(m1[0]-c*r.exp())<D("1e-80")
    w1=[xi/(xi+1)]
    w2=[xi/(xi+2)]
    for k in range(1,2*max(leads)+1):
        w1.append(w1[-1]*k/(xi+1))
        w2.append(w2[-1]*k/(xi+2))
    results=[]
    for n,p,h in survival_polynomials(r,leads):
        # Directly integrate the square of the survival probability
        # against the exponential density with rate xi.
        M=1-2*sum(x*y for x,y in zip(h,w1))+sum(x*y for x,y in zip(square(h),w2))
        assert M>0
        # Exact stationarity forces E[exp(-B) p_n(B)]=n(1-r).
        mean=sum(x*y for x,y in zip(p,m1))
        assert abs(mean-n*c)<D("1e-90")
        centered=var+(n*c)**2
        centered+=2*sum(x*(m1[k+1]-(H+c*n)*m1[k]) for k,x in enumerate(p))
        centered+=sum(x*y for x,y in zip(square(p),m2))
        g2=centered/c**2
        assert g2>0
        scale=D(n)**3/rho**n
        results.append(dict(L=n,M=f"{M:.10E}",second=f"{g2:.10E}",
                            scaled_M=f"{scale*M:.9f}",
                            scaled_second=f"{scale*g2:.9f}",
                            ratio=f"{g2/M:.9f}"))
    return dict(r=str(r),xi=f"{xi:.12f}",rho=f"{rho:.12f}",limits=constants(r,t,xi),rows=results)


def run(precision=145):
    with localcontext() as ctx:
        ctx.prec=precision
        return [condition(r,[1,2,4,8,16,32,64,128,256,512])
                for r in (D("0.5"),D("0.75"))]


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print(json.dumps(run(),indent=2))
