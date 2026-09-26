import re,html
from fractions import Fraction as F
from math import isqrt
from itertools import combinations
t=open('ratio.html',encoding='latin-1').read()
s=html.unescape(re.sub(r'<[^>]+>',' ',t)); s=re.sub(r'\s+',' ',s)
i=s.find('In 2016, Gibbs [ 349 ]'); j=s.find('Herrmann, Pethoe',i)
seg=s[i:j]
def issq(q):
    q=F(q)
    if q<0: return False
    n,d=q.numerator,q.denominator
    return isqrt(n)**2==n and isqrt(d)**2==d
def num(x): return F(x.replace(' ',''))
pat=re.compile(r'\{([^{}]*)\}\s*can be extended with\s*([-\d/ ]+?)\s*or\s*([-\d/ ]+?)\s*[;.,]')
res=[]
for m in pat.finditer(seg):
    Q=[num(x) for x in m.group(1).split(',')]
    e1,e2=num(m.group(2)),num(m.group(3))
    S=Q+[e1,e2]
    ok=sum(issq(a*b+1) for a,b in combinations(S,2))
    fails=[(str(a),str(b)) for a,b in combinations(S,2) if not issq(a*b+1)]
    res.append((len(set(S)),ok,fails, all(x>0 for x in S)))
print('parsed quintuple-with-two-extensions statements:',len(res))
for k,r in enumerate(res,1): print(k,'distinct',r[0],'squares',r[1],'/21','fail',r[2],'allpos' if r[3] else '')
# the quadruple with three sextuple extensions
q=[F(11825,2016),F(51200,693),F(9163,92160),F(497,990)]
ext=[(F(10989,280),F(551,3080)),(F(10989,280),F(19035,9856)),(F(551,3080),F(17577,1760))]
allx=sorted(set(x for p in ext for x in p))
S8=q+allx
print('DKP quadruple: union size',len(S8),'squares',sum(issq(a*b+1) for a,b in combinations(S8,2)),'/',len(S8)*(len(S8)-1)//2)
for p in ext: 
    S=q+list(p); print(' sextuple ok:',all(issq(a*b+1) for a,b in combinations(S,2)))
sev=0
for extra in combinations(allx,3):
    S=q+list(extra); c=sum(issq(a*b+1) for a,b in combinations(S,2)); print(' 7-subset',[str(x) for x in extra],c,'/21')
