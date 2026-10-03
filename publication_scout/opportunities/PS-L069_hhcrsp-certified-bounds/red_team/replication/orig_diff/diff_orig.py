"""Red team 2026-10-03: diff IOLab JSON instances against the ORIGINAL Mankowska et al. files
(prodlog.wiwi.uni-halle.de, HHCRSP.zip dated 05.05.2015, sha256 e588db2c...), CPLEX-format files (sets A-D).
Then re-check the 70 IOLab BKS for sets A-D using the ORIGINAL (unrounded) distance matrix, exact rationals."""
import re, json, glob, os, sys
from fractions import Fraction as F
sys.path.insert(0, '..'); import rt_check
ORIG, J, SOL = sys.argv[1], sys.argv[2], sys.argv[3]
def blocks(txt):
    out = {}
    for m in re.finditer(r'^(\w+)\s*=(.*?);', txt, flags=re.S | re.M):
        out[m.group(1)] = re.findall(r'-?\d+(?:\.\d+)?(?:[eE]-?\d+)?', m.group(2))
    return out
tot = dict(inst=0, dmax_round_err=F(0), d_mismatch_beyond_round=0, e_l_mismatch=0, dur_mismatch=0, dur_vehicle_varying=0,
           sync_mismatch=0, req_mismatch=0, abil_mismatch=0, numbers=0)
rows = []
for f in sorted(glob.glob(os.path.join(ORIG, 'InstanzCPLEX_*.txt'))):
    name = os.path.basename(f)[:-4]
    b = blocks(open(f).read())
    N, V, S = int(b['nbNodes'][0]), int(b['nbVehi'][0]), int(b['nbServi'][0])
    n = N - 2
    inst = json.load(open(os.path.join(J, name + '.json')), parse_float=F, parse_int=F)
    assert len(inst['patients']) == n, name
    d = [[F(x) for x in b['d'][i * N:(i + 1) * N]] for i in range(N)]
    Dj = inst['distances']
    for i in range(n + 1):
        for j in range(n + 1):
            diff = abs(Dj[i][j] - d[i][j]); tot['numbers'] += 1
            tot['dmax_round_err'] = max(tot['dmax_round_err'], diff)
            if diff > F(1, 2000): tot['d_mismatch_beyond_round'] += 1
    r = [[int(x) for x in b['r'][i * S:(i + 1) * S]] for i in range(N)]
    a = [[int(x) for x in b['a'][k * S:(k + 1) * S]] for k in range(V)]
    p = [[[F(x) for x in b['p'][(i * V + k) * S:(i * V + k + 1) * S]] for k in range(V)] for i in range(N)]
    e = [F(x) for x in b['e']]; l = [F(x) for x in b['l']]
    mind = [F(x) for x in b['mind']]; maxd = [F(x) for x in b['maxd']]
    for i, pt in enumerate(inst['patients'], start=1):
        if (pt['time_window'][0], pt['time_window'][1]) != (e[i], l[i]): tot['e_l_mismatch'] += 1
        req = sorted(int(rc['service'][1:]) for rc in pt['required_caregivers'])
        oreq = [s + 1 for s in range(S) if r[i][s]]
        if req != oreq: tot['req_mismatch'] += 1
        defd = {s['id']: s['default_duration'] for s in inst['services']}
        for rc in pt['required_caregivers']:
            s = int(rc['service'][1:]) - 1
            vals = set(p[i][k][s] for k in range(V) if a[k][s])
            if len(vals) > 1: tot['dur_vehicle_varying'] += 1
            if rc.get('duration', defd[rc['service']]) not in vals: tot['dur_mismatch'] += 1
        if len(req) == 2:
            sy = pt['synchronization']
            js = (F(0), F(0)) if sy['type'] == 'simultaneous' else tuple(F(x) for x in sy['distance'])
            if js != (mind[i], maxd[i]): tot['sync_mismatch'] += 1
    for k, c in enumerate(inst['caregivers']):
        if sorted(int(s[1:]) for s in c['abilities']) != [s + 1 for s in range(S) if a[k][s]]: tot['abil_mismatch'] += 1
    tot['inst'] += 1
    # re-check BKS with original distances
    sf = glob.glob(os.path.join(SOL, 'sol-%s-*.json' % name))[0]
    inst_o = dict(inst); inst_o['distances'] = [row[:n + 1] for row in d[:n + 1]]
    errs_r, info_r = rt_check.check(inst, rt_check.load(sf))
    errs_o, info_o = rt_check.check(inst_o, rt_check.load(sf))
    rows.append((name, len(errs_r), len(errs_o), float(info_r['cost']), float(info_o['cost']), errs_o[:2]))
print(json.dumps({k: (str(v) if isinstance(v, F) else v) for k, v in tot.items()}))
print('max |d_json - d_orig| = %.7f' % float(tot['dmax_round_err']))
nf = 0
for r_ in rows:
    nf += r_[2] == 0
    print('%s\terrs_rounded=%d\terrs_original=%d\tcost_rounded=%.6f\tcost_original=%.6f\t%s' % r_)
print('BKS checked under original distances: %d, feasible: %d' % (len(rows), nf))
