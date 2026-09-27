#!/usr/bin/env python3
"""Feasibility pilot for PS-L029 / PS-L030 (exploratory, NOT a result).

For every vertex x of the subtour polytope SEP_n (Cook-Hougardy-Petrich lists, Boyd format) compute

    V_TSP(x) = min { x.c : c >= 0 metric, c(T) >= 1 for every Hamiltonian cycle T }       (CHP 'gap+')
    V_2EC(x) = min { x.c : c >= 0 metric, c(H) >= 1 for every 2-edge-connected spanning subgraph H }

by cutting planes (HiGHS via highspy, warm-started), and report gap(x) = 1/V(x).  alpha_n = max_x gap(x).
Since every tour is 2-edge-connected, V_2EC(x) >= V_TSP(x), so a TSP dual certificate is also a 2EC dual
certificate; V_2EC is computed only for vertices whose TSP gap exceeds the best 2EC gap found so far.

Exactness: after the float LP converges, the optimal basis is re-solved in exact rational arithmetic
(python-flint fmpq_mat) to get an exact dual y (certifies V >= sum y_H, checked exactly) and an exact primal c.
Primal feasibility of c for the FULL constraint set is re-checked with integer arithmetic for tours (Held-Karp
on integer-scaled costs) and with a MIP on integer-scaled costs for 2EC (float MIP on integer data: pilot-level).

Usage: python3 subtour_gap.py data/vertices9.txt [--max-vertices N] [--no-2ec] [--all-2ec] [--time-limit S]
"""
import sys, time, argparse, itertools, json
from fractions import Fraction
from math import lcm
import numpy as np
import highspy
import flint

INF = highspy.kHighsInf


# ----------------------------------------------------------------------------------------------- input
def read_boyd(path, max_vertices=None):
    verts = []
    with open(path) as f:
        for line in f:
            if not line.strip() or line.startswith('c'):
                continue
            vals = [Fraction(t) for t in line.split()]
            verts.append(vals)
            if max_vertices and len(verts) >= max_vertices:
                break
    m = len(verts[0])
    n = int(round((1 + (1 + 8 * m) ** 0.5) / 2))
    assert n * (n - 1) // 2 == m
    return n, verts


def edge_list(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]  # Boyd order 1-2,1-3,...,(n-1)-n


def check_sep(n, x):
    """exact check that x is in SEP_n (degree = 2, x >= 0, every cut >= 2) -- cuts by brute force (n <= 12)."""
    E = edge_list(n)
    deg = [Fraction(0)] * n
    for (i, j), v in zip(E, x):
        assert v >= 0
        deg[i] += v; deg[j] += v
    assert all(d == 2 for d in deg)
    for mask in range(1, 1 << (n - 1)):          # subsets not containing vertex n-1
        s = sum(v for (i, j), v in zip(E, x) if ((mask >> i) & 1) != ((mask >> j) & 1))
        if s < 2:
            return False
    return True


# ----------------------------------------------------------------------------------------------- tours
def held_karp(C):
    """exact min-cost Hamiltonian cycle; C is an n x n numpy array (float or int64). returns (cost, tour list)."""
    n = C.shape[0]
    N = n - 1
    big = np.iinfo(np.int64).max // 4 if C.dtype.kind == 'i' else 1e300
    dp = np.full((1 << N, N), big, dtype=C.dtype)
    par = np.full((1 << N, N), -1, dtype=np.int16)
    Cs = C[1:, 1:]
    for j in range(N):
        dp[1 << j, j] = C[0, j + 1]
    for mask in range(1, 1 << N):
        row = dp[mask]
        tot = row[:, None] + Cs
        # only j inside mask are valid predecessors
        inside = np.array([(mask >> j) & 1 for j in range(N)], dtype=bool)
        tot[~inside, :] = big
        best = tot.min(axis=0)
        arg = tot.argmin(axis=0)
        for k in range(N):
            if (mask >> k) & 1:
                continue
            nm = mask | (1 << k)
            if best[k] < dp[nm, k]:
                dp[nm, k] = best[k]
                par[nm, k] = arg[k]
    full = (1 << N) - 1
    fin = dp[full] + C[1:, 0]
    k = int(np.argmin(fin))
    cost = fin[k]
    tour = []
    mask = full
    while k >= 0:
        tour.append(k + 1)
        pk = int(par[mask, k])
        mask ^= (1 << k)
        k = pk
    tour.append(0)
    tour.reverse()
    return cost, tour


