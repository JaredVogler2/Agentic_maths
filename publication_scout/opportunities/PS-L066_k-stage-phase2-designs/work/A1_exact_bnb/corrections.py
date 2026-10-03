#!/usr/bin/env python3
"""List every Table S1/S2 entry for which the certified class-C design is strictly better than the
published PSO design (optimal: smaller exact EN0; minimax: smaller N_K, or equal N_K and smaller EN0),
with exact values, as a markdown table; plus counts.  Reads results_C.jsonl and timeouts_C.jsonl."""
import json, os, sys
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '../../verification'))
from exact_eval import eval_dp, parse
rows = [json.loads(l) for l in open(os.path.join(here, 'results_C.jsonl'))]
tmo = [json.loads(l) for l in open(os.path.join(here, 'timeouts_C.jsonl'))]
done = {(r['K'], r['p0'], r['alpha'], r['beta'], r['type']) for r in rows}
tmo_open = [t for t in tmo if tuple(t['key']) not in done]
better, same, tie = [], [], []
for r in rows:
    pubd = parse(r['pub_design']); best = parse(r['designs'][0])
    ap, ep = eval_dp(pubd, r['p0']), None
    enp = ap['EN']; enb = F(r['EN_exact'])
    Np, Nb = pubd[-1][1], best[-1][1]
    if r['type'] == 'optimal':
        imp = enb < enp
    else:
        imp = Nb < Np or (Nb == Np and enb < enp)
    if imp:
        better.append((r, enp, enb, Np, Nb))
    elif r['pub_design'].replace(' ', '') in [d.replace(' ', '') for d in r['designs']]:
        same.append(r)
    else:
        tie.append(r)
print(f"rows certified: {len(rows)}; not certified (timeout): {len(tmo_open)} {[t['key'] for t in tmo_open]}")
print(f"published design is a certified optimum: {len(same)}; equal EN, different design: {len(tie)}; "
      f"strictly improvable: {len(better)}")
print()
print("| K | p0 | p1 | alpha | beta | type | published PSO design | N | EN0 (pub) | certified design | N | EN0 (cert) | EN0 saving | alpha | power |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r, enp, enb, Np, Nb in sorted(better, key=lambda x: (x[0]['K'], x[0]['type'], float(x[0]['p0']), x[0]['alpha'], x[0]['beta'])):
    print(f"| {r['K']} | {r['p0']} | {r['p1']} | {r['alpha']} | {r['beta']} | {r['type']} | {r['pub_design']} | {Np} | "
          f"{float(enp):.4f} | {'; '.join(r['designs'])} | {Nb} | {float(enb):.4f} | {float(enp - enb):.4f} | "
          f"{r['alpha_exact'][0]:.5f} | {r['power_exact'][0]:.5f} |")
