# Own true map (sequential z_i = min(x_i + r_i s, z_{i+1}), z_n=1) -- exact rationals; checks all 4 exceptional orbits
from fractions import Fraction as F
import random
random.seed(20261003)
def F_(x,r):  # x=(x2,x3,x4)
    X=(F(0),)+tuple(x); s=1-X[3]; z=[None]*4; z[3]=F(1)
    for i in (2,1,0): z[i]=min(X[i]+r[i]*s, z[i+1])
    return (z[0],z[1],z[2])
def gaps(x): X=(0,)+tuple(x)+(1,); return tuple(X[k+1]-X[k] for k in range(4))
def Zs(x): return frozenset(k+1 for k,d in enumerate(gaps(x)) if d==0)
def orbit_ok(x,r,p,Zsize):
    y=x; Zs_=[]
    for _ in range(p): Zs_.append(Zs(y)); y=F_(y,r)
    return y==x and all(len(z)==Zsize for z in Zs_) and len(set(Zs_))==p and all(min(gaps(q))>=0 for q in [x])
def fd_linear(x,r,p,dirs,eps):
    # exact finite differences of p-fold true map along face directions (must stay in same piece: checked by linearity at 2 eps)
    def P(y):
        for _ in range(p): y=F_(y,r)
        return y
    base=P(x); cols=[]
    for d in dirs:
        y1=P(tuple(a+eps*b for a,b in zip(x,d))); y2=P(tuple(a+2*eps*b for a,b in zip(x,d)))
        c1=[(u-v)/eps for u,v in zip(y1,base)]; c2=[(u-v)/(2*eps) for u,v in zip(y2,base)]
        if c1!=c2: return None
        cols.append(c1)
    return cols
bad=0; N=0; fdfail=0; fdn=0
for t in range(400):
    den=random.choice([7,10,97,1000,10**6])
    rs=sorted(random.sample(range(den+1, (random.choice([2,5,50]))*den+2),3),reverse=True)
    r=tuple(F(q,den) for q in rs)+(F(1),); r1,r2,r3,_=r
    S=r1+r2+r3+1; fp=(r1/S,(r1+r2)/S,(r1+r2+r3)/S)
    D=r1**2*r2; T=2*r1*r3+r2**2-r2*r3**2; den_=1+D-T
    A=r1*(r1*r2-r1*r3-r2+r3**2-r3+1)/den_; B=(r1**2*r3-r1**2+r1*r2-r1*r3**2-r2**2+r2*r3**2-r2*r3+r2)/den_
    sing=(A,A+B,F(1))
    a=r1*(r3-1)/(r1*r3-1); adj=(F(0),F(0),a)
    b=r2/(1+r2); opp=(F(0),b,b)
    N+=1
    ok=(F_(fp,r)==fp and min(gaps(fp))>0 and orbit_ok(sing,r,4,1) and orbit_ok(adj,r,4,2) and orbit_ok(opp,r,2,2))
    if not ok: bad+=1; print('FAIL',r)
    # FD check of singleton return map: face d4=0 i.e. x4=1; directions in (x2,x3)
    eps=F(1,10**12)
    cols=fd_linear(sing,r,4,[(1,0,0),(0,1,0)],eps)
    fdn+=1
    if cols is None: fdfail+=1; continue
    M=[[cols[j][i] for j in range(2)] for i in range(2)]
    tr=M[0][0]+M[1][1]; det=M[0][0]*M[1][1]-M[0][1]*M[1][0]
    if tr!=T or det!=D: bad+=1; print('FD mismatch',r,tr,T,det,D)
    # adjacent: face x2=x3=0 (wait: Z={1,2}) direction x4 ; opposite: x3=x4 direction (0,1,1)
    c=fd_linear(adj,r,4,[(0,0,1)],eps)
    if c is None or c[0][2]!=r1*r3: bad+=1; print('adj fd',r,c)
    c=fd_linear(opp,r,2,[(0,1,1)],eps)
    if c is None or c[0][1]!=-r2: bad+=1; print('opp fd',r,c)
print('speed vectors',N,'failures',bad,'fd non-linear (piece change)',fdfail,'of',fdn)
