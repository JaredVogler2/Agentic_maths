"""Independent scalar checks of the age transient argument, pure Python 3.10+."""
import json
from fractions import Fraction as F
from math import comb, erf, exp, log, sqrt


def exact():
    events = 0
    for n in (10, 20, 30, 40, 50, 100):
        m = n//5
        slots = 7*n//10
        for p, p2 in ((F(3,4), F(3,4)), (F(3,4), F(1)), (F(4,5), F(9,10)),
                      (F(999,1000), F(9999,10000)), (F(1), F(1))):
            for attempts in range(m+1):
                other = slots-attempts
                omission = F(0)
                for i in range(attempts+1):
                    for j in range(other+1):
                        events += 1
                        weight = comb(attempts,i)*(1-p)**i*p**(attempts-i)
                        weight *= comb(other,j)*(1-p2)**j*p2**(other-j)
                        omission += weight * max(0, i+j-2*n//5)
                assert omission <= (1-p)/2**(n//10)
    return events


def binomial_tv(m, p, t):
    # Independent binomial evaluation uses direct L1 norm of the two laws.
    def pmf(q):
        mode = int((m+1)*q)
        mass = [0.0]*(m+1)
        mass[mode] = 1.0
        odds = q/(1-q)
        for k in range(mode, 0, -1):
            mass[k-1] = mass[k]*k/(m-k+1)/odds
        for k in range(mode, m):
            mass[k+1] = mass[k]*(m-k)/(k+1)*odds
        norm = sum(mass)
        return [x/norm for x in mass]
    a = 1/(1+p)
    b = a*(1-(-p)**t)
    delta = .5*sum(abs(x-y) for x,y in zip(pmf(a),pmf(b)))
    scale = sqrt(m/p)*p**t
    return delta, erf(scale/sqrt(8))


def profile():
    records = {}
    for m in (200, 2000, 20000, 200000):
        errors = []
        for p in (.75, .9, .99, 1-1/m):
            turn = log(m/p)/(-2*log(p))
            for shift in (-2, -1, 0, 1, 2):
                t = round(turn-shift/log(p))
                a,b = binomial_tv(m,p,t)
                errors.append(abs(a-b))
        records[m] = max(errors)
    return records


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(dict(exact_outcome_pairs=exact(), max_profile_errors=profile()), indent=2))
