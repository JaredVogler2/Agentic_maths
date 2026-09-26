import re,html
from fractions import Fraction as F
from itertools import combinations
exec(open('zen_check.py').read().split("print('rows parsed'")[0])  # reuse parsing (defines sext)
from collections import defaultdict
q5=defaultdict(list)
for idx,S in sext:
    for Q in combinations(sorted(S),5):
        q5[Q].append([x for x in S if x not in Q][0])
zen=set()
for Q,L in q5.items():
    if len(L)>=2:
        for e1,e2 in combinations(L,2): zen.add(frozenset(list(Q)+[e1,e2]))
t=open('ratio.html',encoding='latin-1').read()
s=html.unescape(re.sub(r'<[^>]+>',' ',t)); s=re.sub(r'\s+',' ',s)
i=s.find('In 2016, Gibbs [ 349 ]'); j=s.find('Herrmann, Pethoe',i); seg=s[i:j]
pat=re.compile(r'\{([^{}]*)\}\s*can be extended with\s*([-\d/ ]+?)\s*or\s*([-\d/ ]+?)\s*[;.,]')
rat=set()
for m in pat.finditer(seg):
    Q=[F(x.replace(' ','')) for x in m.group(1).split(',')]
    rat.add(frozenset(Q+[F(m.group(2).replace(' ','')),F(m.group(3).replace(' ',''))]))
def canon(S):
    a=tuple(sorted(S)); b=tuple(sorted(-x for x in S)); return min(a,b)
Z={canon(S) for S in zen}; Rr={canon(S) for S in rat}
print('ratio.html sets',len(rat),'zenodo sets',len(zen),'| up to global sign: ratio',len(Rr),'zenodo',len(Z),'overlap',len(Z&Rr),'union',len(Z|Rr))
q=[F(11825,2016),F(51200,693),F(9163,92160),F(497,990)]
extra=[canon(q+[F(10989,280),F(551,3080),F(19035,9856)]), canon(q+[F(10989,280),F(551,3080),F(17577,1760)])]
print('DKP-quadruple 20/21 sets already in union:',[e in (Z|Rr) for e in extra], ' new union size:',len(Z|Rr|set(extra)))
from itertools import permutations
allsets=Z|Rr|set(extra)
hits=0
for S in allsets:
    for T in combinations(S,3):
        if any((1+B*C)**2==B*C*(A-B)*(A-C) for A,B,C in permutations(T)): hits+=1
print('order-4 sub-triples among the', len(allsets), 'almost-septuples (35 triples each):', hits)
