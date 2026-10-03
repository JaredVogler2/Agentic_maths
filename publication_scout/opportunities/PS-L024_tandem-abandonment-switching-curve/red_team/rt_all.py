import json, sys
from rt_replicate import *
cases = json.load(open('../work/A2_exact_certification/cases.json'))
rule = sys.argv[1]; L = int(sys.argv[2]); names = sys.argv[3:] or list(cases)
for nm in names:
    for a in (None, F(1, 10), F(1, 100)):
        r = run(nm, par_of(cases[nm]['par']), rule, L, a)
        m, f, pol = r['m'], r['f'], r['pol']
        inter = [s for s in m.S if s[0] >= 1 and s[1] >= 1]
        n1 = sum(1 for k, s in enumerate(m.S) if s in set(inter) and pol[k] == 1)
        vs = [(x[0], x[1], x[2], round(x[3], 4), round(x[4], 4)) for x in r['viol']]
        core = [v for v in vs if v[1] <= 8 and v[2] <= 8]
        print(json.dumps(dict(case=nm, rule=rule, L=L, crit=r['alpha'], g=r['g'], interior=len(inter),
                              interior_serve1=n1, viol_core_1to8=core, viol_all=vs, secs=r['secs'])), flush=True)
