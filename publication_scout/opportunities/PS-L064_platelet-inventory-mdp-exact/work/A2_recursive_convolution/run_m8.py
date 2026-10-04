"""m = 8 exact VI (authors' code model: post-order stock <= 20; m = 8 ADP.py uses the same order-up-to-20 rule)
for published Figure EC.1 settings, plus a replica of the authors' m = 8 simulation estimator
(ExpCost with replication=100, seeds 5/6) applied to the exact optimal policy -> paired (CRN) comparison with the
published Myopic (iteration 0) and ADP cost estimates.
Usage: python3 run_m8.py REPO [max_settings]; appends to m8_results.jsonl (checkpointing)."""
import ast, json, os, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'A1_exact_vi'))
from platelet_rec import PlateletRec, solve, x_index, codes
from replica import sim_authors

REPO = sys.argv[1]; MAXS = int(sys.argv[2]) if len(sys.argv) > 2 else 99
OUT = 'm8_results.jsonl'
d = pd.read_csv(f"{REPO}/data/Figure EC.1/ADPerf_m8_RelGap.csv")
keys = d[['CS', 'Endog.']].drop_duplicates().values.tolist()
# order: exogenous first (cheap), then baseline endogenous
keys.sort(key=lambda k: (ast.literal_eval(k[1])[7] != 0.0, ast.literal_eval(k[1])[7] != -0.03, k[0]))
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        r = json.loads(line); done.add((str(r['cost']), str(r['logit'])))
n = 0
for cs_s, pl_s in keys:
    if n >= MAXS:
        break
    cs = ast.literal_eval(cs_s); pl = ast.literal_eval(pl_s)
    if (str(cs), str(pl)) in done:
        continue
    t0 = time.time()
    M = PlateletRec(8, pl[:7], pl[7:], cs)
    M.xcode = codes(M.X)
    r = solve(M, tol=1e-6)
    i0 = x_index(M, [0] * 7)
    sim_opt = sim_authors(M, r['pol'], replication=100)
    g = d[(d.CS == cs_s) & (d['Endog.'] == pl_s)].sort_values('Iteration')
    rec = dict(m=8, cost=cs, logit=pl, n_states=int(7 * M.nx), n_post_order=int(M.nu), weeks=r['weeks'],
               vstar_lo=float(r['lo0'][i0]), vstar_hi=float(r['hi0'][i0]), sim_replica_opt_100rep=sim_opt,
               pub_it0_cost=float(g.Cost.iloc[0]), pub_best_cost=float(g.Cost.min()),
               pub_best_iter=int(g.Iteration.iloc[int(np.argmin(g.Cost.values))]), pub_final_cost=float(g.Cost.iloc[-1]),
               seconds=time.time() - t0)
    with open(OUT, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps(rec), flush=True)
    n += 1
print('checked', sum(1 for _ in open(OUT)), 'settings')
