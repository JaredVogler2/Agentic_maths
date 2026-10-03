"""Certified upper bound C(G) <= C by an LP-based branch-and-bound tree with exact-rational leaf certificates.

Model: variables x_h (hexagonal faces), y_e (edges); rows: vertex cover equalities (=1); global cuts: {0,1/2}-CG cuts
from vertex sets S (see lp_cert.py; each is valid for every integral Clar cover, recomputed by the checker from S).
Tree: each internal node branches on one variable j into children with j fixed to 0 and to 1 (bounds [l,u]).
Leaf certificate: duals (pi per vertex, mu >= 0 per cut). For any x feasible at the node,
    c^T x <= pi^T 1 + mu^T g + sum_j max(l_j r_j, u_j r_j),   r = c - A^T pi - G^T mu,
evaluated exactly with Fractions. A leaf is closed if this bound is < C+1 (objective c = hexagon indicator), or if
the same expression with c = 0 is < 0 (Farkas: node infeasible). The tree covers every integral point because the
root has bounds [0,1] and every split is {x_j = 0} | {x_j = 1}. check_tree() re-verifies everything from scratch.
"""
import json, sys, time
from fractions import Fraction
import numpy as np
import highspy
from clar_tools import hexes_edges
from lp_cert import candidate_sets, cut_row

class Model:
    def __init__(self, adj):
        self.adj = adj
        self.n = len(adj)
        self.faces, self.hexes, self.edges = hexes_edges(adj)
        self.nx = len(self.hexes); self.N = self.nx + len(self.edges)
        self.cover = [[] for _ in range(self.n)]
        for i, f in enumerate(self.hexes):
            for v in f: self.cover[v].append(i)
        for j, (a, b) in enumerate(self.edges):
            self.cover[a].append(self.nx + j); self.cover[b].append(self.nx + j)
        self.cuts = []  # list of (S, idx, val, rhs)

    def add_cut(self, S):
        idx, val, rhs = cut_row(S, self.hexes, self.edges, self.nx)
        self.cuts.append((sorted(S), idx, val, rhs))

    def exact_bound(self, pi, mu, lo, up, zero_cost=False):
        """pi: list of Fractions (len n); mu: dict cut index -> Fraction >= 0; lo/up: per-variable bounds (0/1)."""
        col = [Fraction(0)] * self.N
        for v in range(self.n):
            p = pi[v]
            if p:
                for j in self.cover[v]: col[j] += p
        ub = sum(pi, Fraction(0))
        for k, m in mu.items():
            assert m >= 0
            S, idx, val, rhs = self.cuts[k]
            ub += m * rhs
            for i, c in zip(idx, val): col[i] += m * c
        for j in range(self.N):
            c = 0 if (zero_cost or j >= self.nx) else 1
            r = c - col[j]
            ub += max(lo[j] * r, up[j] * r)
        return ub

def frac(x, den):
    return Fraction(x).limit_denominator(den)

