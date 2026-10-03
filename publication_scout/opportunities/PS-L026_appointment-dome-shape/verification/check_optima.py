"""Independent check of the certified optima for small n (n = 3, 4, 5), using only the symbolic Lindley closed form
(lindley_symbolic.py; no code from work/).  For every certified V1 optimum in work/A3_certify/cert_V1.jsonl with
n <= 5 (and V2 optima in cert_V2.jsonl with n <= 4):
  * KKT: |dF/dx_i| < 1e-20 on free coordinates (x_i > 0), dF/dx_i > 0 on active ones (x_i = 0);
  * Hessian (symbolic) positive definite at the point (smallest eigenvalue printed);
  * dome: no i < j with x_{i+1} - x_i < 0 and x_{j+1} - x_j > 0 (own implementation).
Negative controls: (a) the point moved by 1e-6 in one coordinate must FAIL the KKT test; (b) the optimum for
omega checked against the objective for a different omega must FAIL; (c) a hand-made valley vector must be
flagged as non-dome."""
import sys, os, json
import sympy as sp, mpmath as mp
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from lindley_symbolic import closed_form

mp.mp.dps = 50
root = os.path.join(here, '..', 'work', 'A3_certify')


def is_dome(x):
    d = [x[i + 1] - x[i] for i in range(len(x) - 1)]
    for i in range(len(d)):
        for j in range(i + 1, len(d)):
            if d[i] < 0 and d[j] > 0:
                return False
    return True


assert is_dome([1, 2, 3, 2, 1]) and is_dome([0, 0, 1, 1, 0.5]) and not is_dome([1, 0.5, 1])

cache = {}


def form(n, wW, wI, wO, T):
    key = (n, wW, wI, wO, T)
    if key not in cache:
        # exact binary64 values: the certified instances use the weights exactly as stored (e.g. 1 - 0.99)
        xs, F = closed_form(n, sp.Rational(wW), sp.Rational(wI), sp.Rational(wO) if wO else 0,
                            sp.Rational(T) if T is not None else None)
        g = [sp.diff(F, v) for v in xs]
        H = [[sp.diff(gi, v) for v in xs] for gi in g]
        cache[key] = (xs, sp.lambdify(xs, g, 'mpmath'), sp.lambdify(xs, H, 'mpmath'))
    return cache[key]


def kkt_ok(gfun, x, active):
    gv = gfun(*x)
    for i, v in enumerate(gv):
        if i in active:
            if not v > 0:
                return False, gv
        elif abs(v) > mp.mpf('1e-20'):
            return False, gv
    return True, gv


checked = 0
fails = 0
neg_ok = 0
neg_total = 0
rows = []
for fn, nmax in (('cert_V1.jsonl', 5), ('cert_V2.jsonl', 4)):
    p = os.path.join(root, fn)
    if os.path.exists(p):
        for l in open(p):
            q = json.loads(l)
            # the symbolic overtime integral assumes t_n <= T (branch d >= 0); V2 rows beyond T are skipped here
            if q['n'] <= nmax and (not q['wO'] or sum(float(v) for v in q['x']) < q['T']):
                rows.append(q)
for r in rows:
    if r['verdict'] == 'NOT_CERTIFIED':
        continue
    n = r['n']
    xs, gfun, Hfun = form(n, r['wW'], r['wI'], r['wO'], r['T'])
    x = [mp.mpf(v) for v in r['x']]
    active = [i - 1 for i in r['active']]
    ok, gv = kkt_ok(gfun, x, active)
    free = [i for i in range(n - 1) if i not in active]
    H = mp.matrix([[Hfun(*x)[a][b] for b in free] for a in free]) if free else None
    lam = min(mp.eig(H, left=False, right=False)).real if free else mp.mpf(1)
    dome = is_dome(x)
    checked += 1
    if not (ok and lam > 0 and dome == (r['verdict'] == 'DOME')):
        fails += 1
        print('FAIL', n, r['wI'], r['wO'], r['T'], ok, lam, dome, r['verdict'])
    # negative control (a): perturbation
    if free:
        neg_total += 1
        y = list(x); y[free[0]] += mp.mpf('1e-6')
        if not kkt_ok(gfun, y, active)[0]:
            neg_ok += 1
    # negative control (b): wrong weight (V1 only)
    if not r['wO'] and free:
        neg_total += 1
        om2 = 0.3 if abs(r['wI'] - 0.3) > 1e-9 else 0.6
        _, g2, _ = form(n, 1 - om2, om2, 0.0, None)
        if not kkt_ok(g2, x, active)[0]:
            neg_ok += 1
print('checked %d certified optima (n <= 5 V1, n <= 4 V2): %d failures; negative controls rejected %d/%d'
      % (checked, fails, neg_ok, neg_total))
assert checked > 0 and fails == 0 and neg_ok == neg_total
print('ALL CHECKS PASSED')
