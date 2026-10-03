"""Wave 2 (B1): numerical solution of the implicit r6<->1 flow of Fernique 2022 (lower_bound.sage lines 192-226).
Reading of the cell: unit disc d0 at the origin, lattice (x1,0),(x2,y2) with x1=2*x2; small discs d3,d4,d5
(mutually tangent) and their point reflections through (x1/2,0); 1 + 6 discs per cell.
SEARCH code (floating point). Validity is checked by brute-force overlap over translates."""
import numpy as np, sys
from scipy.optimize import least_squares
def eqs(v, r):
    x1,x2,y2,x3,y3,x4,y4,x5,y5 = v
    return [x1-2*x2, x1+x2-(x3+x4+x5), y2-(y3+y4+y5), x3**2+y3**2-(1+r)**2,
            (x4-x3)**2+(y4-y3)**2-4*r*r, (x4-x5)**2+(y4-y5)**2-4*r*r, (x3-x5)**2+(y3-y5)**2-4*r*r,
            (x4-x1)**2+y4**2-(1+r)**2, (x2-x5)**2+(y2-y5)**2-(1+r)**2, (x1-2*x3)**2+(2*y3)**2-4*r*r]
def discs(v, r):
    x1,x2,y2,x3,y3,x4,y4,x5,y5 = v
    D=[(0,0,1),(x3,y3,r),(x4,y4,r),(x5,y5,r)]
    D+= [(x1-x,-y,rr) for (x,y,rr) in D[1:]]
    return D, np.array([x1,0.]), np.array([x2,y2])
def min_gap(v, r, K=3):
    D,u,w = discs(v,r); g=1e9
    for i,(xi,yi,ri) in enumerate(D):
        for j,(xj,yj,rj) in enumerate(D):
            for k in range(-K,K+1):
                for l in range(-K,K+1):
                    if i==j and k==0 and l==0: continue
                    p = np.array([xj,yj])+k*u+l*w
                    g=min(g, np.hypot(p[0]-xi,p[1]-yi)-ri-rj)
    return g
def density(v,r):
    return np.pi*(1+6*r*r)/abs(v[0]*v[2])
def solve(r, starts=3000, seed=0):
    rng=np.random.default_rng(seed); best=None
    for _ in range(starts):
        v0=rng.uniform(-3,3,9); v0[0]=abs(v0[0])+1; v0[2]=abs(v0[2])+0.5
        s=least_squares(eqs, v0, args=(r,), xtol=1e-14, ftol=1e-14)
        if np.max(np.abs(eqs(s.x,r)))>1e-10: continue
        g=min_gap(s.x,r)
        if g>-1e-9:
            d=density(s.x,r)
            if best is None or d>best[0]: best=(d,s.x)
    return best
if __name__=='__main__':
    for r in [float(a) for a in sys.argv[1:]]:
        b=solve(r)
        print(r, None if b is None else (b[0], list(np.round(b[1],6))))
