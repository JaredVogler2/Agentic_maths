#!/usr/bin/env python3
"""Definition-level checker for the Mankowska et al. (2014) HHCRSP, IOLab JSON format.
Standard library only; all arithmetic in exact rationals (fractions.Fraction from the decimal strings).

Definition checked (Mankowska et al. 2014 as restated in Montemanni, Ceschia, Schaerf, EJCO 13 (2025) 100101, Sec. 3):
 * every required (patient, service) pair is performed exactly once, by a caregiver having that skill;
 * the two services of a double-service patient are performed by two distinct caregivers;
 * each caregiver route starts and ends at the depot (node 0); start(next) >= start(prev) + duration(prev) + tau(prev,next);
   start(first) >= tau(0,first) (caregivers leave the depot at time 0 or later);
 * start >= e_i (hard earliest start); lateness start - l_i is allowed and penalised;
 * synchronisation: 'simultaneous' => start2 == start1; 'sequential' [dmin,dmax] => dmin <= start2 - start1 <= dmax
   (service order as listed in required_caregivers);
 * each caregiver id appears in at most one route (added 2026-10-03 after red-team case M9);
 * if a visit carries 'departure_time', it equals start + service duration (added after red-team case M6);
 * cost = (total travel + sum of per-service tardiness + max per-service tardiness) / 3.
Usage: check_solution.py INSTANCE.json SOLUTION.json [--claimed VALUE] [--tol 0]
Exit code 0 iff feasible (and |cost - claimed| <= tol if --claimed given)."""
import json, sys
from fractions import Fraction as F

def fr(x):
    return F(repr(x)) if isinstance(x, float) else F(x)

def check(inst, sol):
    errs = []
    pats = {p['id']: p for p in inst['patients']}
    idx = {p['id']: i + 1 for i, p in enumerate(inst['patients'])}
    dist = [[fr(v) for v in row] for row in inst['distances']]
    n = len(inst['patients'])
    assert len(dist) == n + 1 and all(len(r) == n + 1 for r in dist), 'distance matrix shape'
    sdef = {s['id']: fr(s.get('default_duration', 0)) for s in inst.get('services', [])}
    skills = {c['id']: set(c['abilities']) for c in inst['caregivers']}
    req = {}
    for p in inst['patients']:
        for r in p['required_caregivers']:
            key = (p['id'], r['service'])
            if key in req: errs.append(f'duplicate requirement {key}')
            req[key] = fr(r['duration']) if 'duration' in r else sdef[r['service']]
    done = {}
    travel = F(0)
    nvisits = 0
    seen_cg = set()
    for route in sol['routes']:
        c = route['caregiver_id']
        if c not in skills: errs.append(f'unknown caregiver {c}'); continue
        if c in seen_cg: errs.append(f'caregiver {c} appears in more than one route')
        seen_cg.add(c)
        prev, tfree = 0, F(0)
        for st in route.get('locations', []):
            pid = st.get('patient_id', st.get('patient')); s = st.get('service_id', st.get('service'))
            start = fr(st['arrival_time'])  # IOLab: 'arrival_time' = service start time
            key = (pid, s)
            nvisits += 1
            if key not in req: errs.append(f'{c}: service {key} not required'); continue
            if key in done: errs.append(f'{key} served twice')
            if s not in skills[c]: errs.append(f'{c} lacks skill {s} for {pid}')
            j = idx[pid]
            if start < tfree + dist[prev][j]: errs.append(f'{c}: {key} starts {float(start)} < ready {float(tfree + dist[prev][j])}')
            e, l = map(fr, pats[pid]['time_window'])
            if start < e: errs.append(f'{c}: {key} starts before e={e}')
            if 'departure_time' in st and fr(st['departure_time']) != start + req[key]:
                errs.append(f'{c}: {key} departure_time {st["departure_time"]} != start + duration')
            done[key] = (c, start)
            travel += dist[prev][j]
            prev, tfree = j, start + req[key]
        travel += dist[prev][0]
    for key in req:
        if key not in done: errs.append(f'{key} not served')
    tard = []
    for p in inst['patients']:
        rs = p['required_caregivers']
        l = fr(p['time_window'][1])
        for r in rs:
            k = (p['id'], r['service'])
            if k in done: tard.append(max(F(0), done[k][1] - l))
        if len(rs) == 2:
            k1, k2 = (p['id'], rs[0]['service']), (p['id'], rs[1]['service'])
            if k1 in done and k2 in done:
                (c1, t1), (c2, t2) = done[k1], done[k2]
                if c1 == c2: errs.append(f'{p["id"]}: both services by {c1}')
                sy = p.get('synchronization', {})
                if sy.get('type') == 'simultaneous':
                    if t1 != t2: errs.append(f'{p["id"]}: not simultaneous {t1} {t2}')
                elif sy.get('type') == 'sequential':
                    dmin, dmax = map(fr, sy['distance'])
                    if not (dmin <= t2 - t1 <= dmax): errs.append(f'{p["id"]}: gap {float(t2-t1)} not in [{dmin},{dmax}]')
                else: errs.append(f'{p["id"]}: unknown sync {sy}')
        elif len(rs) > 2: errs.append('more than 2 services: unsupported')
    tot, mx = sum(tard, F(0)), max(tard, default=F(0))
    cost = (travel + tot + mx) / 3
    return errs, dict(travel=travel, total_tardiness=tot, max_tardiness=mx, cost=cost, visits=nvisits, required=len(req))

if __name__ == '__main__':
    a = sys.argv[1:]
    inst, sol = json.load(open(a[0])), json.load(open(a[1]))
    claimed = F(a[a.index('--claimed') + 1]) if '--claimed' in a else None
    tol = F(a[a.index('--tol') + 1]) if '--tol' in a else F(0)
    errs, r = check(inst, sol)
    print(f"checked {r['visits']} visits / {r['required']} required services; travel={float(r['travel']):.4f} "
          f"tot_tard={float(r['total_tardiness']):.4f} max_tard={float(r['max_tardiness']):.4f} cost={float(r['cost']):.6f} exact={r['cost']}")
    for e in errs[:20]: print('VIOLATION', e)
    ok = not errs and r['visits'] > 0
    if claimed is not None:
        ok = ok and abs(r['cost'] - claimed) <= tol
        print('claimed', float(claimed), 'match' if abs(r['cost'] - claimed) <= tol else 'MISMATCH')
    print('FEASIBLE' if not errs else f'INFEASIBLE ({len(errs)} violations)')
    sys.exit(0 if ok else 1)
