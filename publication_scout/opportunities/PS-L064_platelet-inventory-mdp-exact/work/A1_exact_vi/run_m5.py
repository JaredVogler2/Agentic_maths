"""m = 5: exact optimal values for the 36 published settings (Figure 7 / Table 3 of arXiv:2307.09395v2),
exact evaluation of the Myopic policy (ADP iteration 0), and replicas of the authors' simulation
estimator (same seeds -> common random numbers with the published ADP cost estimates).
Writes one JSON line per setting to m5_results.jsonl (checkpointing)."""
import ast, json, os, sys, time
import numpy as np, pandas as pd
from platelet_mdp import PlateletMDP, solve, finite_horizon, evaluate_policy, rounding_margin
from replica import sim_authors

REPO = sys.argv[1]
OUT = 'm5_results.jsonl'
f7 = pd.read_csv(f"{REPO}/data/Figure 7/ADPerf_ExcMyp_m5_LB_Rep4000.csv")
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        r = json.loads(line); done.add((str(r['cost']), str(r['logit'])))
keys = f7[['CS', 'Endog.']].drop_duplicates().values.tolist()
for cs_s, pl_s in keys:
    cs = ast.literal_eval(cs_s); pl = ast.literal_eval(pl_s)
    if (str(cs), str(pl)) in done:
        continue
    t0 = time.time()
    g = f7[(f7.CS == cs_s) & (f7['Endog.'] == pl_s)].sort_values('Iteration')
    M = PlateletMDP(5, pl[:4], pl[4:], cs)
    sol = solve(M)
    marg = rounding_margin(M, sol['hi0'].max())
    fh_opt = finite_horizon(M, 100)[0]
    # myopic policy = argmin of expected one-period cost (authors: b = 0 -> Vhat = 0), ties -> smallest z
    myo = [M.stage_myopic(t).argmin(1) for t in range(7)]
    my_lo, my_hi, _ = evaluate_policy(M, myo)
    fh_myo = finite_horizon(M, 100, myo)[0]
    sim_myo = sim_authors(M, myo)
    sim_opt = sim_authors(M, sol['pol'])
    rec = dict(cost=cs, logit=pl, n_states=int(7 * M.nx), n_pairs_per_day=int(M.npairs),
               vstar_lo=float(sol['lo0'][0]), vstar_hi=float(sol['hi0'][0]), margin=float(marg),
               weeks=sol['weeks'], fh100_opt=float(fh_opt),
               myopic_inf_lo=float(my_lo[0]), myopic_inf_hi=float(my_hi[0]), myopic_fh100=float(fh_myo),
               sim_replica_myopic=sim_myo, sim_replica_opt=sim_opt,
               pub_it0_cost=float(g.Cost.iloc[0]), pub_it0_low=float(g.Low.iloc[0]), pub_it0_high=float(g.High.iloc[0]),
               pub_final_cost=float(g.Cost.iloc[-1]), pub_final_low=float(g.Low.iloc[-1]), pub_final_high=float(g.High.iloc[-1]),
               pub_best_cost=float(g.Cost.min()), pub_best_iter=int(g.Iteration.iloc[int(np.argmin(g.Cost.values))]),
               pub_LB=float(g.LB.iloc[0]), pub_LB_low=float(g.LBLow.iloc[0]), pub_LB_high=float(g.LBHigh.iloc[0]),
               seconds=time.time() - t0)
    with open(OUT, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
n = sum(1 for _ in open(OUT))
print('checked', n, 'settings')
