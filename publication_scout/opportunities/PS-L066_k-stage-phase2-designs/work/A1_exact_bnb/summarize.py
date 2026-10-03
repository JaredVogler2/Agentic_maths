#!/usr/bin/env python3
"""Summarise results_<cls>.jsonl against the published PSO designs (markdown table to stdout)."""
import json, os, sys
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
cls = sys.argv[1] if len(sys.argv) > 1 else 'C'
rows = [json.loads(l) for l in open(os.path.join(here, f'results_{cls}.jsonl'))]
print(f"| K | p0 | p1 | alpha | beta | type | status | certified design(s) | N | EN0 (exact, 4 dp) | published PSO design | pub N | pub EN0 | EN gap | N searched |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
nbetter = 0; nsame = 0; nsameEN_difdesign = 0
for r in rows:
    gap = r['pub_EN'] - r['EN']
    same = r['pub_design'].replace(' ', '') in [d.replace(' ', '') for d in r['designs']]
    if gap > 1e-9 or (r['type'] == 'minimax' and r['N'] < r['pub_N']):
        nbetter += 1; flag = '**better**'
    elif same:
        nsame += 1; flag = 'same'
    else:
        nsameEN_difdesign += 1; flag = 'tie'
    print(f"| {r['K']} | {r['p0']} | {r['p1']} | {r['alpha']} | {r['beta']} | {r['type']} | {r['status']} | "
          f"{'; '.join(r['designs'])} | {r['N']} | {r['EN']:.4f} | {r['pub_design']} | {r['pub_N']} | {r['pub_EN']:.4f} | "
          f"{gap:.4f} {flag} | {r['Nmax_searched']} |")
print()
print(f"rows: {len(rows)}; published design certified optimal (identical): {nsame}; "
      f"tie in EN with a different design: {nsameEN_difdesign}; strictly improvable: {nbetter}")
assert all(r['status'] == 'certified' for r in rows)
