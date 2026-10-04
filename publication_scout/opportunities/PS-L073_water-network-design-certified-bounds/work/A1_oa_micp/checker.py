"""Definition-level feasibility + cost checker for a pipe-sizing design of a MINLPLib waternd_* instance.

Given one diameter option per pipe, the hydraulic state is unique: heads h solve
   sum_out q - sum_in q = c_j at every junction j,  q_a = phi^{-1}((h_i - h_j)/R_a),
   phi(q) = q|q|^0.852,  R_a = 1/(K_a * (1.27323954473516*Area)^2.435),  reservoir heads fixed.
(The heads minimise the strictly convex dual function Phi(h) = sum_a |dh_a|^g/(g R_a^{1/1.852}) - sum_j c_j h_j,
 g = 1 + 1/1.852, so the solution is unique.)  The design is feasible iff hlo_j <= h_j <= hup_j and |q_a| <= v_a*Area_a.
Solve: scipy L-BFGS on Phi, then Newton in mpmath (50 digits) on the conservation equations.
This file does not import the MILP code; it shares only the instance parser.
"""
import json
import sys

import mpmath as mp
import numpy as np
from scipy.optimize import minimize

from wnd_instance import parse

ALPHA = mp.mpf('1.852')
mp.mp.dps = 50


def resistances(inst, design):
    R = []
    for a, k in zip(inst['arcs'], design):
        area = mp.mpf(repr(a['options'][k]['area']))
        R.append(1 / (mp.mpf(repr(a['K'])) * (mp.mpf('1.27323954473516') * area) ** mp.mpf('2.435')))
    return R


def solve_heads(inst, design):
    J = list(inst['junc'])
    idx = {n: t for t, n in enumerate(J)}
    H = {s: mp.mpf(repr(v)) for s, v in inst['reservoirs'].items()}
    R = resistances(inst, design)
    Rf = np.array([float(r) for r in R])
    c = np.array([inst['junc'][n] for n in J])
    g = 1 + 1 / 1.852
    ends = [(a['i'], a['j']) for a in inst['arcs']]

    def headvec(h, n):
        return h[idx[n]] if n in idx else float(H[n])

    def phi_obj(h):
        f = -c @ h
        grad = -c.copy()
        for (i, j), r in zip(ends, Rf):
            dh = headvec(h, i) - headvec(h, j)
            f += abs(dh) ** g / (g * r ** (1 / 1.852))
            q = np.sign(dh) * (abs(dh) / r) ** (1 / 1.852)
            if i in idx:
                grad[idx[i]] += q
            if j in idx:
                grad[idx[j]] -= q
        return f, grad
    h0 = np.full(len(J), float(max(H.values())) - 1.0)
    res = minimize(phi_obj, h0, jac=True, method='L-BFGS-B', options=dict(maxiter=20000, gtol=1e-13, ftol=1e-16))
    h = [mp.mpf(x) for x in res.x]

    def F(hv):
        out = [-mp.mpf(repr(inst['junc'][n])) for n in J]
        Jm = mp.zeros(len(J), len(J))
        qs = []
        for (i, j), r in zip(ends, R):
            hi = hv[idx[i]] if i in idx else H[i]
            hj = hv[idx[j]] if j in idx else H[j]
            dh = hi - hj
            q = mp.sign(dh) * (abs(dh) / r) ** (1 / ALPHA)
            dq = (1 / ALPHA) * (abs(dh) / r) ** (1 / ALPHA - 1) / r if dh != 0 else mp.mpf(10) ** 30
            qs.append(q)
            for n, s in ((i, 1), (j, -1)):
                if n in idx:
                    out[idx[n]] += s * q
                    for m, t in ((i, 1), (j, -1)):
                        if m in idx:
                            Jm[idx[n], idx[m]] += s * t * dq
        return out, Jm, qs
    for it in range(60):
        out, Jm, qs = F(h)
        r = max(abs(x) for x in out)
        if r < mp.mpf(10) ** -40:
            break
        step = mp.lu_solve(Jm, mp.matrix(out))
        lam = mp.mpf(1)
        while True:
            hn = [h[t] - lam * step[t] for t in range(len(J))]
            on, _, _ = F(hn)
            if max(abs(x) for x in on) < r or lam < mp.mpf(10) ** -12:
                break
            lam /= 2
        h = hn
    out, Jm, qs = F(h)
    return {n: h[idx[n]] for n in J}, qs, max(abs(x) for x in out)


def check(inst, design):
    assert len(design) == len(inst['arcs'])
    cost = sum(a['options'][k]['cost'] for a, k in zip(inst['arcs'], design))
    heads, qs, resid = solve_heads(inst, design)
    lo_m = min(heads[n] - mp.mpf(repr(inst['hlo'][n])) for n in heads)
    up_m = min(mp.mpf(repr(inst['hup'][n])) - heads[n] for n in heads)
    vel_m = min(mp.mpf(repr(a['v'])) * mp.mpf(repr(a['options'][k]['area'])) - abs(q)
                for a, k, q in zip(inst['arcs'], design, qs))
    feas = lo_m >= 0 and up_m >= 0 and vel_m >= 0
    return dict(cost=cost, feasible=bool(feas), min_head_margin=float(lo_m), min_upper_margin=float(up_m),
                min_velocity_margin=float(vel_m), conservation_residual=float(resid), n_arcs=len(design),
                n_junctions=len(heads))


if __name__ == '__main__':
    inst = parse(sys.argv[1])
    design = json.load(open(sys.argv[2]))['design']
    r = check(inst, design)
    print(json.dumps(r, indent=1))
    print('checked 1 design:', inst['name'], 'arcs', r['n_arcs'], 'junctions', r['n_junctions'])
