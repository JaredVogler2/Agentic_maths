"""Negative controls for certify.py: each must FAIL to certify.
 NC1: existence box centred at the true solution shifted by 1e-6 p.u. (box radius 1e-9) must not be contained.
 NC2: use the runner-up's rigorous upper bound as the threshold U: the true optimum tree must then NOT be excluded,
      i.e. the procedure cannot certify the runner-up.
 NC3: perturbed data (bus-30 Qd 600 -> 60 kVAr): float ranking changes the loss values; the certificate for the
      original numbers must not transfer (the winner's enclosure must move by > 1 kW).
 NC4: a non-tree open set (5 branches whose closure leaves a loop) must be rejected by the radiality check."""
import sys, os
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', 'work', 'A1_enum33'))
from certify import load, lower_bound, existence, A, tree_struct
from bfs import setup, bfs
case = sys.argv[1]; d = load(case); m = len(d['branches']); kW = A(d['baseMVA'] * 1000)
R = [A(b[2]) for b in d['branches']]; X = [A(b[3]) for b in d['branches']]
P = [A(x) for x in d['Pd']]; Q = [A(x) for x in d['Qd']]
n_, S_, Z_, E_ = setup(d)
cl = lambda opens: [k for k in range(m) if k not in set(o - 1 for o in opens)]
win = [7, 9, 14, 32, 37]; ru = [7, 9, 14, 28, 32]; passed = 0
_, _, _, _, V = bfs(n_, S_, Z_, E_, cl(win))
ok, _, _ = existence(d, cl(win), [v + 1e-6 for v in V]); print('NC1 shifted box contained?', ok, '-> PASS' if not ok else '-> FAIL'); passed += (not ok)
_, _, _, _, V2 = bfs(n_, S_, Z_, E_, cl(ru)); ok2, loss2, _ = existence(d, cl(ru), V2)
st, lb, _ = lower_bound(d, R, X, P, Q, cl(win), stop_above=loss2.upper())
print('NC2 optimum tree vs runner-up threshold:', st, '-> PASS' if st == 'BOUND' else '-> FAIL'); passed += (st == 'BOUND')
d3 = load(case); d3['Qd'] = list(d3['Qd']); d3['Qd'][29] = Fr(60, 1000) / d3['baseMVA']
n3, S3, Z3, E3 = setup(d3); _, _, _, _, V3 = bfs(n3, S3, Z3, E3, cl(win)); ok3, loss3, _ = existence(d3, cl(win), V3)
_, _, _, _, V = bfs(n_, S_, Z_, E_, cl(win)); _, loss, _ = existence(d, cl(win), V)
moved = abs(float((loss3 * kW).mid()) - float((loss * kW).mid())); print('NC3 enclosure moved by %.3f kW' % moved, '-> PASS' if moved > 1 else '-> FAIL'); passed += (moved > 1)
try:
    tree_struct(d['n'], E_, cl([1, 2, 3, 4, 5])); print('NC4 non-spanning set accepted -> FAIL')
except AssertionError:
    print('NC4 non-spanning set rejected -> PASS'); passed += 1
print('negative controls run 4, passed', passed)
