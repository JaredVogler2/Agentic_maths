import sys, time, pickle
sys.setrecursionlimit(10000)
from phylo import all_shapes
nmax=int(sys.argv[1]); t=time.time()
S=all_shapes(nmax)
for n in sorted(S): print(n, len(S[n]))
pickle.dump(S, open(f'shapes_upto{nmax}.pkl','wb'))
print('time',round(time.time()-t,1))
