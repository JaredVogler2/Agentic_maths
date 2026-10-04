#!/usr/bin/env python3
"""Red-team independent HHCRSP (Mankowska benchmark) solution checker.

Written 2026-10-03 from the written definition only (S1 Sec. 3 as quoted in deep_dive.md section 1 and the
IOLab README instance/solution format), WITHOUT reading verification/check_solution.py or work/A1_cpsat_compact/*.

Exact arithmetic: every JSON number is parsed from its decimal string into fractions.Fraction.

Definition encoded (each item is checked):
  R1 every route belongs to an existing caregiver, each caregiver at most one route
  R2 each (patient, service) requirement is served exactly once; no visit to a non-required (patient, service)
  R3 the caregiver has the ability for the service
  R4 the two services of a double-service patient are done by distinct caregivers
  R5 departure_time == arrival_time + duration  (arrival_time is the service start in the IOLab format)
  R6 start >= e_i (hard earliest start); lateness start - l_i is allowed and penalised
  R7 first visit: start >= dist(depot, p)  (caregiver leaves depot at time >= 0)
     subsequent: start_next >= start_prev + dur_prev + dist(p_prev, p_next)
  R8 simultaneous: start(s_a) == start(s_b); sequential with distance [dmin, dmax]:
     dmin <= start(second listed) - start(first listed) <= dmax
  Cost = (travel incl. return to depot + sum of per-service tardiness + max per-service tardiness) / 3
Options: --no-return computes travel without the return leg (to test which variant matches published values).
"""
import json, sys, glob, os
from fractions import Fraction as F


def load(path):
    with open(path) as fh:
        return json.load(fh, parse_float=lambda s: F(s), parse_int=lambda s: F(s))


def check(inst, sol, with_return=True):
    errs = []
    pats = {p['id']: p for p in inst['patients']}
    pidx = {p['id']: k + 1 for k, p in enumerate(inst['patients'])}  # matrix order d, p1..pn (list order)
    D = inst['distances']
    n = len(inst['patients'])
    if len(D) != n + 1 or any(len(r) != n + 1 for r in D):
        errs.append('distance matrix shape')
    defdur = {s['id']: s['default_duration'] for s in inst['services']}
    abil = {c['id']: set(c['abilities']) for c in inst['caregivers']}
    req = {}
    for p in inst['patients']:
        for r in p['required_caregivers']:
            dur = r.get('duration', defdur.get(r['service']))
            key = (p['id'], r['service'])
            if key in req:
                errs.append('duplicate requirement %s' % (key,))
            req[key] = dur
    served = {}
    travel = F(0)
    seen_cg = set()
    nvisits = 0
    for route in sol['routes']:
        c = route['caregiver_id']
        if c not in abil:
            errs.append('R1 unknown caregiver %s' % c); continue
        if c in seen_cg:
            errs.append('R1 caregiver %s has two routes' % c)
        seen_cg.add(c)
        prev_node, prev_free = 0, F(0)
        locs = route.get('locations', [])
        for v in locs:
            nvisits += 1
            p = v.get('patient', v.get('patient_id')); s = v.get('service', v.get('service_id'))
            key = (p, s)
            if key not in req:
                errs.append('R2 visit to non-required %s' % (key,)); continue
            if key in served:
                errs.append('R2 %s served twice' % (key,))
            if s not in abil[c]:
                errs.append('R3 %s lacks skill %s' % (c, s))
            t = v['arrival_time']; dep = v['departure_time']
            if dep != t + req[key]:
                errs.append('R5 departure != start+duration at %s' % (key,))
            e, l = pats[p]['time_window']
            if t < e:
                errs.append('R6 start %s < e %s at %s' % (float(t), float(e), key))
            node = pidx[p]
            dist = D[prev_node][node]
            travel += dist
            if t < prev_free + dist:
                errs.append('R7 travel-time violation at %s (%s < %s)' % (key, float(t), float(prev_free + dist)))
            served[key] = (c, t)
            prev_node, prev_free = node, t + req[key]
        if locs and with_return:
            travel += D[prev_node][0]
    for key in req:
        if key not in served:
            errs.append('R2 %s not served' % (key,))
    tard = []
    for key, (c, t) in served.items():
        l = pats[key[0]]['time_window'][1]
        tard.append(max(F(0), t - l))
    for p in inst['patients']:
        rs = p['required_caregivers']
        if len(rs) == 2:
            k1, k2 = (p['id'], rs[0]['service']), (p['id'], rs[1]['service'])
            if k1 in served and k2 in served:
                (c1, t1), (c2, t2) = served[k1], served[k2]
                if c1 == c2:
                    errs.append('R4 same caregiver for both services of %s' % p['id'])
                sy = p.get('synchronization', {})
                if sy.get('type') == 'simultaneous':
                    if t1 != t2:
                        errs.append('R8 simultaneous violated at %s' % p['id'])
                elif sy.get('type') == 'sequential':
                    lo, hi = sy['distance']
                    if not (lo <= t2 - t1 <= hi):
                        errs.append('R8 sequential gap %s not in [%s,%s] at %s' % (float(t2 - t1), lo, hi, p['id']))
                else:
                    errs.append('double service without sync type at %s' % p['id'])
        elif len(rs) != 1:
            errs.append('patient with %d services' % len(rs))
    st = sum(tard, F(0)); mt = max(tard) if tard else F(0)
    cost = (travel + st + mt) / 3
    return errs, dict(travel=travel, sum_tard=st, max_tard=mt, cost=cost, visits=nvisits, reqs=len(req))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    with_return = '--no-return' not in sys.argv
    inst_dir, sol_files = args[0], args[1:]
    nchk = nfeas = 0
    for sf in sol_files:
        base = os.path.basename(sf)
        name = base[len('sol-'):].rsplit('-', 1)[0] if base.startswith('sol-') else base.rsplit('.', 1)[0]
        inst = load(os.path.join(inst_dir, name + '.json'))
        sol = load(sf)
        errs, info = check(inst, sol, with_return)
        nchk += 1; nfeas += (not errs)
        print('%s\t%s\tcost=%.6f\ttravel=%.3f\tsumT=%.3f\tmaxT=%.3f\tvisits=%d/%d\t%s' % (
            name, 'FEAS' if not errs else 'INFEAS', float(info['cost']), float(info['travel']),
            float(info['sum_tard']), float(info['max_tard']), info['visits'], info['reqs'],
            '' if not errs else '; '.join(errs[:3])))
    print('CHECKED %d solutions, %d feasible' % (nchk, nfeas))
    if nchk == 0:
        print('ERROR: no solutions checked'); sys.exit(2)


if __name__ == '__main__':
    main()
