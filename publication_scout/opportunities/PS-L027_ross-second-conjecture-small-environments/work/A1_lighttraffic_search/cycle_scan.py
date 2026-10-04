"""Float scan: pure cycle Q=(P-I)+eta(Pi-I) (unit forward rate), f_j=2+cos(2 pi j/m + pi/(2m)).
Second-order coefficient A_B(c)=b1[a^2 b2/2 + sum_j beta_j khat(-lambda_j c)], khat(z)=(b1 z-1+Bhat(z))/z^2.
Service: deterministic (Bhat=e^{-z}) or Erlang-k mean 1 (Bhat=(1+z/k)^{-k})."""
import numpy as np
def modes(Q,f):
    n=len(Q); A=np.vstack([Q.T,np.ones(n)]); b=np.zeros(n+1); b[-1]=1
    pi=np.linalg.lstsq(A,b,rcond=None)[0]; a=pi@f; g=f-a
    lam,V=np.linalg.eig(Q); Vi=np.linalg.inv(V); beta=((pi*g)@V)*(Vi@g)
    keep=np.abs(lam)>1e-10; return lam[keep],beta[keep],a,pi@(g*g)
def Acurve(lam,beta,cs,k=None):
    out=[]
    for c in cs:
        z=-lam*c; Bh=np.exp(-z) if k is None else (1+z/k)**(-k)
        out.append((beta*(z-1+Bh)/z**2).sum().real)
    return np.array(out)
def cyc(m,eta):
    P=np.roll(np.eye(m),1,axis=1); Q=(P-np.eye(m))+eta*(np.ones((m,m))/m-np.eye(m))
    f=2+np.cos(2*np.pi*np.arange(m)/m+np.pi/(2*m)); return Q,f
if __name__=="__main__":
    cs=np.linspace(0.05,40,40000)
    for m in [20,22,23,24,25,26,28,30,32,40,48,64]:
        lam,beta,a,v=modes(*cyc(m,0.0))
        row=[]
        for k in [None,1000,400,200,100]:
            A=Acurve(lam,beta,cs,k); rm=np.minimum.accumulate(A); i=np.argmax(A-rm)
            j=np.argmin(A[:i+1]) if i>0 else 0
            row.append("%s:%.2e(c1=%.3f,c2=%.3f)"%('det' if k is None else k,(A-rm)[i],cs[j],cs[i]))
        print(m," ".join(row),flush=True)
