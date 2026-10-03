"""Integer family: b_ik = n^3 + n*beta_ik, P = pi (equivalently b = 1 + s^2 beta, P = s^3 pi with s = 1/n, scaled by n^3).
beta = (b12,b13,b14,b23,b24,b34) = (-7,7,-8,7,-7,8), pi = (P1,P2,P3) = (6,9,-27).  Certify with exact_count.py."""
import sys, json, time, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'verification'))
import sympy as sp
from exact_count import certify
BETA = {(1,2): -7, (1,3): 7, (1,4): -8, (2,3): 7, (2,4): -7, (3,4): 8}
PI = [6, 9, -27]
def params(n):
    return {p: sp.Integer(n**3 + n*v) for p, v in BETA.items()}, [sp.Integer(v) for v in PI]
if __name__ == '__main__':
    for n in map(int, sys.argv[1:]):
        b, P = params(n); t0 = time.time()
        r1 = certify(b, P, seed=1, verbose=False); r2 = certify(b, P, seed=2, verbose=False)
        print(json.dumps(dict(n=n, D=[r1['D'], r2['D']], squarefree=[r1['squarefree'], r2['squarefree']],
              n_real=[r1['n_real'], r2['n_real']], b={f'{k[0]}{k[1]}': str(v) for k, v in b.items()},
              P=[str(v) for v in P], secs=round(time.time()-t0, 1))), flush=True)
