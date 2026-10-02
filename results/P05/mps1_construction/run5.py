import sys, json
from coarse3 import solve
for K in map(int,sys.argv[2:]):
    st,p,n=solve(K,float(sys.argv[1]),workers=4,use_tr=False,use_as=False)
    print(json.dumps({'K':K,'status':st,'ngadgets':n,'plan':p}),flush=True)
