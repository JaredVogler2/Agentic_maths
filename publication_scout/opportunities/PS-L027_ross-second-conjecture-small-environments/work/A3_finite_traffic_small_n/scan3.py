"""Exploratory FINITE-traffic probe for small environments (n=3 by default): random generators Q (incl.
strongly non-reversible ones), random f, Erlang-k service (k=10, mean 1), loads rho = eps*a in {0.3,0.6,0.9}.
w(c) = E N / k from the truncated (env, phases) CTMC (same model as verification/independent_ctmc_check.py,
re-implemented here). v2 (after v1 truncation artifact): peak load < 1, adaptive Nmax. Records the largest relative increase of w along a log-grid of c. float64 exploration."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spla, sys, json, time
def w_of(Q,f,c,eps,k,Nmax):
    n=len(Q); S=n*(Nmax+1); rows=[];cols=[];vals=[]
    I=np.arange(Nmax+1)
    for i in range(n):
        base=i*(Nmax+1)
        for j in range(n):
            if j!=i and Q[i,j]>0:
                rows+=list(base+I); cols+=list(j*(Nmax+1)+I); vals+=[c*Q[i,j]]*(Nmax+1)
        ok=I[I+k<=Nmax]; rows+=list(base+ok); cols+=list(base+ok+k); vals+=[eps*f[i]]*len(ok)
        ok=I[I>0]; rows+=list(base+ok); cols+=list(base+ok-1); vals+=[float(k)]*len(ok)
    G=sp.csr_matrix((vals,(rows,cols)),shape=(S,S)); G=G-sp.diags(np.asarray(G.sum(1)).ravel())
    A=G.T.tolil(); A[0,:]=np.ones(S); b=np.zeros(S); b[0]=1
    p=spla.spsolve(A.tocsc(),b); tail=p.reshape(n,Nmax+1)[:,-k:].sum()
    return float(p@np.tile(I,n))/k, tail
n=int(sys.argv[1]); trials=int(sys.argv[2]); rng=np.random.default_rng(int(sys.argv[3])); tlim=float(sys.argv[4])
k=10; cs=np.exp(np.linspace(np.log(0.03),np.log(30),25)); t0=time.time(); best=[]; done=0
for t in range(trials):
    if time.time()-t0>tlim: break
    R=np.exp(rng.normal(0,2,(n,n))); 
    if t%2==0:  # push towards a directed cycle (most non-reversible)
        for i in range(n): R[i,(i+1)%n]*=50
    np.fill_diagonal(R,0); Q=R/np.max(R.sum(1)); f=rng.uniform(0,1,n); f[rng.integers(n)]=0 if t%3==0 else f[0]
    pi=np.linalg.lstsq(np.vstack([(Q-np.diag(Q.sum(1))).T,np.ones(n)]),np.r_[np.zeros(n),1],rcond=None)[0]
    Qg=Q.copy(); a=pi@f
    for rho_peak in (0.3,0.6,0.9):     # v2: PEAK load eps*max f = rho_peak < 1 (no locally unstable states)
        eps=rho_peak/max(f); ws=[];tails=[]
        for c in cs:
            Nmax=int(k*(12/(1-rho_peak)+20))
            while True:            # v2: grow truncation until the top-k mass is negligible
                w,tl=w_of(Qg,f,c,eps,k,Nmax)
                if tl<1e-13: break
                Nmax*=2
            ws.append(w); tails.append(tl)
        rho=rho_peak
        ws=np.array(ws); rel=np.max((ws-np.minimum.accumulate(ws))/ws)
        best.append((rel,t,rho)); done+=1
        if rel>1e-9: print("RISE",t,rho,rel,max(tails),json.dumps({"Q":Q.tolist(),"f":f.tolist()}),flush=True)
best.sort(reverse=True)
print(json.dumps({"n":n,"cases":done,"max_rel_rise":best[0][0] if best else None,"top":best[:3],"secs":round(time.time()-t0)}))
