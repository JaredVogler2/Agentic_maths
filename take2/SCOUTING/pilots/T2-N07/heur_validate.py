#!/usr/bin/env python3
"""Calibrate the heuristic N(B) ~ S*c_inf*log B on the same family yz(y+z) = x^3+x^2+3x+c0 (c0 != -1),
where solutions exist: compare predicted and actual ORDERED solution counts in the box max(|x|,|y|,|z|) <= B."""
import re, math
from heur_density import count_mod_yz, singular_series, c_inf_yz
ci,_ = c_inf_yz(1)
bad = {2: 7, 3: 5, 5: 3, 7: 3}
rows=[]; tot_pred={}; tot_act={}
for line in open('heur_validate_direct.txt'):
    c0 = int(line.split(' : ')[0])
    sols = [tuple(map(int,t)) for t in re.findall(r'\[(-?\d+), (-?\d+), (-?\d+)\]', line)]
    S,_ = singular_series(lambda m: count_mod_yz((1,1,3,c0), m), 600, bad)
    out=[]
    for B in (10**2, 10**3, 10**4):
        act = sum((1 if y==z else 2) for (x,y,z) in sols if max(abs(x),abs(y),abs(z))<=B)
        pred = S*ci*math.log(B)
        out.append(f'B=1e{int(math.log10(B))}: actual {act:4d} vs pred {pred:6.1f}')
        tot_pred[B]=tot_pred.get(B,0)+pred; tot_act[B]=tot_act.get(B,0)+act
    print(f'c0={c0:3d} S={S:.4f} rate={S*ci:.3f} | ' + ' | '.join(out))
print('TOTAL over the 10 equations: ' + ' | '.join(f'B={B}: actual {tot_act[B]} vs predicted {tot_pred[B]:.1f} (ratio {tot_act[B]/tot_pred[B]:.2f})' for B in sorted(tot_act)))
print('increments 1e3->1e4 (tests the log-B slope): actual', tot_act[10**4]-tot_act[10**3], 'predicted', round(tot_pred[10**4]-tot_pred[10**3],1))
