#!/usr/bin/env python3
"""PS-L033 ball-arithmetic (python-flint arb) re-check of the search-side near-misses and suspicious values.
Written 2026-10-03 from the definitions; shares no code with work/ (it only READS the search result files).

Part I (infinitesimal form, F01): a_i(lam,t) = d/dt d/dlam_i log f_lam(t), where
  f_lam(t) = d/dt prod_i (1 - exp(-lam_i t)).  The derivative is obtained by sympy differentiation of log f
  (not by the hand-derived closed form used in work/lib.py) and evaluated in arb at 256 bits.
  Conjecture(n) <=> max over basic l-vectors v of sum_i v_i a_i <= 0 for all sorted lam, t > 0.
  Ties: if lam_i = lam_j exactly then a_i = a_j exactly (f is symmetric in lam), so v.a is evaluated as
  sum over DISTINCT rates of (integer net coefficient) * a_value; a zero net coefficient gives an exact 0.
  Basic l-vectors are enumerated by brute force from the definition (Wang-Cheng 2022, p.2).
Part II (finite pairs, A2): d(t) = log f_lam(t) - log f_mu(t) must be nondecreasing; d is evaluated in arb on the
  search's t grids and every consecutive increment is classified (>0 / <0 / undecided).
Negative controls: (i) non-basic direction (1,-1,-1) and reversed direction (-1,1) must give a certified v.a > 0
  somewhere; (ii) the known non-lr pairs (2,4,6)/(3,3,5) and (2,2)/(1,3) must show a certified decrease of d.
Usage: python3 arb_certify_candidates.py   (run from this folder)
"""
import json, itertools, os, sys
from fractions import Fraction as Fr
import sympy as sp
from flint import arb, ctx

ctx.prec = 256
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, '..', 'work')

def basic_vectors(n):
    out = []
    for v in itertools.product((-1, 0, 1), repeat=n):
        if v[0] != 1 or v.count(1) < v.count(-1):
            continue
        if any(all(x >= 0 for x in v[:p]) and all(x <= 0 for x in v[p:]) for p in range(1, n + 1)):
            out.append(v)
    return out

# ---- symbolic a_i for a configuration with m distinct rates r_1..r_m of multiplicities k_1..k_m ----
_cache = {}
def a_exprs(ks):
    """returns (symbols r, t, list of expressions a_j = d/dt d/dr_j log f for ONE component with rate r_j)."""
    key = tuple(ks)
    if key in _cache:
        return _cache[key]
    m = len(ks); t = sp.Symbol('t', positive=True)
    # give each component its own symbol, differentiate wrt one representative, then identify
    syms = [[sp.Symbol(f'x{j}_{c}', positive=True) for c in range(k)] for j, k in enumerate(ks)]
    flat = [s for grp in syms for s in grp]
    F = sp.Mul(*[1 - sp.exp(-s * t) for s in flat])
    logf = sp.log(sp.diff(F, t))
    r = [sp.Symbol(f'r{j}', positive=True) for j in range(m)]
    sub = {s: r[j] for j, grp in enumerate(syms) for s in grp}
    exprs = [sp.diff(logf, syms[j][0], t).subs(sub) for j in range(m)]
    _cache[key] = (r, t, exprs)
    return _cache[key]

def to_arb(e, env):
    if e.is_Symbol: return env[e]
    if e.is_Integer: return arb(int(e))
    if e.is_Rational: return arb(int(e.p)) / int(e.q)
    if e.is_Add:
        s = arb(0)
        for a in e.args: s += to_arb(a, env)
        return s
    if e.is_Mul:
        s = arb(1)
        for a in e.args: s *= to_arb(a, env)
        return s
    if e.is_Pow:
        b = to_arb(e.args[0], env); x = e.args[1]
        if x.is_Integer:
            return b ** int(x)
        return (to_arb(x, env) * b.log()).exp()
    if isinstance(e, sp.exp): return to_arb(e.args[0], env).exp()
    if isinstance(e, sp.log): return to_arb(e.args[0], env).log()
    raise ValueError(type(e))

