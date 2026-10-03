import random
from fractions import Fraction as Fr
from collections import Counter
from bb import *
from cyc import classify
random.seed(2)
def rs(n,den=997): return tuple(sorted(Fr(random.randint(0,den),den) for _ in range(n-1)))
for name,r in [('Region2 r=(1/2,2,1)',(Fr(1,2),Fr(2),Fr(1))),('Region2 r=(1/3,3,1)',(Fr(1,3),Fr(3),Fr(1))),('Region2 boundary-ish r=(1/2,3/2,1)',(Fr(1,2),Fr(3,2),Fr(1)))]:
    C=Counter()
    for _ in range(200):
        c=classify(rs(3),r)
        C[(c['kind'],c.get('period'),tuple(c['cycle']) if c.get('period',9)<=2 else None, round(c.get('rho',0),4))]+=1
    print(name,'r1/(r1+1)=',r[0]/(r[0]+1))
    for k,v in C.most_common(): print('  ',v,k)
# Region k ray r2=3/4, r1=1.2..10.0 step .1 ; BBE99 list
bbe=[10,20345,24,7,7,7,25,65,18761,211,15,19,323]+[4]*25+[155,95,2919,495,156,17,17,628,142,13,13,13,13,13,35,22,31]+[9]*18+[32,23,60,544,14,14,14,14,14,14,14,75,33,19,19,19]
print(len(bbe), 'BBE values for', len(range(12,101)),'r1 values')
