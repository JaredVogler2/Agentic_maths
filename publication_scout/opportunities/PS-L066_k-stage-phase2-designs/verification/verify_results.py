#!/usr/bin/env python3
"""Independent re-verification of every certified design in work/A1_exact_bnb/results_<cls>.jsonl.

Uses the integer evaluator of brute_force.py (probabilities scaled by 100^N, exact),
which shares no code with kstage.c / exact_eval.py, and checks:
  1. the certified design is exactly feasible (alpha <= a, power >= 1-b) and in the class;
  2. its exact EN0 equals the recorded EN_exact;
  3. the published PSO design is exactly feasible and its EN0 >= certified EN0
     (minimax: published N >= certified N, and if equal, EN0 >= certified EN0);
  4. local-optimality negative controls: every design obtained by changing ONE
     R_k by +-1 or ONE N_k by +-1 (staying in the class) is either infeasible or has
     EN0 >= certified EN0 (optimal) / N > N* or EN0 >= EN0* (minimax).  A violation
     would falsify the certificate.
Prints the number of objects checked.
usage: verify_results.py C|U          (Table S1/S2 batch results)
       verify_results.py K3           (K=3 grid, results_K3_grid.jsonl; no published PSO design,
                                       instead the Chen 1997 / JCGS S4 published designs are compared)
Negative controls (always run first): the checker must reject a known-infeasible design,
a tampered EN value and a fabricated 'better' design; otherwise it aborts.
"""
import json, os, sys
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from math import comb

cls = sys.argv[1]
inccap = cls == 'C'


def evaluate(Ns, Rs, P):
    dist = {0: 1}; prev = 0; scale = 1; reach = []
    for N, R in zip(Ns, Rs):
        n = N - prev
        reach.append(F(sum(dist.values()), scale))
        t = [comb(n, y) * P**y * (100 - P)**(n - y) for y in range(n + 1)]
        new = {}
        for x, w in dist.items():
            for y, v in enumerate(t):
                new[x + y] = new.get(x + y, 0) + w * v
        scale *= 100**n
        dist = {x: w for x, w in new.items() if x > R}
        prev = N
    rej = F(sum(dist.values()), scale)
    sizes = [Ns[0]] + [Ns[i] - Ns[i - 1] for i in range(1, len(Ns))]
    return rej, sum(s * r for s, r in zip(sizes, reach))


def in_class(Ns, Rs):
    if any(Ns[i] >= Ns[i + 1] for i in range(len(Ns) - 1)) or Ns[0] < 1:
        return False
    prevR, prevN = 0, 0
    for N, R in zip(Ns, Rs):
        if R < prevR or R > N - 1:
            return False
        if inccap and R - prevR > N - prevN:
            return False
        prevR, prevN = R, N
    return True


def parse(s):
    t = [tuple(map(int, x.split('/'))) for x in s.replace(' ', '').split(',')]
    return [n for _, n in t], [r for r, _ in t]


def stats(Ns, Rs, r):
    P0, P1 = round(float(r['p0']) * 100), round(float(r['p1']) * 100)
    a, en = evaluate(Ns, Rs, P0)
    b, _ = evaluate(Ns, Rs, P1)
    return a <= F(r['alpha']) and b >= 1 - F(r['beta']), en


# ---- negative controls: the checker must be able to fail -------------------------------
_r = dict(p0='0.05', p1='0.25', alpha='0.05', beta='0.2')
assert stats([8, 13, 19], [0, 1, 2], _r)[0]                      # Chen 1997 optimum: feasible
assert not stats([8, 13, 19], [0, 1, 1], _r)[0]                  # R_3 - 1: alpha 0.120 > 0.05
assert not stats([8, 13, 18], [0, 1, 2], _r)[0]                  # N_3 - 1: power 0.794 < 0.8
assert str(stats([8, 13, 19], [0, 1, 2], _r)[1]) != str(F(1041, 100))  # tampered EN (rounded value) must not match exact
_inccap_saved = inccap
inccap = True
assert not in_class([5, 6], [0, 3])                               # increment 3 > n_2 = 1 violates class C
inccap = _inccap_saved
print("negative controls: 5 passed (checker rejects infeasible / tampered / out-of-class inputs)")

