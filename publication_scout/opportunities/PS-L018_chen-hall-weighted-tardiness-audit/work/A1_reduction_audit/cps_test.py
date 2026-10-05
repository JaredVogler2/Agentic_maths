from construct import *
from solve_cpsat import solve
import time,sys
n=int(sys.argv[1]); F=[(i,i+1) for i in range(1,n)]
D,Gm=graph_delta(n,F); jobs,p=build_instance(n,D)
cl,best=claimed_opt(n,D,p)
# hint: best canonical
bx=None
for mask in range(1<<n):
    x=[(mask>>i)&1 for i in range(n)]
    st=canonical_schedule(n,x,jobs,p); c=cost(jobs,p['P'],st)
    if bx is None or c<bx[0]: bx=(c,st)
print('best canonical',bx[0],'claimed',cl)
t=time.time(); r=solve(jobs,p['P'],ub=p['K'],time_limit=float(sys.argv[2]),hint=bx[1])
print(n,r['status'],r.get('obj'),r.get('bound'),round(time.time()-t,1))
