"""Single damped mode K(t)=Re(e^{-i phi} e^{(-d+i)t}) = e^{-dt}cos(t-phi), t>=0 (even extension).
PD (Bochner) check on a frequency grid; second-order rise of A_1(c)=int_0^1(1-u)K(cu)du over c. float exploration."""
import numpy as np
c=np.linspace(0.005,300,300001)
w=np.linspace(-60,60,240001)
def rise(d,phi):
    beta=np.exp(-1j*phi); z=c*(d-1j)   # int_0^1 (1-u) e^{-z u} du = (z-1+e^{-z})/z^2 ; K uses conj convention
    I=(beta*(z-1+np.exp(-z))/z**2).real
    return np.max(I-np.minimum.accumulate(I))
def pd(d,phi):
    beta=np.exp(-1j*phi)
    # spectral density of even extension: 2 Re int_0^inf K(t) cos(wt) dt ; K = Re(beta e^{(-d+i)t})
    S=(beta/(d-1j-1j*w)+beta/(d-1j+1j*w)).real
    return S.min()>=-1e-12
res=[]
for phi in np.linspace(-np.pi/2,np.pi/2,61):
    lo,hi=0.0,3.0
    if not pd(1e-3+0,phi) : pass
    for _ in range(30):
        m=(lo+hi)/2
        ok = pd(m,phi) and rise(m,phi)>1e-13
        if ok: lo=m
        else: hi=m
    res.append((phi,lo,pd(max(lo,1e-6),phi)))
for r in res: print("phi %.4f  d*~%.5f"%(r[0],r[1]))
