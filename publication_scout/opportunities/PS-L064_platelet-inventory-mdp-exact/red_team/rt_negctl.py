"""Negative controls: mutated models must FAIL to reproduce published numbers (m=3, setting [10,1,20,5],[1,.5,-.4,-.8])."""
import json, numpy as np, pandas as pd, sys
import rt_solver as R
from rt_run import simulate, myopic_policy  # noqa (rt_run guarded below)
REPO = sys.argv[1]
f6 = pd.read_csv(REPO + '/data/Figure 6/LBA_InfoRelaxRandHorizonLength_4000rep_v2.csv')
f4 = pd.read_csv(REPO + '/data/Figure 4/ADPerformanceOptGap_Myopic_Exact.csv')
cs = [10, 1, 20, 5]; pl = [1, 0.5, -0.4, -0.8]
pub_opt = f6[(f6.Cost == str(cs)) & (f6.Endogeneity == str(pl))].Optimal.iloc[0]
pub_my = f4[(f4.CS == str(cs)) & (f4['Endog.'] == str(pl)) & (f4.Iteration == 0)].Cost.iloc[0] / 0.95
for mut in [None, 'no_hold_expiring', 'shelf_reversed', 'demand_shift']:
    M = R.build(3, cs[0], cs[3], pl, mutation=mut); x0 = M['xidx'][(0, 0)]
    V = np.zeros((7, M['nX']))
    while True:
        newV, _, _ = R.bellman(M, V)
        if np.abs(newV - V).max() < 0.1: break
        V = newV
    my = simulate(M, myopic_policy(M), pl, cs)[0]
    print(json.dumps(dict(mutation=mut, jacobi_minus_fig6=float(V[0, x0] - pub_opt), myopic_minus_pub=my - pub_my)))
