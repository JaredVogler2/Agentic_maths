"""Exact enclosure checks for HYPER.md. Run with assertions enabled.

All predicates use rational endpoint arithmetic, including the signs used
for root isolation. Exponential bounds use positive Taylor polynomials and
a geometric remainder, followed by outward rounding to rational endpoints.
"""
from fractions import Fraction as F
from math import isqrt
from functools import lru_cache
import json


class I:
    def __init__(self, x, y=None):
        self.l=F(x)
        self.h=F(x if y is None else y)
        assert self.l<=self.h
    def __add__(self,y):
        y=box(y)
        return I(self.l+y.l,self.h+y.h)
    __radd__=__add__
    def __neg__(self):
        return I(-self.h,-self.l)
    def __sub__(self,y):
        return self+(-box(y))
    def __rsub__(self,y):
        return box(y)+(-self)
    def __mul__(self,y):
        y=box(y)
        a=(self.l*y.l,self.l*y.h,self.h*y.l,self.h*y.h)
        return I(min(a),max(a))
    __rmul__=__mul__
    def __truediv__(self,y):
        y=box(y)
        assert y.l*y.h>0
        return self*I(1/y.h,1/y.l)
    def __rtruediv__(self,y):
        return box(y)/self
    def __pow__(self,n):
        assert n>=0 and type(n)==int
        if n==0:return I(1)
        if n%2==0 and self.l<=0<=self.h:
            return I(0,max(self.l**n,self.h**n))
        return I(min(self.l**n,self.h**n),max(self.l**n,self.h**n))
    def __lt__(self,y):
        return self.h<box(y).l
    def __gt__(self,y):
        return self.l>box(y).h


def box(x):
    return x if isinstance(x,I) else I(x)


