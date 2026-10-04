"""Baseline: reproduce Shmalo (arXiv:2609.25084v1) Section 3 numbers.
(1) exact-rational re-check of the stated fractions (Lemma 3.2, eq. (3.9), (3.11), (4.6), Thm 5.1);
(2) the closed form G(d) (3.5) at d* = tan(pi/64)+1/2048 (mpmath 40 digits);
(3) the same gap computed from the 64x64 generator Q_{64,1/2048} and g_64 by our spectral A-coefficient code
    (float64), i.e. (A_1(3pi)-A_1(2pi)) must equal G(d*) [eq. (3.4): A_1 = 2 + I_d/2]."""
from fractions import Fraction as Fr
import numpy as np, mpmath as mp, sys
sys.path.insert(0,'../A1_lighttraffic_search')
from cycle_scan import modes, Acurve
n=0
assert Fr(363599,115776720)-Fr(1,320)==Fr(7187,463106880); n+=1
assert Fr(-1,720)+Fr(399*400,720*401**2)*Fr(23,7)==Fr(363599,115776720); n+=1
assert Fr(1,320)-Fr(1,60000)-Fr(30001,21000000)==Fr(5879,3500000); n+=1
assert Fr(5879,3500000)-Fr(1,600)==Fr(137,10500000); n+=1
assert Fr(1,320)-Fr(121,2100000)-Fr(1,40000)-Fr(1,1500)==Fr(1663,700000); n+=1
assert Fr(1,40)-Fr(1,96)-Fr(1,60000)-Fr(30001,21000000)==Fr(275899,21000000); n+=1
assert Fr(1,20)-Fr(10192775,205273088)-Fr(1,100000)==Fr(215083341,641478400000); n+=1
print(f"(1) {n} stated rational identities re-checked exactly")
mp.mp.dps=40
d=mp.tan(mp.pi/64)+mp.mpf(1)/2048
G=-d/(12*mp.pi*(1+d**2))+(1-d**2)/(72*mp.pi**2*(1+d**2)**2)*(-5+4*mp.e**(-3*mp.pi*d)+9*mp.e**(-2*mp.pi*d))
print("(2) d* =",mp.nstr(d,15)," < 10192775/205273088 =",mp.nstr(mp.mpf(10192775)/205273088,15), d<mp.mpf(10192775)/205273088)
print("    G(d*) =",mp.nstr(G,15)," > 1/320 =",1/320, G>mp.mpf(1)/320)
m=64; P=np.roll(np.eye(m),1,axis=1); Q=(P-np.eye(m))/np.sin(2*np.pi/m)+(1/2048)*(np.ones((m,m))/m-np.eye(m))
f=2+np.cos(2*np.pi*np.arange(m)/m+np.pi/(2*m))
lam,beta,a,v=modes(Q,f); A=Acurve(lam,beta,np.array([2*np.pi,3*np.pi]))
print("(3) A_1(3pi)-A_1(2pi) from 64x64 generator =",A[1]-A[0],"  closed form G(d*) =",float(G),"  |diff| =",abs(A[1]-A[0]-float(G)))
assert abs(A[1]-A[0]-float(G))<1e-10
print("CHECKED: 7 rational identities, 1 closed-form value, 1 matrix-vs-closed-form comparison")
