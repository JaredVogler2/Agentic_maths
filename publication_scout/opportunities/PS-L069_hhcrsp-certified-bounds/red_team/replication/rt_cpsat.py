#!/usr/bin/env python3
"""Red-team independent CP-SAT model for the Mankowska HHCRSP (written 2026-10-03 from the definition in S1 Sec. 3,
without reading work/A1_cpsat_compact/*).

Formulation (differs from the discovery's in node set and data handling; same solver family, so correlated):
  nodes per caregiver k: depot 0 + every task (patient, service) that k is skilled for; AddCircuit with
  self-loop literal = "k does not do task"; depot self-loop = "k unused".
  All data scaled by 1000 (every number in the instances has <= 3 decimals; asserted below).
  Objective (scaled by 3000 relative to the published cost): travel incl. return + sum tardiness + max tardiness.
Usage: rt_cpsat.py <instance.json> <time_limit_s> [workers=2] [out_solution.json]
Prints one JSON line with status, objective/3000, bound/3000.
"""
import json, sys
from fractions import Fraction as F
from ortools.sat.python import cp_model

S = 1000


def sc(x):
    v = F(x) * S
    assert v.denominator == 1, ('not 3-decimal', x)
    return int(v)


def main():
    path, tl = sys.argv[1], float(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    out = sys.argv[4] if len(sys.argv) > 4 else None
    inst = json.load(open(path), parse_float=lambda s: F(s))
    pats = inst['patients']
    D = [[sc(x) for x in row] for row in inst['distances']]
    defdur = {s['id']: s['default_duration'] for s in inst['services']}
    tasks = []  # (pidx(1-based), patient, service, dur)
    for i, p in enumerate(pats):
        for r in p['required_caregivers']:
            tasks.append((i + 1, p, r['service'], sc(r.get('duration', defdur[r['service']]))))
    nT = len(tasks)
    H = (max(sc(p['time_window'][0]) for p in pats) + sum(t[3] for t in tasks)
         + sum(max(D[t[0]]) for t in tasks)
         + sum(sc(p['synchronization']['distance'][0]) for p in pats
               if p.get('synchronization', {}).get('type') == 'sequential'))
    m = cp_model.CpModel()
    St = [m.NewIntVar(sc(t[1]['time_window'][0]), H, 's%d' % j) for j, t in enumerate(tasks)]
    Td = [m.NewIntVar(0, H, 'T%d' % j) for j in range(nT)]
    for j, t in enumerate(tasks):
        m.Add(Td[j] >= St[j] - sc(t[1]['time_window'][1]))
    Mx = m.NewIntVar(0, H, 'Mx')
    for j in range(nT):
        m.Add(Mx >= Td[j])
    assign = {}
    travel_terms = []
    for c in inst['caregivers']:
        k = c['id']
        elig = [j for j, t in enumerate(tasks) if t[2] in c['abilities']]
        arcs = []
        node = {j: n + 1 for n, j in enumerate(elig)}
        used = m.NewBoolVar('used_%s' % k)
        arcs.append((0, 0, used.Not()))
        for j in elig:
            x = m.NewBoolVar('x_%s_%d' % (k, j)); assign[(k, j)] = x
            arcs.append((node[j], node[j], x.Not()))
            a = m.NewBoolVar('dep_%s_%d' % (k, j)); arcs.append((0, node[j], a))
            m.Add(St[j] >= D[0][tasks[j][0]]).OnlyEnforceIf(a)
            travel_terms.append((a, D[0][tasks[j][0]]))
            b = m.NewBoolVar('ret_%s_%d' % (k, j)); arcs.append((node[j], 0, b))
            travel_terms.append((b, D[tasks[j][0]][0]))
            for j2 in elig:
                if j2 == j or tasks[j2][0] == tasks[j][0]:
                    continue
                y = m.NewBoolVar('y_%s_%d_%d' % (k, j, j2)); arcs.append((node[j], node[j2], y))
                dd = D[tasks[j][0]][tasks[j2][0]]
                m.Add(St[j2] >= St[j] + tasks[j][3] + dd).OnlyEnforceIf(y)
                travel_terms.append((y, dd))
        m.AddCircuit(arcs)
    for j in range(nT):
        m.AddExactlyOne([assign[(c['id'], j)] for c in inst['caregivers'] if (c['id'], j) in assign])
    # double-service patients
    byp = {}
    for j, t in enumerate(tasks):
        byp.setdefault(t[0], []).append(j)
    for pi, js in byp.items():
        if len(js) == 2:
            j1, j2 = js  # listed order = precedence order
            for c in inst['caregivers']:
                if (c['id'], j1) in assign and (c['id'], j2) in assign:
                    m.AddBoolOr([assign[(c['id'], j1)].Not(), assign[(c['id'], j2)].Not()])
            sy = pats[pi - 1]['synchronization']
            if sy['type'] == 'simultaneous':
                m.Add(St[j2] == St[j1])
            else:
                lo, hi = sy['distance']
                m.Add(St[j2] - St[j1] >= sc(lo)); m.Add(St[j2] - St[j1] <= sc(hi))
    obj = sum(l * w for l, w in travel_terms) + sum(Td) + Mx
    m.Minimize(obj)
    sol = cp_model.CpSolver()
    sol.parameters.max_time_in_seconds = tl
    sol.parameters.num_workers = workers
    sol.parameters.random_seed = 7
    st = sol.Solve(m)
    res = dict(instance=path.split('/')[-1], status=sol.StatusName(st), workers=workers, time_limit=tl,
               wall=round(sol.WallTime(), 2))
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res['obj_scaled'] = int(sol.ObjectiveValue()); res['cost'] = sol.ObjectiveValue() / (3 * S)
        res['bound'] = sol.BestObjectiveBound() / (3 * S)
        if out:
            routes = []
            for c in inst['caregivers']:
                k = c['id']
                js = sorted([j for j in range(nT) if (k, j) in assign and sol.Value(assign[(k, j)])],
                            key=lambda j: sol.Value(St[j]))
                locs = [dict(patient=tasks[j][1]['id'], service=tasks[j][2],
                             arrival_time=sol.Value(St[j]) / S,
                             departure_time=(sol.Value(St[j]) + tasks[j][3]) / S) for j in js]
                routes.append(dict(caregiver_id=k, locations=locs))
            json.dump(dict(routes=routes), open(out, 'w'), indent=1)
    print(json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
