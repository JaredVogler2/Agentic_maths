import random, time, sys
from fractions import Fraction as Fr
from bb import *
bbe=[10,20345,24,7,7,7,25,65,18761,211,15,19,323]+[4]*25+[155,95,2919,495,156,17,17,628,142,13,13,13,13,13,35,22,31]+[9]*18+[32,23,60,544,14,14,14,14,14,14,14,75,33,19,19,19]
inits=[(Fr(0),Fr(0)),(Fr(1,3),Fr(2,3)),(Fr(1,2),Fr(1,2)),(Fr(0),Fr(1)),(Fr(1,7),Fr(5,7))]
match=0; tot=0
for k,t in enumerate(range(12,101)):
    r=(Fr(t,10),Fr(3,4),Fr(1))
    per=[]
    for s in inits:
        res=orbit_class(s,r,max_iter=60000)
        per.append(res.get('period',res['kind'][:4]) if res['kind']=='cycle' else res['kind'][:5])
    ok=bbe[k] in per
    match+=ok; tot+=1
    print(f"r1={t/10:.1f} BBE={bbe[k]} ours={per} {'MATCH' if ok else ''}",flush=True)
print('matches',match,'of',tot)
