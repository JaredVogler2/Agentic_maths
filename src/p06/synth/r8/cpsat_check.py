#!/usr/bin/env python3
"""P06 / R8: independent cross-check of SAT/UNSAT verdicts of synth.py ('full' mode only) with a
different formulation in OR-tools CP-SAT.

Formulation (shares only tcore.py's object lists, windows and predicate/rule evaluation):
  * table: Tr[cell] in [0, Q), Rule[cell, r] in [0, R) for cell = state * |K| + key index, over all
    keys K occurring in the training data;
  * per object (no prefix sharing): state s[o, t] (s[o, 0] = 0), cell index = s*|K| + key(o, t),
    s[o, t+1] = Tr[cell] (AddElement), rho = Rule[cell, r] (AddElement), y = val(o, t, r)[rho]
    (AddElement; sentinel / out-of-range rules get the value 0, excluded by y >= 1);
  * target validity as linear inequalities on y;
  * injectivity: h[o] = sum y * base^pos (an injective integer encoding of the output) and
    AddAllDifferent(h[o] : o of size n) for every training n.
  * optional Krattenthaler statistics (cfg "stats"): per object, #{cells equal to the bound} constraints.
  * optional first-order marginals (cfg "marginals"), as linear constraints on value indicators.
No CEGAR, no symmetry breaking, no one-hot variables.  Usage: python3 cpsat_check.py CFG.json
Nothing here is a bijection claim.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tcore as T  # noqa: E402
import runs  # noqa: E402
from ortools.sat.python import cp_model  # noqa: E402


def check(c, time_limit=600, workers=1):
    cfg = runs.full_cfg(c)
    k, Q, w = cfg["k"], cfg["q"], cfg["w"]
    preds, rules = cfg["preds"], cfg["rules"]
    R = len(rules)
    data = []
    keys = {}
    for n in cfg["ntrain"]:
        cols = list(range(n)) if cfg["dir"] == "LR" else list(range(n - 1, -1, -1))
        for X in T.objects(cfg["src"], n, k):
            steps = []
            for c_ in cols:
                win = T.window(X, n, k, c_, w)
                pv = tuple(T.pred_eval(p, win, c_, n, k, w) for p in preds)
                kid = keys.setdefault(pv, len(keys))
                vals = []
                for r in range(min(k, n - c_)):
                    vr = []
                    for ru in rules:
                        v = T.rule_eval(ru, win, w, c_)
                        vr.append(v if (v is not None and 1 <= v <= c_ + 1) else 0)
                    vals.append(vr)
                steps.append((c_, kid, vals))
            data.append((n, X, steps))
    K = len(keys)
    m = cp_model.CpModel()
    Tr = [m.NewIntVar(0, Q - 1, "tr%d" % i) for i in range(Q * K)]
    Rl = [[m.NewIntVar(0, R - 1, "rl%d_%d" % (i, r)) for i in range(Q * K)] for r in range(k)]
    hashes = {}
    from collections import defaultdict as _dd
    cells = _dd(list)
    for oi, (n, X, steps) in enumerate(data):
        s = m.NewConstant(0)
        Y = {}
        for (c_, kid, vals) in steps:
            cell = m.NewIntVar(0, Q * K - 1, "")
            m.Add(cell == s * K + kid)
            for r, vr in enumerate(vals):
                rho = m.NewIntVar(0, R - 1, "")
                m.AddElement(cell, Rl[r], rho)
                y = m.NewIntVar(0, c_ + 1, "")
                m.AddElement(rho, vr, y)
                m.Add(y >= 1)
                Y[(r, c_)] = y
            s2 = m.NewIntVar(0, Q - 1, "")
            m.AddElement(cell, Tr, s2)
            s = s2
        # validity
        for r in range(k):
            for c_ in range(n - r - 1):
                m.Add(Y[(r, c_)] <= Y[(r, c_ + 1)])
        for r in range(k - 1):
            for c_ in range(n - r - 1):
                if cfg["tgt"] == "gog":
                    m.Add(Y[(r, c_)] <= Y[(r + 1, c_)])
                    m.Add(Y[(r, c_ + 1)] <= Y[(r + 1, c_)] + 1)
                else:
                    m.Add(Y[(r + 1, c_)] <= Y[(r, c_)])
        if cfg.get("stats"):
            # Krattenthaler statistics (T2*): target (s,t) = source (s,t), in F1 (tcore.kr_stats)
            s0, t0 = T.kr_stats(cfg["src"], X, n, k)
            if cfg["tgt"] == "gog":
                cells_s = [((k - 1, c_), c_ + 1) for c_ in range(n - k + 1)]
                cells_t = [((0, c_), 1) for c_ in range(n)]
            else:
                cells_s = [((k - 1, c_), 1) for c_ in range(n - k + 1)]
                cells_t = [((0, c_), c_ + 1) for c_ in range(n)]
            for scells, bound in ((cells_s, s0), (cells_t, t0)):
                bs = []
                for (key, val) in scells:
                    b = m.NewBoolVar("")
                    m.Add(Y[key] == val).OnlyEnforceIf(b)
                    m.Add(Y[key] != val).OnlyEnforceIf(b.Not())
                    bs.append(b)
                m.Add(sum(bs) == bound)
        for (r_, c2), yv in Y.items():
            cells[(n, r_, c2)].append(yv)
        base = n + 1
        h = m.NewIntVar(0, base ** len(Y), "")
        m.Add(h == sum(Y[key] * base ** i for i, key in enumerate(sorted(Y))))
        hashes.setdefault(n, []).append(h)
    for n, hs in hashes.items():
        m.AddAllDifferent(hs)
    if cfg.get("marginals"):
        # first-order marginals (implied by bijectivity): per n, cell and value, #sources = #targets
        from collections import defaultdict
        tcnt = defaultdict(int)
        for n in cfg["ntrain"]:
            for Z in T.objects(cfg["tgt"], n, k):
                for r in range(k):
                    for c_, val in enumerate(Z[r]):
                        tcnt[(n, r, c_, val)] += 1
        for (n, r, c_), ys in cells.items():
            for val in range(1, c_ + 2):
                bs = []
                for y in ys:
                    b = m.NewBoolVar("")
                    m.Add(y == val).OnlyEnforceIf(b)
                    m.Add(y != val).OnlyEnforceIf(b.Not())
                    bs.append(b)
                m.Add(sum(bs) == tcnt.get((n, r, c_, val), 0))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = workers
    t0 = time.time()
    st = solver.Solve(m)
    name = solver.StatusName(st)
    return {"status": {"OPTIMAL": "SAT", "FEASIBLE": "SAT", "INFEASIBLE": "UNSAT"}.get(name, name),
            "time": round(time.time() - t0, 2), "keys": K, "objects": len(data)}


if __name__ == "__main__":
    cfgs = json.load(open(sys.argv[1]))
    if isinstance(cfgs, dict):
        cfgs = [cfgs]
    tl = float(sys.argv[2]) if len(sys.argv) > 2 else 600
    for c in cfgs:
        res = check(c, tl)
        row = {"id": c.get("id"), "expect_from_sat_encoding": c.get("expect"), **res}
        row["agrees"] = (res["status"] == c.get("expect")) if res["status"] in ("SAT", "UNSAT") else None
        print(json.dumps(row), flush=True)
