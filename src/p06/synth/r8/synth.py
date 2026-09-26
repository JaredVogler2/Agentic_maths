#!/usr/bin/env python3
"""P06 / R8: exact SAT synthesis of finite-state column transducers T(dir, q, w, P) in frame F1.

Encoding (research/P06_SYNTH_R8.md sec. 3):
  * Training objects are merged into a prefix tree.  A node is (n, all input columns read so far,
    including the look-ahead w).  Objects with the same node have the same state and the same
    output column, because the transducer is deterministic.  For 'LR' the node at step t
    (column c = t) has read columns 0..min(n-1, c+w); for 'RL' (column c = n-1-t) columns
    max(0, c-w)..n-1.
  * Every node has a predicate vector phi (all library predicates on its window).
  * Unknowns: the table cells (q, kappa):
        Tr[q,kap,q']        one-hot next state
        Src[q,kap,r,(r',d)] one-hot source cell and Cst[q,kap,r,cst] one-hot constant of the
                            output rule of row r:  y[r][c] = x[r'][c+d] + cst.
    'full' mode: kappa = phi (the key is the full predicate vector of the library).
    'select' mode: kappa = the vector of m library predicates chosen by the solver (sel[i,j];
    bits b[phi,i]; K[phi,kappa] <-> key of phi is kappa).  Class-level variables
    RT[phi,q,q'], RS[phi,q,r,si], RC[phi,q,r,ci] are the table entry seen by class phi in state q
    (K[phi,kap] & Tr[q,kap,q'] -> RT[phi,q,q'], at-most-one), so the per-node clauses do not
    multiply by 2^m.
  * Per node: state St[v,q] (runs as in SAT-based DFA identification), the chosen source value
    SV[v,r,x] and constant C[v,r,cst], and the output value E[v,r,val] (one-hot, val in 1..c+1):
        St[u,q] & RT[phi,q,q'] -> St[v,q']
        St[u,q] & RS[phi,q,r,si] -> SV[v,r,x[r'][c+d]]      (False if that cell is a sentinel)
        St[u,q] & RC[phi,q,r,ci] -> C[v,r,ci]
        SV[v,r,x] & C[v,r,cst]   -> E[v,r,x+cst]             (False if outside [1, c+1])
  * Target validity: every target inequality of F1 as a binary clause over E (within a column,
    and between consecutive columns, i.e. between a node and its parent).
  * Injectivity (per n): all pairs eagerly for every training n with at most eager_max objects
    (complete; default 450, i.e. n <= 5 for k <= 3); for larger n eager seeding with the pairs of
    objects at L1 distance 1 (neighbours), then CEGAR -- decode, find objects with equal outputs, add "outputs differ"
    clauses for colliding pairs (shared Same[v1,v2,r] variables), re-solve.  Because
    |source(n)| = |target(n)|, valid + injective on a training n = bijective at that n.
  * Optional first-order marginals ('marginals'): for every training n, column, row and value, the
    number of sources with that output entry equals the number of targets with that entry (implied by
    bijectivity; k-modulo totalizers).  They make the pigeonhole-type UNSAT proofs easy.
  * Symmetry breaking on state names: BFS-canonical numbering over the cells ordered by
    (state, key index).
  * Occam bias ('exc'): per-state default entries DTr, DSrc, DCst; exception indicators
    XT[q,kap], XO[q,kap,r] (a cell differs from its state's default).  The number of exceptions is
    minimised by DESCENT: solve without bound, then require fewer exceptions than the best
    injective solution found so far (incremental totalizer), until UNSAT (minimum proved) or a
    per-call time limit (best found, minimality not proved).  The frozen spec lists only the
    exception cells; every other cell uses its state's default.
  * Optional: Krattenthaler statistics (T2*): per-object cardinality constraints (s,t) = (s',t').
  * Inverse synthesis ('fixed' mode): the outputs are given; rules must reproduce them.
Nothing here is a bijection claim.
"""
from __future__ import annotations

import itertools
import json
import os
import random
import sys
import threading
import time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tcore as T  # noqa: E402

from pysat.formula import IDPool  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
from pysat.card import CardEnc, EncType, ITotalizer  # noqa: E402


