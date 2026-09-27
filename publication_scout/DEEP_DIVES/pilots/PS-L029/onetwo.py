#!/usr/bin/env python3
"""PS-L030 companion pilot: per-vertex 1,2-TSP gap  g12(x) = max_{c in {1,2}^E} OPT_TSP(c) / c.x  (exploratory).

Reduction: edges outside supp(x) get cost 2 w.l.o.g. (does not change c.x, cannot decrease OPT_TSP).
Per vertex: Dinkelbach iterations on alpha; inner problem = Qian et al.'s IP
    max z - alpha * c.x  s.t.  z <= c(T) for all tours T,  c_e = 1 + y_e (y binary on supp(x)), c_e = 2 off supp(x)
solved with HiGHS MIP and lazily added tours (exact Held-Karp on integer costs {1,2}).
Pruning: 1,2 costs are metric, so g12(x) <= metric gap+(x) (taken from subtour_gap.py --json output).
Usage: python3 onetwo.py data/vertices9.txt out_n9.json
"""
import sys, time, json
from fractions import Fraction
import numpy as np
import highspy
from subtour_gap import read_boyd, edge_list, held_karp, tour_edges


def inner(n, x, S, alpha, eidx):
    """max_c OPT_TSP(c) - alpha c.x over c in {1,2}^E with c=2 off S. returns (value, c(list int), opt)."""
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    k = len(S)
    xs = [float(x[e]) for e in S]
    # variables: y_0..y_{k-1} binary, z continuous in [n, 2n]
    h.addVars(k + 1, np.zeros(k + 1), np.array([1.0] * k + [2.0 * n]))
    h.changeColsIntegrality(k, np.arange(k, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * k))
    a = float(alpha)
    h.changeColsCost(k + 1, np.arange(k + 1, dtype=np.int32), np.array([-a * v for v in xs] + [1.0]))
    h.changeObjectiveSense(highspy.ObjSense.kMaximize)
    pos = {e: t for t, e in enumerate(S)}
    seen = set()
    while True:
        h.run()
        sol = h.getSolution().col_value
        y = [int(round(sol[t])) for t in range(k)]
        c = [2] * len(x)
        for e, t in pos.items():
            c[e] = 1 + y[t]
        C = np.zeros((n, n), dtype=np.int64)
        for q, (i, j) in enumerate(edge_list(n)):
            C[i, j] = C[j, i] = c[q]
        opt, tour = held_karp(C)
        opt = int(opt)
        if opt < sol[k] - 1e-7:
            te = tour_edges(tour, eidx)
            key = tuple(te)
            assert key not in seen
            seen.add(key)
            inS = [pos[e] for e in te if e in pos]
            rhs = 2 * n - len(inS)       # z - sum_{e in T cap S} y_e <= |T cap S| + 2|T \\ S|
            idx = inS + [k]
            vals = [-1.0] * len(inS) + [1.0]
            h.addRow(-highspy.kHighsInf, float(rhs), len(idx), np.array(idx, dtype=np.int32), np.array(vals))
            continue
        cx = sum(Fraction(c[e]) * x[e] for e in range(len(x)))
        return Fraction(opt) - alpha * cx, c, opt, cx


def main():
    path, js = sys.argv[1], sys.argv[2]
    t0 = time.time()
    n, verts = read_boyd(path)
    E = edge_list(n); eidx = {e: q for q, e in enumerate(E)}
    rec = {r['idx']: r for r in json.load(open(js))['records']}
    order = sorted(range(len(verts)), key=lambda i: -Fraction(rec[i]['tsp_gap']))
    best = Fraction(1); att = []; solved = 0
    for i in order:
        gplus = Fraction(rec[i]['tsp_gap'])
        if rec[i]['tsp_stop'] == 'converged' and gplus < best:
            break
        x = verts[i]
        S = [e for e in range(len(x)) if x[e] != 0]
        alpha = best
        while True:
            val, c, opt, cx = inner(n, x, S, alpha, eidx)
            r = Fraction(opt) / cx
            if val > 0:
                alpha = r
                continue
            break
        solved += 1
        # alpha is now max(best, g12(x)); r = ratio of the maximiser at the final alpha
        if alpha > best:
            best, att = alpha, [i]
        elif r == best:
            att.append(i)
    print(f'n={n}: 1,2-TSP gap = {best} attained at vertex idx {att}; vertices needing the MIP: {solved}; '
          f'{time.time()-t0:.1f}s')


if __name__ == '__main__':
    main()
