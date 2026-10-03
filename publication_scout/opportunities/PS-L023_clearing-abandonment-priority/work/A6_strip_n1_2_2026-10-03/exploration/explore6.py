import sympy as sp
from fractions import Fraction as Fr
from derive import B_affine, Lseq, a, b, n, X
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a; c1=(b+1)/(a+1)
m=n-1; lam = m*(Dm + c0)/(b+m)
H1 = sp.together(c1*L2 - R - S*lam)
al = sp.lambdify((a,b,n), H1.subs(Dm,0)); be = sp.lambdify((a,b,n), sp.diff(H1,Dm))
def Dseq(av,bv,N):
    lamv=[Fr(0)]; 
    for k in range(1,N+1): lamv.append(Fr(k)/(k+av)*(lamv[-1]+bv/(bv+k-1)))
    return [None]+[(bv+k)*lamv[k]/k - bv/av for k in range(1,N+1)]
for av,bv in [(Fr(98,47),Fr(2,7)),(Fr(276,47),Fr(23,5)),(Fr(7,2),Fr(2)),(Fr(3,2)+Fr(1,1000),Fr(1,2)),(Fr(5,2)-Fr(1,1000),Fr(1,2)), (Fr(3),Fr(1,2)), (Fr(30),Fr(28,1)+Fr(1,2))]:
    D=Dseq(av,bv,200); F=bv*(av-bv)/av
    print('a,b=',av,bv)
    for nn in [2,3,4,5,6,8,10,15,20,30,50,100,200]:
        bt=be(av,bv,nn); 
        thr = -al(av,bv,nn)/bt if bt!=0 else None
        Ds=F/(av*(nn-1+bv-1)+bv)
        print('  n=%d beta=%.3g D=%.5g thr=%.5g D*=%.5g (thr-D)/(D-D*)=%s'%(nn,float(bt),float(D[nn-1]),float(thr),float(Ds), '%.3g'%float((thr-D[nn-1])/(D[nn-1]-Ds)) if D[nn-1]!=Ds else 'inf'))
