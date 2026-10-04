#!/usr/bin/env python3
"""Exact integer-scaled models of the Mankowska et al. (2014) HHCRSP (IOLab JSON instances).
All data are scaled by S=1000 (distances have <=3 decimals, time data are integers; checked in data loader).
Objective (scaled, integer) = S*(travel + total tardiness + max tardiness) = 3*S*cost.
Integrality of times is w.l.o.g.: for fixed routes the timing LP has only two-variable +/-1 difference rows
(t_j - t_i >= c, z_i - t_i >= -l_i, D - z_i >= 0, sync gaps), hence a TU matrix and an integral optimum.
Horizon H = S*(max e + sum durations + sum_i max_j d_ij + sum dmin).
CORRECTION 2026-10-03 (red team I6): the original argument ("H bounds the earliest feasible schedule of any fixed
routing") is flawed: a constraint-graph path can use both tasks of a double-service patient, so sum_i max_j d_ij does not
bound it (the task-level bound exceeds H on 70/70 instances, red_team/replication/horizon_check.txt).
Valid replacement argument: in any optimal solution, every start t satisfies t <= max l + T_max <= max l + 3*cost
<= max l + 3*UB_BKS, and this is <= H on all 70 instances (same file), so H cuts no optimum of these 70 instances.
Exactness refers to the IOLab JSON instance version (3-decimal distances), not the original Mankowska distances.
NOTE: highspy and ortools 9.15 clash on HiGHS symbols in one process; run MIP backends in a separate process (run_mip.py).
Backends: CP-SAT (AddCircuit per caregiver) and a big-M MILP (HiGHS via highspy or SCIP via pyscipopt).
"""
import json, sys, time
from fractions import Fraction as F
S = 1000

def load(path):
    d = json.load(open(path))
    pats = d['patients']; n = len(pats)
    def si(x, scale):
        q = F(repr(x)) * scale if isinstance(x, float) else F(x) * scale
        assert q.denominator == 1, (x, scale); return int(q)
    dist = [[si(v, S) for v in row] for row in d['distances']]
    sdef = {s['id']: s.get('default_duration', 0) for s in d.get('services', [])}
    nodes = []  # (pid, service, patient_index, dur, e, l)
    pairs = []  # (node_a, node_b, type, dmin, dmax)
    for i, p in enumerate(pats):
        e, l = (si(x, S) for x in p['time_window'])
        ids = []
        for r in p['required_caregivers']:
            dur = si(r.get('duration', sdef.get(r['service'])), S)
            ids.append(len(nodes)); nodes.append((p['id'], r['service'], i + 1, dur, e, l))
        if len(ids) == 2:
            sy = p['synchronization']
            if sy['type'] == 'simultaneous': pairs.append((ids[0], ids[1], 0, 0))
            else: pairs.append((ids[0], ids[1], si(sy['distance'][0], S), si(sy['distance'][1], S)))
    cgs = [(c['id'], set(c['abilities'])) for c in d['caregivers']]
    maxd = sum(max(row) for row in dist)
    H = max(nd[4] for nd in nodes) + sum(nd[3] for nd in nodes) + maxd + sum(p[2] for p in pairs)
    return dict(raw=d, nodes=nodes, pairs=pairs, cgs=cgs, dist=dist, H=H)

def to_solution(inst, routes, t):
    out = {'routes': []}
    for (cid, _), r in zip(inst['cgs'], routes):
        locs = []
        for v in r:
            pid, s, _, dur, _, _ = inst['nodes'][v]
            locs.append({'patient': pid, 'service': s, 'arrival_time': t[v] / S, 'departure_time': (t[v] + dur) / S})
        out['routes'].append({'caregiver_id': cid, 'locations': locs})
    return out

