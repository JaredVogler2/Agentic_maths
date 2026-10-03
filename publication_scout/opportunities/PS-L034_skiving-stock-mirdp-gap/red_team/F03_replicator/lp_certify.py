"""Red-team replicator, stage 2 (PS-L034 F03).
For each residual instance "L z l1..ln" (z = exact IP optimum from enum_ip.cpp),
find a DUAL certificate u >= 0 (rational) of the SSP LP relaxation
   z_LP = max sum_p x_p  s.t. sum_p a_p x_p <= b, x >= 0, p over ALL a in Z_+^m with l.a >= L
i.e. u.a >= 1 for every packing pattern a, and check b.u <= z+1 EXACTLY (Fractions).
Dual feasibility is checked by an exact unbounded-knapsack DP over residual length
(independent of the pattern enumeration used to build the float LP).
Float LP: HiGHS (threads=1) over enumerated minimal packing patterns; duals rationalized.
Fallback: rescale u by 1/min_pattern_cost (always exactly feasible) ; if still > z+1 the
instance is reported as a CANDIDATE (would refute F03)."""
import sys, json, time
from fractions import Fraction
from collections import Counter
import numpy as np, highspy

def min_pattern_cost(L, lens, u):
    # g[s] = min u.a over a in Z_+^m with l.a >= s ; g[s]=0 for s<=0
    g = [Fraction(0)] * (L + 1)
    for s in range(1, L + 1):
        g[s] = min(u[i] + g[max(0, s - lens[i])] for i in range(len(lens)))
    return g[L]

def minimal_patterns(L, lens):
    m = len(lens); out = []
    def rec(i, a, tot):
        if tot >= L:
            # minimal: removing any used item drops below L
            if all(tot - lens[k] < L for k in range(m) if a[k] > 0):
                out.append(tuple(a))
            return
        if i == m: return
        # choose a[i] >= 0
        c = 0
        while True:
            a[i] = c
            rec(i + 1, a, tot + c * lens[i])
            if tot + c * lens[i] >= L: break
            c += 1
        a[i] = 0
    rec(0, [0] * m, 0)
    return out

_pat_cache = {}
def lp_float(L, lens, b):
    key = (L, lens)
    if key not in _pat_cache: _pat_cache[key] = minimal_patterns(L, lens)
    pats = _pat_cache[key]
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
    m = len(lens); P = len(pats)
    inf = highspy.kHighsInf
    for p in pats:
        h.addVar(0, inf)
    h.changeColsCost(P, np.arange(P, dtype=np.int32), -np.ones(P))
    for i in range(m):
        idx = [j for j in range(P) if pats[j][i] > 0]
        h.addRow(-inf, b[i], len(idx), np.array(idx, dtype=np.int32), np.array([pats[j][i] for j in idx], dtype=float))
    h.run()
    sol = h.getSolution()
    val = -h.getInfo().objective_function_value
    duals = [-d for d in sol.row_dual]  # minimization of -sum x -> sign flip
    return val, duals, pats

def certify(L, z, items):
    c = Counter(items); lens = tuple(sorted(c)); b = [c[x] for x in lens]
    val, duals, pats = lp_float(L, lens, b)
    u = [max(Fraction(0), Fraction(d).limit_denominator(2000)) for d in duals]
    mc = min_pattern_cost(L, lens, u)
    status = "direct"
    if mc < 1:
        if mc <= 0: return None, val, "zero"
        u = [x / mc for x in u]; status = "rescaled"
    bound = sum(bi * ui for bi, ui in zip(b, u))
    assert min_pattern_cost(L, lens, u) >= 1
    return bound, val, status

if __name__ == "__main__":
    fin = sys.argv[1]; t0 = time.time()
    n = 0; cand = []; stats = Counter(); maxgap_float = -1; arg = None
    for line in open(fin):
        v = list(map(int, line.split())); L, z, items = v[0], v[1], v[2:]
        bound, val, st = certify(L, z, items); n += 1; stats[st] += 1
        if val - z > maxgap_float: maxgap_float, arg = val - z, (L, z, items)
        if bound is None or bound > z + 1:
            cand.append((L, z, items, str(bound), val))
        if n % 20000 == 0: print(n, time.time() - t0, dict(stats), len(cand), flush=True)
    print("CHECKED", n, "instances; status", dict(stats), "; candidates (no certificate b.u<=z+1):", len(cand))
    print("max float gap among residuals:", maxgap_float, "at", arg)
    json.dump({"checked": n, "stats": dict(stats), "candidates": cand,
               "max_float_gap": maxgap_float, "argmax": arg}, open(sys.argv[2], "w"), indent=1)
