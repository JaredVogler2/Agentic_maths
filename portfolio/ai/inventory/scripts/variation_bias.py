"""An independent nonquadratic check of the bias and improvement rule.

Demand is a mixture of exponentials with rates 1 and 4 and masses .4 and .6.
Stationary calculations use two methods, a transform cancellation and a
Poisson clock representation for partial sums in the running-maximum series.
All floating-point results are diagnostics.
"""
from math import log, exp, fsum
import json

mix = ((.4,1.), (.6,4.))
s = 3.
r = log(2.2)/s
mu = fsum(w/lam for w,lam in mix)
c = mu-r
K = 1/c
C = K*11/12
S = -K/6


def transform():
    # a_lam=E exp(-lam*(r+B)) at stationarity
    a1 = c/.45
    a4 = a1/3
    terms = ((.4,1.,a1),(.6,4.,a4))
    assert abs(fsum(w*a/lam for w,lam,a in terms)-c)<1e-14
    # Formal rational expression M(s) continues past the first pole.
    assert abs(fsum(w*lam/(lam-s) for w,lam,a in terms)-exp(s*r))<1e-14
    assert abs(fsum(w*a/(s-lam) for w,lam,a in terms))<1e-14
    top = -s*fsum(w*a/(s-lam)**2 for w,lam,a in terms)
    bottom = r-exp(-s*r)*fsum(w*lam/(lam-s)**2 for w,lam,a in terms)
    lap = top/bottom
    H = (r*r-2*r*mu+2*fsum(w*(1-a)/lam**2 for w,lam,a in terms))/(2*c)
    alpha = K*H+C-1+S*lap
    assert exp(-s*H) < lap < 1
    return H,alpha,lap


def clock_series(nmax=420,jmax=1250):
    # Rate-4 Poisson clock. One demand completes after one clock tick for
    # rate 4, or a geometric(.25) count for rate 1.
    H_terms = []
    slope_terms = []
    prev = [1.]+[0.]*jmax
    for n in range(1,nmax+1):
        t = n*r
        p = [exp(-4*t)]
        a = [0.]
        z = 0.
        for j in range(1,jmax+1):
            p.append(p[-1]*4*t/j)
            z = prev[j-1]+.75*z
            a.append(.6*prev[j-1]+.1*z)
        # p[j] is Poisson probability, tail[j] sums the mass from j up.
        tail = [0.]*(jmax+2)
        for j in range(jmax,n-1,-1):
            tail[j] = tail[j+1]+p[j]
        slope_terms.append(fsum(a[j]*tail[j] for j in range(n,jmax+1)))
        H_terms.append(fsum(a[j]*(t*tail[j]-.25*j*tail[j+1])
                            for j in range(n,jmax+1))/n)
        prev = a
    # Bounds on discarded mathematical sums, before rounding.
    b = exp(2*r)*fsum(w*lam/(2+lam) for w,lam in mix)
    err_n = b**(nmax+1)/(1-b)
    m = 4*nmax*r
    err_j = nmax*(2+jmax/4)*exp(jmax-m-jmax*log(jmax/m))
    assert err_n+err_j < 1e-15
    return fsum(H_terms),fsum(slope_terms),err_n+err_j


def simpson(x,func,steps=2048):
    if not x:
        return 0.
    width = x/steps
    def term(i):
        d = width*i
        density = fsum(w*lam*exp(-lam*d) for w,lam in mix)
        weight = 1 if i in (0,steps) else 2+2*(i%2)
        return weight*density*func(x-d)
    return width/3*fsum(term(i) for i in range(steps+1))


def check_derivatives(H,alpha):
    U = H+r
    discrep = max_err = max_forecast_err = 0
    first = None
    for i in range(129):
        y = i/32
        # E[1_{D<y}(1+u(y-D))] = A'(y)+alpha
        direct = simpson(y,lambda x:K*x+C+S*exp(-s*x))
        formula = K*(y-r)+C-1+S*exp(-s*(y-r))
        max_err = max(max_err,abs(direct-formula))
        # For L=1, J=(y-D)^+. Two sufficient forecast moments.
        stock = y-mu+fsum(w*exp(-lam*y)/lam for w,lam in mix)
        lap = exp(-s*(y-r))+fsum(w*s*exp(-lam*y)/(s-lam) for w,lam in mix)
        tail = fsum(w*exp(-lam*y) for w,lam in mix)
        max_forecast_err = max(max_forecast_err,abs(stock-simpson(y,lambda x:x)),
                               abs(lap-tail-simpson(y,lambda x:exp(-s*x))))
        def grad(q):
            return K*(stock+q-r)+C-1-alpha+S*lap*exp(-s*(q-r))
        lo,hi = 0.,U+1
        assert grad(hi)>0
        if grad(0)<0:
            for _ in range(65):
                mid = (lo+hi)/2
                if grad(mid)>0:
                    hi = mid
                else:
                    lo = mid
        q = lo
        gain = ((K*stock+C-1-alpha)*(r-q)-K*(r-q)**2/2
                + S*lap*(exp(-s*(q-r))-1)/s)
        assert gain+1e-12>=K*(r-q)**2/2
        pil = max(0.,U-stock)
        discrep += int(abs(q-pil)>1e-10)
        if i==0:
            first = (pil,q,grad(pil))
            assert 0<q<pil and grad(pil)>0
    assert max_err<1e-8 and max_forecast_err<1e-8
    return dict(points=129,differing_decisions=discrep,
                max_gradient_error=f"{max_err:.3g}",
                max_forecast_error=f"{max_forecast_err:.3g}",
                empty_projection=round(first[0],11),empty_bias=round(first[1],11),
                derivative_at_projection=round(first[2],11))


def run():
    H,alpha,lap = transform()
    H2,alpha2,omitted = clock_series()
    assert max(abs(H-H2),abs(alpha-alpha2))<1e-12
    return dict(order=round(r,11),H=round(H,11),H_series=round(H2,11),
                alpha=round(alpha,11),alpha_series=round(alpha2,11),
                stationary_L3=round(lap,11),truncation_bound=f"{omitted:.3g}",
                one_step=check_derivatives(H,alpha))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),indent=2))
