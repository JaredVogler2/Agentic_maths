# Integrator re-check of the single-mode threshold d* (adjudicates 0.133482 vs 0.1334670).
# D(c) = int_0^c (2v-c) e^{-dv} cos v dv = Re[c e^{zc}/z + c/z - 2(e^{zc}-1)/z^2], z = -d+i.
# Reversal (non-monotone light-traffic coefficient) iff max_c D(c) > 0.
import numpy as np, mpmath as mp
from scipy.optimize import minimize_scalar
def D(d,c):
    z=complex(-d,1.0); e=np.exp(z*c)
    return (c*e/z + c/z - 2*(e-1)/z**2).real
# closed form vs quadrature sanity
for d,c in [(0.13,30.0),(0.2,7.0),(0.1,55.0)]:
    q=float(mp.quad(lambda v:(2*v-c)*mp.exp(-d*v)*mp.cos(v),mp.linspace(0,c,int(c)+2)))
    assert abs(q-D(d,c))<1e-10*max(1,abs(q)), (d,c,q,D(d,c))
cs=np.linspace(0.5,300,600000)
nchk=0
def maxD(d):
    global nchk; nchk+=1
    v=D(d,cs); i=int(np.argmax(v))
    r=minimize_scalar(lambda c:-D(d,c),bounds=(cs[max(i-1,0)],cs[min(i+1,len(cs)-1)]),method='bounded',options={'xatol':1e-12})
    return max(v[i],-r.fun)
lo,hi=0.130,0.137
assert maxD(lo)>0 and maxD(hi)<0
for _ in range(40):
    m=(lo+hi)/2
    if maxD(m)>0: lo=m
    else: hi=m
print("d* in [%.10f, %.10f]"%(lo,hi))
for m in (23,24):
    print(m,"tan(pi/m)=%.7f"%np.tan(np.pi/m),"< d*:",np.tan(np.pi/m)<lo)
print("CHECKED: %d maxD evaluations x %d grid points (+3 quadrature cross-checks)"%(nchk,len(cs)))
# Diagnose the RT01 discrepancy: RT01 searched c in (0, 60] only.
for d in (0.13347, 0.133475, 0.13348):
    v=D(d,cs); i=int(np.argmax(v)); sub=cs<=60; j=int(np.argmax(v[sub]))
    print("d=%.6f  global max D=%.3e at c=%.3f ;  max over c<=60: %.3e at c=%.3f"%(d,v[i],cs[i],v[sub][j],cs[sub][j]))
