"""Apply the local model to certified instances: beta = b/mean - 1, pi = P/mean (s = 1 by homogeneity)."""
import json, glob, sympy as sp
from search_local import counts, pairs
import os
base = '../A3_discriminant_search/'
files = [base+'certificate_params.json'] + sorted(glob.glob(base+'cert/*.json'))
for fn in files:
    try: d = json.load(open(fn))
    except Exception: continue
    if 'b' not in d or 'P' not in d: continue
    b = {(int(k[0]), int(k[1])): sp.Rational(v) for k, v in d['b'].items()}
    if any(v < 0 for v in b.values()): print(os.path.basename(fn), 'signed, skipped'); continue
    m = sum(b.values())/6
    beta = {p: b[p]/m - 1 for p in pairs}; piv = [sp.Rational(p)/m for p in d['P']]
    c = counts(beta, piv)
    print(os.path.basename(fn), 'local real counts A,B,C =', c, 'predicted total', 5+sum(x for x in c if x is not None),
          ' max|beta|=%.3g max|pi|=%.3g' % (max(abs(float(v)) for v in beta.values()), max(abs(float(v)) for v in piv)))
