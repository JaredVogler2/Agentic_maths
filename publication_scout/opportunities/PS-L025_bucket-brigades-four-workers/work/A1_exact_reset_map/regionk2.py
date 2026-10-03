import sys
from fractions import Fraction as Fr
from cyc import float_period, certify_cycle
bbe=[10,20345,24,7,7,7,25,65,18761,211,15,19,323]+[4]*25+[155,95,2919,495,156,17,17,628,142,13,13,13,13,13,35,22,31]+[9]*18+[32,23,60,544,14,14,14,14,14,14,14,75,33,19,19,19]
inits=[(0.0,0.0),(1/3,2/3),(0.5,0.5),(0.1,0.9)]
match=0
for k,t in enumerate(range(12,101)):
    r=(Fr(t,10),Fr(3,4),Fr(1))
    per=[]; cert=[]
    for s in inits:
        p,s0=float_period(s,r,burn=50000,pmax=60000)
        per.append(p)
        if p is not None and p<=400:
            c=certify_cycle(s0,p,r); cert.append(None if c is None else (c['ok'], round(c.get('rho',-1),6)))
    ok=bbe[k] in per; match+=ok
    print(f"r1={t/10:.1f} BBE={bbe[k]} ours={per} cert={cert} {'MATCH' if ok else ''}",flush=True)
print('matches',match,'of',len(bbe))
