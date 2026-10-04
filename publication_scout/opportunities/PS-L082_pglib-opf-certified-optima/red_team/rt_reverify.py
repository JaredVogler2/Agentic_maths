import sys, json, numpy as np
from rt_model import parse, build
from rt_ub import verify
path = sys.argv[1]; mut = sys.argv[2] if len(sys.argv) > 2 else None
d = parse(path)
if mut == 'vmax':   # NC: lower all Vmax to 1.04 (mutated input should be rejected)
    for r in d['bus']: r[11] = '1.04'
if mut == 'rate':   # NC: cut every branch rating to 30%
    for r in d['branch']: r[5] = repr(float(r[5]) * 0.30)
if mut == 'ang':    # NC: angle limits 5 deg
    for r in d['branch']: r[11], r[12] = '-5', '5'
m = build(d); m['raw'] = d
x = np.load(path.split('/')[-1] + '.x.npy'); n = m['n']; ng = len(m['gens'])
v = verify(m, x[:n], x[n:2*n], x[2*n:2*n+ng], x[2*n+ng:])
print(path.split('/')[-1], mut, json.dumps(v))
if mut is None:
    json.dump(dict(case=path.split('/')[-1], **v), open('ub_' + path.split('/')[-1].replace('.m', '') + '.json', 'w'), indent=1)