@lru_cache(maxsize=None)
def exp_at(x):
    x=F(x)
    if x<0:return 1/exp_at(-x)
    if x==0:return I(1)
    t=x
    degree=1
    while t>1:
        t/=2
        degree*=2
    term=total=F(1)
    for i in range(1,42):
        term*=t/i
        total+=term
    hi=total+term*t/42/(1-t/43)
    # The first omitted term is number 42. Subsequent ratios are <= t/43.
    z=I(total,hi)**degree
    d=10**36
    return I(F((d*z.l)//1,d),F(-((-d*z.h)//1),d))


def ex(x):
    b=box(x)
    return I(exp_at(b.l).l, exp_at(b.h).h)


def sqrt(x):
    x=box(x)
    d=10**28
    return I(F(isqrt((x.l*d*d)//1),d), F(1+isqrt((x.h*d*d)//1),d))


def display(x,n=12):
    """Decimal enclosing interval, rounded outward."""
    x=box(x)
    d=10**n
    def as_text(v):
        a,b=divmod(abs(v),d)
        return ('-' if v<0 else '')+str(a)+'.'+str(b).zfill(n)
    return [as_text((x.l*d)//1),as_text(-((-x.h*d)//1))]


def near_zero(x, tol=F(1,10**8)):
    assert x.l<=0<=x.h and x.h-x.l<tol,display(x,18)


def isolate(lo,hi,f):
    # Continuity, the two signs and strict monotonicity in context.
    l,h=F(lo),F(hi)
    assert f(l)<0<f(h)
    for _ in range(40):
        m=(l+h)/2
        value=f(m)
        if value<0:l=m
        else:
            assert value>0
            h=m
    return I(l,h)


def run():
    w,s,a,m=F(1,10),F(9,10),F(1,3),F(200)
    mu=w*a+s*m
    c=mu-1
    k=w*m+s*a
    v=F(4,3)
    def denom(t):
        return (1-a*t)*(1-m*t)-ex(-t)*(1-k*t)
    def deriv(t):
        return -a-m+2*a*m*t+ex(-t)*(1+k-k*t)
    outer=I("2.9848368","2.9848369")
    assert deriv(outer)>0
    z=isolate(outer.l,outer.h,denom)
    beta=a+m-1/z
    eta=(1-a*z)*(m-1/z)
    assert eta>1
    R=c/deriv(z)
    pi=c/(z*a*m)
    assert I(".899")<pi<I(".900")
    e2=1-2*mu+2*(w*a*a+s*m*m)
    e3=1-3*mu+6*(w*a*a+s*m*m)-6*(w*a**3+s*m**3)
    H=e2/(2*c)-beta
    B2=(3*H*e2+e3+6*c*((a+m)*beta-a*m))/(3*c)
    VB=B2-H**2
    U=H+1
    price=(H+beta-eta*R)/c-1
    cop=H+price*c
    assert I(".078")<H<I(".080")
    assert I(".074")<B2<I(".075")
    assert I(".112")<price<I(".113")
    for j in (a,m):
        near_zero(j-beta+eta/(1-j*z))
    near_zero(w/(1-a*z)+s/(1-m*z)-ex(z))
    # Independent moment computation from the two stockout probabilities.
    ua=(m*pi-c)/(m-a)
    um=(c-a*pi)/(m-a)
    assert 0<ua<w and 0<um<s
    near_zero(a*a*ua+m*m*um-c*beta)
    near_zero(a**3*ua+m**3*um-c*((a+m)*beta-a*m))
    # MGF controls for the rate and auxiliary dominating stock.
    def psi(t,order=F(1)):
        t=box(t)
        return ex(t*order)*(w/(1+a*t)+s/(1+m*t))
    def psid(t):
        t=box(t)
        return w/(1+a*t)+s/(1+m*t)-w*a/(1+a*t)**2-s*m/(1+m*t)**2
    assert psid(1)>0 and psi(2)<1
    tau=isolate(".22708",".22709",psid)
    rho=psi(tau)**2
    assert psi(2,v)<1 and psi(F(1,10),v)<I(".16")
    p0=1-w*ex(-1/a)-s*ex(-1/m)
    assert p0>I(".099") and pi*B2>I(".06")
    qhi=((w+s/m)*sqrt(B2)+(s/m)*sqrt(F(24,16)))**2
    assert qhi<I(".0015")
    sensitivity=w/(a*ex(1))+s/m
    assert sensitivity<I(".115")
    short=(w*(1+1/a)*ex(-z)*sqrt((1-pi)/VB)+s/m)/p0
    long=(2*w*w*z*ex(-2*z)/(a*a)+w*s*ex(-z)*(1+1/z)/(m*a))/(p0**2)+s/(m*p0)
    assert short<I(".30") and long<I(".20")
    def ell(y):
        return y-mu+(1+price)*(w*a*ex(-y/a)+s*m*ex(-y/m))
    threshold=ell(v)-cop
    assert threshold>I(".00005")
    assert w+s*v/m==F(".106") and s/m<F(".106")/20
    assert F(20,19)+F(".16")*ex(F(".8"))<I("1.41")
    assert F("1.41")<F("1.19")**2
    residual=F(20,19)*F(".16")*ex(F("-15.2"))/(F(".06")*F(".099")**2)
    assert residual<I(".009")**2
    norm=(F("1.19")+F(".009"))/(1-F(".4")-F(".106")*F(".009"))
    assert norm<F("2.01")
    assert 1+F(".106")*norm<F("1.22")
    assert 1+F(".4")*norm<F("1.81")
    assert F(".115")*F("1.81")+F(".30")*F("1.22")<F(".575")
    assert s*ex(-(v/w+a)/m)>I(".84")
    def remainder(d):
        return (ex(-z*d)-1+z*d)/z
    for d,min_ratio in ((F(".15"),F("1.29")),(F(1,3),F("1.099"))):
        assert remainder(d)/(d*d)>min_ratio
    small=F(".84")*F("1.29")-F(".575")-F(1,2)
    big=(F(".07")**2/(4*F("1.113")*(F(".0015")+F(".07")**2))
         +F(".84")*F("1.099")-F(".575")-F(1,2))
    assert min(small,big)>F(".008")
    assert c-U/(1+price)>0 and c+(v-U)/(1+price)<180
    assert F(".008")/(180*F("1.22")**2)>F(1,40000)
    assert threshold>I(".0015")/40000
    assert price>H and price-H>I(".0015")/40000

    # Integrate the next stock and the bias directly for a nonstationary
    # two-point forecast with the prescribed conditional mean.
    def bias(y):
        return y*y/(2*c)+(beta/c-1-price)*y+eta*(ex(-z*y)-1)/(z*c)
    @lru_cache(maxsize=None)
    def future(x):
        first=second=transform=I(0)
        for prob,j in ((w,a),(s,m)):
            first+=prob*(x-j*(1-ex(-x/j)))
            second+=prob*(x*x-2*j*x+2*j*j*(1-ex(-x/j)))
            transform+=prob*(ex(-z*x)-z*j*ex(-x/j))/(1-z*j)
        return ell(x)+second/(2*c)+(beta/c-1-price)*first+eta*(transform-1)/(z*c)
    checks=0
    for target in (F(0),F(1,2),F(1),F(11,10),F(23,20),v):
        for i in range(11):
            q=target*i/10
            d=q-1
            for mass in (F(1,4),F(1,2),F(3,4)):
                stock=(target-q)/(1-mass)
                near_zero(future(1+stock)-bias(stock)-cop)
                rt=mass+(1-mass)*ex(-z*stock)
                brute=c*(mass*(future(q)-future(1))
                      +(1-mass)*(future(q+stock)-future(1+stock)))
                formula=(target-U)*d-d*d/2+eta*(rt*remainder(d)-d*(rt-R))
                near_zero(brute-formula)
                checks+=1

    return dict(root=display(z,16),pi0=display(pi),H=display(H),
                B2=display(B2),price=display(price),cost=display(cop),
                bias_amplitude=display(eta),stationary_transform=display(R),
                tau=display(tau),rho=display(rho),positive_step=display(p0),
                variance_upper=display(qhi),forecast_ratio_lead_one_upper=display(short),
                forecast_ratio_other_leads_upper=display(long),large_target_margin=display(threshold),
                residual_ratio_upper=display(residual),norm_upper=display(norm),
                cost_balance_small_targets_lower=display(small),cost_balance_middle_targets_lower=display(big),
                conditional_moment_tests=checks,all_lead_lower_multiplier="1/40000")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),sort_keys=True,indent=2))
