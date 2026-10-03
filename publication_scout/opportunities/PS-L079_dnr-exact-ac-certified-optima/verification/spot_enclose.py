"""Rigorous enclosure (certify.existence) vs Part-L lower bound for given open sets; LB must be <= enclosure upper.
Usage: python3 spot_enclose.py <case.m> 'a,b,c,d,e' ['...']"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, '..', 'work', 'A1_enum33'))
from certify import load, lower_bound, existence, A
from bfs import setup, bfs
d = load(sys.argv[1]); m = len(d['branches']); kW = A(d['baseMVA'] * 1000)
R = [A(b[2]) for b in d['branches']]; X = [A(b[3]) for b in d['branches']]
P = [A(x) for x in d['Pd']]; Q = [A(x) for x in d['Qd']]
n_, S_, Z_, E_ = setup(d); n = 0
for arg in sys.argv[2:]:
    opens = [int(t) for t in arg.split(',')]; s = set(o - 1 for o in opens); closed = [k for k in range(m) if k not in s]
    _, _, _, it, V = bfs(n_, S_, Z_, E_, closed, maxit=5000)
    ok, loss, vmin = existence(d, closed, V)
    st, lb, _ = lower_bound(d, R, X, P, Q, closed, iters=3000)
    n += 1
    if ok:
        print(opens, 'enclosure kW [%s, %s]' % ((loss*kW).lower().str(15, radius=False), (loss*kW).upper().str(15, radius=False)),
              'LB kW', (lb*kW).lower().str(15, radius=False), 'LB<=UB' if (lb*kW).lower() <= (loss*kW).upper() else 'LB>UB !!')
    else:
        print(opens, 'existence box not contained (bfs iters %d)' % it, 'LB kW', (lb*kW).lower().str(15, radius=False))
print('configurations checked', n)
