import json, numpy as np
from slp import optimise, pair_list
d=[json.loads(l) for l in open('sweep_1.jsonl') if json.loads(l)['case']==57][0]
r,s=d['r'],d['s']; c=d['best']['comp']; R=np.array([1.0]*c[0]+[r]*c[1]+[s]*c[2])
B=np.array(d['best']['cfg']['B']); F=np.array(d['best']['cfg']['F'])
dens,B,F,it=optimise(R,0,init=(B,F),maxit=2000)
print('polished density %.12f deltaT %.12f diff %.3e'%(dens,d['deltaT'],dens-d['deltaT']))
I,J,KK=pair_list(B,F,R,0.2)
g=F[J]-F[I]+KK; dd=g@B.T; dist=np.sqrt((dd*dd).sum(1)); gap=dist-(R[I]+R[J])
con=[(int(i),int(j),tuple(k),float(x)) for i,j,k,x in zip(I,J,KK,gap) if x<1e-6]
print('contacts',len(con),'(triangulated would need 3N =',3*len(R),')')
for x in sorted(gap)[:22]: print('%.2e'%x, end=' ')
print(); print('B',B.tolist()); print('F',F.tolist()); print('R',R.tolist())
