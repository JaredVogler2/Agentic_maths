import random
from fractions import Fraction as F
from bbmap import reset_min, reset_event
random.seed(8)
def rq(den=60): return F(random.randint(0,den), den)
bad=0; N=0
for trial in range(4000):
    n = random.randint(2,6)
    v = [F(random.randint(1,30), random.randint(1,10)) for _ in range(n)]
    if trial % 2 == 0: v = sorted(v, reverse=True)   # half decreasing, half arbitrary
    xs = sorted(rq() for _ in range(n-1))
    if random.random() < 0.3:   # force some ties
        k = random.randint(0, n-2); xs[k] = xs[k-1] if k>0 else F(0)
        xs.sort()
    x = [F(0)] + xs
    for step in range(5):
        a = reset_min(x, v); b = reset_event(x, v); N+=1
        if a != b: bad += 1; print("MISMATCH", v, x, a, b); break
        x = a
print("closed form vs event sim: compared", N, "resets, mismatches", bad)
