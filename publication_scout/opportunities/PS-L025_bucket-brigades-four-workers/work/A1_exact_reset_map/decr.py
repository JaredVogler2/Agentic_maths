"""Decreasing speeds v1>v2>...>vn: exact rational iteration; does the orbit reach the standard
n-cycle in finitely many resets?  (exact detection)."""
import random, sys
from fractions import Fraction as Fr
from collections import Counter
from bb import orbit_class
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 5)
n=int(sys.argv[1])
def std_cycle(n):
    z=tuple(Fr(0) for _ in range(n-1)); return z
C=Counter(); bad=[]
for t in range(int(sys.argv[3]) if len(sys.argv)>3 else 200):
    den=random.choice([10,20,7,13])
    sp=sorted({Fr(random.randint(den+1,4*den),den) for _ in range(n-1)},reverse=True)
    if len(sp)<n-1: continue
    r=tuple(sp)+(Fr(1),)
    for _ in range(10):
        s=tuple(sorted(Fr(random.randint(0,999),999) for _ in range(n-1)))
        res=orbit_class(s,r,max_iter=5000)
        if res['kind']=='cycle':
            isstd = res['period']==n and std_cycle(n) in res['cycle']
            key=('std' if isstd else 'other', res['period'])
            if not isstd: bad.append((r,s,res['period'],res['cycle'][:3]))
        else: key=(res['kind'],); bad.append((r,s,res['kind']))
        C[key]+=1
print('n',n,dict(C))
for b in bad[:15]: print(b)
