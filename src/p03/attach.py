"""Attachment search for the n=19, alpha>=3 branch of the Earth-Moon small-order problem.

Setting (EpsilonPhoenix, Section 3, applied at n=19): G is 10-critical on 19 vertices, K9-free, min degree >= 9,
e(G) <= 102, I an independent triple, Q a 9-critical subgraph of G-I on t vertices, W = V(G-I) \\ V(Q), s = 16-t.
Given a base H = G[V(Q)] (a fixed graph on t vertices, from an exhaustive list), search for the remaining edges:
  W-B, W-W, I-B, I-W   (B = V(Q); I independent; G[B] = H exactly)
subject to: every vertex degree >= 9; e(G) <= 102; G not 9-colourable; and necessary biplanarity counting
conditions: every U with |U|>=3 spans <= 6|U|-12 edges; every bipartite subgraph on A u B (disjoint, |A|+|B|>=3)
has <= 4(|A|+|B|)-8 edges; no K9.
All conditions except the static ones are enforced lazily with valid clauses (each cut excludes only graphs that
violate the condition, since fixed edges never disappear and cut clauses are monotone).
Survivors of all cuts are reported (they then need a genuine thickness-2 test).
Symmetry breaking: W-vertices sorted by their rows over B (lex non-increasing); I-vertices sorted by their rows over
B u W (lex non-increasing).  Sound: relabelling new vertices within W (resp. I) preserves every other constraint.
"""
import sys, itertools, json, time, argparse, ast, subprocess, os
import networkx as nx
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

HERE = os.path.dirname(os.path.abspath(__file__))
BIP = os.path.join(HERE, 'bip_obstruct')


def colour9(n, adj):
    """exact 9-colouring via SAT; returns list or None"""
    pool = IDPool(); cl = []
    for v in range(n):
        cl.append([pool.id((v, c)) for c in range(9)])
    for u in range(n):
        for v in adj[u]:
            if u < v:
                for c in range(9):
                    cl.append([-pool.id((u, c)), -pool.id((v, c))])
    with Solver(name='cadical195', bootstrap_with=cl) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
        return [next(c for c in range(9) if pool.id((v, c)) in m) for v in range(n)]


def obstructions(n, edges):
    """exact densest-excess and bipartite-excess via the C helper"""
    inp = f"{n} {len(edges)} " + ' '.join(f'{u} {v}' for u, v in edges) + '\n'
    out = subprocess.run([BIP], input=inp, capture_output=True, text=True).stdout.split()
    # B val A mask B mask D val U mask
    bval, Am, Bm, dval, Um = int(out[1]), int(out[3]), int(out[5]), int(out[7]), int(out[9])
    return bval, Am, Bm, dval, Um