def arb_of(q):
    q = Fr(q); return arb(q.numerator) / q.denominator

def max_va(lam, t):
    """lam: list of Fractions (sorted), t: Fraction. Returns (status, max ball upper bound, argmax v)."""
    lam = [Fr(x) for x in lam]; n = len(lam)
    distinct = sorted(set(lam)); ks = [lam.count(r) for r in distinct]
    r, ts, exprs = a_exprs(ks)
    env = {r[j]: arb_of(distinct[j]) for j in range(len(distinct))}; env[ts] = arb_of(t)
    avals = [to_arb(e, env) for e in exprs]
    idx = [distinct.index(x) for x in lam]
    best = None; status = "ALL_NONPOSITIVE"
    for v in basic_vectors(n):
        net = [0] * len(distinct)
        for i, vi in enumerate(v): net[idx[i]] += vi
        if all(c == 0 for c in net):
            continue                          # exactly 0 by symmetry
        val = arb(0)
        for c, a in zip(net, avals): val += c * a
        if not (val < 0):
            status = "POSITIVE_CERTIFIED" if val > 0 else "UNDECIDED"
        up = float(val.mid()) + float(val.rad())
        if best is None or up > best[0]:
            best = (up, v)
        if status != "ALL_NONPOSITIVE":
            return status, best[0], best[1]
    return status, best[0], best[1]

def single_va(lam, t, v):
    lam = [Fr(x) for x in lam]; distinct = sorted(set(lam)); ks = [lam.count(x) for x in distinct]
    r, ts, exprs = a_exprs(ks)
    env = {r[j]: arb_of(distinct[j]) for j in range(len(distinct))}; env[ts] = arb_of(t)
    avals = [to_arb(e, env) for e in exprs]
    val = arb(0)
    for i, vi in enumerate(v): val += vi * avals[distinct.index(lam[i])]
    return val

# ---- Part II ----
def logf_arb(rates, t):
    F = arb(1); s = arb(0)
    for r in rates:
        e = (-r * t).exp(); F *= (1 - e); s += r * e / (1 - e)
    return (F * s).log()

def d_monotone(lam, mu, tgrid):
    L = [arb_of(x) for x in lam]; M = [arb_of(x) for x in mu]
    vals = [logf_arb(L, arb_of(Fr(t))) - logf_arb(M, arb_of(Fr(t))) for t in tgrid]
    inc = dec = und = 0; first_dec = None
    for k in range(len(vals) - 1):
        dd = vals[k + 1] - vals[k]
        if dd > 0: inc += 1
        elif dd < 0:
            dec += 1
            if first_dec is None: first_dec = (tgrid[k], tgrid[k + 1])
        else: und += 1
    return {"increments_pos": inc, "increments_neg": dec, "undecided": und, "first_decrease": first_dec}

def geom(a, b, N):
    import math
    return [a * (b / a) ** (k / (N - 1)) for k in range(N)]

