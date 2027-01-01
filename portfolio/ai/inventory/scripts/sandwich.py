"""Finite rational checks for the all-lead separation from adaptive control."""
from fractions import Fraction as F
from collections import defaultdict
import json


def audit():
    # Upper opportunity via the exponent at z and two applications of the
    # killed-chain operator, compared to an independent reflected distribution.
    z = F(26,25)
    psi=(z+1+38*z**(-64))/40
    assert psi < F(13,100) and psi*z**48<F(17,20)
    assert F(1,36)+F(17,20)**16*F(13,87)<F(1,25)
    law=[(1,1),(0,1),(-64,38)]
    def killed(fn,b):
        return sum(F(w,40)*(1+fn(b+x)) for x,w in law if b+x>0)
    def one(b):
        return killed(lambda a:F(1+a,37),b)
    def two(b):
        return killed(one,b)
    # The working arrays include all states reachable for the required calls.
    vals = [1+b for b in range(48*15+20)]
    den = 37
    for _ in range(2):
        add = [v+den for v in vals]
        add[0] = 0
        vals = [add[b+1]+add[b]+38*add[max(0,b-64)] for b in range(len(add)-1)]
        den *= 40
    records=[]
    for L in range(1,16):
        vals=[vals[b+1]+vals[b]+38*vals[max(0,b-64)] for b in range(len(vals)-1)]
        den *= 40
        b=(64 if L<=2 else 48)*L
        mass={b-1:1}
        for _ in range(L):
            nxt=defaultdict(int)
            for stock,p in mass.items():
                for x,w in law:
                    nxt[max(0,stock+x)]+=w*p
            mass=nxt
        direct=sum(p*two(stock) for stock,p in mass.items())/40**L
        assert direct == F(vals[b-1],den)
        assert direct < F(1,25)
        records.append(dict(L=L,lower_b=b,upper_f=str(direct)))
    t = F(389,10)
    assert 39-F(38,37**64)>t and t**48>10**76
    assert F(50,37)*(48*3+2)<10**3
    for L in (1,2):
        assert F(50,37)*(64*L+2)*t**(-64*L)<F(1,10**(75*L))
    return dict(first_fifteen=records, maximum_upper=round(float(max(
        F(r['upper_f']) for r in records)),10), base_certified='10^-75')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Run without -O")
    print(json.dumps(audit(),indent=2,sort_keys=True))
