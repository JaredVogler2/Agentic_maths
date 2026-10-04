"""Exact MICP (Fenchel-duality / content-cocontent) formulation solved by outer approximation with HiGHS.

For a fixed design with resistances R_a, (q, h) is the hydraulic solution iff
  conservation(q), and  sum_a [ R_a|q_a|^b/b + |dh_a|^g/(g R_a^{1/al}) ] <= sum_a q_a dh_a        (*)
with al=1.852, b=1+al, g=1+1/al, because Fenchel-Young gives each bracket >= q_a dh_a, with equality iff
dh_a = R_a q_a|q_a|^{al-1}.  Under conservation, sum_a q_a dh_a = sum_s H_s netout_s(q) + sum_j c_j h_j is LINEAR
(reservoir heads H_s fixed).  Disaggregating q_a = sum_p q_ap, dh_a = sum_p dh_ap with |q_ap| <= U x_ap,
|dh_ap| <= M x_ap gives an exact mixed-integer convex program (cf. Tasseff et al. 2020).
Replacing each convex univariate term by tangent lines (outer approximation) gives an MILP RELAXATION, so its
dual bound is a valid lower bound on the design cost (up to floating-point/MILP tolerances: NOT certified).
Loop: solve MILP -> design x -> independent checker; feasible => optimal (MILP bound = cost of x);
infeasible => add tangents at the MILP point and a no-good cut on x (valid because x was checked infeasible).
"""
import json
import sys
import time

import highspy
import numpy as np

from checker import check
from wnd_instance import parse

AL = 1.852
B = 1 + AL
G = 1 + 1 / AL


def build(inst, ntan=8):
    arcs = inst['arcs']
    J = list(inst['junc'])
    S = inst['reservoirs']
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    inf = highspy.kHighsInf
    hmax = max(max(inst['hup'].values()), max(S.values()))
    hmin = min(min(inst['hlo'].values()), min(S.values()))
    var = {}
    nv = [0]

    def add(lb, ub, cost=0.0, integer=False):
        h.addVar(lb, ub)
        k = nv[0]
        nv[0] += 1
        if cost:
            h.changeColCost(k, cost)
        if integer:
            h.changeColIntegrality(k, highspy.HighsVarType.kInteger)
        return k
    hv = {n: add(inst['hlo'][n], inst['hup'][n]) for n in J}
    tangents = []  # (col_t, kind, coef) kind 'q': f=c|q|^B/B ; 'd': f=c|d|^G/G
    cols = []
    for ai, a in enumerate(arcs):
        row = []
        for p, o in enumerate(a['options']):
            R = 1.0 / (a['K'] * (1.27323954473516 * o['area']) ** 2.435)
            U = a['v'] * o['area']
            M = min(hmax - hmin, R * U ** AL)
            x = add(0, 1, o['cost'], True)
            q = add(-U, U)
            d = add(-M, M)
            t = add(0, inf)
            s = add(0, inf)
            # |q| <= U x, |d| <= M x
            h.addRow(-inf, 0, 2, np.array([q, x], dtype=np.int32), np.array([1.0, -U]))
            h.addRow(-inf, 0, 2, np.array([q, x], dtype=np.int32), np.array([-1.0, -U]))
            h.addRow(-inf, 0, 2, np.array([d, x], dtype=np.int32), np.array([1.0, -M]))
            h.addRow(-inf, 0, 2, np.array([d, x], dtype=np.int32), np.array([-1.0, -M]))
            row.append(dict(x=x, q=q, d=d, t=t, s=s, R=R, U=U, M=M))
        cols.append(row)
        # sum x = 1
        idxs = np.array([r['x'] for r in row], dtype=np.int32)
        h.addRow(1, 1, len(idxs), idxs, np.ones(len(idxs)))
        # h_i - h_j - sum d = 0 (reservoir heads constant)
        ind, val, rhs = [], [], 0.0
        for n, sg in ((a['i'], 1.0), (a['j'], -1.0)):
            if n in hv:
                ind.append(hv[n]); val.append(sg)
            else:
                rhs -= sg * S[n]
        for r in row:
            ind.append(r['d']); val.append(-1.0)
        h.addRow(rhs, rhs, len(ind), np.array(ind, dtype=np.int32), np.array(val))
    # conservation at junctions
    for n in J:
        ind, val = [], []
        for ai, a in enumerate(arcs):
            sg = 1.0 if a['i'] == n else (-1.0 if a['j'] == n else 0.0)
            if sg:
                for r in cols[ai]:
                    ind.append(r['q']); val.append(sg)
        c = inst['junc'][n]
        h.addRow(c, c, len(ind), np.array(ind, dtype=np.int32), np.array(val))
    # (*) sum (t+s) - sum_s H_s netout_s(q) - sum_j c_j h_j <= 0
    ind, val = [], []
    for ai, a in enumerate(arcs):
        for r in cols[ai]:
            ind += [r['t'], r['s']]; val += [1.0, 1.0]
        for n, sg in ((a['i'], 1.0), (a['j'], -1.0)):
            if n in S:
                for r in cols[ai]:
                    ind.append(r['q']); val.append(-S[n] * sg)
    for n in J:
        ind.append(hv[n]); val.append(-inst['junc'][n])
    # merge duplicates
    acc = {}
    for i_, v_ in zip(ind, val):
        acc[i_] = acc.get(i_, 0.0) + v_
    h.addRow(-inf, 0, len(acc), np.array(list(acc), dtype=np.int32), np.array(list(acc.values())))
    st = dict(h=h, cols=cols, hv=hv, ntan=0)
    for row in cols:
        for r in row:
            for f in np.linspace(-1, 1, 2 * ntan + 1):
                add_tan(st, r, 'q', f * r['U'])
                add_tan(st, r, 'd', f * r['M'])
    return st


