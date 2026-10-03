import sympy as sp, pickle, random, sys
from fractions import Fraction as Fr
from derive import a, b, n
d = pickle.load(open('regular.pkl','rb'))
fK = sp.lambdify((a,b,n), d['K']); fz1 = sp.lambdify((a,b,n), d['z1'])
def lam_seq(c, bv, N):
    L=[Fr(0)]
    for k in range(1,N+1): L.append(Fr(k)/(k+c)*(L[-1]+bv/(bv+k-1)))
    return L
def dd(nodes, vals):
    # divided difference
    v=list(vals); x=list(nodes)
    for lvl in range(1,len(x)):
        v=[(v[i+1]-v[i])/(x[i+lvl]-x[i]) for i in range(len(v)-1)]
    return v[0]
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 5)
N=int(sys.argv[2]) if len(sys.argv)>2 else 120
pairs=[]
for _ in range(150):
    bv=Fr(random.randint(1,200),random.randint(1,40)); t=Fr(random.randint(1,200),random.randint(1,40))
    pairs.append((bv+t,bv))
for bv in (Fr(1,50),Fr(1,5),Fr(1),Fr(3),Fr(20)):
    for t in (Fr(1,1000),Fr(1,2),Fr(999,1000),Fr(1),Fr(1001,1000),Fr(3,2),Fr(1999,1000),Fr(2),Fr(2001,1000),Fr(3),Fr(5),Fr(50)):
        pairs.append((bv+t,bv))
fails=[]; cnt=0
for av,bv in pairs:
    La=lam_seq(av,bv,N); Lb=[lam_seq(bv+k,bv,N) for k in range(4)]
    for nn in range(2,N+1):
        mm=nn-1
        E = dd([bv+1,bv+2,av],[Lb[1][mm],Lb[2][mm],La[mm]]) if av-bv not in (1,2) else None
        hi = dd([bv,bv+1,bv+2],[Lb[0][mm],Lb[1][mm],Lb[2][mm]])
        lo = dd([bv+1,bv+2,bv+3],[Lb[1][mm],Lb[2][mm],Lb[3][mm]]) if av<=bv+3 else Fr(0)
        if E is not None: assert lo<=E<=hi, (av,bv,nn)
        K=fK(av,bv,nn); z=fz1(av,bv,nn)
        bound = z + K*(hi if K>=0 else lo)
        cnt+=1
        if bound>0: fails.append((float(av),float(bv),nn,float(K)))
print('pairs',len(pairs),'states',cnt,'fails',len(fails))
import collections
print(collections.Counter((round(f[0]-f[1],3),f[1]) for f in fails).most_common(40))
