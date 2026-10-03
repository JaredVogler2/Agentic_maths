#!/usr/bin/env python3
"""Red-team re-count of F01 from the raw websocket dump (opt_groups.jsonl).

Independent of work/A0_benchmark_data/{parse_shiny,analyze_open}.py: here we use the
*labelled heatmap cells* (plot, row label, column label, value = fraction solved) and
drop every cell whose row or column label is "ALL" (aggregates).  Count = round(10*value).
Route 2 (cross-check): the "a / b" hover strings, denominator 10 only.
Both routes must agree cell-multiset-wise per group.

Also checks the parse against S1 Table 10 (weighted columns CF+PIEF, HCF+PIEF, PIEF+PIEF,
JL-BNP, JL-BNP-PICEF; unweighted not checked because Table 10 uses RCVF there).
"""
import json, re, sys, collections
from fractions import Fraction

path = sys.argv[1] if len(sys.argv) > 1 else "../../work/A0_benchmark_data/opt_groups.jsonl"
groups = {}
for line in open(path):
    d = json.loads(line)
    k = tuple(d["key"])
    assert k not in groups, ("duplicate group", k)
    cells = {}
    fr = []
    for r in d["rows"]:
        if r[0] == "__fractions__":
            for f in r[2]:
                m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", str(f[3]))
                assert m, f
                fr.append((int(m.group(1)), int(m.group(2))))
            continue
        plot, row, col, val = r
        if row == "ALL" or col == "ALL":
            continue
        name = (plot, row, col)
        assert name not in cells, name
        v = Fraction(val) * 10
        c = round(v)
        assert abs(v - c) < Fraction(1, 20), (k, name, val)
        cells[name] = c
    groups[k] = (cells, sorted(a for a, b in fr if b == 10))
if not groups:
    sys.exit("FAIL: no groups read")
print("groups read:", len(groups))
assert len(groups) == 432

KMAP = {"cycle_len": lambda K: K, "cycle_len+1": lambda K: K + 1, "2*cycle_len": lambda K: 2 * K}
tot = collections.Counter()
by = collections.defaultdict(collections.Counter)
none_solved = []
ncells = collections.Counter()
mismatch = 0
rows_out = []
for k, (cells, fr10) in sorted(groups.items(), key=lambda t: (int(t[0][0]), t[0][1], int(t[0][2]), t[0][3], t[0][4])):
    R, nd, K, Lc, w = k
    K = int(K); L = KMAP[Lc](K); w = (w == "1")
    counts = sorted(cells.values())
    if counts != fr10:
        mismatch += 1
    ncells[(w, len(counts))] += 1
    assert all(0 <= c <= 10 for c in counts)
    ub = 10 - max(counts)                 # instances unsolved by every method <= 10 - best single
    lb = max(0, 10 - sum(counts))         # union of solved <= sum
    tag = "w" if w else "u"
    tot[(tag, "ub")] += ub; tot[(tag, "lb")] += lb
    by[(tag, "R")][int(R)] += ub
    by[(tag, "N")][nd] += ub
    by[(tag, "K")][K] += ub
    by[(tag, "L")][Lc] += ub
    if max(counts) == 0:
        none_solved.append((R, nd, K, L, tag))
    rows_out.append((int(R), nd, K, L, tag, len(counts), max(counts), sum(counts), lb, ub))

print("route1(labelled heatmap) vs route2(hover a/10) multiset mismatches:", mismatch)
print("method-cell counts per group (weighted?, n):", dict(ncells))
print("weighted: open count in [%d, %d]" % (tot[("w", "lb")], tot[("w", "ub")]))
print("unweighted: open count in [%d, %d]" % (tot[("u", "lb")], tot[("u", "ub")]))
for t in ("R", "N", "K", "L"):
    print("weighted UB by", t, dict(by[("w", t)]))
print("groups with no method solving any instance:", len(none_solved))
for g in none_solved:
    print("   ", g)
print("groups with ub>0 (weighted):", sum(1 for r in rows_out if r[4] == "w" and r[9] > 0))
print("min |R| among groups with ub>0:", min((r[0] for r in rows_out if r[9] > 0), default=None))

# --- Table 10 cross-check (weighted, standard implementations) ---
T10 = {  # column -> {(param, value): #opt}
    ("distPlot", "CF-CYCLE", "PIEF-CHAIN"): {"R": {50: 360, 100: 360, 200: 360, 500: 260, 750: 163, 1000: 99},
                                              "N": {"0.05": 499, "0.1": 518, "0.2": 585},
                                              "K": {3: 510, 4: 444, 5: 374, 6: 274},
                                              "L": {"cycle_len": 558, "cycle_len+1": 548, "2*cycle_len": 496}},
    ("distPlot", "HCF-CYCLE", "PIEF-CHAIN"): {"R": {50: 360, 100: 360, 200: 360, 500: 320, 750: 203, 1000: 122},
                                               "N": {"0.05": 503, "0.1": 553, "0.2": 669},
                                               "K": {3: 510, 4: 444, 5: 413, 6: 358},
                                               "L": {"cycle_len": 597, "cycle_len+1": 591, "2*cycle_len": 537}},
    ("distPlot", "PIEF-CYCLE", "PIEF-CHAIN"): {"R": {50: 360, 100: 360, 200: 360, 500: 321, 750: 223, 1000: 148},
                                                "N": {"0.05": 505, "0.1": 562, "0.2": 705},
                                                "K": {3: 511, 4: 446, 5: 420, 6: 395},
                                                "L": {"cycle_len": 611, "cycle_len+1": 604, "2*cycle_len": 557}},
    ("otherPlot", "JL-BNP", "NA"): {"R": {50: 356, 100: 344, 200: 321, 500: 194, 750: 99, 1000: 62},
                                    "N": {"0.05": 407, "0.1": 415, "0.2": 554},
                                    "K": {3: 433, 4: 332, 5: 298, 6: 313},
                                    "L": {"cycle_len": 512, "cycle_len+1": 486, "2*cycle_len": 378}},
    ("otherPlot", "JL-BNP-PICEF", "NA"): {"R": {50: 353, 100: 335, 200: 294, 500: 160, 750: 94, 1000: 55},
                                          "N": {"0.05": 408, "0.1": 392, "0.2": 491},
                                          "K": {3: 404, 4: 303, 5: 288, 6: 296},
                                          "L": {"cycle_len": 487, "cycle_len+1": 426, "2*cycle_len": 378}},
}
ok = bad = 0
for meth, tab in T10.items():
    for par, vals in tab.items():
        for v, expect in vals.items():
            s = 0
            for k, (cells, _) in groups.items():
                if k[4] != "1":
                    continue
                kv = {"R": int(k[0]), "N": k[1], "K": int(k[2]), "L": k[3]}[par]
                if kv == v:
                    s += cells[meth]
            if s == expect:
                ok += 1
            else:
                bad += 1
                print("TABLE10 MISMATCH", meth, par, v, "app", s, "paper", expect)
print("Table 10 weighted margin checks: %d agree, %d disagree" % (ok, bad))

with open("rt_census_groups.csv", "w") as f:
    f.write("R,NDDfrac,K,L,w,n_cells,best_single,sum_counts,open_lb,open_ub\n")
    for r in rows_out:
        f.write(",".join(map(str, r)) + "\n")
