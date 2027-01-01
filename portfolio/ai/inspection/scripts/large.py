"""Generating functions and interval checks for trees beyond enumeration."""
from fractions import Fraction as F
from math import comb
from quickcheck import example

SCALE = 10**60


def outward(x, upper):
    return F(-((-x*SCALE)//1) if upper else (x*SCALE)//1, SCALE)


def single(d,r, upper=None):
    # Backward generating-function computation. Keep only its value and
    # derivative at zero. The recurrence is monotone in both arguments.
    zero,one = F(0),F(1)
    for p in [F(1,4)]*r + [F(1,2)]*d:
        t = 1-p+p*zero
        zero,one = t*t, 2*t*p*one
        if upper is not None:
            zero,one = outward(zero,upper),outward(one,upper)
    return one


def full_distribution(d,r):
    # Forward law of the complete frontier. Each individual has two children.
    law = [F(0),F(1)]
    for p in [F(1,2)]*d + [F(1,4)]*r:
        nxt = [F(0)]*(2*len(law)-1)
        for i,prob in enumerate(law):
            for k in range(2*i+1):
                nxt[k] += prob*comb(2*i,k)*p**k*(1-p)**(2*i-k)
        assert sum(nxt) == 1
        law = nxt
    return law


def large_cuts():
    # Complete binary tree with independent fair edges. Fail is the
    # probability of no open path. B is expected first-closed edge count
    # times the failure indicator. Both recursions preserve order.
    fail = B = F(0)
    depths = (32,48,64,96,128,256,512,1024)
    for level in range(1,max(depths)+1):
        t = (1+fail)/2
        fail,B = outward(t*t,False), outward(t*(1+B),False)
        if level in depths:
            assert (1-fail)*level <= 4
            assert (1-fail)*level**2 <= 128*B
    return len(depths)


def audit():
    rows = []
    for d in list(range(1,9))+[12,16,20,24,32,64,128,256,512,1024]:
        e = example(d)
        r = e["bottom"]
        lo,hi = single(d,r,False),single(d,r,True)
        assert lo >= F(e["one_lower"]) and hi-lo < F(1,10**50)
        if d <= 7:
            assert lo <= single(d,r) <= hi
        if d <= 4:
            law = full_distribution(d,r)
            assert single(d,r)==law[1]
            assert sum(j*w for j,w in enumerate(law)) == F(1,2**r)
            assert sum(j*(2-j)*w for j,w in enumerate(law)) == F(e["one_lower"])
        rows.append({"top":d,"bottom":r,"tests":e["tests"],
                     "certified_ratio":e["ratio_lower"],
                     "single_probability":f"{float(lo):.11g}"})
    return {"examples":rows,"deep_cuts":large_cuts()}
