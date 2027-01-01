"""Integer-rational checks of unused capacity and observation requirements."""
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json


@lru_cache(None)
def primitive(x):
    """Logarithm enclosure by an atanh expansion on [1,2]."""
    assert 1<=x<=2
    y=(x-1)/(x+1)
    m=12
    low=2*sum(y**(2*j+1)/(2*j+1) for j in range(m))
    error=2*y**(2*m+1)/((2*m+1)*(1-y*y))
    return low,low+error


@lru_cache(None)
def log_interval(x):
    assert x>0
    k=0
    while x>=2:
        x/=2
        k+=1
    while x<1:
        x*=2
        k-=1
    a,b=primitive(x)
    l,u=primitive(F(2))
    return a+min(k*l,k*u),b+max(k*l,k*u)


def run():
    base=Path(__file__).resolve().parents[1]/"evidence"
    rows=json.loads((base/"feedback.json").read_text())["records"]
    checks=levels=0
    min_ratio=None
    for row in rows:
        a=F(row["alpha"])
        t=1-a
        L,g=row["L"],row["g"]
        points=[(F(c),F(z)) for c,z in row["polygon"]]
        for c,z in points:
            if z==1:
                assert c==1/(1+a*L)
            exp=g*(1-z)+1/a
            # Show log((1-c)/alpha) - exp*log(1-alpha) >= 0
            # by subtracting an upper bound from a lower bound.
            lower=log_interval((1-c)/a)[0]-exp*log_interval(t)[1]
            assert lower>=0
            min_ratio=lower if min_ratio is None else min(min_ratio,lower)
            checks+=1
        for k in range(1,g-L+1):
            cmin=1-t**k
            candidates=[z for c,z in points if c>=cmin]
            for (c,z),(d,w) in zip(points,points[1:]+points[:1]):
                if min(c,d)<cmin<max(c,d):
                    candidates.append(z+(w-z)*(cmin-c)/(d-c))
            assert candidates and g*(1-max(candidates))<=L+k
            levels+=1
    return dict(models=len(rows),log_bounds=checks,capacity_tests=levels,
                smallest_log_margin_bound_floor_e6=int(min_ratio*10**6))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base=Path(__file__).resolve().parents[1]/"evidence"
    assert run()==json.loads((base/"slack_test.json").read_text())
    print("PASS capacity tradeoff using rational logarithm bounds")
