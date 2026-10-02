"""HiGHS-based LP dual for the IRDCS exact-cover relaxation, with exact rational rounding.

Instance: points P (subset of [1, n]) and classes C (a, m) (point sets range(a, n+1, m), all inside P).
LP relaxation: y_c >= 0, sum_{c ni x} y_c = 1 (x in P), sum_{c: mod m} y_c <= 1 (each m).
Farkas / weak duality: if w : P -> Q satisfies  sum_x w(x) - sum_m max(0, max_{c of mod m} w(c)) > 0
then no 0/1 (indeed no fractional) solution exists.  We find w by solving
   max sum w - sum z   s.t.  w(c) <= z_m,  z >= 0,  -B <= w <= B,  objective <= 1
with HiGHS, then round to rationals and re-evaluate exactly; HiGHS is never trusted.
"""
from fractions import Fraction as Fr
import numpy as np
import highspy


def pts_of(n, c):
    return range(c[0], n + 1, c[1])


def exact_value(n, P, C, w):
    zs = {}
    for c in C:
        v = sum(w[x] for x in pts_of(n, c))
        if v > zs.get(c[1], 0):
            zs[c[1]] = v
    return sum(w[x] for x in P) - sum(zs.values())


def lp_dual(n, P, C, B=100.0):
    P = list(P)
    idx = {x: i for i, x in enumerate(P)}
    mods = sorted({m for _, m in C})
    midx = {m: len(P) + j for j, m in enumerate(mods)}
    nv = len(P) + len(mods)
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    lp = highspy.HighsLp()
    lp.num_col_ = nv
    cost = np.concatenate([-np.ones(len(P)), np.ones(len(mods))])  # minimise -(sum w - sum z)
    lp.col_cost_ = cost
    lp.col_lower_ = np.concatenate([-B * np.ones(len(P)), np.zeros(len(mods))])
    lp.col_upper_ = np.concatenate([B * np.ones(len(P)), np.full(len(mods), highspy.kHighsInf)])
    starts, index, value, lo, up = [0], [], [], [], []
    for c in C:
        for x in pts_of(n, c):
            index.append(idx[x]); value.append(1.0)
        index.append(midx[c[1]]); value.append(-1.0)
        starts.append(len(index)); lo.append(-highspy.kHighsInf); up.append(0.0)
    # objective cap: sum w - sum z <= 1
    index.extend(range(nv)); value.extend((-cost).tolist()); starts.append(len(index))
    lo.append(-highspy.kHighsInf); up.append(1.0)
    lp.num_row_ = len(lo)
    lp.row_lower_ = np.array(lo); lp.row_upper_ = np.array(up)
    lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(index, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(value)
    lp.a_matrix_.num_col_ = nv; lp.a_matrix_.num_row_ = len(lo)
    h.passModel(lp)
    h.run()
    if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        return None, 0.0
    sol = h.getSolution().col_value
    return {x: sol[idx[x]] for x in P}, -h.getInfo().objective_function_value


def certificate(n, P, C):
    """Exact rational w with exact_value > 0, or None."""
    wf, obj = lp_dual(n, P, C)
    if wf is None or obj < 1e-7:
        return None
    for den in (10**3, 10**5, 10**7, 10**9):
        w = {x: Fr(v).limit_denominator(den) for x, v in wf.items()}
        if exact_value(n, P, C, w) > 0:
            return w
    return None


def all_classes(n, M):
    return [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]
