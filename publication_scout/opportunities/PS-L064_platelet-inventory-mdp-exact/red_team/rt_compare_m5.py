"""Compare red-team m=5 sample with research claims (m5_results.jsonl) and the published Figure 7 CSV.
Gap definitions (own): ADP(best) CRN gap = (min_i pub Cost_i - opt_sim)/opt_sim; Myopic CRN gap = (pub it0 - opt_sim)/opt_sim;
LB looseness = (V* - LB)/V*."""
import json, sys, pandas as pd
REPO = sys.argv[1]
f = pd.read_csv(REPO + '/data/Figure 7/ADPerf_ExcMyp_m5_LB_Rep4000.csv')
rs = {(str(r['cost']), str(r['logit'])): r for r in map(json.loads, open('../work/A1_exact_vi/m5_results.jsonl'))}
for r in map(json.loads, open('rt_results_m5.jsonl')):
    k = (str(r['cost']), str(r['logit'])); d = f[(f.CS == k[0]) & (f['Endog.'] == k[1])].sort_values('Iteration')
    LB = d.LB.iloc[0]; best = d.Cost.min(); it0 = d.Cost.iloc[0]; opt = r['opt_sim'][0]; ref = rs[k]
    print(json.dumps(dict(cost=r['cost'], logit=r['logit'][-4:] if r['logit'][0] == 1.9 else 'exo-emp',
        dV_vs_research=r['V00'] - (ref['vstar_lo'] + ref['vstar_hi']) / 2, cert=r['cert'],
        myopic_sim_minus_pub_it0=r['myopic_sim'][0] - it0, opt_sim_minus_research=opt - ref['sim_replica_opt'][0],
        LB_below_V=bool(LB < r['V00']), LB_loose_pct=round((r['V00'] - LB) / r['V00'] * 100, 3),
        ADPbest_gap_pct=round((best - opt) / opt * 100, 3), best_iter=int(d.Iteration.iloc[d.Cost.values.argmin()]),
        myopic_crn_gap_pct=round((it0 - opt) / opt * 100, 3), pub_ADP_vs_LB_pct=round((best - LB) / LB * 100, 3))))
