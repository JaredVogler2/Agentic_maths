#!/usr/bin/env python3
"""Negative controls / boundary tests for the red-team tools.
(a) checker: mutated solutions must be rejected or must change the objective;
(b) exact bound: a deliberately broken dual (y scaled down) must be rejected by the exact cycle check;
    bound on a tiny hand-made instance equals brute force;
(c) census: perturbing one cell must break the Table-10 agreement; empty input must fail.
"""
import json, os, sys, copy, itertools, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rt_kep as K_
HERE = os.path.dirname(os.path.abspath(__file__))
OPP = os.path.abspath(os.path.join(HERE, "..", ".."))
INST = sys.argv[1] if len(sys.argv) > 1 else "/tmp/kep/inst"
passed = failed = 0
def expect(cond, msg):
    global passed, failed
    if cond: passed += 1
    else: failed += 1; print("CONTROL FAILED:", msg)

# (a) checker mutants on a real solution with both cycles and chains
r = json.load(open(os.path.join(OPP, "work/A1_cf_pief_highs/runs/100_0.10_0_K4_L5_w_pief.json")))
pairs, ndds, arcs = K_.load(os.path.join(INST, r["instance"]))
sol = r["solution"]; K, L, w = r["K"], r["L"], r["weighted"]
base = K_.check(sol, pairs, ndds, arcs, K, L, w)
expect(base == r["primal_value"], "base solution")
def rejects(s, k=K, l=L, ww=w, label=""):
    try:
        v = K_.check(s, pairs, ndds, arcs, k, l, ww)
        return v != base
    except ValueError:
        return True
assert sol["cycles"] and sol["chains"], "need cycles and chains for controls"
m = copy.deepcopy(sol); m["cycles"][0] = m["cycles"][0][::-1]; expect(rejects(m), "reversed cycle")
m = copy.deepcopy(sol); m["cycles"].append(m["cycles"][0]); expect(rejects(m), "duplicated cycle")
m = copy.deepcopy(sol); m["chains"][0] = m["chains"][0][1:]; expect(rejects(m), "chain without NDD")
m = copy.deepcopy(sol); m["chains"][0].append(m["cycles"][0][0]); expect(rejects(m), "vertex shared by chain and cycle")
m = copy.deepcopy(sol); m["cycles"][0] = [m["chains"][0][0]] + m["cycles"][0][1:]; expect(rejects(m), "NDD in a cycle")
expect(rejects(sol, k=max(len(c) for c in sol["cycles"]) - 1), "K too small")
expect(rejects(sol, l=max(len(c) for c in sol["chains"]) - 1), "L too small (tau counted)")
expect(rejects(sol, ww=not w), "wrong weighting")
# boundary: chain of exactly L donors accepted
expect(not rejects(sol, l=max(len(c) for c in sol["chains"])), "chain with exactly L donors accepted")
# fake arc
m = copy.deepcopy(sol); c = m["cycles"][0]
nonarc = next(v for v in sorted(pairs) if v not in arcs[c[0]] and v not in c and all(v not in x for x in m["cycles"] + m["chains"]))
m["cycles"][0] = [c[0], nonarc] + c[2:] if len(c) > 2 else [c[0], nonarc]
expect(rejects(m), "non-existent arc")

# (b) exact bound controls
W = K_.weights(arcs, w)
cyc = K_.cycles(pairs, arcs, K)
yf, lp = K_.dual_lp_y(pairs, ndds, W, cyc, L)
num, viol = K_.exact_bound_from_y({v: 0.5 * y for v, y in yf.items()}, pairs, ndds, W, cyc, L)
expect(num is None and viol > 0, "halved dual must violate some cycle")
num, viol = K_.exact_bound_from_y(yf, pairs, ndds, W, cyc, L)
expect(num is not None and num / K_.SCALE >= base, "valid bound >= primal")
# tiny instance: brute force vs bound vs SCIP
tiny = {"data": {
    "0": {"sources": [0], "matches": [{"recipient": 1, "score": 5}, {"recipient": 2, "score": 1}]},
    "1": {"sources": [1], "matches": [{"recipient": 0, "score": 4}, {"recipient": 2, "score": 7}]},
    "2": {"sources": [2], "matches": [{"recipient": 0, "score": 3}, {"recipient": 3, "score": 2}]},
    "3": {"sources": [3], "matches": [{"recipient": 1, "score": 6}]},
    "4": {"altruistic": True, "matches": [{"recipient": 3, "score": 9}, {"recipient": 0, "score": 2}]}}}
tf = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(tiny, tf); tf.close()
tp, tn, ta = K_.load(tf.name)
for (Kt, Lt) in [(2, 1), (2, 2), (3, 3), (3, 4), (4, 5)]:
    Wt = K_.weights(ta, True)
    cols = [("c", c) for c in K_.cycles(tp, ta, Kt)]
    def chains_from(n):
        out = [[n]]; st = [[n]]
        while st:
            p = st.pop()
            if len(p) >= Lt: continue
            for u in Wt[p[-1]]:
                if u not in p: q = p + [u]; out.append(q); st.append(q)
        return out
    for n in tn: cols += [("h", ch) for ch in chains_from(n)]
    best = 0
    for k in range(len(cols) + 1):
        for sub in itertools.combinations(cols, k):
            vs = [v for _, c in sub for v in c]
            if len(vs) != len(set(vs)): continue
            s = {"cycles": [list(c) for t, c in sub if t == "c"], "chains": [list(c) for t, c in sub if t == "h"]}
            best = max(best, K_.check(s, tp, tn, ta, Kt, Lt, True))
    nb, _, _ = K_.certified_ub(tf.name, Kt, Lt, True)
    res = K_.scip_opt(tf.name, Kt, Lt, True)
    expect(nb / K_.SCALE >= best - 1e-9, "tiny bound >= brute force K=%d L=%d" % (Kt, Lt))
    expect(res["optimal"] and K_.check(res["sol"], tp, tn, ta, Kt, Lt, True) == best, "tiny SCIP == brute force K=%d L=%d (best %d)" % (Kt, Lt, best))
os.unlink(tf.name)

# (c) census controls
src = os.path.join(OPP, "work/A0_benchmark_data/opt_groups.jsonl")
lines = open(src).read().splitlines()
mut = []
done = False
for ln in lines:
    d = json.loads(ln)
    if not done and d["key"] == ["500", "0.1", "4", "2*cycle_len", "1"]:
        for row in d["rows"]:
            if row[0] == "distPlot" and row[1] == "PIEF-CYCLE" and row[2] == "PIEF-CHAIN":
                row[3] = "1"; done = True
            if row[0] == "__fractions__" and row[1] == "distPlot":
                for f in row[2]:
                    if f[1] == 7 and f[2] == 2: f[3] = "10 / 10"
    mut.append(json.dumps(d))
expect(done, "mutation applied")
with tempfile.TemporaryDirectory() as td:
    p = os.path.join(td, "m.jsonl"); open(p, "w").write("\n".join(mut) + "\n")
    o = subprocess.run([sys.executable, os.path.join(HERE, "rt_census.py"), p], cwd=td, capture_output=True, text=True).stdout
    expect("TABLE10 MISMATCH" in o and "open count in [296, 370]" in o, "mutated census detected / counts shift")
    p2 = os.path.join(td, "e.jsonl"); open(p2, "w").write("")
    rc = subprocess.run([sys.executable, os.path.join(HERE, "rt_census.py"), p2], cwd=td, capture_output=True, text=True).returncode
    expect(rc != 0, "empty census input fails")
print("negative controls / boundary tests: %d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)
