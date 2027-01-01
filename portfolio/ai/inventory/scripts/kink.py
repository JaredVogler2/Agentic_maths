"""Exact checks of the finite supports and reversed excursion representation."""
from fractions import Fraction as F
from itertools import product
import json

laws = (
    ((1, 0, -4), (1, 3, 2), F(61,31), F(9,10)),
    ((1, 0, -64), (1, 1, 38), F(1,25), F(1,2)),
    ((1, 0, -1), (1, 3, 8), F(1,4), F(1,100)),
)


def reversed_paths(increments, theta):
    # Use integer weights with common denominator den^j. Compare all suffix lengths.
    num, den = theta.numerator, theta.denominator
    checks = branch = 0
    for n in range(1, 9):
        for xs in product(increments, repeat=n):
            b = 0
            factors = []
            for x in xs:
                z = b+x
                factors.append(den if z>0 else num if z==0 else 0)
                b = max(0,z)
            left = 0
            factor = den**n
            for v in factors[::-1]:
                factor = factor*v//den
                left += factor
            sums=[0]
            for x in xs[::-1]:
                sums.append(sums[-1]+x)
            assert max(sums)==b
            times = [k for k,x in enumerate(sums) if x==b]
            right=times[0]*den**n
            for j,(a,t) in enumerate(zip(times,times[1:]),1):
                right+=(t-a)*num**j*den**(n-j)
                branch+=1
            assert left == right
            checks += 1
    return checks,branch


def step(v, weights, increments, theta):
    def value(z):
        if z<0:
            return F(0)
        return (theta if not z else 1)*(1+v[z])
    return [sum(weight*value(b+x) for weight,x in zip(weights,increments))/sum(weights)
            for b in range(len(v)-1)]


def support(increments,weights,theta):
    # Grid of real, unconstrained arrival changes q-2. Compare the exact conditional
    # expectation directly with the finite-horizon lower support.
    checks=positive=0
    prev = [F(0)]*33
    tau=(1-theta)*F(weights[1],sum(weights))
    for j in range(1,9):
        v=step(prev, weights, increments, theta)
        assert v[1]-v[0]>=tau and all(u<=w for u,w in zip(v,v[1:]))
        for b in (0,1,2,3,4,5,6,9,16):
            for a,q in product(range(12),[F(0),F(1,3),F(3,2),F(2),F(5,2),F(10),F(100)]):
                stock=F(a,2)
                change=stock-b+q-2
                left=F(0)
                for x,p in zip(increments,weights):
                    original=max(0,b+x)
                    current=max(0,b+x+change)
                    left+=p*(1+prev[original])*(current-original)
                lower=v[b]*change+(tau*max(0,q-2) if b==0 else 0)
                assert left>=lower*sum(weights)
                positive+=int(left>lower*sum(weights))
                checks+=1
        prev=v
    return checks,positive


def prices(increments,weights,price,theta):
    # Bound rho by bisection, then F', R, R' and w by interval arithmetic.
    up,zero,down=(F(w,sum(weights)) for w in weights)
    m=-increments[-1]
    lo,hi=F(0),F(1,2)
    def d(x):
        return up+zero*x+down*x**(m+1)-x
    assert d(lo)>0>d(hi)
    for _ in range(64):
        mid=(lo+hi)/2
        if d(mid)>0:lo=mid
        else:hi=mid
    fp=lambda x:x/(1-zero-(m+1)*down*x**m)
    R=lambda x:1-up/x
    assert fp(hi)>=fp(lo)>hi and 0<=R(lo)<=R(hi)<1
    def estimate(t,x,y):
        # up*(F'-rho)/rho^2
        rp=up*(fp(x)-y)/y**2
        return fp(x)/(1-x)+t*rp/(1-t*R(x))
    assert estimate(0,hi,lo)<price<estimate(1,lo,hi)
    lower=estimate(theta,lo,hi)
    upper=estimate(theta,hi,lo)
    tau=(1-theta)*zero
    assert upper<price<lower+tau*(1-hi)
    jmax=64
    v=[F(0)]*(2*jmax+1)
    dist=[F(1)]
    first=None
    for j in range(1,jmax+1):
        v=step(v,weights,increments,theta)
        nxt=[F(0)]*(len(dist)+1)
        for b,mass in enumerate(dist):
            for x,w in zip(increments,weights):
                nxt[max(0,b+x)]+=mass*w/sum(weights)
        dist=nxt
        assert sum(dist)==1
        g=sum(x*p for x,p in zip(v,dist))
        assert g<=upper
        if g+tau*(1-hi)>price and first is None:
            first=j
    assert first is not None
    return dict(weight=str(theta), left=round(float(estimate(0,lo,hi)),8),
                right=round(float(estimate(1,hi,lo)),8), mixed=round(float(lower),8),
                with_credit=round(float(lower+tau*(1-hi)),8), horizon_and_lead=first)


def run():
    answer=[]
    for increments,weights,price,theta in laws:
        paths,ties=reversed_paths(increments,theta)
        checks,strict=support(increments,weights,theta)
        panel=prices(increments,weights,price,theta)
        answer.append(dict(price=str(price), paths=paths, ties=ties, supports=checks,
                           strict=strict, panel=panel))
    return answer


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    print(json.dumps(run(),sort_keys=True,indent=2))
