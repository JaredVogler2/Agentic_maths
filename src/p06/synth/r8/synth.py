#!/usr/bin/env python3
"""P06 / R8: exact SAT synthesis of finite-state column transducers T(dir, q, w, P) in frame F1.

Encoding (research/P06_SYNTH_R8.md sec. 3):
  * Training objects are merged into a prefix tree.  A node is (n, all input columns read so far,
    including the look-ahead w).  Objects with the same node have the same state and the same
    output column, because the transducer is deterministic.  For 'LR' the node at step t
    (column c = t) has read columns 0..min(n-1, c+w); for 'RL' (column c = n-1-t) columns
    max(0, c-w)..n-1.
  * Unknowns: the table cells (q, key):
        Tr[q,key,q']        one-hot next state
        Src[q,key,r,(r',d)] one-hot source cell and Cst[q,key,r,cst] one-hot constant of the
                            output rule of row r:  y[r][c] = x[r'][c+d] + cst.
    'full' mode: key = full predicate vector of the library.  'select' mode: key = the vector of
    m library predicates chosen by the solver (sel[i,j]; bits b[phi,i]; K[phi,kappa]).
  * Per node: state St[v,q] (runs as in SAT-based DFA identification), the chosen source value
    SV[v,r,x] and constant C[v,r,cst], and the output value E[v,r,val] (one-hot, val in 1..c+1):
        St[u,q] & K & Tr[q,key,q']        -> St[v,q']
        St[u,q] & K & Src[q,key,r,(r',d)] -> SV[v,r,x[r'][c+d]]      (False if that cell is a sentinel)
        St[u,q] & K & Cst[q,key,r,cst]    -> C[v,r,cst]
        SV[v,r,x] & C[v,r,cst]            -> E[v,r,x+cst]             (False if outside [1, c+1])
  * Target validity: every target inequality of F1 as a binary clause over E (within a column,
    and between consecutive columns, i.e. between a node and its parent).
  * Injectivity (per n): CEGAR -- decode, find objects with equal outputs, add "outputs differ"
    clauses for colliding pairs (with shared Same[v1,v2,r] variables), re-solve.  Because
    |source(n)| = |target(n)|, valid + injective on a training n = bijective at that n.
  * Symmetry breaking on state names: BFS-canonical numbering over the cells ordered by
    (state, key index).
  * Occam bias ('exc'): per-state default entries DTr, DSrc, DCst; exception indicators
    XT[q,key], XO[q,key,r]; the number of exceptions is bounded by an incremental totalizer and
    raised from 0 until SAT, so the result has the minimum number of exceptions (on the training
    data).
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
        self.eager_max = cfg.get("eager_max", 0)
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

    def keys_for_node(self, vid):
        if self.mode == "full":
            return [(self.nd_phi[vid], None)]
        phi = self.nd_phi[vid]
        return [(kap, self.v("K", phi, kap)) for kap in range(1 << self.m)]

    def one_hot(self, lits):
        self.add(list(lits))
        for a, b in itertools.combinations(lits, 2):
            self.add([-a, -b])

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
        # ---- select mode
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
        # ---- nodes
        fixed = self.fixed is not None
        for vid in range(self.N):
            u = self.nd_par[vid]
            c = self.nd_c[vid]
            rows = self.nd_rows[vid]
            final = self.nd_final[vid]
            win = self.nd_win[vid]
            if not final:
                sts = [v("St", vid, q) for q in range(Q)]
                for a, b in itertools.combinations(sts, 2):
                    add([-a, -b])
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
                pre = [] if u < 0 else [-v("St", u, q)]
                for kap, klit in self.keys_for_node(vid):
                    pk = pre if klit is None else pre + [-klit]
                    if not final:
                        for q2 in range(Q):
                            add(pk + [-v("Tr", q, kap, q2), v("St", vid, q2)])
                    for r in range(rows):
                        for si in range(NS):
                            x = srcval[si]
                            if x is None:
                                add(pk + [-v("Src", q, kap, r, si)])
                            else:
                                add(pk + [-v("Src", q, kap, r, si), v("SV", vid, r, x)])
                        for ci in range(NC):
                            add(pk + [-v("Cst", q, kap, r, ci), v("C", vid, r, ci)])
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

    def solve(self, time_limit=3600.0, max_iter=100000, pairs_per_group=64, seed=0):
        rng = random.Random(seed)
        t0 = time.time()
        S = self.S
        if self.conflict is not None:
            S.delete()
            return {"status": "UNSAT", "reason": "prefix conflict", "conflict": str(self.conflict), "iters": 0,
                    "time": 0.0}
        by_n = defaultdict(list)
        for i, o in enumerate(self.objs):
            by_n[o[0]].append(i)
        if self.fixed is None and self.eager_max:
            for n, lst in by_n.items():
                if len(lst) <= self.eager_max:
                    for i1, i2 in itertools.combinations(lst, 2):
                        for cl in self.distinct_clauses(i1, i2):
                            S.add_clause(cl)
        it = added_pairs = 0
        B = tot = None
        if self.exc:
            tot = ITotalizer(lits=self.exc_lits, ubound=len(self.exc_lits), top_id=self.pool.top)
            S.append_formula(tot.cnf.clauses)
            self.pool.occupy(self.pool.top + 1, tot.top_id)
            B = self.cfg.get("exc_min", 0)
            Bmax = min(self.cfg.get("exc_max", len(self.exc_lits)), len(self.exc_lits))
        while True:
            it += 1
            if time.time() - t0 > time_limit or it > max_iter:
                S.delete()
                return {"status": "TIMEOUT", "iters": it, "pairs_added": added_pairs,
                        "time": time.time() - t0, "exc_bound": B}
            assum = [-tot.rhs[B]] if (B is not None and B < len(self.exc_lits)) else []
            ok = S.solve(assumptions=assum)
            if not ok:
                if B is not None and B < Bmax:
                    B += 1
                    self.log("  exception bound raised to %d (iter %d, %.1fs)" % (B, it, time.time() - t0))
                    continue
                S.delete()
                return {"status": "UNSAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                        "exc_bound": B}
            model = S.get_model()
            tv = bytearray(max(len(model), self.pool.top) + 2)
            for lit in model:
                if lit > 0:
                    tv[lit] = 1
            val = lambda x: x < len(tv) and tv[x] == 1  # noqa: E731
            if self.fixed is not None:
                S.delete()
                return {"status": "SAT", "iters": it, "time": time.time() - t0, "val": val, "exc_bound": B}
            outs = self.decode_outputs(val)
            groups = defaultdict(list)
            for i, Y in enumerate(outs):
                groups[(self.objs[i][0], Y)].append(i)
            coll = [g for g in groups.values() if len(g) > 1]
            if not coll:
                S.delete()
                return {"status": "SAT", "iters": it, "pairs_added": added_pairs, "time": time.time() - t0,
                        "val": val, "outs": outs, "exc_bound": B}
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

    # -------------------------------------------------------------------------------- decode
    def decode_table(self, val):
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
        exercised = set()
        for (n, X, path, _) in self.objs:
            q = 0
            for vid in path:
                kap = kof(vid)
                exercised.add((q, kap))
                q = next(q2 for q2 in range(Q) if val(self.v("Tr", q, kap, q2)))
        table = {}
        nexc = 0
        for (q, kap) in sorted(exercised):
            nxt = next(q2 for q2 in range(Q) if val(self.v("Tr", q, kap, q2)))
            rl = []
            for r in range(k):
                si = next(s for s in range(NS) if val(self.v("Src", q, kap, r, s)))
                ci = next(c for c in range(NC) if val(self.v("Cst", q, kap, r, c)))
                rl.append(self.rules.index((self.srcs[si][0], self.srcs[si][1], self.csts[ci])))
            if self.mode == "full":
                bits = "".join("1" if b else "0" for b in self.pvs[kap])
            else:
                bits = "".join("1" if (kap >> i) & 1 else "0" for i in used_slots)
            table["%d|%s" % (q, bits)] = [nxt, rl]
            if self.exc:
                nexc += val(self.v("XT", q, kap)) + sum(val(self.v("XO", q, kap, r)) for r in range(k))
        spec = {"k": k, "dir": self.dir, "q": Q, "w": self.w, "preds": [list(p) for p in self.preds],
                "keyidx": keyidx, "rules": [list(r) for r in self.rules], "table": table,
                "src": self.src, "tgt": self.tgt}
        if self.exc:
            spec["exceptions_exercised"] = int(nexc)
        return spec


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
    log("  nodes %d, distinct keys %d, vars %d, clauses %d (build %.1fs, encode %.1fs)" % (
        S.N, len(S.pvs), S.pool.top, S.nclauses, tb - t0, te - tb))
    res = S.solve(time_limit=cfg.get("time_limit", 3600), pairs_per_group=cfg.get("pairs_per_group", 64),
                  seed=cfg.get("seed", 0))
    rec.update({kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in res.items()
                if kk not in ("val", "outs")})
    if res["status"] != "SAT":
        return rec
    spec = S.decode_table(res["val"])
    Tt = T.Transducer(spec)
    rec["spec"] = spec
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