def solve_cpsat(inst, tlimit=60, workers=2, hint=None, log=False, lb_only=False):
    from ortools.sat.python import cp_model
    N, D, H = inst['nodes'], inst['dist'], inst['H']
    m = cp_model.CpModel()
    V = range(len(N))
    t = [m.NewIntVar(N[v][4], H, f't{v}') for v in V]
    z = [m.NewIntVar(0, H, f'z{v}') for v in V]
    for v in V: m.Add(z[v] >= t[v] - N[v][5])
    Dm = m.NewIntVar(0, H, 'Dmax'); m.AddMaxEquality(Dm, z)
    vis = {}; arcs_all = []
    for k, (cid, ab) in enumerate(inst['cgs']):
        Vk = [v for v in V if N[v][1] in ab]
        arcs = []
        used = m.NewBoolVar(f'used{k}')
        arcs.append((0, 0, used.Not()))
        for v in Vk:
            vis[k, v] = m.NewBoolVar(f'vis{k}_{v}')
            arcs.append((v + 1, v + 1, vis[k, v].Not()))
            m.AddImplication(vis[k, v], used)
            a = m.NewBoolVar(f'x{k}_0_{v}'); arcs.append((0, v + 1, a)); arcs_all.append((a, D[0][N[v][2]]))
            m.Add(t[v] >= D[0][N[v][2]]).OnlyEnforceIf(a)
            b = m.NewBoolVar(f'x{k}_{v}_0'); arcs.append((v + 1, 0, b)); arcs_all.append((b, D[N[v][2]][0]))
        for u in Vk:
            for v in Vk:
                if u == v or N[u][0] == N[v][0]: continue  # same patient's two services never consecutive for one caregiver
                a = m.NewBoolVar(f'x{k}_{u}_{v}'); arcs.append((u + 1, v + 1, a))
                dd = D[N[u][2]][N[v][2]]; arcs_all.append((a, dd))
                m.Add(t[v] >= t[u] + N[u][3] + dd).OnlyEnforceIf(a)
        m.AddCircuit(arcs)
    for v in V:
        m.AddExactlyOne([vis[k, v] for k in range(len(inst['cgs'])) if (k, v) in vis])
    for (a, b, lo, hi) in inst['pairs']:
        m.Add(t[b] - t[a] >= lo); m.Add(t[b] - t[a] <= hi)
        for k in range(len(inst['cgs'])):
            if (k, a) in vis and (k, b) in vis: m.AddBoolOr([vis[k, a].Not(), vis[k, b].Not()])
    obj = sum(c * a for a, c in arcs_all) + sum(z) + Dm
    m.Minimize(obj)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tlimit; sv.parameters.num_workers = workers
    sv.parameters.log_search_progress = log
    t0 = time.time(); st = sv.Solve(m); el = time.time() - t0
    res = dict(status=sv.StatusName(st), lb=sv.BestObjectiveBound(), time=el)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res['ub'] = sv.ObjectiveValue()
        tv = [sv.Value(x) for x in t]
        routes = []
        for k in range(len(inst['cgs'])):
            r = sorted([v for v in V if (k, v) in vis and sv.Value(vis[k, v])], key=lambda v: tv[v]); routes.append(r)
        res['solution'] = to_solution(inst, routes, tv)
    return res

