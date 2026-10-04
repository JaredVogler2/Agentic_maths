"""RT01: own certificate generator + exact check for given N and bound B (string). usage: files NM N B"""
import sys, json, math
import numpy as np
from fractions import Fraction as Fr
from rt_threshold import counts, lemQ, const, R_phi, K
files,NM,N,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
cnt=counts(files,NM); Q=lemQ(cnt,N)
zf=1/float(B); c,Pz=const(cnt,Q,N,zf)
v=dict(Pz)
for it in range(200000):
    ph=R_phi(v,zf); nv={k:c[k]+ph[k] for k in K}
    if max(abs(nv[k]-v[k]) for k in K)<1e-15: v=nv; break
    v=nv
else: print("no convergence"); sys.exit(1)
# Jacobian numerically
h=1e-7; J=np.zeros((17,17)); base=R_phi(v,zf)
for j,kj in enumerate(K):
    w=dict(v); w[kj]+=h; p=R_phi(w,zf)
    for i,ki in enumerate(K): J[i,j]=(p[ki]-base[ki])/h
rho=max(abs(np.linalg.eigvals(J))); w=np.linalg.solve(np.eye(17)-J,np.ones(17))
print("N=%d B=%s spectral radius of J at fixed point %.6f, min w %.3g"%(N,B,rho,w.min()))
eta=1e-9
z=Fr(B)**-1 if False else 1/Fr(B)
D=10**12
vv={k:Fr(math.ceil((v[k]+eta*w[i])*D),D) for i,k in enumerate(K)}
cz,Pzz=const(cnt,Q,N,z); ph=R_phi(vv,z); ok=0; bad=0; ms=None
for k in K:
    s1=vv[k]-Pzz[k]; s2=vv[k]-(cz[k]+ph[k])
    for s in (s1,s2):
        if s>=0: ok+=1
        else: bad+=1
    ms=s2 if ms is None else min(ms,s2)
print("exact check: %d conditions ok, %d failed, min slack(ii) %.3e"%(ok,bad,float(ms)))
if bad==0:
    json.dump({"N":N,"B":B,"zeta":[z.numerator,z.denominator],"values":{k:[vv[k].numerator,vv[k].denominator] for k in K},
       "exact_counts":{k:cnt[k][1:N+1] for k in K}},open("rt_cert_N%d_B%s.json"%(N,B),"w"),indent=0)
    print("CERTIFICATE VALID (own generator), written")
