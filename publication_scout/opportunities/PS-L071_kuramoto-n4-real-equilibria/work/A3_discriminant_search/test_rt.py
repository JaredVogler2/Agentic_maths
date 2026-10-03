import sys, time, numpy as np
sys.path.insert(0,'..'); import kt
rng=np.random.default_rng(1)
p=rng.normal(size=9)*np.r_[np.ones(6)*8,np.ones(3)*2]; Z=kt.solve_all(p,rng)
t0=time.time(); n=0; f=0
for i in range(2000):
    q=p+0.05*np.linalg.norm(p[:6])*rng.normal(size=9)/3
    Zq=kt.retrack(Z,p,q,rng)
    n+=1
    if Zq is None: f+=1; continue
    p,Z=q,Zq
print('retrack %.0f/s fails %d'%(n/(time.time()-t0),f))
