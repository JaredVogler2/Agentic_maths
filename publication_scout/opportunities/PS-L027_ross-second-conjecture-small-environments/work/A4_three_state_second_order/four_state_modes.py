"""Exploration toward n = 4 (second order): K(t) = e^{-dt}(cos t + T sin t) + A e^{-g t}, d >= 1 (4-state sector
|Im|/|Re| <= 1, UNVERIFIED_FROM_MEMORY), A real (either sign), g > 0, total Bochner positivity on a frequency grid.
Maximise max_c D(c)/K(0) by random search + Nelder-Mead. parameters clipped: d in [1,1+e^4], |T|<=60, |A|<=50, g in [e^-6,e^6]; float64 exploration only (not realisability-checked)."""
import numpy as np, scipy.optimize as so
cs=np.concatenate([np.linspace(1e-3,20,4000),np.linspace(20,300,2000)]); ws=np.concatenate([np.linspace(0,50,5001),np.logspace(np.log10(50),4,300)])
def unpack(p): return 1+np.exp(np.clip(p[0],-8,4)), float(np.clip(p[1],-60,60)), float(np.clip(p[2],-50,50)), np.exp(np.clip(p[3],-6,6))
def Dmax(p):
    d,T,A,g=unpack(p); z=-d+1j; beta=1-1j*T
    S=((beta/(d-1j+1j*ws)+np.conj(beta)/(d+1j+1j*ws)).real + 2*A*g/(g*g+ws*ws))
    if S.min()< -1e-12 or 1+A<=1e-9: return 1.0
    J=cs*(np.exp(z*cs)+1)/z-2*(np.exp(z*cs)-1)/z**2
    L=lambda y: 2-y-(2+y)*np.exp(-y)
    D=(beta*J).real + A*L(g*cs)/g**2
    if not np.isfinite(D).all(): return 1.0
    return -D.max()/(1+A)
rng=np.random.default_rng(0); best=(1,None)
for t in range(300):
    p0=np.array([rng.normal(-1,1.5),rng.normal(0,2),rng.normal(0,1),rng.normal(0,1.5)])
    r=so.minimize(Dmax,p0,method='Nelder-Mead',options={'maxiter':3000,'xatol':1e-10,'fatol':1e-14})
    if r.fun<best[0]: best=(r.fun,r.x)
print("best max_c D/K(0) over 300 restarts:",-best[0],"params (d,T,A,g):",unpack(best[1]))