class Attach:
    def __init__(self, H_edges, t, s, emax=102, mindeg=9):
        self.t, self.s = t, s
        self.n = n = t + s + 3
        self.B = list(range(t)); self.W = list(range(t, t + s)); self.I = list(range(t + s, n))
        self.fixed = set((min(u, v), max(u, v)) for u, v in H_edges)
        self.pool = IDPool(); self.cls = []
        self.var = {}
        for u, v in itertools.combinations(range(n), 2):
            if u < t and v < t:
                continue                    # inside base: fixed
            if u in self.I and v in self.I:
                continue                    # I independent
            self.var[(u, v)] = self.pool.id(('e', u, v))
        # degrees
        for v in range(n):
            fixed_deg = sum(1 for e in self.fixed if v in e)
            lits = [x for e, x in self.var.items() if v in e]
            need = mindeg - fixed_deg
            if need > len(lits):
                self.cls.append([])  # infeasible
            elif need > 0:
                self.cls += CardEnc.atleast(lits=lits, bound=need, vpool=self.pool, encoding=EncType.seqcounter).clauses
        budget = emax - len(self.fixed)
        allv = list(self.var.values())
        if budget < 0:
            self.cls.append([])
        elif budget < len(allv):
            self.cls += CardEnc.atmost(lits=allv, bound=budget, vpool=self.pool, encoding=EncType.seqcounter).clauses
        self.lex(self.W, self.B)
        self.lex(self.I, self.B + self.W)

    def X(self, u, v):
        return self.var.get((min(u, v), max(u, v)))

    def lex(self, verts, cols):
        for i, j in zip(verts, verts[1:]):
            eq_prev = None
            for k, c in enumerate(cols):
                A = self.X(i, c); Bv = self.X(j, c)
                if eq_prev is None:
                    self.cls.append([A, -Bv])
                else:
                    self.cls.append([-eq_prev, A, -Bv])
                if k == len(cols) - 1:
                    break
                e = self.pool.id(('lx', i, j, k))
                if eq_prev is not None:
                    self.cls.append([-e, eq_prev])
                self.cls.append([-e, -A, Bv]); self.cls.append([-e, A, -Bv])
                base = [] if eq_prev is None else [-eq_prev]
                self.cls.append(base + [e, A, Bv]); self.cls.append(base + [e, -A, -Bv])
                eq_prev = e

    def run(self, log=None, max_iter=10**7, verbose=500, cutlog=None, counting=True, stop_at_first=False):
        self.counting = counting
        self.cutlog = cutlog
        self.inv = {x: e for e, x in self.var.items()}
        t0 = time.time()
        s = Solver(name='cadical195', bootstrap_with=self.cls)
        st = {'iters': 0, 'colour': 0, 'dens': 0, 'bip': 0, 'k9': 0, 'survivors': 0}
        survivors = []
        n = self.n
        while st['iters'] < max_iter:
            st['iters'] += 1
            if not s.solve():
                break
            m = set(l for l in s.get_model() if l > 0)
            present = [e for e, x in self.var.items() if x in m]
            edges = sorted(self.fixed) + present
            adj = [set() for _ in range(n)]
            for u, v in edges:
                adj[u].add(v); adj[v].add(u)
            cut = None
            # K9
            G = nx.Graph(edges)
            for C in nx.find_cliques(G):
                if len(C) >= 9:
                    C = sorted(C[:9])
                    cut = [-self.X(u, v) for u, v in itertools.combinations(C, 2) if self.X(u, v)]
                    rec = {'kind': 'k9', 'C': C}
                    st['k9'] += 1; break
            if cut is None and self.counting:
                bval, Am, Bm, dval, Um = obstructions(n, edges)
                if dval > 0:
                    U = [v for v in range(n) if Um >> v & 1]
                    cut = [-self.X(u, v) for u, v in itertools.combinations(U, 2) if self.X(u, v) and self.X(u, v) in m]
                    rec = {'kind': 'dens', 'U': U}
                    st['dens'] += 1
                elif bval > 0:
                    A = [v for v in range(n) if Am >> v & 1]; Bs = [v for v in range(n) if Bm >> v & 1]
                    cut = [-self.X(a, b) for a in A for b in Bs if self.X(a, b) and self.X(a, b) in m]
                    rec = {'kind': 'bip', 'A': A, 'B': Bs}
                    st['bip'] += 1
            if cut is None:
                col = colour9(n, adj)
                if col is not None:
                    cut = [x for (u, v), x in self.var.items() if col[u] == col[v]]
                    rec = {'kind': 'colour', 'colouring': col}
                    st['colour'] += 1
            if cut is None:
                st['survivors'] += 1
                survivors.append(present)
                if log:
                    log.write(json.dumps({'edges': edges}) + '\n'); log.flush()
                cut = [-self.var[e] for e in present]     # block this graph and all supergraphs (to be tested!)
                rec = {'kind': 'survivor'}
                if stop_at_first:
                    st['time'] = round(time.time() - t0, 1)
                    return st, survivors
            s.add_clause(cut)
            if self.cutlog is not None:
                rec['clause'] = [[1 if l > 0 else -1] + list(self.inv[abs(l)]) for l in cut]
                self.cutlog.write(json.dumps(rec) + '\n')
            if verbose and st['iters'] % verbose == 0:
                print('   ', st, '%.0fs' % (time.time() - t0), flush=True)
        st['time'] = round(time.time() - t0, 1)
        st['status'] = 'UNSAT' if st['iters'] < max_iter else 'CAP'
        return st, survivors


def parse_sms(line):
    return [tuple(e) for e in ast.literal_eval(line.strip())]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--bases', required=True, help='SMS output file with base graphs (lines starting with [)')
    ap.add_argument('--t', type=int, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default=None, help='comma-separated base indices')
    ap.add_argument('--no-counting', action='store_true', help='positive control: disable (F1)/(F2) cuts')
    ap.add_argument('--stop-at-first', action='store_true')
    ap.add_argument('--emax', type=int, default=102, help='edge budget (102 = 6n-12; larger only for controls)')
    args = ap.parse_args()
    s_ = 16 - args.t
    lines = [l for l in open(args.bases) if l.startswith('[')]
    log = open(args.out, 'w')
    tot = {'bases': 0, 'survivors': 0}
    os.makedirs(args.out + '.cuts', exist_ok=True)
    only = set(int(x) for x in args.only.split(',')) if args.only else None
    for k, line in enumerate(lines):
        if only is not None and k not in only:
            continue
        H = parse_sms(line)
        A = Attach(H, args.t, s_, emax=args.emax)
        with open(os.path.join(args.out + '.cuts', f'base{k}.jsonl'), 'w') as cl:
            cl.write(json.dumps({'kind': 'header', 't': args.t, 's': s_, 'base_edges': sorted(A.fixed)}) + '\n')
            st, surv = A.run(log=log, cutlog=cl, counting=not args.no_counting, stop_at_first=args.stop_at_first)
            cl.write(json.dumps({'kind': 'result', 'stats': st}) + '\n')
        tot['bases'] += 1; tot['survivors'] += st['survivors']
        print(f'base {k}: e(H)={len(H)} {st}', flush=True)
    print('TOTAL', tot)
