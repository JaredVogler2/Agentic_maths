"""RT01: re-check Bui's printed certificates (4.63 with 6 types; 4.5238 with 17 types) in exact arithmetic, own transcription."""
from fractions import Fraction as Fr
from rt_threshold import R_phi
n=0;f=0
x=Fr(100,463); e,F,g,h,l,m=Fr(34,67),Fr(139,103),Fr(67,82),Fr(101,155),Fr(95,126),Fr(106,177)
conds=[e>=x+x*F, F>=x+x*F+x*g+x*g*l+g*h, g>=x+x*F+x*g+x*g*l, h>=x+2*x*g+x*e*l, l>=x+x*F+x*h+x*g*m, m>=x+x*g+x*h+x*e*m]
n+=len(conds); f+=conds.count(False)
z=Fr(10000,45238)
v=dict(C=Fr(871,2500),D=Fr(2157,5000),E=Fr(2879,5000),F=Fr(1003,625),G=Fr(4757,5000),H=Fr(1851,2500),P=Fr(3267,5000),
 Q=Fr(939,2500),R=Fr(599,2500),S=Fr(309,1000),T=Fr(727,2500),U=Fr(633,1250),V=Fr(621,5000),W=Fr(509,5000),X=Fr(833,5000),Y=Fr(689,5000),Z=Fr(567,5000))
ph=R_phi(v,z)
for k in v:
    n+=1
    if v[k]<ph[k]: f+=1; print("fail",k,float(v[k]-ph[k]))
print("checked %d certificate conditions, %d failures"%(n,f)); assert n==23 and f==0
