"""m = 3 reproduction: exact V*(0,0) for the 36 published settings vs the authors' data
(Figure 6 'Optimal' column and Figure 4 'Optimal' column)."""
import ast, json, sys, time
import numpy as np, pandas as pd
from platelet_mdp import PlateletMDP, solve, finite_horizon, rounding_margin
from replica import jacobi_vi_authors, sim_authors

REPO = sys.argv[1]
f6 = pd.read_csv(f"{REPO}/data/Figure 6/LBA_InfoRelaxRandHorizonLength_4000rep_v2.csv")
f4 = pd.read_csv(f"{REPO}/data/Figure 4/ADPerformanceOptGap_Myopic_Exact.csv")
f4 = f4[f4.Iteration == 0]
rows = []
t0 = time.time()
for _, r in f6.iterrows():
    cs = ast.literal_eval(r.Cost); pl = ast.literal_eval(r.Endogeneity)
    M = PlateletMDP(3, pl[:2], pl[2:], cs)
    sol = solve(M)
    lo, hi = sol['lo0'][0], sol['hi0'][0]
    marg = rounding_margin(M, sol['hi0'].max())
    fh = finite_horizon(M, 100)[0]
    fh_pol = finite_horizon(M, 100, sol['pol'])[0]
    Vj, pj = jacobi_vi_authors(M)
    simm, simh = sim_authors(M, pj)
    g4 = f4[(f4.CS == r.Cost) & (f4['Endog.'] == r.Endogeneity)]
    rows.append(dict(cost=cs, logit=pl, exact_lo=lo, exact_hi=hi, margin=marg, fh100_opt=fh,
                     fh100_infpol=fh_pol, jacobi_replica=Vj[0][0], fig6_optimal=r.Optimal,
                     fig6_LB=r.InfoRelax, fig6_LB_low=r.Low, fig6_LB_high=r.High,
                     sim_replica_mean=simm, sim_replica_hw=simh,
                     fig4_optimal=float(g4.Optimal.iloc[0]) if len(g4) else None,
                     fig4_myopic_it0=float(g4.Cost.iloc[0]) if len(g4) else None,
                     n_states=int(M.nx * 7), weeks=sol['weeks']))
    print(json.dumps(rows[-1]), flush=True)
print('checked', len(rows), 'settings', time.time() - t0, 's')
pd.DataFrame(rows).to_csv('m3_results.csv', index=False)
