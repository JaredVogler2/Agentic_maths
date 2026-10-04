"""Exact method 2: LP-duality lower-bound certificate for the time-indexed formulation on the candidate grid.

Primal LP (relaxation of the exact grid ILP; see solve_ti.py for why the grid is w.l.o.g.):
  min sum c_{jt} x_{jt}  s.t.  sum_t x_{jt} = 1 (all j),  sum_{j, t in (t'-p, t']} x_{jt} <= 1 (all t' in Omega), x >= 0
Dual:  max sum_j u_j + sum_{t'} v_{t'}   s.t.  u_j + sum_{t' in [t, t+p)} v_{t'} <= c_{jt},  v <= 0.
Certificate: take HiGHS's floating duals v, round to rationals with v <= 0, then set
  u_j := min_t (c_{jt} - sum_{t' in [t,t+p)} v_{t'})   (exact Fractions)
which is dual feasible BY CONSTRUCTION, so LB := sum u + sum v is an exact lower bound on the LP and hence on
OPT. Since OPT is an integer, OPT >= ceil(LB).
Columns with c_{jt} > ub (ub = cost of a verified feasible schedule) are dropped: all costs are >= 0, so a
schedule using such a column costs more than ub >= OPT; the restricted problem has the same optimum. The float solver is only a heuristic for finding v; the
bound itself is checked in exact rational arithmetic. A matching upper bound is any verified feasible schedule.
"""
import bisect
from fractions import Fraction

import highspy
import numpy as np


def grid(jobs, P):
    N = len(jobs)
    return sorted({j["r"] + k * P for j in jobs for k in range(N)})


def lp_certificate(jobs, P, ub, denom=2**20, scale=None):
    N = len(jobs)
    Om = grid(jobs, P)
    T = len(Om)
    cols = []  # (j, t_index, cost)
    for j, jb in enumerate(jobs):
        for ti, t in enumerate(Om):
            c = jb["w"] * max(0, t + P - jb["d"])
            if t >= jb["r"] and c <= ub:   # columns costing more than a verified UB cannot occur in an optimum
                cols.append((j, ti, c))
    # covering: column (j,t) appears in capacity row t' iff t' in [t, t+P)
    cover = []
    for (j, ti, c) in cols:
        t = Om[ti]
        lo = ti
        hi = bisect.bisect_left(Om, t + P)
        cover.append(range(lo, hi))
    cmax = max(c for _, _, c in cols)
    sc = scale or max(1, cmax)
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("solver", "simplex")
    inf = highspy.kHighsInf
    ncol = len(cols)
    h.addVars(ncol, np.zeros(ncol), np.full(ncol, inf))
    h.changeColsCost(ncol, np.arange(ncol, dtype=np.int32), np.array([c / sc for _, _, c in cols], dtype=float))
    # rows: N assignment rows, then T capacity rows
    rows_idx = [[] for _ in range(N + T)]
    for k, (j, ti, c) in enumerate(cols):
        rows_idx[j].append(k)
        for tp in cover[k]:
            rows_idx[N + tp].append(k)
    for r in range(N + T):
        idx = np.array(rows_idx[r], dtype=np.int32)
        lo, up = (1.0, 1.0) if r < N else (-inf, 1.0)
        h.addRow(lo, up, len(idx), idx, np.ones(len(idx)))
    h.run()
    status = h.modelStatusToString(h.getModelStatus())
    lpval = h.getInfo().objective_function_value * sc
    sol = h.getSolution()
    rd = list(sol.row_dual)
    # exact certificate
    v = []
    for tp in range(T):
        val = rd[N + tp] * sc
        q = Fraction(round(val * denom), denom)
        if q > 0:
            q = Fraction(0)
        v.append(q)
    u = [None] * N
    for k, (j, ti, c) in enumerate(cols):
        red = Fraction(c) - sum((v[tp] for tp in cover[k]), Fraction(0))
        if u[j] is None or red < u[j]:
            u[j] = red
    LB = sum(u) + sum(v)
    # sanity: dual feasibility re-check (independent loop)
    for k, (j, ti, c) in enumerate(cols):
        assert u[j] + sum((v[tp] for tp in cover[k]), Fraction(0)) <= c
    assert all(x <= 0 for x in v)
    return dict(status=status, lp_float=lpval, LB=LB, ncols=ncol, grid=T)
