from construct import *
from solve_ti import solve_ti
import sys,time
n=int(sys.argv[1]); F=[(i,i+1) for i in range(1,n)]
D,Gm=graph_delta(n,F); jobs,p=build_instance(n,D); cl,b=claimed_opt(n,D,p)
t=time.time(); r=solve_ti(jobs,p['P'],time_limit=float(sys.argv[2]))
print(n,r['status'],r.get('obj'),r.get('bound'),'claimed',cl,r['nvars'],r['grid'],round(time.time()-t,1))
if 'start' in r: print('checker',cost(jobs,p['P'],r['start']))