def main():
    report = {"part_I": [], "part_II": [], "controls": []}
    # Part I: cluster-scan maxima and A1 best points
    cl = json.load(open(os.path.join(WORK, 'A1_infinitesimal_search', 'cluster_scan_results.json')))
    for rec in cl:
        k1, k2, k3 = rec["k"]; c = Fr(rec["c"]); d = Fr(rec["d"])
        lam = [Fr(1)] * k1 + [c] * k2 + [c * d] * k3
        st, up, v = max_va(lam, Fr(rec["t"]))
        report["part_I"].append({"src": "cluster_scan", "n": rec["n"], "float_ratio": rec["max_W_over_sum_abs_a"],
                                 "arb_status": st, "max_upper_bound_nonzero_v": up, "argmax_v": v})
        print(json.dumps(report["part_I"][-1]), flush=True)
    for fn in sorted(os.listdir(os.path.join(WORK, 'A1_infinitesimal_search'))):
        if not (fn.startswith('results_') and fn.endswith('.jsonl')):
            continue
        for line in open(os.path.join(WORK, 'A1_infinitesimal_search', fn)):
            rec = json.loads(line)
            if (rec["n"] < 6 or rec["n"] > 8) and rec["best_Omega"] <= 0:
                continue                           # n = 6..8 best points, plus every float-positive record (any n)
            st, up, v = max_va([Fr(x) for x in rec["lam"]], Fr(rec["t"]))
            report["part_I"].append({"src": fn, "n": rec["n"], "seed": rec["seed"], "float_best_Omega": rec["best_Omega"],
                                     "arb_status": st, "max_upper_bound_nonzero_v": up, "argmax_v": v})
            print(json.dumps(report["part_I"][-1]), flush=True)
    # Part II: A2 worst pairs
    for n in (6, 7, 8):
        for line in open(os.path.join(WORK, 'A2_global_pairs', f'results_n{n}.jsonl')):
            rec = json.loads(line); lam = [Fr(x) for x in rec["lam"]]; mu = [Fr(x) for x in rec["mu"]]
            g1 = geom(1e-3, 60, 3000); g2 = [x / float(lam[-1]) * 10 for x in g1]
            r1 = d_monotone(lam, mu, g1); r2 = d_monotone(lam, mu, g2)
            report["part_II"].append({"n": n, "float_worst_relative_drop": rec["worst_relative_drop"], "grid1": r1, "grid2": r2})
            print(json.dumps(report["part_II"][-1]), flush=True)
    # Negative controls
    tg = [Fr(k, 8) for k in range(1, 161)]
    found = None
    for lam in ([Fr(2), Fr(4), Fr(6)], [Fr(1), Fr(2), Fr(3)], [Fr(1), Fr(3), Fr(9)]):
        for t in tg:
            val = single_va(lam, t, (1, -1, -1))
            if val > 0: found = (lam, t); break
        if found: break
    report["controls"].append({"control": "non-basic direction (1,-1,-1) gives certified v.a > 0",
                               "witness": None if not found else [str(x) for x in found[0]] + [str(found[1])], "PASS": bool(found)})
    found = None
    for lam in ([Fr(1), Fr(2)], [Fr(1), Fr(3)], [Fr(2), Fr(3)]):
        for t in tg:
            if single_va(lam, t, (-1, 1)) > 0: found = (lam, t); break
        if found: break
    report["controls"].append({"control": "reversed direction (-1,1) gives certified v.a > 0",
                               "witness": None if not found else [str(x) for x in found[0]] + [str(found[1])], "PASS": bool(found)})
    for lam, mu in (([2, 4, 6], [3, 3, 5]), ([2, 2], [1, 3])):
        r = d_monotone([Fr(x) for x in lam], [Fr(x) for x in mu], geom(1e-3, 20, 2000))
        report["controls"].append({"control": f"non-lr pair {lam} vs {mu} shows certified decrease", **r,
                                   "PASS": r["increments_neg"] > 0})
    for lam, mu in (([2, 4, 6, 8, 10], [3, 5, 7, 7, 9]),):
        r = d_monotone([Fr(x) for x in lam], [Fr(x) for x in mu], geom(1e-3, 20, 2000))
        report["controls"].append({"control": f"positive control (Thm 2.1 case) {lam} vs {mu}: no certified decrease", **r,
                                   "PASS": r["increments_neg"] == 0})
    for c in report["controls"]: print(json.dumps(c), flush=True)
    json.dump(report, open(os.path.join(HERE, 'arb_certify_report.json'), 'w'), indent=1)
    okI = all(r["arb_status"] == "ALL_NONPOSITIVE" for r in report["part_I"])
    okII = all(r["grid1"]["increments_neg"] == 0 and r["grid2"]["increments_neg"] == 0 for r in report["part_II"])
    okC = all(c["PASS"] for c in report["controls"])
    assert report["part_I"] and report["part_II"] and report["controls"], "nothing checked"
    print(f"objects checked: Part I {len(report['part_I'])} points, Part II {len(report['part_II'])} pairs x 2 grids, controls {len(report['controls'])}")
    print(f"Part I all certified W<=0: {okI}; Part II no certified decrease: {okII}; controls pass: {okC}")

if __name__ == "__main__":
    main()