def add_tan(st, r, kind, z0):
    h = st['h']
    if kind == 'q':
        c, e, col, tcol = r['R'], B, r['q'], r['t']
    else:
        c, e, col, tcol = r['R'] ** (-1 / AL), G, r['d'], r['s']
    f0 = c * abs(z0) ** e / e
    g0 = c * np.sign(z0) * abs(z0) ** (e - 1)
    # t >= f0 + g0 (z - z0)  <=>  g0 z - t <= g0 z0 - f0 ; shift by tiny safety to keep it a relaxation
    rhs = g0 * z0 - f0 + 1e-9 * (1 + abs(f0))
    h.addRow(-highspy.kHighsInf, rhs, 2, np.array([col, tcol], dtype=np.int32), np.array([g0, -1.0]))
    st['ntan'] += 1


def solve(path, max_iter=200, time_limit=1200, ntan=8, mip_time=600):
    inst = parse(path)
    st = build(inst, ntan)
    h = st['h']
    h.setOptionValue('mip_rel_gap', 1e-4)
    h.setOptionValue('time_limit', float(mip_time))
    t0 = time.time()
    log = []
    best = None
    for it in range(max_iter):
        h.run()
        info = h.getInfo()
        lb = info.mip_dual_bound
        sol = np.array(h.getSolution().col_value)
        design = [int(np.argmax([sol[r['x']] for r in row])) for row in st['cols']]
        chk = check(inst, design)
        log.append(dict(iter=it, mip_status=h.modelStatusToString(h.getModelStatus()), lb=lb,
                        design_cost=chk['cost'], feasible=chk['feasible'], margin=chk['min_head_margin'],
                        vel=chk['min_velocity_margin'], ntan=st['ntan'], t=round(time.time() - t0, 1)))
        print(json.dumps(log[-1]), flush=True)
        if chk['feasible']:
            best = dict(design=design, check=chk, lb=lb)
            break
        # cuts at MILP point + no-good on infeasible design
        for row, k in zip(st['cols'], design):
            r = row[k]
            add_tan(st, r, 'q', sol[r['q']])
            add_tan(st, r, 'd', sol[r['d']])
        xs = [row[k]['x'] for row, k in zip(st['cols'], design)]
        h.addRow(-highspy.kHighsInf, len(xs) - 1, len(xs), np.array(xs, dtype=np.int32), np.ones(len(xs)))
        if time.time() - t0 > time_limit:
            break
    return inst, best, log


if __name__ == '__main__':
    path = sys.argv[1]
    out = sys.argv[2]
    inst, best, log = solve(path)
    json.dump(dict(instance=inst['name'], best=best, log=log), open(out, 'w'), indent=1)
    if best:
        print('OPTIMAL design found: cost', best['check']['cost'], 'MILP dual bound', best['lb'])
        json.dump(dict(design=best['design']), open(out.replace('.json', '_design.json'), 'w'))
    print('MILP iterations:', len(log), 'designs checked:', len(log))
