"""Rational checks for the fixed-density reversal in TAIL.md.

The forecast laws used here test conditional identities. No claim is
made that these laws can all arise under the projected policy.
"""
import json
from fractions import Fraction as F

if __package__:
    from .tail import carry, exponential_enclosure, parameters, shortfall
else:
    from tail import carry, exponential_enclosure, parameters, shortfall


def shifted(w, m, V, q, probability):
    """Integrate the shifted identity before telescoping in time."""
    c, H, target = parameters(w,m)
    a = V-target
    d = q-1
    support = ((F(0),probability),((V-q)/(1-probability),1-probability))
    assert sum(p*(j+q) for j,p in support)==V
    lhs = rhs = value = F(0)
    for j,p in support:
        y = j+q
        correction = shortfall(y,w,m)
        assert correction == (1-m)*max(0,1-y)**2/2 + F(1,6)*max(0,1-y)**3
        lhs += p*(carry(y,w,m)-j*j-2*m*(H+a))
        rhs += p*(-2*c*a+2*(H+a)*d-d*d-correction)
        value += p*(d*d+correction)
    assert lhs == rhs
    if m>=100 and probability>=F(1,6):
        assert value <= d*d - (m/18)*max(0,-d)**2
    return value


def upper_exp(x):
    return exponential_enclosure(x)[1]


def upper_transform(t,m):
    return (upper_exp(t)-1)/(2*t)+1/(2+2*m*t)


def run():
    w=F(1,2)
    samples = reversals = price_cases = 0
    for m in map(F,(1,5,10000,10**8)):
        c,H,target=parameters(w,m)
        p=(H+m)/c-1
        assert c==(m-F(1,2))/2 and H==F(1,2)+5/(12*(m-F(1,2)))
        variance=2*c*(H+m)-c*c
        assert variance/(2*c*c)==p+F(1,2)
        for V in (F(0),F(1,4),F(1),F(3,2),target,F(2),F(3),F(6)):
            for i in range(18):
                for u in (F(1,10),F(1,4),F(1,2),F(3,4),F(9,10)):
                    val=shifted(w,m,V,V*i/17,u)
                    samples += 1
                    reversals += int(val<0)
        if m>=10000:
            for j in range(101):
                order=1+F(j,20)
                cb=c+1-order
                Hb=cb/2+variance/(2*cb)-m
                gap=Hb-H+p*(cb-c)
                assert gap==variance*(order-1)**2/(2*c*c*cb)
                assert gap>=(order-1)**2/m
                assert (Hb+m)/cb<3
                assert 2*(1+p)/(Hb+m)<=6/m
                price_cases+=1
    # Upper bounds decrease with m. Check endpoint values by series
    # bounds with a positive geometric remainder.
    t=F(3,10)
    assert ((t-1)*upper_exp(t)+1)/(2*t*t)-1/(200*t*t)>0
    assert upper_transform(F(1),100)<1
    assert (exponential_enclosure(F(2))[0]-1)/4>1
    assert upper_transform(F(1,60),10000)<F(52,100)
    assert upper_exp(F(1,3))*F(52,100)<1
    assert F(52,100)<F(3,4)**2
    assert upper_transform(F(1,50),10000)*upper_exp(F(1,10))<F(6,10)
    assert upper_transform(F(1,10),10000)*upper_exp(F(1,2))<F(9,10)
    # For x>=20, lambda=1/(3x) and m>=300x give m*lambda>=100.
    assert (upper_exp(F(1,60))-1)*30+F(1,202)<F(52,100)
    # Residual for a nonpositive shift is absorbed at all L>=1.
    assert 36*22*12*4 < 2**19
    # Taylor estimates at the smallest allowable m for the large-target test.
    assert F(25,2)-10-F(125,600)>2
    assert (1-F(24,100))/2>F(1,3)
    m=F(10**8)
    # Coefficient lower bound for the all-lead comparison with V<=U.
    coefficient=(m/(18*1232)-4)/2
    assert coefficient>1
    # Explicit lead-one all-target bound via six consecutive demands.
    assert F(1,4)+F(25,2)**2/(2*m)<=F(3,10)
    reset_bound=F(6,32)+F(1,4)+F(3,10)*(1-F(1,32))
    assert reset_bound<F(3,4) and (1-12/m)/2>F(2,5)
    block=F(1,8)**5*F(2,5)
    assert block==F(1,81920)
    margin=block*F(1,32)-12/m
    assert margin>0
    return dict(conditional_shifted_checks=samples,
                negative_conditional_brackets=reversals,
                constant_price_checks=price_cases,
                explicit_tail_mean=str(m),
                nonpositive_shift_all_leads_gap_over_Q_div_m_at_least=str(coefficient),
                lead_one_small_targets_reset_upper=str(reset_bound),
                lead_one_small_targets_block_probability_lower=str(block),
                lead_one_small_targets_cost_margin_lower=str(margin))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    print(json.dumps(run(),sort_keys=True,indent=2))
