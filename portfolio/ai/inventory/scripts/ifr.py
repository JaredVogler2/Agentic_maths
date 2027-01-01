"""Uniform constants and two-phase survival recursion for IFR.md.

Imports the rational interval operations from the companion hyper.py.
All reported bounds are outward rounded decimal enclosures.
"""
from fractions import Fraction as F
import json
if __package__:
    from .hyper import I, ex, display, near_zero
else:
    from hyper import I, ex, display, near_zero


def check_constants():
    r=F(1,4)
    p=F(".65")
    assert (1-r/2)*F(3,4)>p
    assert (1-r/4)/4==F(15,64)
    assert F(3,4)*F(1,4)*F(15,64)>F(".04")
    assert ex(F(49,24))/8<1
    mgf=ex(F(7,96))/F(5,4)
    assert mgf<I(".861") and F(".861")<F(".928")**2
    assert F(".861")*ex(F(".55")/4)<1
    assert F(28,27)+ex(F(3,4))<I("1.78")**2
    kappa=7/(4*r)-F(1,4)
    # Increasing endpoint ratios for 0<r<=1/4 by log differentiation.
    assert F(3)*7/4>r and F(".55")*7/4>2*r
    residual=F(28,27)*ex(-3*kappa)/(F(".04")*r)
    base=F(".861")*ex(-F(".55")*kappa)/(p*r)**2
    assert residual<I(".0005")**2 and base<1
    norm=(F("1.78")+F(".0005"))/(1-F(".928")*(1+F(".0005")))
    assert norm<25 and 1+F(".928")*norm<25
    debit=(r+1/p)*25*ex(-4)/4
    assert debit<I(".21")
    return dict(mgf_upper=display(mgf),residual_coefficient_upper=display(residual,16),
                residual_base_upper=display(base),weighted_ratio_upper=display(norm),
                positive_term_upper=display(debit),cost_improvement_lower="0.29")


def audit_phase(r,a):
    # Let x=a*zeta-1>0. The root map below is strictly increasing.
    def eq(x):
        return x*(1-a+x)-a*ex(-r*(1+x)/a)
    lo=F(0)
    hi=a/10
    assert eq(lo)<0<eq(hi)
    for _ in range(74):
        mid=(lo+hi)/2
        if eq(mid)<0:lo=mid
        else:
            assert eq(mid)>0
            hi=mid
    z=(I(lo,hi)+1)/a
    beta=a+1-1/z
    eta=-ex(-r*z)/z
    assert z>1/a and eta<0 and -eta<r*ex(-4)/4
    for j in (a,F(1)):
        near_zero(j-beta+eta/(1-j*z))
    checks=0
    for scale in (F(0),F(1,4),F(1),F(2)):
        y=r*scale
        x=y+r
        result=I(0)
        for j,weight in ((a,-a/(1-a)),(F(1),1/(1-a))):
            # Each term integrates the survival recursion directly using
            # the CDF, expected carry and a truncated Laplace factor.
            cdf=1-ex(-x/j)
            carry=x-j*cdf
            laplace=(ex(-z*x)-ex(-x/j))/(1-z*j)
            result+=weight*(carry+beta*cdf-eta*laplace)
        near_zero(result-(y+beta-eta*ex(-z*y)-(1+a-r)))
        checks+=1
    return dict(order=str(r),short_mean=str(a),zeta=display(z),checks=checks)


def run():
    laws=[audit_phase(r,r/k) for r in (F(1,4),F(3,20),F(1,16)) for k in (4,5,8)]
    return dict(constants=check_constants(),laws=laws,
                recursion_checks=sum(x["checks"] for x in laws))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),sort_keys=True,indent=2))