class BB:
    def __init__(self, adj, C, cand_maxfaces=4, cut_rounds=20, verbose=False, node_limit=10**6, time_limit=None, local_rounds=3):
        self.M = Model(adj); self.C = C; self.verbose = verbose
        self.node_limit = node_limit; self.time_limit = time_limit
        M = self.M
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        for i in range(M.N): h.addVar(0, 1)
        h.changeColsCost(M.nx, np.arange(M.nx, dtype=np.int32), np.array([-1.0] * M.nx))
        for v in range(M.n):
            h.addRow(1, 1, len(M.cover[v]), np.array(M.cover[v], dtype=np.int32), np.ones(len(M.cover[v])))
        self.h = h
        # root cut loop over candidate face unions
        cand = candidate_sets(adj, M.faces, cand_maxfaces)
        rows = [cut_row(S, M.hexes, M.edges, M.nx) for S in cand]
        used = set()
        import scipy.sparse as sp
        ri, ci, vv = [], [], []
        for k, (idx, val, rhs) in enumerate(rows):
            ri += [k] * len(idx); ci += idx; vv += val
        self.pool = sp.csr_matrix((np.array(vv, dtype=float), (np.array(ri), np.array(ci))), shape=(len(rows), M.N))
        self.pool_rhs = np.array([r[2] for r in rows], dtype=float)
        self.pool_sets = cand; self.pool_rows = rows; self.pool_used = used
        self.local_rounds = local_rounds
        for r in range(cut_rounds):
            h.run(); sol = np.array(h.getSolution().col_value)
            viol = []
            for k, (idx, val, rhs) in enumerate(rows):
                if k in used: continue
                if idx and float(np.dot(sol[idx], val)) > rhs + 1e-6: viol.append((float(np.dot(sol[idx], val)) - rhs, k))
            if not viol: break
            viol.sort(reverse=True)
            for _, k in viol[:1000]:
                used.add(k); M.add_cut(cand[k])
                idx, val, rhs = rows[k]
                h.addRow(-highspy.kHighsInf, rhs, len(idx), np.array(idx, dtype=np.int32), np.array(val, dtype=float))
        h.run()
        self.root_lp = -h.getInfo().objective_function_value
        self.tree = []  # nodes: dict(id, fix, kind, ...)

    def solve_node(self, lo, up):
        h = self.h
        h.changeColsBounds(self.M.N, np.arange(self.M.N, dtype=np.int32), np.array(lo, dtype=float), np.array(up, dtype=float))
        h.run()
        st = h.getModelStatus()
        return st

    def leaf_cert(self, lo, up, infeasible):
        M = self.M; h = self.h
        n = M.n
        if infeasible:
            has, ray = h.getDualRay()
            if not has: return None
            cands = [list(ray)]
            cands.append([-r for r in ray])
        else:
            rd = list(h.getSolution().row_dual)
            cands = [[-d for d in rd]]
        for vec in cands:
            for den in (10**4, 10**6, 10**9, 10**12):
                pi = [frac(x, den) for x in vec[:n]]
                mu = {}
                for k, x in enumerate(vec[n:]):
                    f = frac(x, den)
                    if f > 0: mu[k] = f
                ub = M.exact_bound(pi, mu, lo, up, zero_cost=infeasible)
                if (infeasible and ub < 0) or (not infeasible and ub < self.C + 1):
                    return {'pi': {str(v): str(pi[v]) for v in range(n) if pi[v]}, 'mu': {str(k): str(m) for k, m in mu.items()},
                            'bound': str(ub)}
        return None

    def run(self):
        t0 = time.time()
        M = self.M
        stack = [(dict(), 0)]
        nid = 0
        self.tree = []
        while stack:
            if len(self.tree) >= self.node_limit or (self.time_limit and time.time() - t0 > self.time_limit):
                return False
            fix, depth = stack.pop()
            lo = [0] * M.N; up = [1] * M.N
            for j, b in fix.items(): lo[j] = up[j] = b
            st = self.solve_node(lo, up)
            node = {'fix': {str(j): b for j, b in fix.items()}}
            if st == highspy.HighsModelStatus.kInfeasible:
                cert = self.leaf_cert(lo, up, True)
                if cert is None: raise RuntimeError('no Farkas certificate')
                node.update(kind='infeasible', cert=cert); self.tree.append(node); continue
            assert st == highspy.HighsModelStatus.kOptimal, self.h.modelStatusToString(st)
            obj = -self.h.getInfo().objective_function_value
            for _ in range(self.local_rounds):
                if obj < self.C + 1 - 1e-7: break
                sol = np.array(self.h.getSolution().col_value)
                vio = self.pool @ sol - self.pool_rhs
                order = [k for k in np.argsort(-vio)[:300] if vio[k] > 1e-6 and k not in self.pool_used][:100]
                if not order: break
                for k in order:
                    self.pool_used.add(k); M.add_cut(self.pool_sets[k])
                    idx, val, rhs = self.pool_rows[k]
                    self.h.addRow(-highspy.kHighsInf, rhs, len(idx), np.array(idx, dtype=np.int32), np.array(val, dtype=float))
                self.h.run()
                if self.h.getModelStatus() != highspy.HighsModelStatus.kOptimal: break
                obj = -self.h.getInfo().objective_function_value
            if self.h.getModelStatus() == highspy.HighsModelStatus.kInfeasible:
                cert = self.leaf_cert(lo, up, True)
                if cert is None: raise RuntimeError('no Farkas certificate')
                node.update(kind='infeasible', cert=cert); self.tree.append(node); continue
            if obj < self.C + 1 - 1e-7:
                cert = self.leaf_cert(lo, up, False)
                if cert is not None:
                    node.update(kind='bound', cert=cert); self.tree.append(node); continue
            sol = np.array(self.h.getSolution().col_value)
            # integral and > C would refute the claim
            frac_j = [(abs(sol[j] - 0.5), j) for j in range(M.N) if 1e-6 < sol[j] < 1 - 1e-6 and j not in fix]
            if not frac_j:
                return 'counter'  # integral solution with value > C (claim false or numerical issue)
            # branch on the most fractional hexagon variable if any, else edge
            hx = [(a, j) for a, j in frac_j if j < M.nx]
            _, j = min(hx) if hx else min(frac_j)
            node.update(kind='branch', var=j); self.tree.append(node)
            for b in (0, 1):
                f2 = dict(fix); f2[j] = b
                stack.append((f2, depth + 1))
            if self.verbose and len(self.tree) % 200 == 0:
                print('nodes', len(self.tree), 'stack', len(stack), round(time.time() - t0, 1), flush=True)
        return True

    def export(self):
        return {'C': self.C, 'n': self.M.n, 'hexes': self.M.hexes, 'edges': self.M.edges, 'cuts': [S for S, _, _, _ in self.M.cuts], 'tree': self.tree}

def check_tree(adj, data):
    """Independent re-check of a stored tree certificate. Returns (ok, n_leaves, n_nodes)."""
    M = Model(adj); C = data['C']
    for S in data['cuts']: M.add_cut(S)
    nodes = {}
    for nd in data['tree']:
        key = frozenset((int(j), b) for j, b in nd['fix'].items())
        assert key not in nodes
        nodes[key] = nd
    # coverage: walk from root
    leaves = 0
    stack = [frozenset()]
    while stack:
        key = stack.pop()
        nd = nodes[key]
        lo = [0] * M.N; up = [1] * M.N
        for j, b in key: lo[j] = up[j] = b
        if nd['kind'] == 'branch':
            j = nd['var']
            assert all(j != jj for jj, _ in key)
            stack.append(key | {(j, 0)}); stack.append(key | {(j, 1)})
            continue
        pi = [Fraction(0)] * M.n
        for v, p in nd['cert']['pi'].items(): pi[int(v)] = Fraction(p)
        mu = {int(k): Fraction(m) for k, m in nd['cert']['mu'].items()}
        ub = M.exact_bound(pi, mu, lo, up, zero_cost=(nd['kind'] == 'infeasible'))
        if nd['kind'] == 'infeasible': assert ub < 0
        else: assert ub < C + 1
        leaves += 1
    return True, leaves, len(nodes)
