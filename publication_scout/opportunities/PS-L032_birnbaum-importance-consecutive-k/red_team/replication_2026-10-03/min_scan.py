# Minimality scan for k=3,4 (reading F: 2i<=n; reading C: i<=ceil(n/2)), all i, all t>=2 with tk+1<i.
# Uses the run-length DP from dp_count.py (my own code). Reports first n with a violation (I(i)<=I(tk+1)).
from dp_count import BI
import math
for k in (3,4):
  for rd in ('F','C'):
    first=None; pairs=0
    for n in range(2*k+1, 90):
        imax = n//2 if rd=='F' else math.ceil(n/2)
        b={x:BI(n,k,x) for x in range(1,imax+1)}
        viol=[]
        for t in range(2,n):
            j=t*k+1
            if j>=imax: break
            for i in range(j+1,imax+1):
                pairs+=1
                if b[i]<=b[j]: viol.append((i,j,t,b[i]-b[j]))
        if viol and first is None:
            first=(n,viol); 
        if first: break
    print(f'k={k} reading {rd}: pairs checked={pairs} first n={first[0]} violations={first[1]}')
# boundary/negative controls for claim instance
print('n=71 k=3, I(35) vs I(34):', BI(71,3,35)-BI(71,3,34), ' (n=71 F-reading i<=35)')
print('n=72 k=3, I(36)-I(34):', BI(72,3,36)-BI(72,3,34), ' I(35)-I(34):', BI(72,3,35)-BI(72,3,34), ' I(36)-I(31):',BI(72,3,36)-BI(72,3,31))
print('symmetry check I(i)=I(n+1-i):', BI(72,3,36)==BI(72,3,37), BI(72,3,34)==BI(72,3,39))
