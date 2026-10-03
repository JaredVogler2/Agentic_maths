#!/usr/bin/env python3
"""KE-Opt solver (search code): PIEF-CYCLE or CF-CYCLE + PIEF-CHAIN, solved with HiGHS (1 thread).

Problem (Barkel et al. 2025, Sec. 3.1): vertex-disjoint cycles of length <= K among RDPs and chains
<NDD, v1, ..., v_{l-1}, tau> of length l <= L (the arc to tau counted; it has weight 0), maximise total
arc weight. Weighted variant: weight = 'score' from the JSON file. Unweighted: weight 1 per real arc.

Outputs JSON with: primal objective, solution (cycles, chains), MIP dual bound (HiGHS, uncertified),
LP relaxation value, and an exactly re-checked LP dual bound (integer arithmetic, see lp_dual_bound).

Usage: kep_solve.py INSTANCE.json K L {w|u} [--cycle pief|cf] [--time 600] [--out out.json] [--lp-only]
"""
import argparse, json, sys, time
from collections import deque
import numpy as np
import scipy.sparse as sp
import highspy

INF = highspy.kHighsInf


def load(path, weighted):
    d = json.load(open(path))["data"]
    keys = sorted(d.keys(), key=int)
    R = [int(k) for k in keys if not d[k].get("altruistic", False)]
    N = [int(k) for k in keys if d[k].get("altruistic", False)]
    idx = {v: i for i, v in enumerate(R + N)}
    nR = len(R)
    arcs = {}  # (u,v) internal idx -> weight
    for k in keys:
        u = idx[int(k)]
        for m in d[k].get("matches", []):
            v = idx[m["recipient"]]
            assert v < nR
            arcs[(u, v)] = int(m["score"]) if weighted else 1
    return R + N, nR, len(N), arcs


def bfs(adj, sources, n):
    dist = [10**9] * n
    q = deque()
    for s in sources:
        dist[s] = 0; q.append(s)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] > dist[u] + 1:
                dist[v] = dist[u] + 1; q.append(v)
    return dist


