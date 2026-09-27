#!/usr/bin/env python3
"""Fast root-LP screening of patterns (N, O) with a persistent HiGHS model per N (warm starts).
Equivalent root LP to engine.PatternLP.solve():
    max cost(N)  s.t.  cost(U) >= 1 for all minimal union masks U  (shared by all O),
                       cost(O) <= 1                                (the only O-dependent row; with the above, = 1),
                       N is an NE with margin dN,
                       cost(N) <= Phi(P) for the lazily generated potential cuts (valid for the best NE N),
                       0 <= x <= UB.
Only patterns whose root value exceeds tau need a branch and bound."""
import sys
import numpy as np
import highspy

sys.setrecursionlimit(100000)
from engine import UB

INF = highspy.kHighsInf


class FastRoot:
    def __init__(self, g, N, dN=1e-5):
        self.g, self.N = g, N
        m = g.m
        self.uN = g.Ubits[g.prof2U[N]]
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        for e in range(m):
            h.addVar(0.0, UB)
        h.changeColsCost(m, np.arange(m, dtype=np.int32), self.uN)
        h.changeObjectiveSense(highspy.ObjSense.kMaximize)
        idx = np.arange(m, dtype=np.int32)
        # row 0: cost(O) <= 1 (coefficients set per O)
        h.addRow(-INF, 1.0, m, idx, np.zeros(m))
        for U in g.minimal:
            h.addRow(1.0, INF, m, idx, g.Ubits[U])
        for i in range(3):
            R, _ = g.dev_rows(N, i)
            for r in R:
                h.addRow(dN, INF, m, idx, r)
        self.h = h
        self.idx = idx

    def root(self, O, max_cuts=200):
        g, h = self.g, self.h
        uO = g.Ubits[O]
        for e in range(g.m):
            h.changeCoeff(0, e, float(uO[e]))
        for _ in range(max_cuts):
            h.run()
            st = h.getModelStatus()
            if st != highspy.HighsModelStatus.kOptimal:
                return None, None
            x = np.array(h.getSolution().col_value)
            val = float(self.uN @ x)
            pv = g.Phi @ x
            j = int(np.argmin(pv))
            if pv[j] >= val - 1e-9:
                return val, x
            h.addRow(-INF, 0.0, g.m, self.idx, self.uN - g.Phi[j])
        return val, x


class FastBnB:
    """Depth-first branch and bound over the disjuncts of pattern (N, O) on the persistent model of a FastRoot
    (warm-started dual simplex; disjunct rows are added and deleted along the DFS).  Same logic as engine.BnB."""

    def __init__(self, fr, O, incumbent, d=1e-5, node_limit=20000, time_limit=60.0):
        import time as _t
        from engine import PatternLP
        self.fr, self.g, self.O = fr, fr.g, O
        self.inc, self.inc_x = incumbent, None
        self.d = d
        self.nodes, self.node_limit, self.time_limit = 0, node_limit, time_limit
        self.t0 = _t.time()
        self._time = _t.time
        self.exhausted = True
        self.plp = PatternLP.__new__(PatternLP)      # only for option_rows / violators
        self.plp.g, self.plp.N, self.plp.O, self.plp.d = self.g, fr.N, O, d
        self.plp.uN = fr.uN
        self.onpath = set()          # profiles already constrained on the current DFS path

    def solve(self, max_cuts=200):
        g, h = self.g, self.fr.h
        for _ in range(max_cuts):
            h.run()
            if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
                return None, None
            x = np.array(h.getSolution().col_value)
            val = float(self.fr.uN @ x)
            pv = g.Phi @ x
            j = int(np.argmin(pv))
            if pv[j] >= val - 1e-9:
                return val, x
            h.addRow(-INF, 0.0, g.m, self.fr.idx, self.fr.uN - g.Phi[j])
        return val, x

    def run(self):
        v, x = self.fr.root(self.O)          # sets the O row
        if v is None or v <= self.inc + 1e-9:
            self.nodes = 1
            return self.inc, None
        self._rec()
        return self.inc, self.inc_x

    def _limit(self):
        if self.nodes >= self.node_limit or self._time() - self.t0 > self.time_limit:
            self.exhausted = False
            return True
        return False

    def _rec(self):
        if self._limit():
            return
        self.nodes += 1
        val, x = self.solve()
        if x is None or val <= self.inc + 1e-9:
            return
        bad, cp, gap = self.plp.violators(x)
        # a profile constrained on the current path can reappear only through LP tolerances: its chosen disjunct is
        # enforced by the LP, so it is not branched on again
        bad = [int(P) for P in bad if int(P) not in self.onpath]
        if len(bad) == 0:
            self.inc, self.inc_x = val, x.copy()
            return
        P = bad[0]
        opts = self.plp.option_rows(P)
        viol = np.array([o[0] @ x - o[1] for o in opts])
        h = self.fr.h
        self.onpath.add(P)
        for j in np.argsort(viol):
            row, rhs, _tag = opts[j]
            k = h.getNumRow()
            h.addRow(-INF, float(rhs), self.g.m, self.fr.idx, row)
            self._rec()
            h.deleteRows(1, np.array([k], dtype=np.int32))
            if self._limit():
                break
        self.onpath.discard(P)
