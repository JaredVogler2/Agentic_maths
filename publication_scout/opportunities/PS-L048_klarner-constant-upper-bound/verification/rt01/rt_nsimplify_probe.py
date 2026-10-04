"""RT01 probe: does discovery check_cert.py's ev() (sympy nsimplify) return the exact value? Compare to exact Fractions."""
import json, sympy as sp
from fractions import Fraction as Fr
from rt_threshold import R_phi, K
cert=json.load(open('../../work/A1_initial_terms/cert_N18_B4.4980.json'))
z=Fr(*cert['zeta']); v={k:Fr(*cert['values'][k]) for k in K}
ex=R_phi(v,z)
zeta=sp.Symbol('zeta'); S={k:sp.Symbol(k) for k in K}
loc=dict(S); loc['zeta']=zeta
EQS={'C':'zeta + zeta*E','P':'E*H + Q*D + X*R + V*Y + U*Y*Z','U':'D*H + S*D + Y*R + W*Y + U*Z**2','Q':'zeta*G + zeta*(G*E) + zeta**2*(U + T*G + R*U)'}
n=0; diff=0
for k,e in EQS.items():
    expr=sp.sympify(e,locals=loc)
    exact_sub=expr.subs({**{S[j]:sp.Rational(v[j].numerator,v[j].denominator) for j in K}, zeta:sp.Rational(z.numerator,z.denominator)})
    ns=sp.nsimplify(exact_sub)
    n+=1
    same=(ns==exact_sub)
    d=abs(float(sp.Rational(exact_sub)-sp.Rational(str(ns)))) if ns.is_Rational else float('nan')
    print(k,"nsimplify exact?",same," |diff|=",d," ns=",str(ns)[:60])
    assert sp.Rational(exact_sub)==sp.Rational(ex[k].numerator,ex[k].denominator)
print("probed",n,"RHS values")
