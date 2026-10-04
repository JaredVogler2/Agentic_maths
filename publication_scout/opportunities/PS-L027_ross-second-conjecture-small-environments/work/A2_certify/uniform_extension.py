"""Extend the m=24 deterministic-service certificate to continuous service B ~ Unif[1-h,1+h], h=1/200,
using Shmalo Lemma 3.3: |Delta_B - Delta_1| <= L_C Var(B)/2, where C(t)=E[F(0)F(t)] lies in
[a^2 - Var f, a^2 + Var f] (Cauchy-Schwarz), so L_C = 2 Var f. Then Cor 2.4 with b1=1, b2=1+h^2/3. Exact rationals."""
import json, re, sys
from fractions import Fraction as Fr
txt=open(sys.argv[1]).read(); cert=json.loads(txt[txt.index('{'):txt.rindex('}')+1])
m=cert["m"]; f=[Fr(x) for x in cert["f"]]; assert len(f)==m==24
a=sum(f)/m; var=sum((x-a)**2 for x in f)/m; LC=2*var
h=Fr(1,200); VarB=h*h/3; b1=Fr(1); b2=1+VarB
D=Fr(cert["Delta_lower_rational"]); DB=D-LC*VarB/2
print("Var f =",float(var)," L_C =",float(LC)," loss =",float(LC*VarB/2)," Delta_unif lower =",float(DB))
assert DB>0
M=max(f); eps=Fr(1); e=0
while not (eps*M*b1<1 and eps*M**3*b1**2*b2/(2*(1-eps*M*b1)) < DB/2): eps/=2; e+=1
gap=eps**2*(DB-eps*M**3*b1**2*b2/(2*(1-eps*M*b1))); assert gap>0
print(f"CHECKED: uniform[199/200,201/200] service: w(152/5)-w(29) > 0 for all 0<eps<=2^-{e}; gap at 2^-{e} >= {float(gap):.4e}")
