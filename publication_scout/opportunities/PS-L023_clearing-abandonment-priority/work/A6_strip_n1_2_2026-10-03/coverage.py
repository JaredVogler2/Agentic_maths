# Route coverage for the strip n1 (gamma common): for each n>=2 decide whether
#  'aff'  : H(n) >= H(n; D=D*(n-1)) >= 0  (valid when beta*(a-b) >= 0), or
#  'step' : Z(n) = coef*Z(n-1) + forc with coef >= 0, forc <= 0 (Z = B - max(c0,c1) L),
# proves G(n1,n) >= 0 at r = max(c0,c1). Exact rational arithmetic (fractions).
import sympy as sp
import pickle, random, sys, collections
from exact_eval import exact_fn
from fractions import Fraction as Fr
from derive import a, b, n
n1=int(sys.argv[1]); seed=int(sys.argv[2]); NP=int(sys.argv[3]); N=int(sys.argv[4]); side=sys.argv[5]  # side: lt / gt
o=pickle.load(open('sym_n1_%d.pkl'%n1,'rb'))
c='0' if side=='lt' else '1'
f=dict(Hs=exact_fn((a,b,n),o['Hs'+c]), beta=exact_fn((a,b,n),o['beta']), coef=exact_fn((a,b,n),o['coef'+c]),
       forc=exact_fn((a,b,n),o['forc'+c]), R=exact_fn((a,b,n),o['R']), S=exact_fn((a,b,n),o['S']))
Lv=o['L']
random.seed(seed)
stats=collections.Counter(); unc=[]; viol=0
for _ in range(NP):
    x=Fr(random.randint(1,400),random.randint(1,80)); y=Fr(random.randint(1,400),random.randint(1,80))
    if x==y: continue
    av,bv=(min(x,y),max(x,y)) if side=='lt' else (max(x,y),min(x,y))
    if side=='gt' and (av-bv).denominator==1 and av-bv<=n1: continue
    Lval=Fr(str(sp.Rational(Lv.subs({a:sp.Rational(av.numerator,av.denominator),b:sp.Rational(bv.numerator,bv.denominator)}))))
    cmax=max(bv/av,(bv+1)/(av+1))
    lam=[Fr(0)]
    for k in range(1,N+1): lam.append(Fr(k)/(k+av)*(lam[-1]+bv/(bv+k-1)))
    for nn in range(2,N+1):
        Bv=f['R'](av,bv,nn)+f['S'](av,bv,nn)*lam[nn-1]
        if Bv>cmax*Lval: viol+=1
        aff=(f['beta'](av,bv,nn)*(av-bv)>=0 or nn==2) and f['Hs'](av,bv,nn)>=0
        step=f['coef'](av,bv,nn)>=0 and f['forc'](av,bv,nn)<=0
        k=('aff' if aff else '')+('step' if step else '')
        stats[k or 'NONE']+=1
        if not k: unc.append((float(av),float(bv),nn))
print('n1=%d side=%s pairs=%d N=%d'%(n1,side,NP,N),dict(stats),'T>max violations:',viol)
print('uncovered sample',unc[:10])
