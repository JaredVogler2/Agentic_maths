"""Large-n V1 instances: certified optimum and the sign pattern of the gap differences in the plateau.
Hypothesis tested (pre-registered 2026-10-03): if the convergence of the gaps to the plateau value is oscillatory
(negative/complex linearised root), a certified valley appears in the plateau for large n."""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A2_float_sweep'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'A3_certify'))
from sweep import solve
from certify import certify
from flint import arb
out = sys.argv[1]
cases = [(int(a.split(':')[0]), float(a.split(':')[1])) for a in sys.argv[2:]]
for n, om in cases:
    t0 = time.time()
    x, f, kkt = solve(n, 1 - om, om, 0.0, None)
    res = certify((n, 1 - om, om, 0.0, None), x)
    xs = [float(v) for v in res['x']]
    from mpmath import mp, mpf
    mp.dps = 40
    xm = [mpf(v) for v in res['x']]
    diffs = [xm[i + 1] - xm[i] for i in range(len(xm) - 1)]
    signs = ''.join('+' if d > 0 else '-' for d in diffs)
    res['signs'] = signs
    res['diffs'] = [mp.nstr(d, 6) for d in diffs]
    res['seconds'] = time.time() - t0
    with open(out, 'a') as fh:
        fh.write(json.dumps(res) + '\n')
    print(n, om, res['verdict'], res['krawczyk'], signs, '%.0fs' % res['seconds'], flush=True)
