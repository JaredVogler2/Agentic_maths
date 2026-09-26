import sys
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool, CNF
L=int(sys.argv[1]); out=sys.argv[2]
divs=[d for d in range(3,L+1) if L%d==0]
pool=IDPool(); cnf=CNF()
var=lambda d,r: pool.id(('x',d,r))
for d in divs: var(d,0)
for d in divs:
    for r in range(d): var(d,r)
for d in divs:
    cnf.extend(CardEnc.atmost(lits=[var(d,r) for r in range(d)],bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
for x in range(L): cnf.append([var(d,x%d) for d in divs])
cnf.append([var(L,0)])
cnf.to_file(out)
print(L, len(divs), round(sum(1/d for d in divs),4), pool.top, len(cnf.clauses))
