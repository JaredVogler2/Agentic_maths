"""Small exact tests for Theorem 28c, using only Python's standard library."""
from fractions import Fraction as F
from itertools import product
from math import comb, exp, lcm, pi, sqrt
import json


PARAMETERS = [(F(1,5),F(2,5)),(F(1,2),F(1,2)),(F(4,5),F(2,5))]


def physical(bits,alpha,L,c,g,R):
    """One training bit and eight operational ones. Return virtual positions."""
    init = bits[0]
    events = bits[1:]
    T = len(events)
    main = [0]*T
    phys = [0]*T
    virtual = actual = 0
    exposures = []
    seen = []
    over = 0
    envelope = 0
    for s,y in enumerate(events):
        virtual += main[s]
        actual += phys[s]
        if s<L:
            assert actual==virtual==0
        else:
            Q = actual-(g-R)*virtual
            assert 1<=Q<=envelope+1 and max(0,actual-g)<=max(0,Q-R)
            assert actual>0
            over += max(0,actual-g)
            envelope = max(0,envelope+1-R*y)
        if s+L<T:
            position = virtual+sum(main[s+1:s+L])
            assert position in (0,1)
            on = init+sum(seen)-(1+len(seen))*alpha>c
            order = (1-position)*int(on)
            main[s+L] = order
            phys[s+L] = (g-R)*order+1
            exposures.append(position+order)
        else:
            exposures.append(0)
        sale = min(actual,g*y)
        if s>=L:
            seen.append(int(sale>0))
            assert seen[-1]==y
        actual -= sale
        virtual = max(0,virtual-y)
    return exposures,over


def paths():
    g,R = 9,2
    Lset = (1,2,3)
    T = 8
    checks = overflows = identities = 0
    for alpha,sigma in PARAMETERS:
        assert sigma**2==alpha*(1-alpha)
        plus,minus = alpha+sigma/3,alpha-sigma/3
        def mass(p,m,k):
            return p**k*(1-p)**(m-k)
        likelihood = {(m,k):(mass(plus,m,k),mass(minus,m,k))
                      for m in range(1,T+2) for k in range(m+1)}
        bayes = sum(comb(m,k)*min(likelihood[m,k])
                    for m in range(1,T+1) for k in range(m+1))/(2*T)
        for L,c in product(Lset,(-1,0,1)):
            ep = em = excess = F(0)
            for bits in product(range(2),repeat=T+1):
                z,h = physical(bits,alpha,L,c,g,R)
                checks += 1
                overflows += int(h>0)
                p,q = likelihood[T+1,sum(bits)]
                ep += p*sum(z)/T
                em += q*sum(z)/T
                for s,chosen in enumerate(z):
                    a,b = likelihood[1+s,sum(bits[:1+s])]
                    wrong = chosen if a<b else 1-chosen
                    excess += (p+q)*wrong*abs(a-b)/((a+b)*2*T)
            assert (1-ep+em)/2==bayes+excess
            eta = F(R,g)
            wp = (1+L*plus)/(2*(1+L*alpha))
            wm = (1+L*minus)/(2*(1+L*alpha))
            up = (1+L*alpha)/(1+L*plus)*(1-(1-eta)*ep)
            um = (1+L*alpha)/(1+L*minus)*(1-eta)*em
            assert wp+wm==1 and wp*up+wm*um==eta/2+(1-eta)*(bayes+excess)
            identities += 1
    assert checks==13824 and overflows>0 and identities==27
    return {'path_policy_cases':checks,'with_physical_overflow':overflows,
            'exact_posterior_and_weight_identities':identities}


