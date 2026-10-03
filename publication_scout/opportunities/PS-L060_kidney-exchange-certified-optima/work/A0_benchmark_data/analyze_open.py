#!/usr/bin/env python3
"""From opt_groups.jsonl compute, per 10-instance group, the best single-method count of instances solved to
optimality (max over all individual methods in the four heatmaps; aggregate 'ALL' cells, whose denominator is not 10,
are excluded). 10 - best is an UPPER bound on the number of instances of the group that no method solved (the union
over methods is not identifiable from per-method counts). Writes open_groups.csv and prints totals."""
import json, re, os, collections
D = os.path.dirname(os.path.abspath(__file__))
rows_out = []
Lmap = {"cycle_len": lambda K: K, "cycle_len+1": lambda K: K + 1, "2*cycle_len": lambda K: 2 * K}
for l in open(os.path.join(D, "opt_groups.jsonl")):
    j = json.loads(l)
    size, ndd, K, ch, wt = j["key"]
    best = -1; bestm = []; nmeth = 0
    labels = {}
    for r in j["rows"]:
        if r[0] == "__fractions__":
            for (plot, x, y, txt, cd) in r[2]:
                m = re.match(r"\s*(\d+)\s*/\s*(\d+)", str(txt))
                if not m or int(m.group(2)) != 10: continue
                nmeth += 1
                v = int(m.group(1))
                if v > best: best = v; bestm = [(plot, x, y)]
                elif v == best: bestm.append((plot, x, y))
    rows_out.append(dict(R=int(size), NDDfrac=ndd, K=int(K), L=Lmap[ch](int(K)), weighted=wt == "1",
                         n_method_cells=nmeth, best_single_method_opt=best, max_open=10 - best))
rows_out.sort(key=lambda r: (not r["weighted"], r["R"], r["NDDfrac"], r["K"], r["L"]))
with open(os.path.join(D, "open_groups.csv"), "w") as f:
    keys = list(rows_out[0].keys()); f.write(",".join(keys) + "\n")
    for r in rows_out: f.write(",".join(str(r[k]) for k in keys) + "\n")
print("groups parsed:", len(rows_out), " (expected 432)")
assert len(rows_out) > 0
tot = collections.Counter(); grp = collections.Counter()
for r in rows_out:
    tot[r["weighted"]] += r["max_open"]
    if r["max_open"] > 0: grp[r["weighted"]] += 1
print("upper bound on instances unsolved by every single method: weighted", tot[True], "unweighted", tot[False])
print("groups with max_open>0: weighted", grp[True], "unweighted", grp[False])
byR = collections.defaultdict(int); byK = collections.defaultdict(int); byN = collections.defaultdict(int)
for r in rows_out:
    byR[(r["weighted"], r["R"])] += r["max_open"]; byK[(r["weighted"], r["K"])] += r["max_open"]; byN[(r["weighted"], r["NDDfrac"])] += r["max_open"]
print("by (weighted,R):", dict(sorted(byR.items())))
print("by (weighted,K):", dict(sorted(byK.items())))
print("by (weighted,NDD):", dict(sorted(byN.items())))
print("smallest groups with open instances:")
for r in sorted([r for r in rows_out if r["max_open"] > 0], key=lambda r: (r["R"], r["K"], r["L"]))[:15]: print(r)

# Lower bound on the union-open count: per group max(0, 10 - sum over individual methods of solved counts).
lb = 0; zero_groups = []
for l in open(os.path.join(D, "opt_groups.jsonl")):
    j = json.loads(l); s = 0
    for r in j["rows"]:
        if r[0] == "__fractions__":
            for (plot, x, y, txt, cd) in r[2]:
                m = re.match(r"\s*(\d+)\s*/\s*(\d+)", str(txt))
                if m and int(m.group(2)) == 10: s += int(m.group(1))
    lb += max(0, 10 - s)
    if s == 0: zero_groups.append(j["key"])
print("lower bound on instances unsolved by every method (10 - sum of per-method counts, per group):", lb)
print("groups where no method solved any instance:", len(zero_groups), zero_groups)
