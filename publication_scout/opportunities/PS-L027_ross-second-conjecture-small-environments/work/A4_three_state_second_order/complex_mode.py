"""3-state environments, complex-pair case: K(t) = e^{-d t}(cos t + T sin t), t>=0 (alpha normalised to 1, time scaled
so Im = 1). Dmitriev-Dynkin/Karpelevich sector for 3x3 generators gives d >= sqrt(3) (UNVERIFIED_FROM_MEMORY; checked
numerically below on random generators). Bochner: S(w) >= 0 for all w gives an interval of admissible T.
Second-order monotonicity <=> D(c) = int_0^c (2v-c) K(v) dv <= 0 for all c>0 (Shmalo Prop. 7.3).
Here: (i) sympy numerator of S, admissible T-range per d; (ii) dense float scan of max_c D(c) over d in [sqrt3, 60],
T in admissible range; (iii) random 3x3 generators: max Im/|Re| over nonreal eigenvalues vs 1/sqrt(3)."""
import sympy as sp, numpy as np
w,d,T=sp.symbols('w d T',real=True)
S=(d-T*(w-1))/(d**2+(w-1)**2)+(d+T*(w+1))/(d**2+(w+1)**2)
N=sp.expand(sp.cancel(sp.together(S)*(d**2+(w-1)**2)*(d**2+(w+1)**2)))
print("numerator of S(w):",sp.collect(N,w))
# admissible T: N(w)>=0 for all w (N is quadratic in w^2? check degree)
print("degree in w:",sp.Poly(N,w).degree())
def Trange(dv):
    Ts=np.linspace(-3,3,6001); ws=np.linspace(-200,200,40001); ok=[]
    f=sp.lambdify((w,T),N.subs(d,dv),'numpy')
    for t in Ts:
        if f(ws,t).min()>=-1e-12: ok.append(t)
    return min(ok),max(ok)
def Dmax(dv,t,cs):
    z=-dv+1j; beta=1-1j*t
    J=cs*(np.exp(z*cs)+1)/z-2*(np.exp(z*cs)-1)/z**2
    return (beta*J).real.max()
cs=np.concatenate([np.linspace(1e-4,10,20001),np.linspace(10,400,20001)])
worst=-np.inf
for dv in np.concatenate([np.linspace(np.sqrt(3),5,40),np.linspace(5,60,23)]):
    lo,hi=Trange(dv)
    for t in np.linspace(lo,hi,41):
        m=Dmax(dv,t,cs); worst=max(worst,m)
print("max over scanned (d,T,c) of D(c) [must be <= 0]:",worst)
rng=np.random.default_rng(0); mx=0; cnt=0
for _ in range(200000):
    R=np.exp(rng.normal(0,3,(3,3))); np.fill_diagonal(R,0); Q=R-np.diag(R.sum(1)); ev=np.linalg.eigvals(Q)
    for l in ev:
        if abs(l.imag)>1e-12: mx=max(mx,abs(l.imag)/abs(l.real)); cnt+=1
print(f"random 3x3 generators: {cnt} nonreal eigenvalues, max Im/|Re| = {mx:.6f} vs 1/sqrt3 = {1/np.sqrt(3):.6f}")
