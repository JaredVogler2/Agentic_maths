import sys, time
from quick_cpsat import solve
for n in [int(v) for v in sys.argv[2].split(',')]:
    t=time.time(); st,sol=solve(n,3,2,float(sys.argv[1]),4)
    print(n,st,round(time.time()-t,1),sorted(sol,key=lambda c:c[0]) if sol else '',flush=True)
