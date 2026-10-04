#!/usr/bin/env python3
"""PS-L059: build the per-parameter verdict table from (A1) StructuralIdentifiability.jl outputs
work/A1_SIjl_global/<model>.txt and (A2) mod-p local test JSON work/A2_modp_local/<json>; check the logical
consistency rules: SI.jl global 'globally' => A2 local True; A2 local False => SI.jl global 'nonidentifiable';
SI.jl local == A2 local. Prints counts of parameters checked and of inconsistencies."""
import json, re, os, sys
W = os.path.join(os.path.dirname(__file__), '..', 'work')
PAIRS = [('PK2', 'PK2.json'), ('Competition_logtransformed', 'Competition.json'), ('NFKB1', 'NFKB1.json'),
         ('JAKSTAT2_reference_from_STRIKEGOLDD', 'JAKSTAT2_reference.json'), ('JAKSTAT2', 'JAKSTAT2_benchmarkSI.json'),
         ('Arabidopsis_transformed', 'Arabidopsis_transformed.json')]

def read_si(path):
    sec, res = None, {'local': {}, 'global': {}, 'funcs': []}
    if not os.path.exists(path):
        return res, 'missing'
    for line in open(path):
        line = line.rstrip('\n')
        if line.startswith('== assess_local'): sec = 'local'; continue
        if line.startswith('== assess_identifiability'): sec = 'global'; continue
        if line.startswith('== find_identifiable'): sec = 'funcs'; continue
        if sec in ('local', 'global') and ' => ' in line:
            k, v = line.split(' => '); res[sec][k.strip()] = v.strip()
        elif sec == 'funcs' and line.strip():
            res['funcs'].append(line.strip())
    return res, 'ok'

total, bad = 0, 0
for m, j in PAIRS:
    cand = [m + '.txt', m + '_run1_OOM.txt', m.replace('_from_STRIKEGOLDD', '') + '_run1_OOM.txt']
    cand = [c for c in cand if os.path.exists(os.path.join(W, 'A1_SIjl_global', c))]
    si, st = read_si(os.path.join(W, 'A1_SIjl_global', cand[0] if cand else m + '.txt'))
    print('SI.jl file:', cand[0] if cand else 'none')
    jp = os.path.join(W, 'A2_modp_local', j)
    a2 = json.load(open(jp)) if os.path.exists(jp) else None
    print('\n### %s' % m)
    print('| parameter | A2 local (mod p, 2 runs) | SI.jl local | SI.jl global | consistent |')
    print('|---|---|---|---|---|')
    params = a2[0]['params'] if a2 else sorted(si['local'])
    for q in params:
        loc = a2[0]['verdict'][q] if a2 else None
        sl = si['local'].get(q, '-'); sg = si['global'].get(q, '-')
        cons = True
        if sl != '-' and loc is not None: cons &= (sl == 'true') == loc
        if sg == 'globally' and loc is False: cons = False
        if loc is False and sg not in ('-', 'nonidentifiable'): cons = False
        if sg == 'nonidentifiable' and sl == 'true' and False: pass
        total += 1; bad += (not cons)
        print('| %s | %s | %s | %s | %s |' % (q, {True: 'identifiable', False: 'NON-id', None: '-'}[loc], sl, sg, 'yes' if cons else 'NO'))
    if si['funcs']:
        print('identifiable functions (SI.jl, prob 0.99):', '; '.join(si['funcs']))
print('\nparameters checked: %d; inconsistencies: %d' % (total, bad))
