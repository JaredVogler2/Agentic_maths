#!/usr/bin/env python3
"""P06 R1 task 3: structured search for LOCAL repair rules (step level, CP-SAT).

Framework (CB12-style sequential algorithm on right (n,3) Gog trapezoids, diagonal coords):
  * step t adds the Gog NW-SE diagonal e = (a, b, c) to the current state T (diagonals U, V, W,
    fixed value f+1 -> f);
  * if the plain standard step gives a GT partial triangle it is used (as in CB12: rules (i), (ii),
    (iiia), (iva) are exactly the standard step);
  * otherwise a RULE maps a bounded FEATURE vector phi(T, e) to one ACTION from a fixed library.
A rule is a finite table feature -> action (at most 2^11 entries, independent of n), i.e. a
bounded case analysis like CB12's.  The search fits the table on sizes m <= MTRAIN (the last step
of size m is step t = m-1; all earlier steps reuse the same table after shifting), then the frozen
table is tested on larger m.

ACTION LIBRARY (all parameters independent of n):
  q  = (q0,q1,q2) in {0,1}^3   uniform decrement of the old entries of U, V, W
  et in {id, b<-c, c<-f, b<-c&c<-f, b<-f&c<-f}   template for the new diagonal
  cv in {0, C, W}              CB12 (ivb)-type cascade on V if V[t] > V[t-1] (floor: new c / W[s])
  cw in {0, 1}                 CB12 (ivb)-type cascade on W if W[t] > W[t-1] (floor f)
  um in {0, 1, 2}              U[0..t-2] += um        (U-prefix moves; needed by the U-imbalance)
  vm in {0, -1}                V[1..t-2] += vm
FEATURES (11 bits): p0,p1,p2 (inversion bits of e); F1 = exists U[s]==V[s]; F2 = exists V[s]==W[s];
  lastUV = U[t-1]==V[t-1]; lastVW = V[t-1]==W[t-1]; G4 = b > V[t-1]-p1; G5 = c > W[t-1]-p2;
  bge = b >= V[t-1]; cge = c >= W[t-1].
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402
import seq3  # noqa: E402
from gogam3 import is_gogam3_Z  # noqa: E402

K = 3
TEMPLATES = ["id", "b<-c", "c<-f", "b<-c&c<-f", "b<-f&c<-f"]
ACTIONS = [(q, et, cv, cw, um, vm)
           for q in itertools.product((0, 1), repeat=3)
           for et in TEMPLATES
           for cv in (0, "C", "W")
           for cw in (0, 1)
           for um in (0, 1, 2)
           for vm in (0, -1)]
ACTION_INDEX = {a: i for i, a in enumerate(ACTIONS)}


def action_cost(act, p):
    """Preference: 0 for the verbatim CB12 analogues, growing with 'exoticness'."""
    q, et, cv, cw, um, vm = act
    c = 0
    c += sum(abs(q[d] - p[d]) for d in range(3))
    c += {"id": 0, "b<-c": 1, "c<-f": 1, "b<-c&c<-f": 2, "b<-f&c<-f": 2}[et]
    c += (1 if cv else 0) + (1 if cw else 0) + 3 * um + 3 * (-vm)
    return c


def features(T, e, t, f):
    U, V, W = T
    a, b, c = e
    p = seq3.bits_of(e, K, t, f)
    F1 = int(t >= 2 and any(U[s] == V[s] for s in range(1, t)))
    F2 = int(t >= 3 and any(V[s] == W[s] for s in range(2, t)))
    lastUV = int(t >= 2 and U[t - 1] == V[t - 1])
    lastVW = int(t >= 3 and V[t - 1] == W[t - 1])
    G4 = int(t >= 2 and b > V[t - 1] - p[1])
    G5 = int(t >= 3 and c > W[t - 1] - p[2])
    bge = int(t >= 2 and b >= V[t - 1])
    cge = int(t >= 3 and c >= W[t - 1])
    return (p[0], p[1], p[2], F1, F2, lastUV, lastVW, G4, G5, bge, cge)


def _cascade(z, t, lo_idx, new_val_at_t, floor_of):
    """CB12 (ivb) cascade on diagonal z (in place): requires z[t] > z[t-1]."""
    bval = z[t]
    cand = [i for i in range(1, t - lo_idx + 1) if z[t - i] <= bval - i]
    if not cand:
        return False
    l = max(cand)
    for s in range(t - l + 1, t + 1):
        z[s] = floor_of(s)
    z[t - l] = bval - l
    return True


def apply_action(T, e, t, f, act):
    q, et, cv, cw, um, vm = act
    a, b, c = e
    if et == "b<-c":
        b = c
    elif et == "c<-f":
        c = f
    elif et == "b<-c&c<-f":
        b, c = c, f
    elif et == "b<-f&c<-f":
        b, c = f, f
    if t < 2 and b != e[1]:
        return None
    O = [list(z) for z in T]
    for d in range(3):
        if q[d]:
            for s in range(d, t):
                O[d][s] -= 1
    O[0][t], O[1][t] = a, b
    if t >= 2:
        O[2][t] = c
    if um:
        for s in range(0, t - 1):
            O[0][s] += um
    if vm:
        for s in range(1, t - 1):
            O[1][s] += vm
    if cw and t >= 3 and O[2][t] > O[2][t - 1]:
        if not _cascade(O[2], t, 2, None, lambda s: f):
            return None
    if cv and t >= 2 and O[1][t] > O[1][t - 1]:
        if cv == "C":
            fl = (lambda s, cc=O[2][t] if t >= 2 else f: cc)
        else:
            fl = (lambda s: O[2][s] if s >= 2 else f)
        if not _cascade(O[1], t, 1, None, fl):
            return None
    return O


class RulePolicy:
    def __init__(self, table=None):
        self.table = dict(table or {})
        # feature -> set of action indices that reproduce every earlier-size output
        self.allowed = {}
        # feature -> list of (m, S, e, required_key) recorded when the feature was solved
        self.history = defaultdict(list)

    def __call__(self, S, e, f, t, ctx):
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(S, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            return O, "std"
        phi = features(S, e, t, f)
        if phi not in self.table:
            raise seq3.Fail(("nofeature", phi))
        O = apply_action(S, e, t, f, ACTIONS[self.table[phi]])
        if O is None:
            raise seq3.Fail(("action_invalid", phi))
        return O, "R%d" % self.table[phi]


def step_problem(pol, m):
    """Domain of the last step at size m under pol (sizes < m).  Returns (defects, holes)."""
    t = m - 1
    f = 1
    gogam = core.gogam_set(m, K)
    nondef = set()
    defects = []
    for d, X in core.iter_gog_gt(m, K):
        Zg = core.gt_to_Z(X, K)
        S = [[None] * m for _ in range(K)]
        S[0][0] = Zg[0][0]
        for tt in range(1, m - 1):
            ff = m - tt
            e = [Zg[dd][tt] if tt >= dd else None for dd in range(K)]
            S, _ = pol(S, e, ff, tt, None)
        e = [Zg[dd][t] if t >= dd else None for dd in range(K)]
        p = seq3.bits_of(e, K, t, f)
        O = seq3.std_apply(S, e, p, K, t)
        if seq3.gt_ok_state(O, K, t, f):
            key = core.Z_key(O, m, K)
            assert key in gogam, "GT std output not in GOGAm"
            assert key not in nondef
            nondef.add(key)
        else:
            defects.append((Zg, S, e))
    holes = gogam - nondef
    return defects, holes


def solve_size(pol, m, time_limit=120.0, fixed_ok=True, verbose=True):
    """Extend pol.table so that the last step at size m is a bijection defects -> holes.
    Features already in pol.table keep their action.  Returns (ok, info)."""
    from ortools.sat.python import cp_model
    t = m - 1
    f = 1
    defects, holes = step_problem(pol, m)
    hole_idx = {h: i for i, h in enumerate(sorted(holes))}
    # candidate outputs
    cand = []   # per defect: list of (action_index, hole_index)
    feats = []
    for (Zg, S, e) in defects:
        phi = features(S, e, t, f)
        feats.append(phi)
        lst = []
        acts = sorted(pol.allowed[phi]) if phi in pol.allowed else range(len(ACTIONS))
        for ai in acts:
            O = apply_action(S, e, t, f, ACTIONS[ai])
            if O is None:
                continue
            key = core.Z_key(O, m, K)
            if key in hole_idx:
                lst.append((ai, hole_idx[key]))
        cand.append(lst)
    info = {"m": m, "defects": len(defects), "holes": len(holes),
            "defects_without_candidate": sum(1 for l in cand if not l),
            "new_features": len({p for p in feats if p not in pol.allowed})}
    if info["defects_without_candidate"]:
        info["status"] = "INFEASIBLE(no candidate)"
        bad = [(feats[i], defects[i]) for i in range(len(defects)) if not cand[i]][:5]
        info["examples"] = [str(b[0]) + " T=" + _show(b[1][1], m, m - 2) + " e=" + str(b[1][2]) for b in bad]
        return False, info
    model = cp_model.CpModel()
    y = {}
    allfeats = sorted(set(feats))
    for i, phi in enumerate(feats):
        for ai, hi in cand[i]:
            if (phi, ai) not in y:
                y[(phi, ai)] = model.NewBoolVar(f"y_{len(y)}")
    for phi in allfeats:
        vs = [v for (pp, ai), v in y.items() if pp == phi]
        model.AddExactlyOne(vs)
    by_hole = defaultdict(list)
    for i, phi in enumerate(feats):
        ok_acts = {ai for ai, hi in cand[i]}
        for (pp, ai), v in y.items():
            if pp == phi and ai not in ok_acts:
                model.Add(v == 0)
        for ai, hi in cand[i]:
            by_hole[hi].append(y[(phi, ai)])
    for hi in range(len(hole_idx)):
        model.Add(sum(by_hole.get(hi, [])) == 1)
    # objective: prefer natural actions
    obj = []
    for (phi, ai), v in y.items():
        obj.append(action_cost(ACTIONS[ai], phi[:3]) * v)
    model.Minimize(sum(obj))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 2
    st = solver.Solve(model)
    info["status"] = solver.StatusName(st)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return False, info
    newrules = {}
    for (phi, ai), v in y.items():
        if solver.Value(v):
            newrules[phi] = ai
    pol.table.update(newrules)
    # record required outputs at this size and shrink the allowed sets accordingly
    hole_list = sorted(holes)
    for i, phi in enumerate(feats):
        ai = newrules[phi]
        key = next(hole_list[hi] for a2, hi in cand[i] if a2 == ai)
        Zg, S, e = defects[i]
        pol.history[phi].append((m, [list(z) for z in S], list(e), key))
    for phi in set(feats):
        keep = set()
        base = pol.allowed.get(phi, set(range(len(ACTIONS))))
        for ai in base:
            good = True
            for (mm, S, e, key) in pol.history[phi]:
                O = apply_action(S, e, mm - 1, 1, ACTIONS[ai])
                if O is None or core.Z_key(O, mm, K) != key:
                    good = False
                    break
            if good:
                keep.add(ai)
        assert newrules[phi] in keep
        pol.allowed[phi] = keep
    info["objective"] = solver.ObjectiveValue()
    info["table_size"] = len(pol.table)
    return True, info


def _show(Z, n, upto):
    return " | ".join(",".join(str(Z[d][x]) for x in range(d, upto + 1)) for d in range(K))


def check_bijection(pol, n):
    gogam = core.gogam_set(n, K)
    seen = set()
    fails = Counter()
    for d, X in core.iter_gog_gt(n, K):
        Zg = core.gt_to_Z(X, K)
        try:
            S, _ = seq3.run(Zg, n, K, pol)
        except seq3.Fail as ex:
            fails[str(ex.args[0][0])] += 1
            continue
        key = core.Z_key(S, n, K)
        if key not in gogam:
            fails["notGOGAm"] += 1
        elif key in seen:
            fails["collision"] += 1
        else:
            seen.add(key)
    return {"n": n, "ok": len(seen) == len(gogam) and not fails, "distinct_valid": len(seen),
            "total": len(gogam), "fails": dict(fails)}


def describe(act):
    q, et, cv, cw, um, vm = act
    return f"q={q} new={et} casV={cv} casW={cw} U+={um} V+={vm}"


if __name__ == "__main__":
    MTRAIN = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    MTEST = int(sys.argv[2]) if len(sys.argv) > 2 else MTRAIN + 1
    pol = RulePolicy()
    log = []
    for m in range(4, MTRAIN + 1):
        t0 = time.time()
        ok, info = solve_size(pol, m)
        info["seconds"] = round(time.time() - t0, 1)
        print(json.dumps(info), flush=True)
        log.append(info)
        if not ok:
            break
    else:
        print("TABLE (feature -> action):")
        for phi, ai in sorted(pol.table.items()):
            print("  ", phi, "->", describe(ACTIONS[ai]))
        for n in range(4, MTEST + 1):
            r = check_bijection(pol, n)
            print(json.dumps(r), flush=True)
            log.append(r)
    if "--out" in sys.argv:
        with open(sys.argv[sys.argv.index("--out") + 1], "w") as fh:
            json.dump({"log": log, "table": {str(k): describe(ACTIONS[v]) for k, v in pol.table.items()}}, fh, indent=1)
