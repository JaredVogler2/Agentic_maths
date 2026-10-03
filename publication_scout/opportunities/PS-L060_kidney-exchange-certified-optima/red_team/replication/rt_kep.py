#!/usr/bin/env python3
"""Red-team independent KEP toolkit (written from the S1 Sec. 3.1 / 4.1.3 definitions; no code
imported or copied from work/ or verification/).

Definitions used (S1 = Barkel et al., arXiv:2504.04091v2):
  * vertices: RDPs (data entries without altruistic=true; vertex id = JSON key; arcs = "matches",
    target = "recipient" id, weight = "score") and NDDs (altruistic=true).
  * cycle <v1..vk>: k distinct RDPs, arcs v_i->v_{i+1}, v_k->v_1, 2 <= k <= K (no self loops exist).
  * chain <v0, v1..v_{l-1}, tau>: NDD v0 then l-1 distinct RDPs, length l counts the arc to tau, l <= L.
  * weights: weighted = sum of scores of arcs into RDPs, arc to tau weight 0; unweighted = every
    non-tau arc weight 1 (= number of transplants to RDPs).
  * feasible solution = vertex-disjoint cycles and chains; objective = total weight.

Upper bound (exact): any y >= 0 on RDPs such that every cycle c with |c| <= K has sum_{v in c} y_v >= w_c
gives  UB = sum_RDP y_v + sum_NDD max(0, G(n)),  where G(n) = max over WALKS n,u1..um (m <= L-1) of
sum (w - y_u) computed by an exact integer DP.  (Walks relax simple chains, so UB is valid.)
y comes from a float LP (GLOP) solve of the dual of CF-CYCLE + position-indexed chains; it is then
scaled to integers with an upward perturbation, and validity is re-checked in exact integer arithmetic.
"""
import json, sys, math, time

SCALE = 10 ** 7


def load(path):
    d = json.load(open(path))["data"]
    pairs, ndds, arcs = set(), set(), {}
    for k, v in d.items():
        u = int(k)
        (ndds if v.get("altruistic", False) else pairs).add(u)
        arcs[u] = {}
        for m in v.get("matches", []):
            r = int(m["recipient"]); s = int(m["score"])
            assert r not in arcs[u], ("duplicate arc", u, r)
            arcs[u][r] = s
    for u in arcs:
        for r in arcs[u]:
            assert r in pairs, ("arc into non-RDP", u, r)
    return pairs, ndds, arcs


def weights(arcs, weighted):
    return {u: {r: (s if weighted else 1) for r, s in a.items()} for u, a in arcs.items()}


# ---------------------------------------------------------------- checker
def check(sol, pairs, ndds, arcs, K, L, weighted):
    """Return objective of a solution {'cycles':[[..]], 'chains':[[ndd, r1, ..]]}; raise on infeasible."""
    W = weights(arcs, weighted)
    used = set(); obj = 0
    for c in sol.get("cycles", []):
        if not (2 <= len(c) <= K):
            raise ValueError("cycle length %d not in [2,K=%d]" % (len(c), K))
        for v in c:
            if v not in pairs: raise ValueError("cycle vertex %r not an RDP" % v)
            if v in used: raise ValueError("vertex %r used twice" % v)
            used.add(v)
        for i in range(len(c)):
            a, b = c[i], c[(i + 1) % len(c)]
            if b not in W[a]: raise ValueError("missing arc %r->%r" % (a, b))
            obj += W[a][b]
    for ch in sol.get("chains", []):
        if len(ch) < 1 or ch[0] not in ndds: raise ValueError("chain does not start at an NDD")
        if len(ch) > L: raise ValueError("chain length %d (incl. tau) > L=%d" % (len(ch), L))
        for i, v in enumerate(ch):
            if i > 0 and v not in pairs: raise ValueError("chain vertex %r not an RDP" % v)
            if v in used: raise ValueError("vertex %r used twice" % v)
            used.add(v)
        for i in range(len(ch) - 1):
            a, b = ch[i], ch[i + 1]
            if b not in W[a]: raise ValueError("missing arc %r->%r" % (a, b))
            obj += W[a][b]
    return obj


# ---------------------------------------------------------------- cycles
def cycles(pairs, arcs, K):
    """All simple cycles of length 2..K among RDPs, each once (rooted at its minimum vertex)."""
    out = []
    P = sorted(pairs)
    for s in P:
        stack = [(s, [s])]
        while stack:
            u, path = stack.pop()
            for v in arcs[u]:
                if v == s and len(path) >= 2:
                    out.append(tuple(path))
                elif v > s and v not in path and len(path) < K:
                    stack.append((v, path + [v]))
    return out


# ---------------------------------------------------------------- exact bound
def chain_G(pairs, ndds, W, yint, L):
    """Exact integer DP: g[k][v] = best continuation value (scaled) for a walk at RDP v after k
    recipient arcs (k = 1..L-1); stopping (arc to tau, weight 0) always allowed."""
    g_next = {v: 0 for v in pairs}          # k = L-1: must stop
    for k in range(L - 2, 0, -1):          # k = L-2 .. 1
        g = {}
        for v in pairs:
            best = 0
            for u, w in W[v].items():
                val = w * SCALE - yint[u] + g_next[u]
                if val > best: best = val
            g[v] = best
        g_next = g
    G = {}
    for n in ndds:
        best = 0
        if L >= 2:
            for u, w in W[n].items():
                val = w * SCALE - yint[u] + g_next[u]
                if val > best: best = val
        G[n] = best
    return G


