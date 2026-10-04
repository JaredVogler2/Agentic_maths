#!/usr/bin/env python3
"""Tests of check_lb_certificate.py: (1) soundness on random small PESP instances against brute-force optima;
(2) negative controls: mutated certificates must be rejected or must not certify the claimed bound."""
import sys, random, json, itertools, math, copy, os
import numpy as np, highspy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_lb_certificate import verify, load_instance
T = 60
def rand_instance(rng, n=4, m=7):
    acts = {}
    for k in range(1, m + 1):
        o, t = rng.sample(range(1, n + 1), 2)
        l = rng.randint(0, 70); span = rng.choice([5, 10, 20, 30, 40, 50, 59]); w = rng.randint(0, 20)
        acts[k] = (o, t, l, l + span, w)
    return acts
def brute(acts, n):
    best = None
    for pis in itertools.product(range(T), repeat=n - 1):
        pi = (0,) + pis; tot = 0
        for (o, t, l, u, w) in acts.values():
            x = l + ((pi[t - 1] - pi[o - 1] - l) % T)
            if x > u: tot = None; break
            tot += w * (x - l)
        if tot is not None and (best is None or tot < best): best = tot
    return best
def simple_cycles(acts):
    # all simple cycles as signed arc sequences (undirected traversal), deduplicated by arc set+orientation class
    adj = {}
    for a, (o, t, l, u, w) in acts.items():
        adj.setdefault(o, []).append((t, a, 1)); adj.setdefault(t, []).append((o, a, -1))
    out = []; seen = set()
    def dfs(start, v, path, vis):
        for nb, a, sg in adj.get(v, []):
            if any(a == p[0] for p in path): continue
            if nb == start and path:
                c = path + [(a, sg)]; key = frozenset(c)
                if key not in seen and frozenset((x, -s) for x, s in c) not in seen:
                    seen.add(key); out.append(c)
            elif nb not in vis and nb > start:
                dfs(start, nb, path + [(a, sg)], vis | {nb})
    for s in adj: dfs(s, s, [], {s})
    return out
def lp_cert(acts, cycles, flips=False):
    ids = sorted(acts); idx = {a: i for i, a in enumerate(ids)}
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    for a in ids: h.addVar(0, acts[a][3] - acts[a][2])
    h.changeColsCost(len(ids), np.arange(len(ids), dtype=np.int32), np.array([acts[a][4] for a in ids], float))
    used = []
    for c0 in cycles:
        for F in (itertools.product((0, 1), repeat=len(c0)) if flips else [(0,) * len(c0)]):
            c = [(a, sg, f) for (a, sg), f in zip(c0, F)]
            # the test derives the flip cut by explicitly building the transformed (reversed-arc) cycle
            d = sum((sg * acts[a][2]) if not f else (-sg) * (-acts[a][3]) for a, sg, f in c)
            r = (-d) % T
            if r == 0: continue
            coef = {}; const = 0
            for a, sg, f in c:
                tsg = sg if not f else -sg
                cc = (T - r) if tsg == 1 else r
                if not f: coef[a] = cc
                else: coef[a] = -cc; const += cc * (acts[a][3] - acts[a][2])
            h.addRow(r * (T - r) - const, highspy.kHighsInf, len(coef), np.array([idx[a] for a in coef], np.int32),
                     np.array(list(coef.values()), float)); used.append(c)
    if not used: return None
    h.run(); d = h.getSolution().row_dual
    return {'cuts': [{'cycle': [[a, sg, f] for a, sg, f in c], 'y': max(0.0, d[k])} for k, c in enumerate(used)]}
rng = random.Random(20261003); n_checked = 0; n_nontrivial = 0
n_infeasible = 0; n_flip_better = 0; n_tight = 0
for trial in range(400):
    if n_checked >= 60: break
    acts = rand_instance(rng)
    opt = brute(acts, 4)
    if opt is None:
        n_infeasible += 1; continue   # infeasible instance: any bound is valid; not counted
    cyc = simple_cycles(acts)
    lbs = []
    for fl in (False, True):
        cert = lp_cert(acts, cyc, flips=fl)
        if cert is None: lbs.append(0); continue
        try:
            nc, na, lb1, lb2, lb = verify(acts, cert)
        except ValueError as e:
            raise SystemExit('valid certificate rejected: %s' % e)
        assert math.ceil(lb) <= opt, ('UNSOUND', trial, fl, lb, opt)
        lbs.append(math.ceil(lb))
    n_checked += 1; n_nontrivial += (lbs[0] > 0); n_flip_better += (lbs[1] > lbs[0]); n_tight += (lbs[1] == opt)
print('soundness: %d feasible random instances checked against brute force (%d with simple-cycle LB>0; flip LB > simple LB on %d; flip LB = OPT on %d; %d infeasible skipped), all LB <= OPT' % (n_checked, n_nontrivial, n_flip_better, n_tight, n_infeasible))
assert n_checked >= 20 and n_nontrivial >= 10
# negative controls on the BL1 certificate given as argv
if len(sys.argv) > 2:
    acts = load_instance(sys.argv[1]); cert = json.load(open(sys.argv[2]))
    _, _, _, _, lb = verify(acts, cert); base = math.ceil(lb)
    rejected = 0
    muts = []
    c1 = copy.deepcopy(cert); c1['cuts'][0]['cycle'] = c1['cuts'][0]['cycle'][:-1]; muts.append(('drop arc (open walk)', c1))
    c2 = copy.deepcopy(cert); c2['cuts'][0]['cycle'][0][1] *= -1; muts.append(('flip orientation of one arc', c2))
    c3 = copy.deepcopy(cert); c3['cuts'][1]['y'] = -1.0; muts.append(('negative multiplier', c3))
    c4 = copy.deepcopy(cert); c4['cuts'][2]['cycle'] = c4['cuts'][2]['cycle'] + c4['cuts'][2]['cycle'][:1]; muts.append(('repeat arc', c4))
    c5 = copy.deepcopy(cert); c5['cuts'][0]['cycle'][0][0] = 10 ** 9; muts.append(('unknown activity', c5))
    for name, c in muts:
        try:
            verify(acts, c); print('NOT REJECTED:', name)
        except ValueError as e:
            rejected += 1; print('rejected (%s): %s' % (name, e))
    # inflate multipliers: must not certify more than 0 + the penalty-limited value; claimed base*2 must fail
    c6 = copy.deepcopy(cert)
    for cu in c6['cuts']: cu['y'] *= 3
    _, _, _, _, lb6 = verify(acts, c6)
    print('inflated multipliers x3: certified', math.ceil(lb6), 'vs base', base, '(penalty form must not exceed LP)')
    assert math.ceil(lb6) <= base + 1
    assert rejected == len(muts), 'a mutated certificate was accepted'
    print('negative controls: %d/%d mutated certificates rejected' % (rejected, len(muts)))
