#!/usr/bin/env python3
"""PS-A03 search engine for 3-player undirected Shapley network design games (float screening + pattern LPs).
Nothing computed here is a result: every instance is re-certified in exact arithmetic (verify/check3.py and the two
pilot checkers) after integer rounding.

Game: undirected simple graph on vertices 0..n-1, 3 pairs (s_i, t_i); strategies = simple paths.
Profiles are indexed by (a, b, c) (path indices of players 1, 2, 3), flattened in C order.

Vectorised Nash test: the cost of player i for switching to path Q depends only on the other players' paths:
dev_i(Q | P_-i) = sum_e A_i[Q, e] c_e / (load_-i(e) + 1), and own_i(P) = dev_i(P_i | P_-i).  So for player 1 the
matrix D1[b, c, Q] gives both, and gap_1(a, b, c) = D1[b, c, a] - min_Q D1[b, c, Q] >= 0 (NE iff all gaps <= 0).

Pattern LP (variables: edge costs x >= 0, normalised cost(O) = 1):
  max cost(N)  s.t.  cost(O) <= cost(U) for all minimal union masks U;  N is an NE with margin dN;
  for every profile P that is cheaper than N at the current point: one chosen disjunct, either
  cost(P) >= cost(N)  or  dev_i(Q | P_-i) <= own_i(P) - d  for one (i, Q).
The disjunctions are generated lazily ("dive"); a "polish" re-derives all choices at the current point."""
import time
import numpy as np
import networkx as nx
from scipy.optimize import linprog

UB = 6.0          # WLOG upper bound on normalised edge costs (see README, search section)


