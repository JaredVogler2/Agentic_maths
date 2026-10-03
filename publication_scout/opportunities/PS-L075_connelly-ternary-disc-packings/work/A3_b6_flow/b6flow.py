"""The r6 <-> 1 flow of Fernique 2022 (lower_bound.sage, implicit polynomial system), solved numerically.
Large disc at origin, periods u=(x1,0), v=(x2,y2); small discs d3,d4,d5 and their point reflections
through (x1/2,0): (x1-x, -y).  SEARCH code (mpmath)."""
import mpmath as mp, sys, os
mp.mp.dps = 50
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A1_binary_flow_competitors'))
from binflows import B

def eqs(r):
    def F(x1,x2,y2,x3,y3,x4,y4,x5,y5):
        y1=0
        return [x1-2*x2, x1+x2-(x3+x4+x5), y1+y2-(y3+y4+y5), x3**2+y3**2-(1+r)**2,
                (x4-x3)**2+(y4-y3)**2-(2*r)**2, (x4-x5)**2+(y4-y5)**2-(2*r)**2, (x3-x5)**2+(y3-y5)**2-(2*r)**2,
                (x4-x1)**2+(y4-y1)**2-(1+r)**2, (x2-x5)**2+(y2-y5)**2-(1+r)**2, ]
    return F
# extra eq of the flow: contact d3 with its reflection: (x1-2x3)^2+(2y3)^2-(2r)^2  -> 10 eqs for 9 unknowns?
def full(r):
    F=eqs(r)
    def G(*z):
        x1,x2,y2,x3,y3,x4,y4,x5,y5=z
        return F(*z)+[(x1-2*x3)**2+(2*y3)**2-(2*r)**2]
    return G

def packing(z, r):
    x1,x2,y2,x3,y3,x4,y4,x5,y5=z
    discs=[(0,0,1),(x3,y3,r),(x4,y4,r),(x5,y5,r),(x1-x3,-y3,r),(x1-x4,-y4,r),(x1-x5,-y5,r)]
    return discs,(x1,0),(x2,y2)

def min_gap(discs,u,v,K=4):
    w=None
    for i,a in enumerate(discs):
        for j,b in enumerate(discs):
            for k in range(-K,K+1):
                for l in range(-K,K+1):
                    if i==j and k==0 and l==0: continue
                    dx=b[0]+k*u[0]+l*v[0]-a[0]; dy=b[1]+k*u[1]+l*v[1]-a[1]
                    g=mp.sqrt(dx*dx+dy*dy)-(a[2]+b[2])
                    if w is None or g<w: w=g
    return w

if __name__=='__main__':
    import random
    random.seed(1)
    r=mp.mpf('0.45')
    best=None
    # random least-squares starts (10 eqs, 9 unknowns: overdetermined -> use 9 of them? the system in the paper has 10 eqs incl. d; use full G with findroot on 9 + check)
    import scipy.optimize as so, numpy as np
    G=full(float(r))
    sols=[]
    for t in range(400):
        z0=np.random.RandomState(t).uniform(-3,3,9)
        res=so.least_squares(lambda z: np.array([float(e) for e in G(*z)]), z0, xtol=1e-14, ftol=1e-14)
        if res.cost<1e-20:
            dz,u,v=packing(list(map(mp.mpf,res.x)),r)
            if abs(u[0]*v[1])>0.1:
                mg=min_gap(dz,u,v)
                d=mp.pi*(1+6*r**2)/abs(u[0]*v[1])
                sols.append((float(d),float(mg),tuple(np.round(res.x,6))))
    sols=sorted(set(sols),reverse=True)
    for s in sols[:10]: print(s)
