import sympy as sp, pickle, itertools
from derive import a,b,n
d=pickle.load(open('gt.pkl','rb'))
f=sp.lambdify((a,b,n),d['P1']); fk=sp.lambdify((a,b,n),d['kt'])
from fractions import Fraction as Fr
neg=[]
for tn in range(1,40):
    t=Fr(tn,40)
    for av in [Fr(x,8) for x in range(1,200)]:
        bv=av-t
        if bv<=0: continue
        for nn in [2,3,4,5,7,10,20,50,100,1000,10**6]:
            if f(av,bv,nn)<0: neg.append((float(t),float(av),nn, fk(av,bv,nn)<=0))
print(len(neg), neg[:20])