def build(V, nR, nN, arcs, K, L, cycle_model):
    n = nR + nN
    out = [[] for _ in range(n)]; inn = [[] for _ in range(n)]
    for (u, v) in arcs:
        out[u].append(v); inn[v].append(u)
    cols_c, cols_meta = [], []  # objective coef, meta
    rows = {}  # row key -> list of (col, coef)
    rtype = {}  # row key -> 'le0','le1','eq0'

    def addcol(c, meta, entries):
        j = len(cols_c); cols_c.append(c); cols_meta.append(meta)
        for (rk, a) in entries:
            rows.setdefault(rk, []).append((j, a))
        return j

    # ---- cycles
    if cycle_model == "cf":
        # enumerate simple cycles with smallest vertex first, length <= K
        for s in range(nR):
            stack = [(s, [s])]
            while stack:
                u, path = stack.pop()
                for v in out[u]:
                    if v >= nR or v < s:
                        continue
                    if v == s and len(path) >= 2:
                        w = sum(arcs[(path[i], path[(i + 1) % len(path)])] for i in range(len(path)))
                        addcol(w, ("cyc", tuple(path)), [(("cap", x), 1) for x in path])
                    elif v > s and v not in path and len(path) < K:
                        stack.append((v, path + [v]))
        for v in range(nR):
            rtype[("cap", v)] = "le1"
    elif cycle_model == "pief":
        for l in range(nR):
            # copy l: vertices >= l, RDPs only
            adj = [[] for _ in range(nR)]; radj = [[] for _ in range(nR)]
            for u in range(l, nR):
                for v in out[u]:
                    if l <= v < nR:
                        adj[u].append(v); radj[v].append(u)
            dfrom = bfs(adj, [l], nR)
            dto = bfs(radj, [l], nR)
            for u in range(l, nR):
                for v in adj[u]:
                    for k in range(1, K + 1):
                        if k == 1 and u != l: continue
                        if k > 1 and u == l: continue
                        if dfrom[u] > k - 1: continue
                        if v == l:
                            if k < 2: continue
                        else:
                            if dto[v] > K - k: continue
                        ent = [(("cap", v), 1)]
                        if v != l and k < K:
                            ent.append((("flow", l, v, k), 1))
                        if u != l:
                            ent.append((("flow", l, u, k - 1), -1))
                        addcol(arcs[(u, v)], ("pc", l, u, v, k), ent)
        for v in range(nR):
            rtype[("cap", v)] = "le1"
    else:
        raise ValueError(cycle_model)
    # ---- chains (PIEF-CHAIN), positions 1..L-1 for real arcs
    if L >= 2 and nN > 0:
        adjR = [[v for v in out[u] if v < nR] for u in range(n)]
        dN = bfs([out[u] if u >= nR else adjR[u] for u in range(n)], list(range(nR, n)), n)
        for u in range(n):
            for v in out[u]:
                for k in range(1, L):
                    if u >= nR and k != 1: continue
                    if u < nR and (k == 1 or dN[u] > k - 1): continue
                    ent = [(("cap", v), 1)]
                    if u >= nR:
                        ent.append((("ndd", u), 1))
                    else:
                        ent.append((("cflow", u, k - 1), 1))  # out at pos k <= in at pos k-1
                    if k < L - 1:
                        ent.append((("cflow", v, k), -1))
                    addcol(arcs[(u, v)], ("ch", u, v, k), ent)
        for u in range(nR, n):
            rtype[("ndd", u)] = "le1"
    for rk in rows:
        if rk[0] == "flow": rtype[rk] = "eq0"
        elif rk[0] == "cflow": rtype[rk] = "le0"
    rkeys = [rk for rk in rows]
    rid = {rk: i for i, rk in enumerate(rkeys)}
    I, J, A = [], [], []
    for rk, ents in rows.items():
        for (j, a) in ents:
            I.append(rid[rk]); J.append(j); A.append(a)
    M = sp.csr_matrix((np.array(A, dtype=np.int64), (np.array(I), np.array(J))), shape=(len(rkeys), len(cols_c)))
    M.sum_duplicates()
    c = np.array(cols_c, dtype=np.int64)
    lo = np.array([0 if rtype[rk] == "eq0" else -INF for rk in rkeys], dtype=float)
    hi = np.array([1 if rtype[rk] == "le1" else 0 for rk in rkeys], dtype=float)
    return c, M, lo, hi, rkeys, rtype, cols_meta


def make_highs(c, M, lo, hi, integer, time_limit, quiet=True):
    h = highspy.Highs()
    h.setOptionValue("output_flag", not quiet)
    h.setOptionValue("threads", 1)
    h.setOptionValue("time_limit", float(time_limit))
    h.setOptionValue("mip_rel_gap", 0.0)
    h.setOptionValue("mip_abs_gap", 0.0)
    lp = highspy.HighsLp()
    nc = len(c)
    lp.num_col_ = nc; lp.num_row_ = M.shape[0]
    lp.col_cost_ = c.astype(float)
    lp.col_lower_ = np.zeros(nc); lp.col_upper_ = np.ones(nc)
    lp.row_lower_ = lo; lp.row_upper_ = hi
    Mc = M.tocsc()
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = Mc.indptr; lp.a_matrix_.index_ = Mc.indices
    lp.a_matrix_.value_ = Mc.data.astype(float)
    lp.sense_ = highspy.ObjSense.kMaximize
    if integer:
        lp.integrality_ = [highspy.HighsVarType.kInteger] * nc
    h.passModel(lp)
    return h


def lp_dual_bound(c, M, rkeys, rtype, row_dual, scale_bits=24):
    """Exact (integer arithmetic) weak-duality bound for max c x, lo<=Mx<=hi, 0<=x<=1.
    y_r: free for eq rows, >=0 for <= rows (upper bound side). Bound = sum_r y_r*hi_r + sum_j max(0, c_j - (M^T y)_j).
    HiGHS reports duals for a max problem with its own sign convention; we take |.| appropriately and clip."""
    S = 1 << scale_bits
    y = np.rint(np.asarray(row_dual, dtype=float) * S).astype(object)
    # orientation: for maximisation HiGHS row duals are <= 0 at upper bounds? normalise by trying both signs
    best = None
    for sgn in (1, -1):
        Y = np.array([int(sgn * v) for v in y], dtype=object)
        for i, rk in enumerate(rkeys):
            if rtype[rk] != "eq0" and Y[i] < 0:
                Y[i] = 0
        Mt = M.T.tocsr()
        # reduced costs exact
        tot = 0
        for i, rk in enumerate(rkeys):
            if rtype[rk] == "le1":
                tot += Y[i]
        Yi = np.array([int(v) for v in Y], dtype=object)
        red = []
        for j in range(Mt.shape[0]):
            s = 0
            for p in range(Mt.indptr[j], Mt.indptr[j + 1]):
                s += int(Mt.data[p]) * Yi[Mt.indices[p]]
            r = int(c[j]) * S - s
            if r > 0:
                tot += r
        # bound = tot / S (exact rational)
        if best is None or tot < best:
            best = tot
    from fractions import Fraction
    return Fraction(best, S)


