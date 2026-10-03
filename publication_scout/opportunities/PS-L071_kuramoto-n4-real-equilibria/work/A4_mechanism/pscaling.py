"""Exact check of the predicted P-scaling regimes on the family beta=(-7,7,-8,7,-7,8), pi=(6,9,-27), N=100:
b = N^3 + N beta (i.e. b = 1 + s^2 beta, s=1/N, times N^3).  P = pi * N^k:  k=0 -> P ~ s^3 (blow-up regime, predicted 20);
k=1 -> P ~ s^2 (= order of beta, predicted <= 14); k=-1 -> P ~ s^4 (predicted <= 12, P~0 regime); P = 0 (<= 12)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'verification'))
import sympy as sp
from exact_count import certify
from family import BETA, PI
N = 100
b = {p: sp.Integer(N**3 + N*v) for p, v in BETA.items()}
for lab, P in [('P=pi*N (P~s^2)', [sp.Integer(v*N) for v in PI]), ('P=pi (P~s^3)', [sp.Integer(v) for v in PI]),
               ('P=pi/N (P~s^4)', [sp.Rational(v, N) for v in PI]), ('P=0', [0, 0, 0])]:
    r = [certify(b, P, seed=s, verbose=False) for s in (1, 2)]
    print(lab, 'D', [x['D'] for x in r], 'squarefree', [x['squarefree'] for x in r], 'n_real', [x['n_real'] for x in r], flush=True)
