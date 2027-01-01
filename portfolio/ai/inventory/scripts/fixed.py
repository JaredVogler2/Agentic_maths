"""Independent rational checks for one common law across every lead in Theorem 4."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod

A,BETA,Z,G=F(1,40),F(1,20),F(11,10),F(3,50)
TAIL=F(3,100)
X=(1,0,-64)
WEIGHTS={1:1,0:1,-64:38}


def moment(t):
    return sum(F(WEIGHTS[d],40)*F(t)**d for d in X)


def constants():
    """The L=1 inequalities and contraction factors cover all positive leads."""
    assert moment(37)<1 and moment(Z)<G and Z/37<TAIL
    assert G*Z**2<1 and G*TAIL**2/BETA<1
    b=A/(1-G)**2 + G**2*Z**2/(1-G)
    e=2*G**2*TAIL**3/(1-G)/(1-TAIL)/BETA
    assert b<F(1,30) and e<F(1,100000)
    h,p=25,1
    assert BETA-F(p,h)>=F(1,150)
    assert F(p,h)-F(1,30)==F(1,150)
    assert 2*(1+b)-(1+F(p,h))<1+F(p,h)
    assert 1+(1+F(p,h))*150==157
    floor=25*(A-158*F(1,100000))/157
    assert floor>F(1,300)
    return {'b_L_upper':str(b),'eta_divided_by_beta_L':str(e),
            'normalized_lower':str(floor)}


def suffixes():
    """Check conditional T probabilities by summing complete demand strings.

    The unknown earlier suffix contributes its starting backlog x. An equal
    remote maximum is ignored, since the comparator takes the earliest one.
    """
    paths=hist=cases=branches=small=big=dependent=0
    worst=F(0)
    for m in range(2,11):
        q=40**m
        early=Counter()
        late=[Counter() for _ in range(m-1)]
        for word in product(X,repeat=m):
            mass=prod(WEIGHTS[x] for x in word)
            paths+=1
            S=[0]
            for step in word:
                S.append(S[-1]+step)
            peak=max(S)
            first=S.index(peak)
            for i in range(m-1):
                if first>i:
                    early[i]+=mass
                else:
                    # Strict crossing past m requires incoming stock at
                    # least this large. Future states use chronological time.
                    late[i][peak-S[m]+1]+=mass
            if m<=6:
                # Compare earliest-maximum logic against a separate forward
                # trace. A zero reflected stock cuts off the old suffix.
                for init in (0,1,64,65,132):
                    y=init
                    time=0 if init==0 else 1
                    for v in reversed(word):
                        y=max(0,y+v)
                        time=0 if y==0 else time+1
                    assert y==max(peak,S[m]+init)
                    if S[m]+init<=peak:
                        assert time==first
                    else:
                        assert time>m
                    hist+=1
        for i,triggers in enumerate(late):
            L=m-i-1
            assert q==early[i]+sum(triggers.values())
            assert F(early[i],q)<=A*G**i/(1-G)
            b=A*G**i/(1-G)+G**m*Z**(2*L)
            weight=early[i]
            # The exact conditional probability is a nondecreasing step
            # function. Check at every jump, then sum only the excess region.
            excess=F(0)
            for x,increment in sorted(triggers.items()):
                weight+=increment
                assert F(weight-early[i],q)<=G**m*Z**x
                if x<=2*L:
                    assert F(weight,q)<=b
                    small+=1
                else:
                    big+=1
                if weight>b*q:
                    excess+=F(2*increment,q)*F(1,37)**x
                cases+=1
            # Bound using all jumps at and after the first excess threshold.
            bound=2*G**m*TAIL**(2*L+1)/(1-TAIL)
            assert excess<=bound
            worst=max(worst,excess/bound)
            assert weight==q
            branches+=1
            dependent+=early[i]<weight
    assert small>0 and big>0 and dependent==branches
    return {'suffixes':paths,'forward_retests':hist,'lead_offset_pairs':branches,
            'backlog_jumps':cases,'below_threshold':small,'above_threshold':big,
            'cases_with_conditional_dependence':dependent,'max_excess_below_bound':worst<1}


def projection():
    """Compare the two counterfactual arrivals over every short demand history."""
    runs=covariances=signs=split=0
    tight=0
    for L in range(1,10):
        for j in (0,1,63,64,65,128):
            gap=Counter()
            for w in product(X,repeat=L):
                mass=prod(WEIGHTS[x] for x in w)
                # Simulate constant orders by stock availability and sales.
                stock=[j]*3
                for k,d in enumerate(X):
                    for x in (d,)+w:
                        available=2+stock[k]
                        sales=min(available,2-x)
                        stock[k]=available-sales
                for other in (1,2):
                    delta=stock[0]-stock[other]
                    assert delta>=int(-64 not in w)
                    gap[other]+=mass*delta
                    signs+=1
                split+=int(-64 not in w)
                runs+=1
            for item in (1,2):
                val=F(gap[item],40**L)
                assert val>=BETA**L
                tight+=int(val==BETA**L)
                covariances+=1
    assert tight>0 and tight<covariances
    return {'starting_conditions':covariances,'equality':tight,'histories':runs,
            'pathwise_comparisons':signs,'strings_without_high_demand':split}


def pathwise():
    """Test the ending-stock bound for every short path, allowing zero orders."""
    n=equal=zeros=tie=0
    for word in product(X,repeat=5):
        S=[0]
        for x in word:
            S.append(S[-1]+x)
        peak=max(S)
        length=S.index(peak)
        for deviation in product((-2,0,1),repeat=5):
            y=0
            for x,d in zip(reversed(word),reversed(deviation)):
                y=max(0,y+x+d)
            loss=sum(max(0,-d) for d in deviation[:length])
            reward=int(word[0]>=0)*max(0,deviation[0])
            assert y-peak>=reward-loss
            equal+=int(y-peak==reward-loss)
            zeros+=int(peak==0 and reward>0)
            tie+=int(S.count(peak)>1 and deviation[0]<0)
            n+=1
    assert 0<equal<n and zeros and tie
    return {'order_demand_pairs':n,'tight':equal,'positive_gain_at_zero_peak':zeros,
            'ties_with_current_decrease':tie}


def audit():
    return {'constants':constants(),'remote':suffixes(),
            'covariance':projection(),'holding':pathwise()}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run without -O.")
    print(audit())
