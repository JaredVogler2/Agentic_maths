#!/usr/bin/env python3
"""Negative controls for check_solution.py: every mutation of a feasible solution must be rejected
. Prints counts; exits 1 if any mutant is accepted."""
import copy, glob, json, os, random, sys
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_solution import check
here = os.path.dirname(os.path.abspath(__file__)); data = f'{here}/../work/data'
random.seed(20261003)
pairs = []
for f in sorted(glob.glob(f'{data}/solutions_iolab_mankowska/*.json')):
    nm = os.path.basename(f)[4:].rsplit('-', 1)[0]
    pairs.append((json.load(open(f'{data}/instances_mankowska/{nm}.json')), json.load(open(f)), nm))
pairs = [p for p in pairs if '_10_' in p[2] or '_25_' in p[2]]
tested = rejected = 0
def visits(sol):
    return [(ri, li) for ri, r in enumerate(sol['routes']) for li, _ in enumerate(r.get('locations', []))]
for inst, sol, nm in pairs:
    errs, base = check(inst, sol); assert not errs, nm
    skills = {c['id']: set(c['abilities']) for c in inst['caregivers']}
    pats = {p['id']: p for p in inst['patients']}
    muts = []
    # 1 start a random visit 1 time unit earlier than allowed by its predecessor chain or e
    for _ in range(3):
        m = copy.deepcopy(sol); ri, li = random.choice(visits(m)); L = m['routes'][ri]['locations'][li]
        L['arrival_time'] = L['arrival_time'] - 1000  # far too early: violates e or travel
        muts.append(('early', m))
    # 2 drop a visit
    m = copy.deepcopy(sol); ri, li = random.choice(visits(m)); del m['routes'][ri]['locations'][li]; muts.append(('drop', m))
    # 3 duplicate a visit at end of another route
    m = copy.deepcopy(sol); ri, li = random.choice(visits(m)); L = copy.deepcopy(m['routes'][ri]['locations'][li]); L['arrival_time'] += 10000
    m['routes'][ri]['locations'].append(L); muts.append(('dup', m))
    # 4 move a visit to a caregiver lacking the skill (if any)
    m = copy.deepcopy(sol)
    for ri, li in visits(m):
        L = m['routes'][ri]['locations'][li]; s = L.get('service', L.get('service_id'))
        bad = [k for k, r in enumerate(m['routes']) if s not in skills[r['caregiver_id']]]
        if bad:
            del m['routes'][ri]['locations'][li]; L['arrival_time'] += 100000
            m['routes'][bad[0]].setdefault('locations', []).append(L); muts.append(('skill', m)); break
    # 5 break a synchronisation: shift the second service of a double patient by +dmax+1 (keeping it last-in-route-safe is not needed)
    m = copy.deepcopy(sol)
    for ri, li in visits(m):
        L = m['routes'][ri]['locations'][li]; p = pats[L.get('patient', L.get('patient_id'))]
        if len(p['required_caregivers']) == 2 and li == len(m['routes'][ri]['locations']) - 1:
            sy = p['synchronization']; L['arrival_time'] += (sy.get('distance', [0, 0])[1] + 1) * (1 if L.get('service', L.get('service_id')) == p['required_caregivers'][1]['service'] else -1) + 0
            muts.append(('sync', m)); break
    # 6 (added after red-team case M9) give one route the caregiver id of another route: same caregiver in two places
    m = copy.deepcopy(sol); rr = [k for k, r in enumerate(m['routes']) if r.get('locations')]
    if len(rr) >= 2:
        m['routes'][rr[1]]['caregiver_id'] = m['routes'][rr[0]]['caregiver_id']; muts.append(('cg-dup', m))
    for kind, m in muts:
        tested += 1
        e, r = check(inst, m)
        if e: rejected += 1
        else: print('ACCEPTED MUTANT', nm, kind)
print(f'instances {len(pairs)}; mutants tested {tested}; rejected {rejected}')
sys.exit(0 if tested > 0 and tested == rejected else 1)