def reserve():
    """Check a rational geometric supersolution and the whole finite queue law."""
    checks = tails = 0
    for m in (1024,65536,16777216):
        for alpha,sigma in PARAMETERS:
            R = 1
            while (1-alpha)**R>F(1,m):
                R += 1
            z = 1-alpha+F(2,m)
            assert 0<z<1
            for r in (alpha-sigma/m,alpha+sigma/m):
                assert 1-r+r*z**R<=z
                # Count all paths with a common integer denominator.
                znum,zden = z.numerator,z.denominator
                u,v = r.numerator,r.denominator
                dist = {0:1}
                scale = 1
                for _ in range(2*R+3):
                    new = {}
                    for state,w in dist.items():
                        for j,a in ((state+1,v-u),(max(0,state+1-R),u)):
                            new[j] = new.get(j,0)+w*a
                    scale *= v
                    assert sum(new.values())==scale
                    dist = new
                    mass = 0
                    for j in range(max(dist),-1,-1):
                        mass += dist.get(j,0)
                        assert mass*zden**j<=scale*znum**j
                        tails += 1
                    loss = sum(w*max(0,j+1-R) for j,w in dist.items())
                    assert F(loss,scale)<=z**R/(1-z)
                checks += 1
    return {'queue_instances':checks,'geometric_tail_checks':tails}


def overlap(alpha,sigma,m):
    """Exact sum of equal-prior binomial testing errors. N=m squared, n=0."""
    plus,minus = alpha+sigma/m,alpha-sigma/m
    d = lcm(plus.denominator,minus.denominator)
    a,b = int(plus*d),int(minus*d)
    N = m*m
    def step(x,k):
        return [u*k+v*(d-k) for u,v in zip([0]+x,x+[0],strict=True)]
    p,q = [1],[1]
    total = 0
    for j in range(N):
        total = total*d+sum(map(min,p,q))
        if j+1<N:
            p,q = step(p,a),step(q,b)
    assert sum(p)==sum(q)==d**(N-1)
    return F(total,2*N*d**(N-1))


def exposure(alpha,r,N,L,c):
    """Exact virtual position from a one-unit pipeline with delayed readings."""
    a,d = r.numerator,r.denominator
    dist = {(0,-1):1}
    total = 0
    for s in range(N-L):
        new = {}
        total *= d
        limit = c+max(0,s-L)*alpha
        for (k,w),n in dist.items():
            # -1 means empty, 0 means on hand, positive denotes time to arrival.
            if w<0 and k>limit:
                w = L
            if w>=0:
                total += n
            for demand,factor in ((0,d-a),(1,a)):
                nxt = w-1 if w>0 or (w==0 and demand) else w
                key = k+demand*(s>=L),nxt
                new[key] = new.get(key,0)+n*factor
        dist = new
    assert sum(dist.values())==d**(N-L)
    return F(total,N*d**(N-L-1))


def balancing(alpha,sigma,m,exact):
    """Two-policy equalization at x=1, n=0, L=2, g=N."""
    N,L = m*m,2
    R = 1
    while (1-alpha)**R>F(1,m):
        R += 1
    eta = F(R,N)
    plus,minus = alpha+sigma/m,alpha-sigma/m
    high,low = [],[]
    for c in (-3,3):
        ep,em = [exposure(alpha,r,N,L,c) for r in (plus,minus)]
        high.append((1+L*alpha)/(1+L*plus)*(1-(1-eta)*ep))
        low.append((1+L*alpha)/(1+L*minus)*(1-eta)*em)
    assert high[0]<low[0] and high[1]>low[1]
    mix = (low[0]-high[0])/(high[1]-low[1]+low[0]-high[0])
    common = (1-mix)*high[0]+mix*high[1]
    assert common==(1-mix)*low[0]+mix*low[1]
    remainder = N*(common-eta/2-(1-eta)*exact)
    assert remainder>=0
    return [str(alpha),N,R,round(float(mix),7),round(float(remainder),7)]


def run():
    record = {**paths(),**reserve()}
    # The normal integral at kappa=0 and x=1 is 1/2-phi(1).
    limit = .5-exp(-.5)/sqrt(2*pi)
    estimates = []
    mixes = []
    for alpha,sigma in PARAMETERS:
        for m in (4,8,16,32):
            exact = overlap(alpha,sigma,m)
            if m in (8,16):
                mixes.append(balancing(alpha,sigma,m,exact))
            scaled = (float(exact)-limit)*m*m
            assert abs(scaled)<2
            estimates.append([str(alpha),m*m,round(scaled,7)])
    record['alpha_N_N_times_testing_difference'] = estimates
    record['alpha_N_R_mixing_weight_N_times_excess'] = mixes
    return record


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    print(json.dumps(run(),indent=2,sort_keys=True))
