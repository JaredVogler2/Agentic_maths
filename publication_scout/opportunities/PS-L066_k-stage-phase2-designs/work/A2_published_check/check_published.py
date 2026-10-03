#!/usr/bin/env python3
"""Exact check of every transcribed PSO design: alpha, power, EN0 (DP) and the
increment constraint 0 <= R_k - R_{k-1} <= n_k of the source's parameterisation."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../../verification'))
from exact_eval import eval_dp, parse
from fractions import Fraction as F
D = json.load(open(os.path.join(here, 'published_designs.json')))
rows = []
for d in D:
    des = parse(d['design'])
    a = eval_dp(des, d['p0']); b = eval_dp(des, d['p1'])
    al, pw, en = a['rej'], b['rej'], a['EN']
    okA = al <= F(d['alpha']); okP = pw >= 1 - F(d['beta'])
    prevR = prevN = 0; inc_ok = True
    for R, N in des:
        if not (0 <= R - prevR <= N - prevN): inc_ok = False
        prevR, prevN = R, N
    d.update(alpha_exact=float(al), power_exact=float(pw), EN_exact=float(en), alpha_ok=okA, power_ok=okP,
             EN_matches_pub=abs(float(en) - float(d['EN_pub'])) < 0.01, inc_ok=inc_ok, Nmax=des[-1][1])
    rows.append(d)
json.dump(rows, open(os.path.join(here, 'published_checked.json'), 'w'), indent=1)
bad = [r for r in rows if not (r['alpha_ok'] and r['power_ok'])]
mis = [r for r in rows if not r['EN_matches_pub']]
print("checked", len(rows), "designs; infeasible:", len(bad), "; EN mismatch vs table:", len(mis))
for r in bad + mis:
    print(r['table'], r['K'], r['p0'], r['p1'], r['alpha'], r['beta'], r['type'], r['design'], 'alpha=%.5f power=%.5f EN=%.4f pubEN=%s' % (r['alpha_exact'], r['power_exact'], r['EN_exact'], r['EN_pub']), 'aok', r['alpha_ok'], 'pok', r['power_ok'])
assert len(rows) == 112