def solve_mip(inst, tlimit=60, threads=2, backend='highs'):
    """Big-M MILP: x[k,u,v] arcs incl. depot (index -1), t, z, Dmax. Time constraints with positive durations
    eliminate subtours. Returns status, primal, dual bound in scaled units."""
    N, D, H = inst['nodes'], inst['dist'], inst['H']
    V = list(range(len(N))); K = range(len(inst['cgs']))
    cols = {}; lb = []; ub = []; cost = []; integ = []
    def var(name, lo, hi, c, isint):
        cols[name] = len(lb); lb.append(lo); ub.append(hi); cost.append(c); integ.append(isint); return cols[name]
    rows = []  # (lo, hi, [(col, coef)])
    for v in V:
        var(('t', v), N[v][4], H, 0, False); var(('z', v), 0, H, 1, False)
    var('D', 0, H, 1, False)
    Vk = {k: [v for v in V if N[v][1] in inst['cgs'][k][1]] for k in K}
    for k in K:
        nodes = [-1] + Vk[k]
        for u in nodes:
            for v in nodes:
                if u == v or (u >= 0 and v >= 0 and N[u][0] == N[v][0]): continue
                pu = 0 if u < 0 else N[u][2]; pv = 0 if v < 0 else N[v][2]
                var(('x', k, u, v), 0, 1, D[pu][pv], True)
        for v in Vk[k]:  # flow conservation
            rows.append((0, 0, [(cols[('x', k, u, v)], 1) for u in [-1] + Vk[k] if ('x', k, u, v) in cols] +
                               [(cols[('x', k, v, w)], -1) for w in [-1] + Vk[k] if ('x', k, v, w) in cols]))
        rows.append((0, 1, [(cols[('x', k, -1, v)], 1) for v in Vk[k]]))  # leave depot at most once
        for u in [-1] + Vk[k]:
            for v in Vk[k]:
                if ('x', k, u, v) not in cols: continue
                if u < 0:  # t_v >= d0v * x
                    rows.append((0, float('inf'), [(cols[('t', v)], 1), (cols[('x', k, u, v)], -D[0][N[v][2]])]))
                else:  # t_v - t_u - M x >= dur+d - M
                    c = N[u][3] + D[N[u][2]][N[v][2]]; M = H + c - N[v][4]
                    rows.append((c - M, float('inf'), [(cols[('t', v)], 1), (cols[('t', u)], -1), (cols[('x', k, u, v)], -M)]))
    for v in V:  # each node served once
        rows.append((1, 1, [(cols[('x', k, u, v)], 1) for k in K for u in [-1] + Vk[k] if ('x', k, u, v) in cols]))
        rows.append((-N[v][5], float('inf'), [(cols[('z', v)], 1), (cols[('t', v)], -1)]))
        rows.append((0, float('inf'), [(cols['D'], 1), (cols[('z', v)], -1)]))
    for (a, b, lo_, hi_) in inst['pairs']:
        rows.append((lo_, hi_, [(cols[('t', b)], 1), (cols[('t', a)], -1)]))
        for k in K:
            if a in Vk[k] and b in Vk[k]:
                rows.append((-float('inf'), 1, [(cols[('x', k, u, a)], 1) for u in [-1] + Vk[k] if ('x', k, u, a) in cols] +
                                              [(cols[('x', k, u, b)], 1) for u in [-1] + Vk[k] if ('x', k, u, b) in cols]))
    t0 = time.time()
    if backend == 'highs':
        import highspy, numpy as np
        h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', float(tlimit))
        h.setOptionValue('threads', threads); h.setOptionValue('mip_rel_gap', 0.0); h.setOptionValue('mip_abs_gap', 0.0)
        inf = highspy.kHighsInf
        for j in range(len(lb)): h.addVar(lb[j], ub[j]); 
        h.changeColsCost(len(cost), np.arange(len(cost), dtype=np.int32), np.array(cost, dtype=float))
        h.changeColsIntegrality(len(integ), np.arange(len(integ), dtype=np.int32),
                                np.array([highspy.HighsVarType.kInteger if i else highspy.HighsVarType.kContinuous for i in integ]))
        for lo_, hi_, ent in rows:
            h.addRow(max(lo_, -inf), min(hi_, inf), len(ent), np.array([e[0] for e in ent], dtype=np.int32), np.array([e[1] for e in ent], dtype=float))
        h.run()
        info = h.getInfo()
        return dict(status=str(h.getModelStatus()), ub=info.objective_function_value, lb=info.mip_dual_bound, time=time.time() - t0,
                    nvars=len(lb), nrows=len(rows))
    else:
        from pyscipopt import Model, quicksum
        m = Model(); m.hideOutput(); m.setParam('limits/time', tlimit); m.setParam('limits/gap', 0.0); m.setParam('limits/absgap', 0.0)
        xs = [m.addVar(lb=lb[j], ub=ub[j], vtype='I' if integ[j] and ub[j] > 1 else ('B' if integ[j] else 'C'), obj=cost[j]) for j in range(len(lb))]
        for lo_, hi_, ent in rows:
            expr = quicksum(c * xs[j] for j, c in ent)
            if lo_ == hi_: m.addCons(expr == lo_)
            else:
                if lo_ > -float('inf'): m.addCons(expr >= lo_)
                if hi_ < float('inf'): m.addCons(expr <= hi_)
        m.optimize()
        return dict(status=m.getStatus(), ub=m.getObjVal() if m.getNSols() else None, lb=m.getDualbound(), time=time.time() - t0,
                    nvars=len(lb), nrows=len(rows))

if __name__ == '__main__':
    inst = load(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 60
    r = solve_cpsat(inst, tl)
    print({k: v for k, v in r.items() if k != 'solution'}, 'cost_ub=', r.get('ub', 0) / 3 / S, 'cost_lb=', r['lb'] / 3 / S)
