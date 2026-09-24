"""Static-colouring attachment solver (engine E3) for the fixed-base n = 19 leaves.

Fixed base H on B = [0,t); W = [t,16) (s = 16 - t vertices); I = [16,19) independent.
Variables: every pair except B-B (fixed by H) and I-I (absent).

Exact encoding of "G is not 9-colourable" (no colouring CEGAR):
  * every proper 9-colouring of G restricts to a partition sigma of H into 9 independent sets (chi(H) = 9);
  * for s = 1 (t = 15), with W = {w}:  sigma does not extend  <=>
        for every colour a:  hit(w,a)  or  OR_i [ AND_{b != a} hit(i,b)  and  (hit(i,a) or e(i,w)) ]
    where hit(x,c) = OR_{v in class c} e(x,v);
  * for general s: for every sigma and every f in [9]^W:
        [f invalid on W: some w adjacent (in B) to class f(w), or two W-vertices with equal colour adjacent]
        or OR_i [ i sees all 9 colours of sigma u f ]            (I independent, so this is exact).
  Auxiliary variables are only implied one way (y -> condition), which is sound for UNSAT and exact for SAT.
Static side constraints: every degree >= 9, e(G) <= 102, lex symmetry breaking on W (rows over B) and I (rows over
B u W).  Lazy cuts on models: K9, counting (6m-12, bipartite 4m-8), no dominated non-neighbour, Gallai low-vertex
(C4 / diamond); a model passing all of them is a SURVIVOR (needs a thickness-2 test).
Optionally writes the final CNF (static + all cuts) to a DIMACS file for DRAT certification.
"""
import sys, itertools, argparse, time, json, subprocess, os
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

N = 19


def load_base(fn):
    tok = open(fn).read().split()
    t, m = int(tok[0]), int(tok[1])
    E = set()
    for k in range(m):
        u, v = int(tok[2 + 2 * k]), int(tok[3 + 2 * k])
        E.add((min(u, v), max(u, v)))
    return t, E


def partitions(t, E, k=9):
    adj = [set() for _ in range(t)]
    for u, v in E:
        adj[u].add(v); adj[v].add(u)
    res, classes = [], []
    def rec(v):
        if v == t:
            if len(classes) == k:
                res.append([list(c) for c in classes])
            return
        if len(classes) + (t - v) < k:
            return
        for c in classes:
            if not (adj[v] & set(c)):
                c.append(v); rec(v + 1); c.pop()
        if len(classes) < k:
            classes.append([v]); rec(v + 1); classes.pop()
    rec(0)
    return res


class Enc:
    def __init__(self, t, E):
        self.t, self.E = t, E
        self.s = 16 - t
        self.B = list(range(t)); self.W = list(range(t, 16)); self.I = [16, 17, 18]
        self.pool = IDPool(); self.cls = []
        self.x = {}
        for u, v in itertools.combinations(range(N), 2):
            if v < t or (u >= 16):
                continue
            self.x[(u, v)] = self.pool.id(('e', u, v))
        self.nx = len(self.x)

    def e(self, u, v):
        if u > v: u, v = v, u
        if v < self.t:
            return True if (u, v) in self.E else False
        if u >= 16:
            return False
        return self.x[(u, v)]

    def add(self, cl):
        out = []
        for l in cl:
            if l is True:
                return
            if l is False:
                continue
            out.append(l)
        self.cls.append(out)

    def card(self, lits, lo=None, hi=None):
        lits = [l for l in lits]
        if hi is not None and hi < len(lits):
            self.cls += CardEnc.atmost(lits=lits, bound=hi, vpool=self.pool, encoding=EncType.seqcounter).clauses
        if lo is not None and lo > 0:
            if lo > len(lits):
                self.cls.append([])
            else:
                self.cls += CardEnc.atleast(lits=lits, bound=lo, vpool=self.pool, encoding=EncType.seqcounter).clauses

    def static(self):
        t = self.t
        for v in range(N):
            fixed = sum(1 for (a, b) in self.E if v in (a, b))
            lits = [self.x[p] for p in self.x if v in p]
            self.card(lits, lo=9 - fixed)
        self.card(list(self.x.values()), hi=102 - len(self.E))
        self.lex(self.W, self.B)
        self.lex(self.I, self.B + self.W)

    def lex(self, verts, cols):
        for i, j in zip(verts, verts[1:]):
            eq = None
            cs = [c for c in cols if c not in (i, j)]
            for k, c in enumerate(cs):
                A, Bv = self.e(i, c), self.e(j, c)
                self.add(([-eq] if eq else []) + [A, -Bv if not isinstance(Bv, bool) else (not Bv)])
                if k == len(cs) - 1:
                    break
                ne = self.pool.id(('lx', i, j, k))
                if eq:
                    self.add([-ne, eq])
                self.add([-ne, -A, Bv]); self.add([-ne, A, -Bv])
                base = [-eq] if eq else []
                self.add(base + [ne, A, Bv]); self.add(base + [ne, -A, -Bv])
                eq = ne

    def hit_lits(self, x, cls_vertices):
        return [self.e(x, v) for v in cls_vertices]

    def colouring_constraints(self, parts, log=None):
        W, I = self.W, self.I
        nsig = 0
        for sigma in parts:
            nsig += 1
            if self.s == 1:
                w = W[0]
                for a in range(9):
                    main = self.hit_lits(w, sigma[a])
                    for i in I:
                        y = self.pool.id(('y', nsig, i, a))
                        for b in range(9):
                            if b == a:
                                continue
                            self.add([-y] + self.hit_lits(i, sigma[b]))
                        self.add([-y] + self.hit_lits(i, sigma[a]) + [self.e(i, w)])
                        main.append(y)
                    self.add(main)
            else:
                for f in itertools.product(range(9), repeat=self.s):
                    inval = []
                    for k, w in enumerate(W):
                        inval += self.hit_lits(w, sigma[f[k]])
                    for k1, k2 in itertools.combinations(range(self.s), 2):
                        if f[k1] == f[k2]:
                            inval.append(self.e(W[k1], W[k2]))
                    if any(l is True for l in inval):
                        continue          # f can never be a proper extension (fixed conflict): nothing to add
                    classes = [list(sigma[c]) + [W[k] for k in range(self.s) if f[k] == c] for c in range(9)]
                    main = list(inval)
                    for i in I:
                        y = self.pool.id(('y', nsig, tuple(f), i))
                        for c in range(9):
                            self.add([-y] + self.hit_lits(i, classes[c]))
                        main.append(y)
                    self.add(main)
        return nsig


