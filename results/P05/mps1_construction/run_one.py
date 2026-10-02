import sys, json
from coarse2 import solve

K = int(sys.argv[1]); tl = float(sys.argv[2]); w = int(sys.argv[3])
st, plan, ng = solve(K, tl, workers=w)
print(json.dumps({'K': K, 'status': st, 'ngadgets': ng, 'plan': plan}), flush=True)
