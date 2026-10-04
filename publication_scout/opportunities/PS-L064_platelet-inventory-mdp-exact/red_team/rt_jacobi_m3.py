"""Replica of S2 m=3 Jacobi VI stop rule (tol 0.1). S2 returns the PREVIOUS iterate V at break."""
import json, numpy as np, pandas as pd, sys
import rt_solver as R
from rt_run_cfg import C, L3
rs = pd.read_csv(sys.argv[1] + '/data/Figure 6/LBA_InfoRelaxRandHorizonLength_4000rep_v2.csv')
print(rs.columns.tolist()); 
out=[]
for cs in C:
    for pl in L3:
        M = R.build(3, cs[0], cs[3], pl); x0 = M['xidx'][(0, 0)]
        V = np.zeros((7, M['nX']))
        while True:
            newV, _, _ = R.bellman(M, V)
            if np.abs(newV - V).max() < 0.1: break
            V = newV
        out.append((cs, pl, float(V[0, x0]), float(newV[0, x0])))
json.dump(out, open('rt_jacobi_m3.json', 'w'))
