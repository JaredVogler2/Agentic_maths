"""Decreasing speeds: test exactly whether the glue count
   g(x) = #{i in 1..n-1 : x_i = x_{i+1}} + [x_n = 1]   (x_1 = 0)
is non-decreasing along orbits, and record steps until the standard cycle (g = n-1)."""
import sys, random
sys.path.insert(0,'../A1_exact_reset_map')
from fractions import Fraction as Fr
from bb import reset
random.seed(12)
def g(st):
    x=(Fr(0),)+tuple(st); n=len(x)
    return sum(x[i]==x[i+1] for i in range(n-1))+(x[-1]==1)
viol=0; N=0; steps=[]
for n in (3,4,5,6):
    for _ in range(300):
        den=random.choice([10,7,13])
        sp=sorted({Fr(random.randint(den+1,4*den),den) for _ in range(n-1)},reverse=True)
        if len(sp)<n-1: continue
        r=tuple(sp)+(Fr(1),)
        s=tuple(sorted(Fr(random.randint(0,999),999) for _ in range(n-1)))
        G=g(s); k=0
        while G<n-1 and k<5000:
            s2=reset(s,r); G2=g(s2)
            if G2<G: viol+=1; print('violation',n,[str(c) for c in r],s,s2); break
            s,G=s2,G2; k+=1
        N+=1; steps.append((n,k))
print('orbits',N,'violations',viol)
for n in (3,4,5,6):
    ks=[k for m,k in steps if m==n]; print('n',n,'orbits',len(ks),'max steps to g=n-1',max(ks),'mean',sum(ks)/len(ks))
