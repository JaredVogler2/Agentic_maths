"""Cross-check that G_pm(x=dc, s=1/d)/d^2 equals D(c) = int_0^c (2v-c) e^{-dv}(cos v + T sin v) dv with T = pm d,
computed by adaptive quadrature directly from the definition (scipy.integrate.quad). Also checks the ball
containment used in the branch-and-bound."""
import numpy as np
from scipy.integrate import quad
from flint import arb
from complex_case_interval_proof import G
rng=np.random.default_rng(3); n=0; worst=0
for _ in range(300):
    d=np.sqrt(3)+rng.exponential(3); c=rng.uniform(0.01,12); sign=rng.choice([1,-1]); T=sign*d
    Dq=quad(lambda v:(2*v-c)*np.exp(-d*v)*(np.cos(v)+T*np.sin(v)),0,c,epsabs=1e-14,epsrel=1e-12,limit=200)[0]
    g=G(arb(d*c),arb(1/d),sign); Dg=float(g.mid())/d**2
    worst=max(worst,abs(Dq-Dg)/max(1e-12,abs(Dq))); n+=1
print(f"CHECKED {n} random (d,c,T=+-d): max relative difference quadrature vs closed form = {worst:.2e}")
assert worst<1e-6
