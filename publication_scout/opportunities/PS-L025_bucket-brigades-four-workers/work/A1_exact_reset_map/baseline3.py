import random, sys, json
from fractions import Fraction as Fr
from collections import Counter
from bb import *
random.seed(1)
def rnd_state(n,den=97):
    xs=sorted(Fr(random.randint(0,den),den) for _ in range(n-1)); return tuple(xs)
def summarize(r,N=300,den=97,max_iter=20000):
    C=Counter(); ex={}
    for _ in range(N):
        res=orbit_class(rnd_state(len(r),den),r,max_iter=max_iter)
        if res['kind']=='cycle':
            key=('cycle',res['period'],tuple(sorted(res['cycle']))[:3] if res['period']<=4 else None)
        else: key=(res['kind'],)
        C[key]+=1
    return C
cases={'Thm1.3 r=(3,2,1)':(3,2,1),'Thm1.3 r=(5/2,3/2,1)':(Fr(5,2),Fr(3,2),1),'Thm1.3 r=(2,1,1) (v2=v3)':(2,1,1),
'Region1 r=(1/2,1/3,1)':(Fr(1,2),Fr(1,3),1),'Region1 nonmonotone r=(1/2,7/5,1)':(Fr(1,2),Fr(7,5),1),
'Region2 r=(1/2,2,1)':(Fr(1,2),2,1),'Region2 r=(1/3,3,1)':(Fr(1,3),3,1)}
out={}
for name,r in cases.items():
    r=tuple(Fr(c) for c in r)
    C=summarize(r)
    th=None
    if r[1]<r[0]:
        r1,r2=r[0],r[1]; th=r1*(r2-1)/(r1*r2-1)
    print(name,'fixed point',fixed_point(r),'theta',th)
    for k,v in C.most_common(): print('   ',v,k)