class Game:
    def __init__(self, n, edges, pairs):
        self.n = n
        self.E = [tuple(sorted(e)) for e in edges]
        self.m = len(self.E)
        eidx = {e: i for i, e in enumerate(self.E)}
        G = nx.Graph()
        G.add_nodes_from(range(n))
        G.add_edges_from(self.E)
        self.pairs = [tuple(p) for p in pairs]
        self.A, self.plist, self.pmask = [], [], []
        for (s, t) in self.pairs:
            P = [sorted(eidx[tuple(sorted((p[j], p[j + 1])))] for j in range(len(p) - 1))
                 for p in nx.all_simple_paths(G, s, t)]
            A = np.zeros((len(P), self.m))
            for a, p in enumerate(P):
                A[a, p] = 1.0
            self.A.append(A)
            self.plist.append(P)
            self.pmask.append(np.array([sum(1 << e for e in p) for p in P], dtype=np.int64))
        self.S = [len(P) for P in self.plist]
        m1, m2, m3 = self.pmask
        U = (m1[:, None, None] | m2[None, :, None] | m3[None, None, :]).ravel()
        self.nprof = U.size
        self.Uuniq, self.prof2U = np.unique(U, return_inverse=True)
        self.prof2U = self.prof2U.ravel()
        self.Ubits = ((self.Uuniq[:, None] >> np.arange(self.m)) & 1).astype(float)
        uu = self.Uuniq
        minimal = np.ones(len(uu), dtype=bool)
        for j in range(len(uu)):
            u = uu[j]
            if np.any(((uu & u) == uu) & (uu != u)):
                minimal[j] = False
        self.minimal = np.nonzero(minimal)[0]
        self._phi = None

    @property
    def Phi(self):
        """unique rows H(n_e(P)) (Rosenthal potential coefficients) over all profiles P."""
        if self._phi is None:
            A1, A2, A3 = self.A
            load = (A1[:, None, None, :] + A2[None, :, None, :] + A3[None, None, :, :]).reshape(-1, self.m)
            Hv = np.array([0.0, 1.0, 1.5, 11.0 / 6.0])
            self._phi = np.unique(Hv[load.astype(int)], axis=0)
        return self._phi

    # ---------------------------------------------------------------- evaluation
    def unflat(self, P):
        S1, S2, S3 = self.S
        return (P // (S2 * S3), (P // S3) % S2, P % S3)

    def costs(self, x):
        cu = self.Ubits @ x
        return cu, cu[self.prof2U]

    def gaps(self, x):
        A1, A2, A3 = self.A
        L = A2[:, None, :] + A3[None, :, :]
        D = (x / (L + 1.0)) @ A1.T                                   # S2 x S3 x S1
        g = (D - D.min(axis=2, keepdims=True)).transpose(2, 0, 1)    # S1 x S2 x S3
        L = A1[:, None, :] + A3[None, :, :]
        D = (x / (L + 1.0)) @ A2.T                                   # S1 x S3 x S2
        g = np.maximum(g, (D - D.min(axis=2, keepdims=True)).transpose(0, 2, 1))
        L = A1[:, None, :] + A2[None, :, :]
        D = (x / (L + 1.0)) @ A3.T                                   # S1 x S2 x S3
        g = np.maximum(g, D - D.min(axis=2, keepdims=True))
        return g.ravel()

    def pos(self, x, margin=0.0):
        """float PoS; profiles whose largest unilateral improvement is <= margin*OPT count as equilibria."""
        cu, cp = self.costs(x)
        opt = cu.min()
        g = self.gaps(x)
        ne = g <= margin * opt + 1e-12 * (1 + cp)
        k = np.argmin(np.where(ne, cp, np.inf))
        return cp[k] / opt, int(k), opt

    # ---------------------------------------------------------------- linear forms
    def others_load(self, P, i):
        idx = self.unflat(P)
        L = np.zeros(self.m)
        for j in range(3):
            if j != i:
                L += self.A[j][idx[j]]
        return L, idx

    def dev_rows(self, P, i):
        """rows r_Q with r_Q @ x = dev_i(Q | P_-i) - own_i(P), for all Q != P_i."""
        L, idx = self.others_load(P, i)
        A = self.A[i]
        R = (A - A[idx[i]]) / (L + 1.0)
        keep = np.arange(len(A)) != idx[i]
        return R[keep], np.nonzero(keep)[0]


class PatternLP:
    def __init__(self, g, N, O, d=1e-5, dN=1e-5):
        self.g, self.N, self.O, self.d, self.dN = g, N, O, d, dN
        self.uN = g.Ubits[g.prof2U[N]]
        self.uO = g.Ubits[O]
        rows, rhs = [], []
        for U in g.minimal:
            if U != O:
                rows.append(self.uO - g.Ubits[U])
                rhs.append(0.0)
        for i in range(3):
            R, _ = g.dev_rows(N, i)
            for r in R:
                rows.append(-r)
                rhs.append(-dN)
        self.base_rows, self.base_rhs = rows, rhs
        self.choice = {}          # profile -> (row, rhs, tag)

    def option_rows(self, P):
        """all disjuncts of profile P: list of (row, rhs, tag); row @ x <= rhs."""
        g = self.g
        opts = [(self.uN - g.Ubits[g.prof2U[P]], 0.0, ('nc',))]
        for i in range(3):
            R, Qs = g.dev_rows(P, i)
            for r, Q in zip(R, Qs):
                opts.append((r, -self.d, ('dev', i, int(Q))))
        return opts

    def solve(self, phi_cuts=True):
        while True:
            rows = self.base_rows + [c[0] for c in self.choice.values()]
            rhs = self.base_rhs + [c[1] for c in self.choice.values()]
            res = linprog(-self.uN, A_ub=np.array(rows) if rows else None, b_ub=np.array(rhs) if rows else None,
                          A_eq=self.uO[None, :], b_eq=[1.0], bounds=[(0.0, UB)] * self.g.m, method='highs')
            if res.status != 0:
                return None, None
            x = res.x
            if not phi_cuts:
                return x, -res.fun
            # valid cut: from any profile P, best-response dynamics reach an NE N' with
            # cost(N) <= cost(N') <= Phi(N') <= Phi(P); add the most violated one lazily
            pv = self.g.Phi @ x
            j = int(np.argmin(pv))
            if pv[j] >= self.uN @ x - 1e-9:
                return x, -res.fun
            self.base_rows.append(self.uN - self.g.Phi[j])
            self.base_rhs.append(0.0)

    def violators(self, x):
        g = self.g
        _, cp = g.costs(x)
        gap = g.gaps(x)
        cN = cp[self.N]
        bad = np.nonzero((cp < cN - 1e-9) & (gap < 0.5 * self.d))[0]
        return bad[np.argsort(cp[bad])], cp, gap

    def pick(self, P, x, rng, greedy=0.8):
        opts = self.option_rows(P)
        viol = np.array([o[0] @ x - o[1] for o in opts])      # > 0 means violated
        order = np.argsort(viol)
        if rng is None or rng.random() < greedy:
            j = order[0]
        else:
            j = order[rng.integers(0, min(3, len(order)))]
        return opts[j]

    def dive(self, x0=None, rng=None, greedy=0.8, max_iter=60, cap=300):
        x, val = self.solve()
        it = 0
        while x is not None and it < max_iter:
            it += 1
            bad, cp, gap = self.violators(x)
            if len(bad) == 0:
                return x, val, it
            for P in bad[:cap]:
                P = int(P)
                if P in self.choice:
                    continue
                o = self.pick(P, x, rng, greedy)
                self.choice[P] = o
            x, val = self.solve()
        return None, None, it


def best_choice_at(plp, x, window):
    """for every profile cheaper than cost(N) + window at x: the disjunct with the largest slack at x."""
    g = plp.g
    _, cp = g.costs(x)
    cN = cp[plp.N]
    cand = np.nonzero(cp < cN + window)[0]
    same = g.prof2U[cand] == g.prof2U[plp.N]
    cand = cand[~same]
    ch = {}
    for P in cand:
        P = int(P)
        opts = plp.option_rows(P)
        slack = np.array([o[1] - o[0] @ x for o in opts])
        ch[P] = opts[int(np.argmax(slack))]
    return ch


def polish(g, x, d=1e-5, dN=1e-5, rounds=6, window=0.05, rng=None):
    """re-derive N (best robust NE), O (cheapest minimal mask) and all choices at x; re-solve; repeat."""
    best_x, best_val = x, None
    for r in range(rounds):
        v, N, opt = g.pos(best_x, margin=0.5 * d)
        cu, cp = g.costs(best_x)
        O = int(g.minimal[np.argmin(cu[g.minimal])])
        if best_val is None:
            best_val = v
        if g.prof2U[N] == O:
            return best_x, best_val
        plp = PatternLP(g, N, O, d, dN)
        plp.choice = best_choice_at(plp, best_x / cu[O], window)
        xn, val, it = plp.dive(rng=rng, greedy=1.0)
        if xn is None:
            return best_x, best_val
        vn, _, _ = g.pos(xn, margin=0.5 * d)
        if vn > best_val + 1e-10:
            best_x, best_val = xn, vn
        else:
            break
    return best_x, best_val


def random_pattern(g, rng, sigma=1.0):
    """random log-normal costs; N = a most expensive NE, O = the optimum at those costs."""
    x = np.exp(sigma * rng.standard_normal(g.m))
    cu, cp = g.costs(x)
    gap = g.gaps(x)
    ne = np.nonzero(gap <= 1e-12 * (1 + cp))[0]
    if len(ne) == 0:
        return None
    costs_ne = cp[ne]
    top = ne[costs_ne >= costs_ne.max() - 1e-12]
    N = int(top[rng.integers(0, len(top))])
    O = int(g.minimal[np.argmin(cu[g.minimal])])
    if g.prof2U[N] == O:
        # all equilibria optimal at this point: pick a random non-optimal profile as N instead
        nonopt = np.nonzero(g.prof2U != O)[0]
        if len(nonopt) == 0:
            return None
        N = int(nonopt[rng.integers(0, len(nonopt))])
    return N, O


def search_instance(g, seconds, seed, d=1e-5, max_restarts=10 ** 9, greedy=0.8):
    rng = np.random.default_rng(seed)
    t0 = time.time()
    best = (1.0, None)
    restarts = 0
    while time.time() - t0 < seconds and restarts < max_restarts:
        restarts += 1
        pat = random_pattern(g, rng)
        if pat is None:
            continue
        N, O = pat
        plp = PatternLP(g, N, O, d, d)
        x0, ub = plp.solve()
        if x0 is None or ub <= best[0] + 1e-9:
            continue
        x, val, it = plp.dive(rng=rng, greedy=greedy)
        if x is None:
            continue
        x, v = polish(g, x, d, d, rng=rng)
        if v > best[0] + 1e-10:
            best = (v, x.copy())
    return best, restarts


class BnB:
    """Depth-first branch and bound over the disjunctions of a pattern (N, O).  Each node is an LP; its value is an
    upper bound for the subtree (more constraints can only lower it).  A leaf (no violator) is feasible: every profile
    cheaper than N has a strictly improving deviation (margin d) or was constrained.  Exhaustive (node limit not hit)
    => the incumbent is the maximum over this pattern (up to the margins and LP tolerances)."""

    def __init__(self, g, N, O, d=1e-5, dN=1e-5, incumbent=1.0, node_limit=20000, time_limit=60.0, branch='cheapest'):
        self.plp = PatternLP(g, N, O, d, dN)
        self.inc = incumbent
        self.inc_x = None
        self.nodes = 0
        self.node_limit = node_limit
        self.time_limit = time_limit
        self.t0 = time.time()
        self.branch = branch
        self.exhausted = True

    def run(self):
        self._rec()
        return self.inc, self.inc_x

    def _rec(self):
        if self.nodes >= self.node_limit or time.time() - self.t0 > self.time_limit:
            self.exhausted = False
            return
        self.nodes += 1
        x, val = self.plp.solve()
        if x is None or val <= self.inc + 1e-9:
            return
        bad, cp, gap = self.plp.violators(x)
        if len(bad) == 0:
            self.inc, self.inc_x = val, x.copy()
            return
        if self.branch == 'cheapest':
            P = int(bad[0])
        else:                                   # most violated in cost
            P = int(bad[np.argmin(cp[bad])])
        opts = self.plp.option_rows(P)
        viol = np.array([o[0] @ x - o[1] for o in opts])
        for j in np.argsort(viol):
            self.plp.choice[P] = opts[j]
            self._rec()
            del self.plp.choice[P]
            if self.nodes >= self.node_limit or time.time() - self.t0 > self.time_limit:
                self.exhausted = False
                return


def first_leaf(g, N, O, incumbent, node_limit=150, time_limit=5.0, d=1e-5):
    """DFS over disjuncts (min-violation first) that stops at the first leaf better than the incumbent."""
    b = BnB(g, N, O, d, d, incumbent=incumbent, node_limit=node_limit, time_limit=time_limit)

    def rec():
        if b.inc_x is not None or b.nodes >= b.node_limit or time.time() - b.t0 > b.time_limit:
            return
        b.nodes += 1
        x, val = b.plp.solve()
        if x is None or val <= b.inc + 1e-9:
            return
        bad, cp, gap = b.plp.violators(x)
        if len(bad) == 0:
            b.inc, b.inc_x = val, x.copy()
            return
        P = int(bad[0])
        opts = b.plp.option_rows(P)
        viol = np.array([o[0] @ x - o[1] for o in opts])
        for j in np.argsort(viol):
            b.plp.choice[P] = opts[j]
            rec()
            del b.plp.choice[P]
            if b.inc_x is not None:
                return
    rec()
    return b.inc_x, b.nodes


def hill_climb(g, x, seconds, rng, d=1e-5, sigma=0.03):
    """multiplicative-noise hill climbing on the robust float PoS (near-equilibria within d/2 count as equilibria)."""
    best = g.pos(x, margin=0.5 * d)[0]
    t0 = time.time()
    while time.time() - t0 < seconds:
        y = x * np.exp(sigma * rng.standard_normal(g.m))
        v = g.pos(y, margin=0.5 * d)[0]
        if v > best + 1e-12:
            best, x = v, y
    return x, best


def heuristic_search(g, seconds, seed, d=1e-5, hc_frac=0.15, bnb_frac=0.0, bnb_nodes=300):
    """random patterns -> first-leaf DFS above the incumbent -> LP polish; then hill climbing + polish."""
    rng = np.random.default_rng(seed)
    t0 = time.time()
    best_v, best_x = 1.0, None
    tries = leaves = 0
    t_pat = seconds * (1 - hc_frac - bnb_frac)
    while time.time() - t0 < t_pat:
        tries += 1
        if rng.random() < 0.5:
            pat = random_pattern(g, rng, sigma=float(rng.choice([0.5, 1.0, 2.0])))
        else:
            N = int(rng.integers(g.nprof))
            O = int(g.minimal[rng.integers(len(g.minimal))])
            pat = None if g.prof2U[N] == O else (N, O)
        if pat is None:
            continue
        x, nodes = first_leaf(g, pat[0], pat[1], best_v, time_limit=max(0.2, t_pat - (time.time() - t0)))
        if x is None:
            continue
        leaves += 1
        x, v = polish(g, x, d, d, rng=rng)
        if v > best_v + 1e-10:
            best_v, best_x = v, x.copy()
    # phase 2: node-limited branch and bound on random patterns, pruned against the incumbent
    while time.time() - t0 < t_pat + seconds * bnb_frac:
        N = int(rng.integers(g.nprof))
        O = int(g.minimal[rng.integers(len(g.minimal))])
        if g.prof2U[N] == O:
            continue
        tries += 1
        b = BnB(g, N, O, d, d, incumbent=best_v, node_limit=bnb_nodes,
                time_limit=max(0.1, t_pat + seconds * bnb_frac - (time.time() - t0)))
        val, x = b.run()
        if x is None:
            continue
        leaves += 1
        x, v = polish(g, x, d, d, rng=rng)
        if v > best_v + 1e-10:
            best_v, best_x = v, x.copy()
    if best_x is not None and hc_frac > 0:
        x, v = hill_climb(g, best_x.copy(), seconds * hc_frac, rng, d)
        x, v = polish(g, x, d, d, rng=rng)
        if v > best_v + 1e-10:
            best_v, best_x = v, x.copy()
    return best_v, best_x, tries, leaves
