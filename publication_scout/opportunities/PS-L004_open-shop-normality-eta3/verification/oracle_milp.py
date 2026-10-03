"""Exact normality oracle 2 (independent): disjunctive big-M MILP solved by HiGHS (scipy.optimize.milp),
with CONTINUOUS start times (the definition, no integrality assumption). Different algorithm (LP-based
branch and bound) and different model from oracle_cpsat.py. Does not import oracle_cpsat."""
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from common import target
def normal(inst, time_limit=300.0):
    T = target(inst)
    ops = [(i, j, p) for j, job in enumerate(inst) for i, p in enumerate(job) if p > 0]
    nop = len(ops)
    pairs = [(a, b) for a in range(nop) for b in range(a + 1, nop)
             if ops[a][0] == ops[b][0] or ops[a][1] == ops[b][1]]
    nv = nop + len(pairs); M = float(T)
    rows, lo, hi = [], [], []
    for k, (a, b) in enumerate(pairs):
        pa, pb = ops[a][2], ops[b][2]; y = nop + k
        # y=1: a before b: s_a + p_a <= s_b  <=>  s_a - s_b + M*y <= M - p_a
        r = np.zeros(nv); r[a] = 1; r[b] = -1; r[y] = M; rows.append(r); lo.append(-np.inf); hi.append(M - pa)
        # y=0: b before a: s_b + p_b <= s_a  <=>  s_b - s_a - M*y <= -p_b
        r = np.zeros(nv); r[b] = 1; r[a] = -1; r[y] = -M; rows.append(r); lo.append(-np.inf); hi.append(-pb)
    lb = np.zeros(nv); ub = np.array([T - o[2] for o in ops] + [1] * len(pairs), dtype=float)
    integ = np.array([0] * nop + [1] * len(pairs))
    cons = [LinearConstraint(np.array(rows), lo, hi)] if rows else []
    res = milp(c=np.zeros(nv), constraints=cons, integrality=integ, bounds=Bounds(lb, ub),
               options={"time_limit": time_limit, "presolve": True})
    if res.status == 0:
        return True, {(o[0], o[1]): float(res.x[k]) for k, o in enumerate(ops)}
    if res.status == 2: return False, None
    return None, None