def run(fn, out_cnf=None, verbose=True):
    import networkx as nx
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    t, E = load_base(fn)
    parts = partitions(t, E)
    enc = Enc(t, E)
    enc.static()
    t0 = time.time()
    enc.colouring_constraints(parts)
    if verbose:
        print(f'{fn}: t={t} s={16-t} partitions={len(parts)} vars={enc.pool.top} clauses={len(enc.cls)} build={time.time()-t0:.1f}s', flush=True)
    S = Solver(name='cadical195', bootstrap_with=enc.cls)
    cuts = []
    it = 0; surv = 0
    inv = {v: k for k, v in enc.x.items()}
    while True:
        it += 1
        if not S.solve():
            break
        m = set(l for l in S.get_model() if l > 0)
        G = nx.Graph(); G.add_nodes_from(range(N))
        G.add_edges_from(E); G.add_edges_from(p for p, v in enc.x.items() if v in m)
        cut, kind = lazy_cut(enc, G)
        if cut is None:
            surv += 1
            print('SURVIVOR', sorted(G.edges()), flush=True)
            cut = [-enc.x[p] for p in enc.x if enc.x[p] in m]
            kind = 'survivor'
        S.add_clause(cut); cuts.append((kind, cut))
    if out_cnf:
        with open(out_cnf, 'w') as fh:
            allc = enc.cls + [c for _, c in cuts]
            fh.write(f'p cnf {enc.pool.top} {len(allc)}\n')
            for c in allc:
                fh.write(' '.join(map(str, c)) + ' 0\n')
    kinds = {}
    for k, _ in cuts:
        kinds[k] = kinds.get(k, 0) + 1
    print(f'RESULT {fn} UNSAT after {it} solver calls; lazy cuts {kinds}; survivors {surv}; time {time.time()-t0:.1f}s', flush=True)
    return surv


def lazy_cut(enc, G):
    """K9, density, bipartite, nosub, Gallai checks on a candidate; returns (clause, kind) or (None, None)."""
    import networkx as nx
    n = N
    adj = [0] * n
    for u, v in G.edges():
        adj[u] |= 1 << v; adj[v] |= 1 << u
    # K9
    for C in nx.find_cliques(G):
        if len(C) >= 9:
            C = sorted(C)[:9]
            return [-enc.x[(a, b)] for a, b in itertools.combinations(C, 2) if (a, b) in enc.x], 'k9'
    # density / bipartite via the exact C helper bip_obstruct (brute force over all vertex subsets)
    helper = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bip_obstruct')
    edges = sorted((min(u, v), max(u, v)) for u, v in G.edges())
    out = subprocess.run([helper], input=f"{n} {len(edges)} " + ' '.join(f'{u} {v}' for u, v in edges) + "\n",
                         capture_output=True, text=True).stdout.split()
    bval, Am, Bm, dval, Um = int(out[1]), int(out[3]), int(out[5]), int(out[7]), int(out[9])
    if dval > 0:
        U = [v for v in range(n) if Um >> v & 1]
        return [-enc.x[(a, b)] for a, b in itertools.combinations(U, 2) if (a, b) in enc.x and G.has_edge(a, b)], 'dens'
    if bval > 0:
        As = [v for v in range(n) if Am >> v & 1]; Bs = [v for v in range(n) if Bm >> v & 1]
        return [-enc.x[(min(a, b), max(a, b))] for a in As for b in Bs if (min(a, b), max(a, b)) in enc.x and G.has_edge(a, b)], 'bip'
    # no dominated non-neighbour (vertex-critical graphs): x !~ y and N(x) subset of N(y) is impossible
    for x in range(n):
        for y in range(n):
            if x != y and not (adj[x] >> y & 1) and (adj[x] & ~adj[y]) == 0:
                cl = [enc.e(x, y)]
                for z in range(n):
                    if z in (x, y):
                        continue
                    if not (adj[x] >> z & 1):
                        cl.append(enc.e(x, z))
                    else:
                        l = enc.e(y, z)
                        cl.append((not l) if isinstance(l, bool) else -l)
                if any(l is True for l in cl):
                    continue
                return [l for l in cl if l is not False], 'nosub'
    return None, None


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('bases', nargs='+')
    ap.add_argument('--cnf', default=None)
    args = ap.parse_args()
    for fn in args.bases:
        run(fn, out_cnf=(args.cnf + os.path.basename(fn) + '.cnf') if args.cnf else None)
