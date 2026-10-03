# Adversarial test of the rigid-phase lemma at engineered ties: if |Z(Fx)|==|Z(x)| then F(x) equals the leader formula.
from fractions import Fraction as F
import random
def F_(x,r):  # x=(x2,x3,x4)
    X=(F(0),)+tuple(x); s=1-X[3]; z=[None]*4; z[3]=F(1)
    for i in (2,1,0): z[i]=min(X[i]+r[i]*s, z[i+1])
    return (z[0],z[1],z[2])
def gaps(x): X=(0,)+tuple(x)+(1,); return tuple(X[k+1]-X[k] for k in range(4))
def Zs(x): return frozenset(k+1 for k,d in enumerate(gaps(x)) if d==0)
random.seed(7)
def leader_map(x,r):
    X=(F(0),)+tuple(x); d=gaps(x); s=1-X[3]; out=[]
    for i in range(3):         # worker i (0-based) -> z_i
        L=i
        while L<3 and d[L]==0: L+=1
        out.append(X[i]+r[L]*s)
    return tuple(out)
viol=0; rigid=0; tiecases=0; N=0
for t in range(20000):
    den=random.choice([5,12,100])
    rs=sorted(random.sample(range(den+1,4*den),3),reverse=True); r=tuple(F(q,den) for q in rs)+(F(1),)
    xs=sorted(F(random.randint(0,30),30) for _ in range(3))
    if random.random()<0.6:  # engineer an exact catch at time T: x_i = z_{i+1} - r_i s for random free i
        i=random.choice([1,2]); X=[F(0)]+xs; s=1-X[3]
        z=[None]*4; z[3]=F(1)
        for j in (2,1,0): z[j]=min(X[j]+r[j]*s,z[j+1])
        cand=z[i+1]-r[i]*s
        if X[i-1]<=cand<=X[i+1] if i<3 else True:
            X[i]=cand; xs=X[1:]; tiecases+=1
    x=tuple(xs); N+=1
    y=F_(x,r)
    if len(Zs(y))<len(Zs(x)): viol+=1; print('glue lost',r,x,y)
    if len(Zs(y))==len(Zs(x)):
        rigid+=1
        if y!=leader_map(x,r): viol+=1; print('rigid mismatch',r,x,y)
print('states',N,'engineered ties',tiecases,'rigid steps',rigid,'violations',viol)
