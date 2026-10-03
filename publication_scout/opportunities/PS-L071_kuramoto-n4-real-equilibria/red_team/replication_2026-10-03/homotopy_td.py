#!/usr/bin/env python3
"""Own total-degree homotopy (stand-in for HomotopyContinuation.jl, which is not installed here).
Variables z=(c1,s1,c2,s2,c3,s3); 6 quadrics; start system z_j^2-1 (2^6=64 paths), gamma trick.
H(z,t) = (1-t)*gamma*g(z) + t*f(z), tracked t:0->1 with Euler predictor + Newton corrector, adaptive step.
Endpoints refined by Newton in mpmath (60 digits) on f with exact rational coefficients, then deduplicated.
Reports #finite distinct, #real (|Im|<1e-30 after refinement), residuals, Jacobian conditioning."""
import sys, json, itertools
import numpy as np, mpmath as mp
from fractions import Fraction as F
mp.mp.dps=60
d=json.load(open(sys.argv[1])); seed=int(sys.argv[2]) if len(sys.argv)>2 else 7
b={tuple(sorted((int(k[0]),int(k[1])))):F(v) for k,v in d['b'].items()}; P=[F(p) for p in d['P']]
B=lambda i,k: b[tuple(sorted((i,k)))]
def f_and_J(z, num=float, cplx=complex):
    c={1:z[0],2:z[2],3:z[4],4:1}; s={1:z[1],2:z[3],3:z[5],4:0}
    idx={('c',1):0,('s',1):1,('c',2):2,('s',2):3,('c',3):4,('s',3):5}
    f=[];J=[[0]*6 for _ in range(6)]
    for i in (1,2,3):
        f.append(c[i]**2+s[i]**2-1); r=len(f)-1
        J[r][idx['c',i]]=2*c[i]; J[r][idx['s',i]]=2*s[i]
    for i in (1,2,3):
        v=-num(P[i-1]); r=len(f)
        row=[0]*6
        for k in (1,2,3,4):
            if k==i: continue
            w=num(B(i,k)); v=v+w*(s[i]*c[k]-c[i]*s[k])
            row[idx['s',i]]+=w*c[k]; row[idx['c',i]]-=w*s[k]
            if k!=4:
                row[idx['c',k]]+=w*s[i]; row[idx['s',k]]-=w*c[i]
        f.append(v); J[r]=row
    return f,J
def F_np(z):
    f,J=f_and_J(list(z)); return np.array(f,dtype=complex),np.array(J,dtype=complex)
HMAX=float(sys.argv[3]) if len(sys.argv)>3 else 0.01
rng=np.random.default_rng(seed); gamma=np.exp(2j*np.pi*rng.random())
def H(z,t):
    f,Jf=F_np(z); g=z**2-1; Jg=np.diag(2*z)
    return (1-t)*gamma*g+t*f, (1-t)*gamma*Jg+t*Jf, f-gamma*g
def track(z):
    t=0.0; h=0.01
    while t<1:
        h=min(h,1-t)
        _,Hz,Ht=H(z,t); dz=-np.linalg.solve(Hz,Ht)
        z1=z+h*dz; t1=t+h; ok=False
        for it in range(4):
            Hv,Hz,_=H(z1,t1); step=np.linalg.solve(Hz,Hv); z1=z1-step
            if np.linalg.norm(step)<1e-10*(1+np.linalg.norm(z1)): ok=True; break
        # accept only if corrector converged fast AND predictor-corrector gap small (guards path jumping)
        if ok and it<=1 and np.linalg.norm(z1-(z+h*dz))<0.05*h*(1+np.linalg.norm(dz)) + 1e-3*(1+np.linalg.norm(z)):
            z=z1; t=t1; h=min(2*h,HMAX)
        else: h/=2
        if h<1e-14 or np.linalg.norm(z)>1e7: return z,False
    return z,True
ends=[]; fails=0
for signs in itertools.product([1,-1],repeat=6):
    z,ok=track(np.array(signs,dtype=complex))
    if ok and np.linalg.norm(z)<1e5: ends.append(z)
    else: fails+=1
sols=[]
for z in ends:
    zm=[mp.mpc(complex(x)) for x in z]; conv=False
    for it in range(60):
        f,J=f_and_J(zm,num=lambda q: mp.mpf(q.numerator)/q.denominator)
        dz=mp.lu_solve(mp.matrix(J),mp.matrix(f)); zm=[a-dz[i] for i,a in enumerate(zm)]
        if mp.norm(dz)<mp.mpf(10)**-50: conv=True; break
    if not conv: continue
    if all(max(abs(a-b) for a,b in zip(zm,s))>1e-20 for s in sols): sols.append(zm)
nreal=sum(1 for s in sols if max(abs(mp.im(x)) for x in s)<mp.mpf(10)**-40)
conds=[]
for s in sols:
    _,J=f_and_J(s,num=lambda q: mp.mpf(q.numerator)/q.denominator); conds.append(float(mp.norm(mp.inverse(mp.matrix(J)),1)))
imag_nonreal=[float(max(abs(mp.im(x)) for x in s)) for s in sols if max(abs(mp.im(x)) for x in s)>=mp.mpf(10)**-40]
print(json.dumps({'paths':64,'diverged_or_failed':fails,'finite_endpoints':len(ends),'distinct_refined':len(sols),'n_real':nreal,
 'max_inv_jac_norm':max(conds) if conds else None,'max_abs_imag_of_nonreal':imag_nonreal,'gamma_seed':seed,'hmax':HMAX,
 'min_pairwise_dist':float(min(max(abs(a-b) for a,b in zip(x,y)) for i,x in enumerate(sols) for y in sols[:i])) if len(sols)>1 else None}))
