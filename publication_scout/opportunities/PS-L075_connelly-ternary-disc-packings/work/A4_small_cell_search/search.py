"""Small-cell periodic packing search (floating point, SLSQP with random restarts).
For a list of radii (one entry per disc in the cell), minimise the cell area a*c with lattice u=(a,0), v=(b,c)
subject to |p_j + k u + l v - p_i| >= R_i + R_j for translates |k|,|l| <= 1 (2 for tiny cells).
Prints best density found. EXPLORATORY ONLY: any hit must be rebuilt as a rational certificate and checked by
verification/verify_packing.py."""
import numpy as np, scipy.optimize as so, sys, json, itertools, time

def solve(radii, seed, K=2):
    rng=np.random.RandomState(seed); n=len(radii); R=np.array(radii)
    A0=np.pi*np.sum(R**2)/0.85
    a=np.sqrt(A0)*rng.uniform(0.7,1.4); c=A0/a; b=rng.uniform(0,a/2); c=max(c,a)
    P=np.column_stack([rng.uniform(0,1,n),rng.uniform(0,1,n)])  # fractional coords
    z0=np.concatenate([[a,b,c],P.ravel()])
    pairs=[]
    for i in range(n):
        for j in range(i,n):
            for k in range(-K,K+1):
                for l in range(-K,K+1):
                    if i==j and (k,l)<=(0,0): continue
                    pairs.append((i,j,k,l))
    pairs=np.array(pairs); I,J,Kk,L=pairs.T; need=(R[I]+R[J])**2
    def cons(z):
        a,b,c=z[:3]; F=z[3:].reshape(n,2)
        fx=F[J,0]-F[I,0]+Kk; fy=F[J,1]-F[I,1]+L
        x=fx*a+fy*b; y=fy*c
        return x*x+y*y-need
    obj=lambda z: z[0]*z[2]
    bounds=[(0.5,20),(0,20),(0.5,20)]+[(0,1)]*(2*n)
    res=so.minimize(obj,z0,method='SLSQP',constraints=[{'type':'ineq','fun':cons},{'type':'ineq','fun':lambda z: np.array([z[0]-2*z[1], z[1]**2+z[2]**2-z[0]**2])}],bounds=bounds,options={'maxiter':500,'ftol':1e-13})
    if not res.success or cons(res.x).min()<-1e-8: return None
    return np.pi*np.sum(R**2)/obj(res.x), res.x

def best(radii, tries=12):
    bd=(0,None)
    for t in range(tries):
        out=solve(radii,t)
        if out and out[0]>bd[0]: bd=out
    return bd

if __name__=='__main__':
    targets=json.loads(sys.argv[1])  # list of [case, label, x, deltaT]
    comps=[(1,1),(1,2),(2,1),(1,3),(2,2),(3,3)]
    t0=time.time()
    for case,lab,x,dT in targets:
        res=[]
        for (nl,ns) in comps:
            d,z=best([1.0]*nl+[x]*ns)
            res.append((d,nl,ns))
        res.sort(reverse=True)
        print(json.dumps(dict(case=case,ratio=lab,x=x,deltaT=dT,top=[(round(float(d),7),nl,ns) for d,nl,ns in res[:3]],beats=bool(res[0][0]>dT),elapsed=round(time.time()-t0))),flush=True)