def exact_bound_from_y(yfloat, pairs, ndds, W, cyc, L, eps=1e-6):
    yint = {v: math.ceil((max(yfloat.get(v, 0.0), 0.0) + eps) * SCALE) for v in pairs}
    viol = 0
    for c in cyc:
        wc = sum(W[c[i]][c[(i + 1) % len(c)]] for i in range(len(c))) * SCALE
        if sum(yint[v] for v in c) < wc:
            viol += 1
    if viol:
        return None, viol
    G = chain_G(pairs, ndds, W, yint, L)
    num = sum(yint.values()) + sum(G.values())
    return num, 0       # bound = num / SCALE exactly


def dual_lp_y(pairs, ndds, W, cyc, L):
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("GLOP")
    inf = s.infinity()
    y = {v: s.NumVar(0, inf, "y%d" % v) for v in pairs}
    t = {n: s.NumVar(0, inf, "t%d" % n) for n in ndds}
    g = {(v, k): s.NumVar(0, inf, "g%d_%d" % (v, k)) for v in pairs for k in range(1, L)}
    for c in cyc:
        wc = sum(W[c[i]][c[(i + 1) % len(c)]] for i in range(len(c)))
        s.Add(sum(y[v] for v in c) >= wc)
    for v in pairs:
        for k in range(1, L - 1):
            for u, w in W[v].items():
                s.Add(g[(v, k)] >= w - y[u] + g[(u, k + 1)])
    if L >= 2:
        for n in ndds:
            for u, w in W[n].items():
                s.Add(t[n] >= w - y[u] + g[(u, 1)])
    s.Minimize(sum(y.values()) + sum(t.values()))
    st = s.Solve()
    assert st == pywraplp.Solver.OPTIMAL, st
    return {v: y[v].solution_value() for v in pairs}, s.Objective().Value()


def certified_ub(path, K, L, weighted):
    pairs, ndds, arcs = load(path)
    W = weights(arcs, weighted)
    cyc = cycles(pairs, arcs, K)
    yf, lpval = dual_lp_y(pairs, ndds, W, cyc, L)
    for eps in (1e-6, 1e-5, 1e-4, 1e-3):
        num, viol = exact_bound_from_y(yf, pairs, ndds, W, cyc, L, eps)
        if num is not None:
            return num, lpval, len(cyc)
    raise RuntimeError("could not repair dual")


# ---------------------------------------------------------------- independent MIP (SCIP)
def scip_opt(path, K, L, weighted, tlim=600):
    from ortools.linear_solver import pywraplp
    pairs, ndds, arcs = load(path)
    W = weights(arcs, weighted)
    cyc = cycles(pairs, arcs, K)
    s = pywraplp.Solver.CreateSolver("SCIP")
    s.SetNumThreads(1)
    s.SetTimeLimit(int(tlim * 1000))
    x = [s.BoolVar("c%d" % i) for i in range(len(cyc))]
    z = {}
    for n in ndds:
        for u in W[n]:
            if L >= 2: z[(n, u, 1)] = s.BoolVar("")
    for v in pairs:
        for u in W[v]:
            for k in range(2, L):
                z[(v, u, k)] = s.BoolVar("")
    inc = {v: [] for v in pairs}
    out = {}
    for (a, b, k), var in z.items():
        inc[b].append(var)
        out.setdefault((a, k), []).append(var)
    incpos = {}
    for (a, b, k), var in z.items():
        incpos.setdefault((b, k), []).append(var)
    cyc_at = {v: [] for v in pairs}
    for i, c in enumerate(cyc):
        for v in c: cyc_at[v].append(x[i])
    for v in pairs:
        s.Add(sum(cyc_at[v]) + sum(inc[v]) <= 1)
        for k in range(1, L - 1):
            s.Add(sum(out.get((v, k + 1), [])) <= sum(incpos.get((v, k), [])))
    for n in ndds:
        s.Add(sum(out.get((n, 1), [])) <= 1)
    obj = sum(sum(W[c[j]][c[(j + 1) % len(c)]] for j in range(len(c))) * x[i] for i, c in enumerate(cyc))
    obj += sum(W[a][b] * var for (a, b, k), var in z.items())
    s.Maximize(obj)
    prm = pywraplp.MPSolverParameters()
    prm.SetDoubleParam(prm.RELATIVE_MIP_GAP, 0.0)   # ortools default is 1e-4 (found the hard way)
    st = s.Solve(prm)
    # reconstruct solution
    sol = {"cycles": [list(cyc[i]) for i in range(len(cyc)) if x[i].solution_value() > 0.5], "chains": []}
    nxt = {}
    for (a, b, k), var in z.items():
        if var.solution_value() > 0.5: nxt[(a, k)] = b
    for n in ndds:
        if (n, 1) in nxt:
            ch = [n]; cur = n; k = 1
            while (cur, k) in nxt:
                cur = nxt[(cur, k)]; ch.append(cur); k += 1
            sol["chains"].append(ch)
    return {"status": int(st), "optimal": st == pywraplp.Solver.OPTIMAL,
            "obj": s.Objective().Value(), "bound": s.Objective().BestBound(), "sol": sol,
            "ncycles": len(cyc)}