class Synth:
    def __init__(self, cfg: dict, log=print):
        self.cfg = cfg
        self.log = log
        self.k = cfg["k"]
        self.src = cfg["src"]
        self.tgt = cfg["tgt"]
        self.dir = cfg["dir"]
        self.w = cfg["w"]
        self.Q = cfg["q"]
        self.preds = [tuple(p) for p in cfg["preds"]]
        self.rules = [tuple(r) for r in cfg["rules"]]
        self.srcs = sorted(set((r[0], r[1]) for r in self.rules))
        self.csts = sorted(set(r[2] for r in self.rules))
        assert len(self.rules) == len(self.srcs) * len(self.csts), "rules must be a product source x constant"
        self.mode = cfg.get("mode", "full")
        self.m = cfg.get("m", 0)
        self.ntrain = list(cfg["ntrain"])
        self.fixed = cfg.get("fixed")          # {n: [(X, Y), ...]} for inverse synthesis
        self.stats = cfg.get("stats", False)
        self.symbreak = cfg.get("symbreak", True)
        self.seed_nbr = cfg.get("seed_nbr", True)
        self.solver_name = cfg.get("solver", "cadical153")
        self.exc = cfg.get("exc", False)
        self.pool = IDPool()
        self.nclauses = 0
        self.conflict = None

    # -------------------------------------------------------------------------------- nodes
    def build_nodes(self):
        k, w = self.k, self.w
        nd_n, nd_c, nd_par, nd_pv, nd_win, nd_final, nd_tv = [], [], [], [], [], [], []
        index = {}
        objs = []
        pvcache = {}
        for n in self.ntrain:
            if self.fixed is not None:
                pairs = self.fixed[n]
            else:
                pairs = [(X, None) for X in T.objects(self.src, n, k)]
            cols = list(range(n)) if self.dir == "LR" else list(range(n - 1, -1, -1))
            for X, Yt in pairs:
                path = []
                parent = -1 - n
                for t, c in enumerate(cols):
                    if self.dir == "LR":
                        rev = range(0, min(n - 1, c + w) + 1) if t == 0 else ([c + w] if c + w <= n - 1 else [])
                    else:
                        rev = range(max(0, c - w), n) if t == 0 else ([c - w] if c - w >= 0 else [])
                    reveal = tuple(tuple(X[r][cc] for r in range(min(k, n - cc))) for cc in rev)
                    key = (parent, reveal)
                    vid = index.get(key)
                    if vid is None:
                        vid = len(nd_n)
                        index[key] = vid
                        win = T.window(X, n, k, c, w)
                        pk = (win, c, n)
                        pv = pvcache.get(pk)
                        if pv is None:
                            pv = tuple(T.pred_eval(p, win, c, n, k, w) for p in self.preds)
                            pvcache[pk] = pv
                        nd_n.append(n)
                        nd_c.append(c)
                        nd_par.append(parent)
                        nd_pv.append(pv)
                        nd_win.append(win)
                        nd_final.append(t == n - 1)
                        nd_tv.append(None)
                    if Yt is not None:
                        tv = tuple(Yt[r][c] for r in range(min(k, n - c)))
                        if nd_tv[vid] is None:
                            nd_tv[vid] = tv
                        elif nd_tv[vid] != tv and self.conflict is None:
                            self.conflict = {"n": n, "c": c, "X": X,
                                             "why": "same input prefix and window, different required outputs"}
                    path.append(vid)
                    parent = vid
                objs.append((n, X, tuple(path), Yt))
        self.N = len(nd_n)
        self.nd_n, self.nd_c, self.nd_par, self.nd_pv = nd_n, nd_c, nd_par, nd_pv
        self.nd_win, self.nd_final, self.nd_tv = nd_win, nd_final, nd_tv
        self.nd_rows = [min(k, nd_n[i] - nd_c[i]) for i in range(self.N)]
        self.objs = objs
        self.pvs = sorted(set(nd_pv))
        self.pv_id = {pv: i for i, pv in enumerate(self.pvs)}
        self.nd_phi = [self.pv_id[pv] for pv in nd_pv]
        self.phi_rows = [0] * len(self.pvs)
        self.phi_nonfinal = [False] * len(self.pvs)
        for i in range(self.N):
            ph = self.nd_phi[i]
            self.phi_rows[ph] = max(self.phi_rows[ph], self.nd_rows[i])
            if not self.nd_final[i]:
                self.phi_nonfinal[ph] = True

    # -------------------------------------------------------------------------------- helpers
    def v(self, *key):
        return self.pool.id(key)

    def add(self, cl):
        self.buf.append(cl)
        if len(self.buf) >= 200000:
            self.flush()

    def flush(self):
        if self.buf:
            self.S.append_formula(self.buf)
            self.nclauses += len(self.buf)
            self.buf = []

    def nkeys(self):
        return len(self.pvs) if self.mode == "full" else (1 << self.m)

    def amo(self, lits):
        for a, b in itertools.combinations(lits, 2):
            self.add([-a, -b])

    def one_hot(self, lits):
        self.add(list(lits))
        self.amo(lits)

    # class-level table entry seen by predicate class phi in state q
    def RT(self, phi, q, q2):
        return self.v("Tr", q, phi, q2) if self.mode == "full" else self.v("RT", phi, q, q2)

    def RS(self, phi, q, r, si):
        return self.v("Src", q, phi, r, si) if self.mode == "full" else self.v("RS", phi, q, r, si)

    def RC(self, phi, q, r, ci):
        return self.v("Cst", q, phi, r, ci) if self.mode == "full" else self.v("RC", phi, q, r, ci)

    # -------------------------------------------------------------------------------- encode
    def encode(self):
        k, Q, w = self.k, self.Q, self.w
        v, add = self.v, self.add
        self.S = Solver(name=self.solver_name)
        self.buf = []
        nk = self.nkeys()
        NS, NC = len(self.srcs), len(self.csts)
        # ---- table
        for q in range(Q):
            for kap in range(nk):
                self.one_hot([v("Tr", q, kap, q2) for q2 in range(Q)])
                for r in range(k):
                    self.one_hot([v("Src", q, kap, r, si) for si in range(NS)])
                    self.one_hot([v("Cst", q, kap, r, ci) for ci in range(NC)])
        # ---- Occam bias
        if self.exc:
            self.exc_lits = []
            for q in range(Q):
                self.one_hot([v("DTr", q, q2) for q2 in range(Q)])
                for r in range(k):
                    self.one_hot([v("DSrc", q, r, si) for si in range(NS)])
                    self.one_hot([v("DCst", q, r, ci) for ci in range(NC)])
                for kap in range(nk):
                    xt = v("XT", q, kap)
                    self.exc_lits.append(xt)
                    for q2 in range(Q):
                        add([xt, -v("DTr", q, q2), v("Tr", q, kap, q2)])
                    for r in range(k):
                        xo = v("XO", q, kap, r)
                        self.exc_lits.append(xo)
                        for si in range(NS):
                            add([xo, -v("DSrc", q, r, si), v("Src", q, kap, r, si)])
                        for ci in range(NC):
                            add([xo, -v("DCst", q, r, ci), v("Cst", q, kap, r, ci)])
        # ---- select mode: predicate selection, key bits, class-level table entries
        if self.mode == "select":
            m, P = self.m, len(self.preds)
            for i in range(m):
                self.one_hot([v("sel", i, j) for j in range(P + 1)])
                if i + 1 < m:
                    add([-v("sel", i + 1, 0), v("sel", i, 0)])
                    for j in range(1, P + 1):
                        add([-v("sel", i, j)] + [v("sel", i + 1, j2) for j2 in range(j + 1, P + 1)])
            for phi, pv in enumerate(self.pvs):
                tru = [j + 1 for j in range(P) if pv[j]]
                for i in range(m):
                    b = v("b", phi, i)
                    add([-b] + [v("sel", i, j) for j in tru])
                    for j in tru:
                        add([-v("sel", i, j), b])
                for kap in range(1 << m):
                    K = v("K", phi, kap)
                    lits = []
                    for i in range(m):
                        bl = v("b", phi, i) if (kap >> i) & 1 else -v("b", phi, i)
                        add([-K, bl])
                        lits.append(-bl)
                    add(lits + [K])
                rows = self.phi_rows[phi]
                for q in range(Q):
                    if self.phi_nonfinal[phi]:
                        for kap in range(1 << m):
                            K = v("K", phi, kap)
                            for q2 in range(Q):
                                add([-K, -v("Tr", q, kap, q2), v("RT", phi, q, q2)])
                        self.amo([v("RT", phi, q, q2) for q2 in range(Q)])
                    for r in range(rows):
                        for kap in range(1 << m):
                            K = v("K", phi, kap)
                            for si in range(NS):
                                add([-K, -v("Src", q, kap, r, si), v("RS", phi, q, r, si)])
                            for ci in range(NC):
                                add([-K, -v("Cst", q, kap, r, ci), v("RC", phi, q, r, ci)])
                        self.amo([v("RS", phi, q, r, si) for si in range(NS)])
                        self.amo([v("RC", phi, q, r, ci) for ci in range(NC)])
        # ---- nodes
        fixed = self.fixed is not None
        for vid in range(self.N):
            u = self.nd_par[vid]
            c = self.nd_c[vid]
            rows = self.nd_rows[vid]
            final = self.nd_final[vid]
            win = self.nd_win[vid]
            phi = self.nd_phi[vid]
            if not final:
                self.amo([v("St", vid, q) for q in range(Q)])
            srcval = [(1 if r2 == -1 else (c + 1 if r2 == -2 else (win[r2][d + w] if r2 < k else None)))
                      for (r2, d) in self.srcs]
            xs = sorted(set(x for x in srcval if x is not None))
            for r in range(rows):
                self.one_hot([v("SV", vid, r, x) for x in xs])
                self.one_hot([v("C", vid, r, ci) for ci in range(NC)])
                if not fixed:
                    self.one_hot([v("E", vid, r, val) for val in range(1, c + 2)])
                for x in xs:
                    for ci, cst in enumerate(self.csts):
                        y = x + cst
                        if fixed:
                            if y != self.nd_tv[vid][r]:
                                add([-v("SV", vid, r, x), -v("C", vid, r, ci)])
                        elif 1 <= y <= c + 1:
                            add([-v("SV", vid, r, x), -v("C", vid, r, ci), v("E", vid, r, y)])
                        else:
                            add([-v("SV", vid, r, x), -v("C", vid, r, ci)])
            qin = [0] if u < 0 else range(Q)
            for q in qin:
                pk = [] if u < 0 else [-v("St", u, q)]
                if not final:
                    for q2 in range(Q):
                        add(pk + [-self.RT(phi, q, q2), v("St", vid, q2)])
                for r in range(rows):
                    for si in range(NS):
                        x = srcval[si]
                        if x is None:
                            add(pk + [-self.RS(phi, q, r, si)])
                        else:
                            add(pk + [-self.RS(phi, q, r, si), v("SV", vid, r, x)])
                    for ci in range(NC):
                        add(pk + [-self.RC(phi, q, r, ci), v("C", vid, r, ci)])
            if self.mode == "select" and not final:
                # at least one successor state (RT has at-most-one only)
                pass
        if self.mode == "select":
            # RT/RS/RC need at-least-one where used: implied by K (exactly one kappa per phi) and the
            # one-hot table entries, through the implications above.
            pass
        # ---- target validity
        if not fixed:
            gog = self.tgt == "gog"
            for vid in range(self.N):
                c = self.nd_c[vid]
                rows = self.nd_rows[vid]
                for r in range(rows - 1):
                    for a in range(1, c + 2):
                        for b in range(1, a):
                            if gog:
                                add([-v("E", vid, r, a), -v("E", vid, r + 1, b)])
                            else:
                                add([-v("E", vid, r + 1, a), -v("E", vid, r, b)])
                u = self.nd_par[vid]
                if u < 0:
                    continue
                L, Rn = (u, vid) if self.dir == "LR" else (vid, u)
                c0 = self.nd_c[L]
                rowsL, rowsR = self.nd_rows[L], self.nd_rows[Rn]
                for r in range(rowsR):
                    for a in range(1, c0 + 2):
                        for b in range(1, a):
                            add([-v("E", L, r, a), -v("E", Rn, r, b)])
                if gog:
                    for r in range(rowsR):
                        if r + 1 >= rowsL:
                            continue
                        for a in range(1, c0 + 3):
                            for b in range(1, a - 1):
                                add([-v("E", Rn, r, a), -v("E", L, r + 1, b)])
        # ---- statistics (T2*)
        if self.stats and not fixed:
            for (n, X, path, _) in self.objs:
                s0, t0 = T.kr_stats(self.src, X, n, k)
                bycol = {self.nd_c[vid]: vid for vid in path}
                if self.tgt == "gog":
                    lits_s = [v("E", bycol[c], k - 1, c + 1) for c in range(n - k + 1)]
                    lits_t = [v("E", bycol[c], 0, 1) for c in range(n)]
                else:
                    lits_s = [v("E", bycol[c], k - 1, 1) for c in range(n - k + 1)]
                    lits_t = [v("E", bycol[c], 0, c + 1) for c in range(n)]
                for lits, bound in ((lits_s, s0), (lits_t, t0)):
                    self.flush()
                    enc = CardEnc.equals(lits=lits, bound=bound, vpool=self.pool, encoding=EncType.seqcounter)
                    for cl in enc.clauses:
                        add(cl)
        # ---- first-order marginals (implied by bijectivity): for every training n, column c, row r and value
        #      y, #{sources X : Y(X)[r][c] = y} = #{targets Z : Z[r][c] = y}  (cardinality constraints over the
        #      E literals, one input per object, so shared prefix nodes count with their multiplicity)
        self.marg_constraints = 0
        if self.cfg.get("marginals") and not fixed:
            enc_t = getattr(EncType, self.cfg.get("marg_enc", "kmtotalizer"))
            by_n = defaultdict(list)
            for (n, X, path, _) in self.objs:
                by_n[n].append(path)
            for n, paths in by_n.items():
                cnt = defaultdict(int)
                for Z in T.objects(self.tgt, n, k):
                    for r in range(k):
                        for c, val in enumerate(Z[r]):
                            cnt[(c, r, val)] += 1
                for c in range(n):
                    for r in range(min(k, n - c)):
                        for val in range(1, c + 2):
                            bound = cnt.get((c, r, val), 0)
                            lits = []
                            for path in paths:
                                vid = next(u for u in path if self.nd_c[u] == c)
                                lits.append(v("E", vid, r, val))
                            if bound == 0:
                                for L in set(lits):
                                    add([-L])
                                continue
                            if bound == len(lits):
                                for L in set(lits):
                                    add([L])
                                continue
                            self.flush()
                            encd = CardEnc.equals(lits=lits, bound=bound, vpool=self.pool, encoding=enc_t)
                            for cl in encd.clauses:
                                add(cl)
                            self.marg_constraints += 1
            self.flush()
        # ---- symmetry breaking (BFS-canonical state numbering)
        if self.symbreak and Q > 1:
            cells = [(q, kap) for q in range(Q) for kap in range(nk)]
            for j in range(1, Q):
                cand = [cc for cc in cells if cc[0] < j]
                prev = None
                for idx, (q, kap) in enumerate(cand):
                    tr = v("Tr", q, kap, j)
                    pre = v("pre", j, idx)
                    P = v("P", j, idx)
                    add([-tr, pre])
                    if prev is not None:
                        add([-prev, pre])
                        add([-pre, prev, tr])
                        add([-P, tr])
                        add([-P, -prev])
                        add([-tr, prev, P])
                    else:
                        add([-pre, tr])
                        add([-P, tr])
                        add([-tr, P])
                    prev = pre
                used = v("used", j)
                add([-used, prev])
                add([-prev, used])
                if j > 1:
                    add([-used, v("used", j - 1)])
                for (q, kap) in cells:
                    add([used, -v("Tr", q, kap, j)])
                if j + 1 < Q:
                    candn = [cc for cc in cells if cc[0] < j + 1]
                    lastj = len(cand) - 1
                    for idx in range(len(candn)):
                        pj = v("P", j + 1, idx)
                        if idx == 0:
                            add([-pj])
                        else:
                            add([-pj, v("pre", j, min(idx - 1, lastj))])
        self.flush()
        # ---- eager injectivity: all pairs for every training n with at most eager_max objects (complete),
        #      and pairs of objects at L1 distance 1 for the other n (seeding for CEGAR)
        self.seeded_pairs = 0
        self.eager_ns = []
        if not fixed:
            by_n = defaultdict(dict)
            for i, o in enumerate(self.objs):
                by_n[o[0]][o[1]] = i
            eager_max = self.cfg.get("eager_max", 450)
            for n, idx in by_n.items():
                if len(idx) <= eager_max:
                    self.eager_ns.append(n)
                    lst = sorted(idx.values())
                    for a in range(len(lst)):
                        for b in range(a + 1, len(lst)):
                            for cl in self.distinct_clauses(lst[a], lst[b]):
                                add(cl)
                            self.seeded_pairs += 1
            self.flush()
        if not fixed and self.seed_nbr:
            for n, idx in by_n.items():
                if n in self.eager_ns:
                    continue
                for X, i in idx.items():
                    for r in range(k):
                        for c in range(len(X[r])):
                            for dlt in (1,):
                                row = list(X[r])
                                row[c] += dlt
                                X2 = X[:r] + (tuple(row),) + X[r + 1:]
                                j = idx.get(X2)
                                if j is not None:
                                    for cl in self.distinct_clauses(i, j):
                                        add(cl)
                                    self.seeded_pairs += 1
            self.flush()

    # -------------------------------------------------------------------------------- solve
    def decode_outputs(self, val):
        k = self.k
        outs = []
        for (n, X, path, _) in self.objs:
            Y = [[None] * (n - r) for r in range(k)]
            for vid in path:
                c = self.nd_c[vid]
                for r in range(self.nd_rows[vid]):
                    for x in range(1, c + 2):
                        if val(self.v("E", vid, r, x)):
                            Y[r][c] = x
                            break
            outs.append(tuple(tuple(row) for row in Y))
        return outs

    def same_var(self, v1, v2, r):
        a, b = (v1, v2) if v1 < v2 else (v2, v1)
        key = ("Same", a, b, r)
        if key in self.pool.obj2id:
            return self.pool.obj2id[key], []
        s = self.pool.id(key)
        c = self.nd_c[a]
        return s, [[-self.v("E", a, r, x), -self.v("E", b, r, x), s] for x in range(1, c + 2)]

    def distinct_clauses(self, i1, i2):
        p1, p2 = self.objs[i1][2], self.objs[i2][2]
        out, big = [], []
        for t in range(len(p1)):
            a, b = p1[t], p2[t]
            if a == b:
                continue
            for r in range(self.nd_rows[a]):
                s, cls = self.same_var(a, b, r)
                out.extend(cls)
                big.append(-s)
        out.append(big)
        return out

    def _solve_limited(self, assum, limit):
        """Per-call time limit where the backend supports interrupts (glucose, minisat, maple);
        CaDiCaL in this pysat build does not, so its calls are unlimited and the caller's hard
        (process-level) timeout applies; improving solutions are checkpointed as they are found."""
        S = self.S
        if self.solver_name.startswith("cadical"):
            return S.solve(assumptions=assum)
        timer = threading.Timer(max(1.0, limit), S.interrupt)
        timer.start()
        try:
            res = S.solve_limited(assumptions=assum, expect_interrupt=True)
        finally:
            timer.cancel()
        S.clear_interrupt()
        return res

    def solve(self, time_limit=3600.0, call_limit=None, max_iter=100000, pairs_per_group=64, seed=0):
        """Returns dict(status, ...).  status SAT: 'best' = (spec, nexc) of the best injective solution;
        'exc_min_proved' tells whether minimality of the exception count was proved."""
        rng = random.Random(seed)
        t0 = time.time()
        S = self.S
        if call_limit is None:
            call_limit = time_limit
        if self.conflict is not None:
            S.delete()
            return {"status": "UNSAT", "reason": "prefix conflict", "conflict": str(self.conflict), "iters": 0,
                    "time": 0.0}
        it = added_pairs = 0
        B = tot = None
        ub = 0
        if self.exc:
            ub = min(len(self.exc_lits), self.cfg.get("exc_cap", 64))
            tot = ITotalizer(lits=self.exc_lits, ubound=ub, top_id=self.pool.top)
            S.append_formula(tot.cnf.clauses)
            self.pool.occupy(self.pool.top + 1, tot.top_id)
        best = None
        history = []
        bound_capped = False
        while True:
            it += 1
            left = time_limit - (time.time() - t0)
            if left <= 0 or it > max_iter:
                break
            assum = [-tot.rhs[B]] if (B is not None) else []
            ok = self._solve_limited(assum, min(left, call_limit))
            if ok is None:
                self.log("  solver call interrupted (iter %d, %.1fs, bound %s)" % (it, time.time() - t0, B))
                break
            if not ok:
                S.delete()
                if best is None:
                    return {"status": "UNSAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                            "seeded_pairs": self.seeded_pairs}
                return {"status": "SAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                        "best": best, "exc_min_proved": (not bound_capped), "history": history,
                        "seeded_pairs": self.seeded_pairs}
            model = S.get_model()
            tv = bytearray(max(len(model), self.pool.top) + 2)
            for lit in model:
                if lit > 0 and lit < len(tv):
                    tv[lit] = 1
            val = lambda x: x < len(tv) and tv[x] == 1  # noqa: E731
            if self.fixed is None:
                outs = self.decode_outputs(val)
                groups = defaultdict(list)
                for i, Y in enumerate(outs):
                    groups[(self.objs[i][0], Y)].append(i)
                coll = [g for g in groups.values() if len(g) > 1]
            else:
                coll = []
            if coll:
                ncoll = sum(len(g) - 1 for g in coll)
                for g in coll:
                    if len(g) * (len(g) - 1) // 2 <= pairs_per_group:
                        prs = list(itertools.combinations(g, 2))
                    else:
                        gg = list(g)
                        rng.shuffle(gg)
                        prs = list(zip(gg, gg[1:]))
                        while len(prs) < pairs_per_group:
                            prs.append(tuple(rng.sample(gg, 2)))
                    for (i1, i2) in prs:
                        for cl in self.distinct_clauses(i1, i2):
                            S.add_clause(cl)
                        added_pairs += 1
                if it % 20 == 0:
                    self.log("  cegar iter %d: %d colliding objects in %d groups, pairs so far %d, %.1fs" % (
                        it, ncoll, len(coll), added_pairs, time.time() - t0))
                continue
            spec, nexc = self.decode_table(val)
            best = (spec, nexc)
            history.append({"iter": it, "time": round(time.time() - t0, 2), "exceptions": nexc})
            ck = self.cfg.get("checkpoint")
            if ck:
                with open(ck, "a") as f:
                    f.write(json.dumps({"iter": it, "time": round(time.time() - t0, 2), "exceptions": nexc,
                                        "pairs_added": added_pairs, "spec": spec}) + "\n")
            if not self.exc:
                S.delete()
                return {"status": "SAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                        "best": best, "history": history, "seeded_pairs": self.seeded_pairs}
            self.log("  injective solution with %d exceptions (iter %d, %.1fs)" % (nexc, it, time.time() - t0))
            if nexc == 0:
                S.delete()
                return {"status": "SAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                        "best": best, "exc_min_proved": True, "history": history,
                        "seeded_pairs": self.seeded_pairs}
            B = nexc - 1
            if B >= ub:
                B = ub - 1
                bound_capped = True
        S.delete()
        if best is None:
            return {"status": "TIMEOUT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                    "seeded_pairs": self.seeded_pairs}
        return {"status": "SAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                "best": best, "exc_min_proved": False, "history": history, "seeded_pairs": self.seeded_pairs}

    # -------------------------------------------------------------------------------- decode
    def decode_table(self, val):
        """Frozen spec of the model.  With 'exc', cells equal to their state's default (on the parts
        that the training data exercise) are omitted and 'defaults' is set; returns (spec, #exceptions)."""
        Q, k = self.Q, self.k
        NS, NC = len(self.srcs), len(self.csts)
        if self.mode == "full":
            keyidx = list(range(len(self.preds)))

            def kof(vid):
                return self.nd_phi[vid]
            used_slots = None
        else:
            slots = [next(j for j in range(len(self.preds) + 1) if val(self.v("sel", i, j))) for i in range(self.m)]
            keyidx = [jj - 1 for jj in slots if jj > 0]
            used_slots = [i for i, jj in enumerate(slots) if jj > 0]

            def kof(vid):
                pv = self.nd_pv[vid]
                kap = 0
                for i, jj in enumerate(slots):
                    if jj and pv[jj - 1]:
                        kap |= (1 << i)
                return kap

        def tr_of(q, kap):
            return next(q2 for q2 in range(Q) if val(self.v("Tr", q, kap, q2)))

        def rules_of(q, kap):
            rl = []
            for r in range(k):
                si = next(s for s in range(NS) if val(self.v("Src", q, kap, r, s)))
                ci = next(c for c in range(NC) if val(self.v("Cst", q, kap, r, c)))
                rl.append(self.rules.index((self.srcs[si][0], self.srcs[si][1], self.csts[ci])))
            return rl

        exercised = {}
        for (n, X, path, _) in self.objs:
            q = 0
            for vid in path:
                kap = kof(vid)
                e = exercised.setdefault((q, kap), [False, 0])
                if not self.nd_final[vid]:
                    e[0] = True
                e[1] = max(e[1], self.nd_rows[vid])
                q = tr_of(q, kap)

        def bits_of(kap):
            if self.mode == "full":
                return "".join("1" if b else "0" for b in self.pvs[kap])
            return "".join("1" if (kap >> i) & 1 else "0" for i in used_slots)

        table = {}
        nexc = 0
        defaults = None
        if self.exc:
            defaults = {}
            for q in range(Q):
                dn = next(q2 for q2 in range(Q) if val(self.v("DTr", q, q2)))
                drl = []
                for r in range(k):
                    si = next(s for s in range(NS) if val(self.v("DSrc", q, r, s)))
                    ci = next(c for c in range(NC) if val(self.v("DCst", q, r, c)))
                    drl.append(self.rules.index((self.srcs[si][0], self.srcs[si][1], self.csts[ci])))
                defaults[q] = (dn, drl)
        for (q, kap), (nonfinal, rows) in sorted(exercised.items()):
            nxt = tr_of(q, kap)
            rl = rules_of(q, kap)
            if self.exc:
                dn, drl = defaults[q]
                eff_n = nxt if nonfinal else dn
                eff_rl = [rl[r] if r < rows else drl[r] for r in range(k)]
                e = int(eff_n != dn) + sum(int(eff_rl[r] != drl[r]) for r in range(k))
                if e:
                    table["%d|%s" % (q, bits_of(kap))] = [eff_n, eff_rl]
                    nexc += e
            else:
                table["%d|%s" % (q, bits_of(kap))] = [nxt, rl]
        spec = {"k": k, "dir": self.dir, "q": Q, "w": self.w, "preds": [list(p) for p in self.preds],
                "keyidx": keyidx, "rules": [list(r) for r in self.rules], "table": table,
                "src": self.src, "tgt": self.tgt}
        if self.exc:
            spec["defaults"] = {str(q): [dn, drl] for q, (dn, drl) in defaults.items()}
            spec["exceptions"] = int(nexc)
        spec["cells_exercised"] = len(exercised)
        return spec, nexc


def run_config(cfg: dict, log=print) -> dict:
    """Synthesize; verify on the training n.  Returns a JSON-able record."""
    t0 = time.time()
    S = Synth(cfg, log=log)
    S.build_nodes()
    tb = time.time()
    S.encode()
    te = time.time()
    rec = {"cfg": {kk: vv for kk, vv in cfg.items() if kk not in ("preds", "rules", "fixed")},
           "npreds": len(cfg["preds"]), "nrules": len(cfg["rules"]), "nodes": S.N, "distinct_pv": len(S.pvs),
           "vars": S.pool.top, "clauses": S.nclauses, "build_s": round(tb - t0, 2), "encode_s": round(te - tb, 2)}
    log("  nodes %d, distinct keys %d, vars %d, clauses %d, seeded pairs %d (build %.1fs, encode %.1fs)" % (
        S.N, len(S.pvs), S.pool.top, S.nclauses, getattr(S, "seeded_pairs", 0), tb - t0, te - tb))
    res = S.solve(time_limit=cfg.get("time_limit", 3600), call_limit=cfg.get("call_limit"),
                  pairs_per_group=cfg.get("pairs_per_group", 64), seed=cfg.get("seed", 0))
    rec.update({kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in res.items()
                if kk not in ("best",)})
    if res["status"] != "SAT":
        return rec
    spec, nexc = res["best"]
    Tt = T.Transducer(spec)
    rec["spec"] = spec
    rec["exceptions"] = nexc if cfg.get("exc") else None
    rec["table_cells"] = len(spec["table"])
    rec["key_preds"] = [T.pred_str(spec["preds"][i]) for i in spec["keyidx"]]
    tr = []
    for n in cfg["ntrain"]:
        if cfg.get("fixed") is not None:
            pairs = cfg["fixed"][n]
            bad = sum(1 for X, Y in pairs if Tt.run(X, n)[0] != Y)
            tr.append({"n": n, "count": len(pairs), "mismatches": bad, "ok": bad == 0})
        else:
            tr.append(T.evaluate(Tt, n, cfg["k"]))
    for x in tr:
        if "first_fail" in x:
            x["first_fail"] = {kk: str(vv) for kk, vv in x["first_fail"].items()}
    rec["train_eval"] = tr
    rec["train_ok"] = all(x["ok"] for x in tr)
    return rec


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    out = run_config(cfg)
    print(json.dumps({kk: vv for kk, vv in out.items() if kk != "spec"}, indent=1))