def extract(x, meta, nR, V):
    sel = [meta[j] for j in range(len(x)) if x[j] > 0.5]
    cycles, chains = [], []
    pc = {}
    nxt_chain = {}
    for m in sel:
        if m[0] == "cyc":
            cycles.append([V[i] for i in m[1]])
        elif m[0] == "pc":
            pc.setdefault(m[1], {})[m[2]] = m[3]
        elif m[0] == "ch":
            nxt_chain[m[1]] = m[2]
    for l, succ in pc.items():
        cyc = [l]; u = succ[l]
        while u != l:
            cyc.append(u); u = succ[u]
        cycles.append([V[i] for i in cyc])
    for u in nxt_chain:
        if u >= nR:
            ch = [u]; w = u
            while w in nxt_chain:
                w = nxt_chain[w]; ch.append(w)
            chains.append([V[i] for i in ch])
    return cycles, chains


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inst"); ap.add_argument("K", type=int); ap.add_argument("L", type=int)
    ap.add_argument("w", choices=["w", "u"])
    ap.add_argument("--cycle", default="pief"); ap.add_argument("--time", type=float, default=600)
    ap.add_argument("--out"); ap.add_argument("--lp-only", action="store_true")
    ap.add_argument("--no-exact", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    V, nR, nN, arcs = load(a.inst, a.w == "w")
    c, M, lo, hi, rkeys, rtype, meta = build(V, nR, nN, arcs, a.K, a.L, a.cycle)
    tb = time.time() - t0
    res = dict(instance=a.inst.split("/")[-1], K=a.K, L=a.L, weighted=a.w == "w", cycle_model=a.cycle,
               chain_model="pief", nR=nR, nN=nN, nA=len(arcs), ncols=len(c), nrows=M.shape[0], build_s=round(tb, 2))
    # LP
    t1 = time.time()
    h = make_highs(c, M, lo, hi, False, a.time)
    h.run()
    st = h.getModelStatus()
    res["lp_status"] = h.modelStatusToString(st)
    if st == highspy.HighsModelStatus.kOptimal:
        res["lp_value"] = h.getInfo().objective_function_value
        if not a.no_exact:
            b = lp_dual_bound(c, M, rkeys, rtype, h.getSolution().row_dual)
            res["lp_dual_bound_exact"] = f"{b.numerator}/{b.denominator}"
            res["lp_dual_bound_floor"] = b.numerator // b.denominator
    res["lp_s"] = round(time.time() - t1, 2)
    if not a.lp_only:
        t2 = time.time()
        rem = max(1.0, a.time - (time.time() - t0))
        h = make_highs(c, M, lo, hi, True, rem)
        h.run()
        st = h.getModelStatus(); info = h.getInfo()
        res["mip_status"] = h.modelStatusToString(st)
        res["mip_s"] = round(time.time() - t2, 2)
        res["mip_dual_bound_highs"] = info.mip_dual_bound
        if info.primal_solution_status == 2 or st == highspy.HighsModelStatus.kOptimal:
            x = list(h.getSolution().col_value)
            res["primal_value"] = int(round(sum(c[j] for j in range(len(c)) if x[j] > 0.5)))
            cy, ch = extract(x, meta, nR, V)
            res["solution"] = dict(cycles=cy, chains=ch)
    res["total_s"] = round(time.time() - t0, 2)
    s = json.dumps(res)
    if a.out:
        open(a.out, "w").write(s)
    print(json.dumps({k: v for k, v in res.items() if k != "solution"}))


if __name__ == "__main__":
    main()