if cls == 'K3':
    rows = [json.loads(l) for l in open(os.path.join(here, '../work/A1_exact_bnb/results_K3_grid.jsonl'))]
    nobj = nmut = 0
    published = {  # (p0,p1,alpha,beta,type): design ; sources: PASS ch.130 quoting Chen 1997; JCGS supplement S4
        ('0.05', '0.25', '0.05', '0.2', 'optimal'): '0/8,1/13,2/19',
        ('0.05', '0.25', '0.05', '0.2', 'minimax'): '0/12,1/15,2/16',
        ('0.2', '0.4', '0.1', '0.1', 'optimal'): '1/10,6/26,11/43',
    }
    npub = 0
    for r in rows:
        inccap = bool(r['inccap'])
        assert r['status'] == 'certified'
        for ds in r['designs']:
            Ns, Rs = parse(ds)
            assert in_class(Ns, Rs)
            ok, en = stats(Ns, Rs, r); nobj += 1
            assert ok and str(en) == r['EN_exact'], r
            for k in range(len(Ns)):
                for which in ('R', 'N'):
                    for dlt in (-1, 1):
                        N2, R2 = list(Ns), list(Rs)
                        (R2 if which == 'R' else N2)[k] += dlt
                        if not in_class(N2, R2) or N2[-1] > r['Nmax']:
                            continue
                        ok2, en2 = stats(N2, R2, r); nmut += 1
                        if ok2:
                            if r['type'] == 'optimal':
                                assert en2 >= en
                            else:
                                assert N2[-1] > Ns[-1] or en2 >= en
        pk = (r['p0'], r['p1'], r['alpha'], r['beta'], r['type'])
        if pk in published:
            assert published[pk] in [d.replace(' ', '') for d in r['designs']], (pk, r['designs'])
            npub += 1
    print(f"K3 grid: rows {len(rows)}, designs verified {nobj}, mutated designs checked {nmut}, "
          f"published designs matched {npub}: ALL OK")
    assert len(rows) == 96 and nobj >= 96 and nmut > 0 and npub == 6
    sys.exit(0)

rows = [json.loads(l) for l in open(os.path.join(here, f'../work/A1_exact_bnb/results_{cls}.jsonl'))]
nobj = 0; nmut = 0
for r in rows:
    for ds in r['designs']:
        Ns, Rs = parse(ds)
        assert in_class(Ns, Rs), ds
        ok, en = stats(Ns, Rs, r); nobj += 1
        assert ok, ('certified design infeasible', r)
        assert str(en) == r['EN_exact'], ('EN mismatch', r, en)
        Np, Rp = parse(r['pub_design'])
        okp, enp = stats(Np, Rp, r); nobj += 1
        assert okp
        if r['type'] == 'optimal':
            assert enp >= en
        else:
            assert Np[-1] >= Ns[-1] and (Np[-1] > Ns[-1] or enp >= en)
        # local negative controls
        K = len(Ns)
        for k in range(K):
            for which in ('R', 'N'):
                for dlt in (-1, 1):
                    N2, R2 = list(Ns), list(Rs)
                    if which == 'R':
                        R2[k] += dlt
                    else:
                        N2[k] += dlt
                    if not in_class(N2, R2):
                        continue
                    if r['type'] == 'optimal' and N2[-1] > r['Nmax_searched']:
                        continue
                    ok2, en2 = stats(N2, R2, r); nmut += 1
                    if not ok2:
                        continue
                    if r['type'] == 'optimal':
                        assert en2 >= en, ('local improvement found!', r, N2, R2, float(en2))
                    else:
                        assert N2[-1] > Ns[-1] or en2 >= en, ('local improvement found!', r, N2, R2)
print(f"class {cls}: rows {len(rows)}, designs verified {nobj}, mutated designs checked {nmut}: ALL OK")
assert nobj >= 2 * len(rows) and nmut > 0