def tour_edges(tour, eidx):
    n = len(tour)
    out = []
    for a in range(n):
        u, v = tour[a], tour[(a + 1) % n]
        out.append(eidx[(min(u, v), max(u, v))])
    return sorted(out)


# ----------------------------------------------------------------------------------------------- 2EC separation
class TwoECSolver:
    """min-cost 2-edge-connected spanning subgraph for metric costs, via a persistent HiGHS MIP with degree 2..3
    (valid restriction: Monma-Munson-Pulleyblank Thm, ABEM Thm 5) and lazily added cut constraints x(delta(S)) >= 2."""

    def __init__(self, n):
        self.n = n
        self.E = edge_list(n)
        self.m = len(self.E)
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        h.setOptionValue('mip_rel_gap', 0.0)
        h.setOptionValue('mip_abs_gap', 1e-9)
        h.addVars(self.m, np.zeros(self.m), np.ones(self.m))
        h.changeColsIntegrality(self.m, np.arange(self.m, dtype=np.int32),
                                np.array([highspy.HighsVarType.kInteger] * self.m))
        for v in range(n):
            idx = [k for k, (i, j) in enumerate(self.E) if v in (i, j)]
            h.addRow(2, 3, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
        self.h = h
        self.ncuts = 0
        self.cutset = set()

    def _add_cut(self, S):
        S = frozenset(S)
        if len(S) > self.n // 2 or (2 * len(S) == self.n and 0 not in S):
            S = frozenset(range(self.n)) - S
        if S in self.cutset:
            return
        self.cutset.add(S)
        idx = [k for k, (i, j) in enumerate(self.E) if (i in S) != (j in S)]
        self.h.addRow(2, INF, len(idx), np.array(idx, dtype=np.int32), np.ones(len(idx)))
        self.ncuts += 1

    def _violated_sets(self, sel):
        # components and bridges of the selected simple graph
        import networkx as nx
        G = nx.Graph()
        G.add_nodes_from(range(self.n))
        G.add_edges_from(self.E[k] for k in sel)
        comps = list(nx.connected_components(G))
        if len(comps) > 1:
            return comps
        out = []
        for (u, v) in nx.bridges(G):
            H = G.copy(); H.remove_edge(u, v)
            out.append(nx.node_connected_component(H, u))
        return out

    def solve(self, cost):
        h = self.h
        h.changeColsCost(self.m, np.arange(self.m, dtype=np.int32), np.asarray(cost, dtype=float))
        while True:
            h.run()
            sol = h.getSolution().col_value
            sel = [k for k in range(self.m) if sol[k] > 0.5]
            bad = self._violated_sets(sel)
            if not bad:
                return sum(cost[k] for k in sel), sel
            for S in bad:
                self._add_cut(S)


# ----------------------------------------------------------------------------------------------- gap LP
class GapLP:
    def __init__(self, n, x):
        self.n = n
        self.E = edge_list(n)
        self.m = len(self.E)
        self.eidx = {e: k for k, e in enumerate(self.E)}
        self.x = x
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        h.addVars(self.m, np.zeros(self.m), np.full(self.m, INF))
        h.changeColsCost(self.m, np.arange(self.m, dtype=np.int32), np.array([float(v) for v in x]))
        # triangle rows: c_ik - c_ij - c_jk <= 0 for every triple and every choice of the 'long' edge
        self.rows = []   # ('tri', (long, a, b)) or ('H', tuple(edge indices))
        starts, idxs, vals = [], [], []
        for (i, j, k) in itertools.combinations(range(n), 3):
            for (p, q, r) in ((i, k, j), (i, j, k), (j, k, i)):   # long edge p-q, via r
                el = self.eidx[(min(p, q), max(p, q))]
                ea = self.eidx[(min(p, r), max(p, r))]
                eb = self.eidx[(min(q, r), max(q, r))]
                starts.append(len(idxs)); idxs += [el, ea, eb]; vals += [1.0, -1.0, -1.0]
                self.rows.append(('tri', (el, ea, eb)))
        nt = len(starts)
        h.addRows(nt, np.full(nt, -INF), np.zeros(nt), len(idxs), np.array(starts, dtype=np.int32),
                  np.array(idxs, dtype=np.int32), np.array(vals))
        self.h = h
        self.Hset = set()

    def add_H(self, edges):
        key = tuple(sorted(edges))
        if key in self.Hset:
            return False
        self.Hset.add(key)
        self.h.addRow(1.0, INF, len(key), np.array(key, dtype=np.int32), np.ones(len(key)))
        self.rows.append(('H', key))
        return True

    def solve(self):
        self.h.run()
        st = self.h.getModelStatus()
        assert st == highspy.HighsModelStatus.kOptimal, self.h.modelStatusToString(st)
        sol = self.h.getSolution()
        return self.h.getInfo().objective_function_value, np.array(sol.col_value)

    def cmatrix(self, c):
        C = np.zeros((self.n, self.n))
        for k, (i, j) in enumerate(self.E):
            C[i, j] = C[j, i] = c[k]
        return C

    def run(self, mode, twoec=None, stop_above=None, max_iter=500):
        """cutting-plane loop. mode 'tsp' or '2ec'. stop_above: stop early once LP value >= stop_above
        (then V >= stop_above is certified by the current dual)."""
        it = 0
        while True:
            it += 1
            if it > max_iter:
                raise RuntimeError('no convergence')
            val, c = self.solve()
            if stop_above is not None and val >= stop_above - 1e-12:
                return val, c, it, 'early'
            if mode == 'tsp':
                cost, tour = held_karp(self.cmatrix(c))
                if cost < 1 - 1e-9:
                    self.add_H(tour_edges(tour, self.eidx))
                    continue
            else:
                cost, sel = twoec.solve(c)
                if cost < 1 - 1e-9:
                    self.add_H(sel)
                    continue
            return val, c, it, 'converged'

    # ------------------------------------------------------------------------------------------- exact certificates
    def exact_certificate(self):
        """re-solve the final basis exactly. returns (V_exact, y_H dict, c_exact) or raises."""
        basis = self.h.getBasis()
        kB = highspy.HighsBasisStatus.kBasic
        colB = [k for k in range(self.m) if basis.col_status[k] == kB]
        nrows = len(self.rows)
        rowN = [r for r in range(nrows) if basis.row_status[r] != kB]
        assert len(colB) == len(rowN), (len(colB), len(rowN))
        # row coefficient accessor
        def rowcoef(r):
            kind, data = self.rows[r]
            if kind == 'tri':
                el, ea, eb = data
                return {el: 1, ea: -1, eb: -1}
            return {e: 1 for e in data}
        coefs = [rowcoef(r) for r in rowN]
        sz = len(colB)
        cpos = {e: t for t, e in enumerate(colB)}
        # dual: for basic columns e: sum_r y_r a_{r,e} = x_e  (unknowns y_r, r in rowN)
        A = flint.fmpq_mat(sz, sz)
        for t, co in enumerate(coefs):
            for e, a in co.items():
                if e in cpos:
                    A[cpos[e], t] = a
        b = flint.fmpq_mat(sz, 1, [flint.fmpq(self.x[e].numerator, self.x[e].denominator) for e in colB])
        y = A.solve(b)
        y = [Fraction(int(y[t, 0].p), int(y[t, 0].q)) for t in range(sz)]
        # dual feasibility checks (exact)
        full_y = {}
        for t, r in enumerate(rowN):
            kind = self.rows[r][0]
            if kind == 'H':
                assert y[t] >= 0, ('negative H dual', y[t])
            else:
                assert y[t] <= 0, ('positive triangle dual', y[t])
            if y[t] != 0:
                full_y[r] = y[t]
        red = list(self.x)
        for r, yr in full_y.items():
            for e, a in rowcoef(r).items():
                red[e] -= yr * a
        assert all(v >= 0 for v in red), 'dual infeasible (reduced cost < 0)'
        Vlow = sum(yr for r, yr in full_y.items() if self.rows[r][0] == 'H')
        # primal: nonbasic columns at 0; nonbasic rows tight
        P = flint.fmpq_mat(sz, sz)
        rhs = []
        for t, (r, co) in enumerate(zip(rowN, coefs)):
            for e, a in co.items():
                if e in cpos:
                    P[t, cpos[e]] = a
            rhs.append(flint.fmpq(1 if self.rows[r][0] == 'H' else 0))
        cB = P.solve(flint.fmpq_mat(sz, 1, rhs))
        c = [Fraction(0)] * self.m
        for e, t in cpos.items():
            c[e] = Fraction(int(cB[t, 0].p), int(cB[t, 0].q))
        assert all(v >= 0 for v in c)
        for r in range(nrows):
            s = sum(a * c[e] for e, a in rowcoef(r).items())
            if self.rows[r][0] == 'H':
                assert s >= 1
            else:
                assert s <= 0
        Vup = sum(ce * xe for ce, xe in zip(c, self.x))
        assert Vup == Vlow, (Vup, Vlow)
        return Vlow, full_y, c


def exact_tsp_opt(n, c):
    """exact min tour cost for rational costs c via integer scaling + Held-Karp in int64."""
    L = 1
    for v in c:
        L = lcm(L, v.denominator)
    E = edge_list(n)
    C = np.zeros((n, n), dtype=np.int64)
    for k, (i, j) in enumerate(E):
        C[i, j] = C[j, i] = int(c[k] * L)
    cost, tour = held_karp(C)
    return Fraction(int(cost), L), tour


def mip_2ec_opt_scaled(n, c):
    """min 2ECSS cost for rational metric c via integer-scaled costs (float MIP on integer data; pilot-level)."""
    L = 1
    for v in c:
        L = lcm(L, v.denominator)
    ci = [int(v * L) for v in c]
    s = TwoECSolver(n)
    val, sel = s.solve(ci)
    return Fraction(int(round(val)), L), sel


def is_metric(n, c):
    E = edge_list(n); ei = {e: k for k, e in enumerate(E)}
    g = lambda a, b: c[ei[(min(a, b), max(a, b))]]
    return all(g(i, k) <= g(i, j) + g(j, k) for i, j, k in itertools.permutations(range(n), 3))


# ----------------------------------------------------------------------------------------------- driver
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('--max-vertices', type=int, default=None)
    ap.add_argument('--no-2ec', action='store_true')
    ap.add_argument('--all-2ec', action='store_true', help='run the 2EC LP on every vertex (no pruning)')
    ap.add_argument('--tsp-stop', type=str, default=None,
                    help='rational r: stop TSP cutting planes once V >= 1/r is certified (pruning mode)')
    ap.add_argument('--time-limit', type=float, default=None)
    ap.add_argument('--json', type=str, default=None)
    ap.add_argument('--from-json', type=str, default=None, help='reuse the TSP phase stored by an earlier --json run')
    args = ap.parse_args()
    t0 = time.time()
    n, verts = read_boyd(args.path, args.max_vertices)
    print(f'n={n} vertices read: {len(verts)} from {args.path}', flush=True)
    twoec = None if args.no_2ec else TwoECSolver(n)
    stop = None if args.tsp_stop is None else 1 / float(Fraction(args.tsp_stop))
    res = []
    if args.from_json:
        res = json.load(open(args.from_json))['records']
        for r in res:
            for k in [k for k in r if k.startswith('2ec')]:
                del r[k]
    for idx, x in enumerate(verts):
        if args.from_json:
            break
        if args.time_limit and time.time() - t0 > args.time_limit:
            print(f'time limit reached after {idx} vertices', flush=True)
            break
        lp = GapLP(n, x)
        val, c, it, how = lp.run('tsp', stop_above=stop)
        Vt, yt, ct = lp.exact_certificate()
        rec = {'idx': idx, 'tsp_V': str(Vt), 'tsp_gap': str(1 / Vt) if Vt else 'inf', 'tsp_iters': it, 'tsp_stop': how,
               'tsp_rows_H': len(lp.Hset)}
        if how == 'converged':
            # full primal feasibility re-check with exact integer Held-Karp
            topt, _ = exact_tsp_opt(n, ct)
            assert topt >= 1, ('exact TSP check failed', topt)
            assert is_metric(n, ct)
            rec['tsp_exact_primal_ok'] = True
        res.append(rec)
    # 2EC phase: only vertices whose TSP gap exceeds the best 2EC gap found so far (processed in decreasing order)
    best2 = Fraction(0)
    order = sorted(range(len(res)), key=lambda t: -Fraction(res[t]['tsp_gap']) if res[t]['tsp_gap'] != 'inf' else 0)
    n2 = 0
    if twoec is not None:
        for t in order:
            if args.time_limit and time.time() - t0 > 2 * args.time_limit:
                print('2EC phase time limit', flush=True); break
            g_tsp = Fraction(res[t]['tsp_gap'])
            if not args.all_2ec and res[t]['tsp_stop'] == 'converged' and g_tsp < best2:
                break   # strict: vertices whose TSP gap ties the best 2EC gap are still solved (to list all attainers)
            if res[t]['tsp_stop'] == 'early' and not args.all_2ec and g_tsp <= best2:
                continue   # exactly certified TSP gap <= best 2EC gap, hence the 2EC gap cannot exceed it
            lp = GapLP(n, verts[res[t]['idx']])
            val, c, it, how = lp.run('2ec', twoec=twoec)
            V2, y2, c2 = lp.exact_certificate()
            g2 = 1 / V2
            n2 += 1
            res[t]['2ec_V'] = str(V2); res[t]['2ec_gap'] = str(g2); res[t]['2ec_iters'] = it
            # re-check primal feasibility of c2 for 2EC with integer-scaled MIP
            o2, _ = mip_2ec_opt_scaled(n, c2)
            assert o2 >= 1, ('2EC primal check failed', o2)
            assert is_metric(n, c2)
            res[t]['2ec_c'] = [str(v) for v in c2]
            if g2 > best2:
                best2 = g2
    dt = time.time() - t0
    conv = [r for r in res if r['tsp_stop'] == 'converged']
    best_tsp = max(Fraction(r['tsp_gap']) for r in conv) if conv else None
    att_tsp = [r['idx'] for r in conv if Fraction(r['tsp_gap']) == best_tsp]
    att_2ec = [r['idx'] for r in res if '2ec_gap' in r and Fraction(r['2ec_gap']) == best2]
    print(f'n={n}: vertices processed {len(res)}; TSP-LP converged {len(conv)}, early-stopped {len(res)-len(conv)}')
    print(f'  max TSP gap+ = {best_tsp}  attained at vertex idx {att_tsp}')
    if twoec is not None:
        print(f'  2EC LPs solved: {n2}; max 2EC gap = {best2} attained at idx {att_2ec}; 2EC MIP cuts: {twoec.ncuts}')
    print(f'  wall time {dt:.1f}s')
    if args.json:
        json.dump({'n': n, 'file': args.path, 'records': res, 'max_tsp': str(best_tsp), 'max_2ec': str(best2),
                   'seconds': dt}, open(args.json, 'w'), indent=0)


if __name__ == '__main__':
    main()
