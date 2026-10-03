# count stoichiometric orbit->species assignments (ignoring closeness) for a group at g=8, composition Mg8 Al16 O32
import numpy as np, spglib, sys
from collections import Counter
g=8; SG=int(sys.argv[1]); need=tuple(map(int, sys.argv[2].split(',')))
hall=[h for h in range(1,531) if spglib.get_spacegroup_type(h).number==SG][0]
sym=spglib.get_symmetry_from_database(hall); N=g**3
pts=np.array([(i,j,k) for i in range(g) for j in range(g) for k in range(g)]); lab=-np.ones(N,int); n=0
for p0 in range(N):
    if lab[p0]>=0: continue
    st=[p0]; lab[p0]=n
    while st:
        p=st.pop()
        for r,t in zip(sym['rotations'],sym['translations']):
            y=np.round(r@pts[p]+t*g).astype(int)%g; q=(y[0]*g+y[1])*g+y[2]
            if lab[q]<0: lab[q]=n; st.append(q)
    n+=1
sizes=Counter(lab); dp=Counter({(0,)*len(need):1})
for o in range(n):
    s=sizes[o]; nd=Counter()
    for c,v in dp.items():
        nd[c]+=v
        for k in range(len(need)):
            c2=list(c); c2[k]+=s
            if c2[k]<=need[k]: nd[tuple(c2)]+=v
    dp=nd
print('group',SG,'orbits',n,'assignments ignoring closeness:',dp[need])
