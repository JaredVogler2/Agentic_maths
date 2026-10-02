import sys, json
from coarse3 import solve
SH=[((0,'hi'),(0,'mid'),(1,'hi')), ((0,'lo'),(1,'lo'),(1,'mid'))]
for K in map(int,sys.argv[2:]):
    st,p,n=solve(K,float(sys.argv[1]),workers=4,azas=False,shapes=SH,use_tr=False)
    print(json.dumps({'K':K,'status':st,'ngadgets':n,'plan':p}),flush=True)
