"""Negative controls for the incumbent verifier and the exact LB certificate (case14_ieee__sad).
NC1: tighten every angle-difference limit to 8.5 deg (incumbent was built for 8.6098 deg): verifier must FAIL.
NC2: tighten every voltage upper limit to 1.04 p.u.: verifier must FAIL.
NC3: perturb the SDP equality multipliers by 1% random noise: the exact LB must stay valid (<= verified UB)
     and drop (it is still a valid Lagrangian bound, just weaker).
"""
import json, copy
from fractions import Fraction as Fr
import numpy as np
from mpc import load
import incumbent as INC
import sdp_lb as S

D = '../data/pglib_opf_case14_ieee__sad.m'
d = load(D); lb = json.load(open('lb_case14_ieee__sad.json'))
V0 = np.array(lb['V_sdp_re']) + 1j * np.array(lb['V_sdp_im'])
sol = INC.local_solve(d, V0, np.array(lb['pg_sdp']), np.array(lb['qg_sdp']))
base = INC.verify(d, sol)
print('baseline: checks %d, failed %s' % (base['n_checks'], base['failed']))
d1 = copy.deepcopy(d)
for l in d1['branch']:
    l['angmax'] = Fr(85, 10); l['angmin'] = Fr(-85, 10)
r1 = INC.verify(d1, sol)
print('NC1 (angle limit 8.5 deg): checks %d, failed %d -> %s' % (r1['n_checks'], len(r1['failed']), 'PASS (detected)' if r1['failed'] else 'CONTROL FAILED'))
d2 = copy.deepcopy(d)
for b in d2['bus']:
    b['Vmax'] = Fr(104, 100)
r2 = INC.verify(d2, sol)
print('NC2 (Vmax 1.04): checks %d, failed %d -> %s' % (r2['n_checks'], len(r2['failed']), 'PASS (detected)' if r2['failed'] else 'CONTROL FAILED'))
m = S.build(d)
prob, X, pg, qg, ce, ci, cs, dt = S.solve_sdp(d, m)
rng = np.random.default_rng(1)
y = [S.rat(c.dual_value * (1 + 0.01 * rng.standard_normal())) for c in ce]
mu = [max(Fr(0), S.rat(c.dual_value)) for c in ci]
us = []
for c in cs:
    dv = c.dual_value
    xv = np.asarray(dv[1]).ravel() if isinstance(dv, (list, tuple)) else np.asarray(dv).ravel()[1:]
    us.append((S.rat(-xv[0]), S.rat(-xv[1])))
LBp, info = S.certify(d, m, y, mu, us)
UB = base['cost_hi']
print('NC3 perturbed multipliers: exact LB %.6f (unperturbed %.6f), UB %.6f -> %s' %
      (float(LBp), lb['exact_LB_float'], UB, 'PASS (valid and weaker)' if float(LBp) <= UB and float(LBp) < lb['exact_LB_float'] else 'CHECK'))
