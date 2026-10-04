"""Summaries of m5_results.jsonl.
Gaps:
  * true gap of a published policy estimate = (published sim cost - sim replica of the exact optimal policy with the
    SAME random numbers) / (sim replica of optimal)  [paired, CRN; both are 1000-rep x 100-period estimates]
  * exact myopic gap = (exact 100-period myopic cost - exact 100-period optimal cost) / exact optimal (no noise)
  * IR LB gap = (V*(0,0) - published LB estimate) / V*(0,0)
  * published Table 3 metric = (published policy cost - published LB) / published LB, with ADP = last iteration (10)
"""
import json, numpy as np, pandas as pd
rows = [json.loads(l) for l in open('m5_results.jsonl')]
d = pd.DataFrame(rows)
print('settings checked:', len(d))
d['kappa'] = d.cost.apply(lambda c: c[0]); d['theta'] = d.cost.apply(lambda c: c[3])
d['scen'] = d.logit.apply(lambda l: 'exo-emp' if l[0] == 1.6 else ('exo-base' if l[4] == 0 else 'endo%s' % l[4:]))
d['simopt'] = d.sim_replica_opt.apply(lambda v: v[0]); d['simmyo'] = d.sim_replica_myopic.apply(lambda v: v[0])
d['myo_replica_exact_match'] = (d.simmyo - d.pub_it0_cost).abs()
d['gap_myo_exact'] = (d.myopic_fh100 - d.fh100_opt) / d.fh100_opt * 100
d['gap_myo_crn'] = (d.pub_it0_cost - d.simopt) / d.simopt * 100
d['gap_adp_final_crn'] = (d.pub_final_cost - d.simopt) / d.simopt * 100
d['gap_adp_best_crn'] = (d.pub_best_cost - d.simopt) / d.simopt * 100
d['gap_LB'] = (d.vstar_lo - d.pub_LB) / d.vstar_lo * 100
d['pub_gap_adp_vs_LB'] = (d.pub_final_cost - d.pub_LB) / d.pub_LB * 100
d['pub_gap_myo_vs_LB'] = (d.pub_it0_cost - d.pub_LB) / d.pub_LB * 100
d['LB_above_Vstar'] = d.pub_LB > d.vstar_hi
d['LBlow_above_Vstar'] = d.pub_LB_low > d.vstar_hi
d['adp_worse_than_myopic'] = d.pub_final_cost > d.pub_it0_cost
print('max |sim replica myopic - published iteration-0 cost| =', d.myo_replica_exact_match.max())
print('max certified bound width on V*(0,0):', (d.vstar_hi - d.vstar_lo).max(), ' max rounding margin:', d.margin.max())
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
cols = ['kappa', 'theta', 'scen', 'vstar_lo', 'fh100_opt', 'simopt', 'pub_it0_cost', 'pub_final_cost', 'pub_LB',
        'gap_myo_exact', 'gap_myo_crn', 'gap_adp_final_crn', 'gap_LB', 'pub_gap_adp_vs_LB']
print(d[cols].round(2).to_string())
for k in [10, 100]:
    s = d[d.kappa == k]
    print(f'\nkappa={k}: n={len(s)}')
    for c in ['pub_gap_myo_vs_LB', 'pub_gap_adp_vs_LB', 'gap_myo_exact', 'gap_myo_crn', 'gap_adp_final_crn', 'gap_adp_best_crn', 'gap_LB']:
        print(f'  {c:20s} min {s[c].min():7.2f} mean {s[c].mean():7.2f} max {s[c].max():7.2f} sd {s[c].std():6.2f}')
print('\nLB estimate above certified V* upper bound:', int(d.LB_above_Vstar.sum()), '; LB 95% lower end above V*:', int(d.LBlow_above_Vstar.sum()))
print('final ADP estimate worse than myopic estimate:', int(d.adp_worse_than_myopic.sum()), 'of', len(d))
print('ADP final CRN gap > 5%:', int((d.gap_adp_final_crn > 5).sum()), '; worst', d.gap_adp_final_crn.max())
d.drop(columns=['sim_replica_opt', 'sim_replica_myopic']).to_csv('m5_summary.csv', index=False)
