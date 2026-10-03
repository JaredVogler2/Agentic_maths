# For a>b: find n>=3 where neither (affine with D>=D*, beta>=0) nor (Z1 recurrence step) applies; report margins.
import sympy as sp, random, sys
from fractions import Fraction as Fr
from derive import B_affine, Lseq, a, b, n, X
Dm=sp.symbols('Dm')
R,S,_,_=B_affine(2); L2=Lseq(2); c1=(b+1)/(a+1); c0=b/a
kt=sp.numer(sp.together(S))
lam=(n-1)*(Dm+c0)/(b+n-1)
H1=sp.together(c1*L2-R-S*lam)
fal=sp.lambdify((a,b,n),H1.subs(Dm,0)); fbe=sp.lambdify((a,b,n),sp.diff(H1,Dm)); fk=sp.lambdify((a,b,n),kt)
Zn,Zp=sp.symbols('Zn Zp')
Lp=(Zp-R.subs(n,n-1)+c1*L2)/S.subs(n,n-1); Lc=(n-1)/(n-1+a)*(Lp+b/(b+n-2))
sig1=sp.factor(sp.together(R+S*Lc-c1*L2).subs(Zp,0)*(n+a+1)*(n+b+1)*kt.subs(n,n-1))
fs=sp.lambdify((a,b,n),sig1)
def Dseq(av,bv,N):
    l=[Fr(0)]
    for k in range(1,N+1): l.append(Fr(k)/(k+av)*(l[-1]+bv/(bv+k-1)))
    return [None]+[(bv+k)*l[k]/k-bv/av for k in range(1,N+1)]
random.seed(int(sys.argv[1])); N=int(sys.argv[2])
W=[]
for _ in range(int(sys.argv[3])):
    bv=Fr(random.randint(1,300),random.randint(1,50)); t=Fr(random.randint(1,300),random.randint(1,100))
    av=bv+t
    if t in (1,2): continue
    D=Dseq(av,bv,N); F=bv*(av-bv)/av
    for nn in range(3,N+1):
        be=fbe(av,bv,nn); k0=fk(av,bv,nn-1); k1=fk(av,bv,nn); s=fs(av,bv,nn)
        if be>=0 or (k0!=0 and k0*k1>0 and s*k0<=0): continue
        thr=-fal(av,bv,nn)/be; Ds=F/(av*(nn+bv-2)+bv)
        W.append((float(t),float(bv),float(av),nn,float(thr/D[nn-1]),float((thr-Ds)/(D[nn-1]-Ds))))
print('window states',len(W))
for w in sorted(W,key=lambda w:w[5])[:25]: print('t=%.3f b=%.3f a=%.3f n=%d thr/D=%.3f (thr-D*)/(D-D*)=%.3f'%w)
import collections
print(sorted(collections.Counter(round(w[0],2) for w in W).items())[:60])
