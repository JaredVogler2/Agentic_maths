#!/usr/bin/env python3
"""Select fibres with rank proven = 1 by ellrank but no generator found (from fib_results.txt) -> heegner_list.gp."""
import re
L=[]
for l in open('fib_results.txt'):
    m=re.match(r'(E\d) (?:c|x)=(-?\d+) .*?=\[(-?\d+), (-?\d+), (-?\d+), (\d+),',l)
    eq,c,c2,rlo,rhi,rk=m.groups()
    if int(rlo)==1 and int(rhi)==1 and int(rk)==0: L.append((eq,int(c)))
print(len(L), {e:sum(1 for x in L if x[0]==e) for e in ('E1','E3','E5','E2')})
open('heegner_list.gp','w').write('HL=['+','.join(f'["{e}",{c}]' for e,c in L)+'];\n')
