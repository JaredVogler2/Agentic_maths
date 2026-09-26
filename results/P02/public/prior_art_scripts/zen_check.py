import re
from fractions import Fraction as F
from math import isqrt
from itertools import combinations, permutations
def issq(q):
    if q<0: return False
    return isqrt(q.numerator)**2==q.numerator and isqrt(q.denominator)**2==q.denominator
txt=open('zen_sext.txt').read()
rows=re.findall(r'^\((\d+)\)\s*\[([^\]]+)\]',txt,re.M)
sext=[]
bad=0
for idx,body in rows:
    S=[F(x.strip()) for x in body.split(',')]
    ok=len(S)==6 and len(set(S))==6 and all(issq(a*b+1) for a,b in combinations(S,2))
    if not ok: bad+=1
    sext.append((int(idx),S))
print('rows parsed',len(sext),'invalid',bad)
# pairs sharing a quintuple
from collections import defaultdict
q5=defaultdict(list)
for idx,S in sext:
    for Q in combinations(sorted(S),5):
        extra=[x for x in S if x not in Q][0]
        q5[Q].append((idx,extra))
pairs=[]
for Q,L in q5.items():
    if len(L)>=2:
        for (i1,e1),(i2,e2) in combinations(L,2):
            pairs.append((Q,i1,i2,e1,e2))
print('quintuples with >=2 sextuple extensions:',sum(1 for L in q5.values() if len(L)>=2),' extension pairs:',len(pairs))
dist={}
allpos=0; sept=0
for Q,i1,i2,e1,e2 in pairs:
    S7=list(Q)+[e1,e2]
    c=sum(issq(a*b+1) for a,b in combinations(S7,2))
    dist[c]=dist.get(c,0)+1
    if all(x>0 for x in S7) or all(x<0 for x in S7): allpos+=1
print('squares distribution for these 7-sets:',dist,' same-sign sets:',allpos)
# order-4 R condition on all embedded triples
trip=set()
for idx,S in sext:
    for T in combinations(sorted(S),3): trip.add(T)
o4=[T for T in trip if any((1+B*C)**2==B*C*(A-B)*(A-C) for A,B,C in permutations(T))]
print('distinct embedded triples:',len(trip),' with R of order 4:',len(o4))
