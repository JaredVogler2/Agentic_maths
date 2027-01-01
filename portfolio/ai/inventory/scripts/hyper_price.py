"""The all-rational cost and demand variant of HYPER.md."""
from fractions import Fraction as F
import json
if __package__:
    from .hyper import I, ex, display, isolate, sqrt
else:
    from hyper import I, ex, display, isolate, sqrt


def law(r,endpoint=False):
    # Express quantities in units of the best constant order. Input r
    # is in the original units for the mixture means 1/3 and 200.
    a=1/(3*r)
    m=200/r
    w=F(1,10)
    s=1-w
    mu=w*a+s*m
    c=mu-1
    k=w*m+s*a
    def denom(t):
        return (1-t*a)*(1-t*m)-ex(-t)*(1-k*t)
    def deriv(t):
        return -a-m+2*a*m*t+ex(-t)*(1+k-k*t)
    root=I("2.82508812107","2.82508812109")
    assert deriv(root)>0 and denom(root.l)<0<denom(root.h)
    z=isolate(root.l,root.h,denom) if endpoint else root
    R=c/deriv(z)
    eta=(1-a*z)*(m-1/z)
    beta=a+m-1/z
    e2=1-2*mu+2*(w*a**2+s*m**2)
    h=e2/(2*c)-beta
    slope=(h+beta-eta*R)/c-1
    if endpoint:return slope-F(1,9)
    price=F(1,9)
    e3=1-3*mu+6*(w*a**2+s*m**2)-6*(w*a**3+s*m**3)
    B2=(3*h*e2+e3+6*c*((a+m)*beta-a*m))/(3*c)
    pi=c/(z*a*m)
    VB=B2-h**2
    assert 0<h<I(".08") and eta>I("1.24")
    assert I(".900")<pi<I(".901") and I(".072")<B2<I(".073")
    p0=1-w*ex(-1/a)-s*ex(-1/m)
    assert p0>I(".098") and pi*B2>I(".06")
    def mgf(t,v):
        return ex(v*t)*(w/(1+a*t)+s/(1+m*t))
    def derivative(t):
        return w/(1+a*t)+s/(1+m*t)-w*a/(1+a*t)**2-s*m/(1+m*t)**2
    assert derivative(1)>0
    v=F(4,3)
    assert mgf(2,v)<1 and mgf(F(1,10),v)<I(".16")
    qhi=((w+s/m)*sqrt(B2)+(s/m)*sqrt(F(24,16)))**2
    assert qhi<I(".0015")
    assert w/(a*ex(1))+s/m<I(".109")
    short=(w*(1+1/a)*ex(-z)*sqrt((1-pi)/VB)+s/m)/p0
    long=(2*w*w*z*ex(-2*z)/a**2+w*s*ex(-z)*(1+1/z)/(m*a))/p0**2+s/(m*p0)
    assert short<I(".327") and long<I(".220")
    threshold=v-mu+(1+price)*(w*a*ex(-v/a)+s*m*ex(-v/m))-h-price*c
    assert threshold>I(".00005")
    assert w+s*v/m<I(".106") and s/m<I(".106")/20
    residual=F(20,19)*F(".16")*ex(F("-15.2"))/(F(".06")*F(".098")**2)
    assert residual<I(".009")**2
    assert F(".109")*F("1.81")+F(".327")*F("1.22")<F(".597")
    assert s*ex(-(v/w+a)/m)>I(".84")
    for d,x in ((F(".15"),F("1.232")),(F(1,3),F("1.056"))):
        assert (ex(-z*d)-1+z*d)/z/d**2>x
    small=F("1.24")*(F(".84")*F("1.232")-F(".597"))-F(1,2)
    big=(F(".07")**2/(4*F("1.113")*(F(".0015")+F(".07")**2))
         +F("1.24")*(F(".84")*F("1.056")-F(".597"))-F(1,2))
    assert min(small,big)>F(".008")
    assert c-(h+1)/(1+price)>0 and c+(v-h-1)/(1+price)<190
    assert F(".008")/(190*F("1.22")**2)>F(1,40000)
    assert threshold>I(".0015")/40000 and price-h>I(".0015")/40000
    return dict(order_original_units=display(r,14),root_normalized=display(z),
                normalized_H=display(h),normalized_c=display(c),
                normalized_B2=display(B2),price_ratio="1/9",
                normalized_bias_amplitude=display(eta),
                normalized_constant_cost=display(h+price*c),
                mean_stock_original_units=display(h*r),
                unscaled_cost_h9_p1=display(r*(9*h+c)),
                forecast_ratio_lead_one_upper=display(short),
                forecast_ratio_other_leads_upper=display(long),
                large_target_margin_normalized=display(threshold),
                balance_small_targets_lower=display(small),
                balance_middle_targets_lower=display(big))


def run():
    r=I("0.9473134304787","0.9473134304788")
    left=law(r.l,True)
    right=law(r.h,True)
    assert left<0<right
    results=law(r)
    results["left_derivative_minus_price"]=display(left,20)
    results["right_derivative_minus_price"]=display(right,20)
    return results


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),sort_keys=True,indent=2))
