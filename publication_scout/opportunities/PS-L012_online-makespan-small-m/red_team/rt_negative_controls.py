#!/usr/bin/env python3
"""Red-team negative controls: mutate the committed trees in several ways; every mutant must be rejected by
BOTH red_team/rt_check_tree.py and work/A1_minimax/check_tree.py."""
import json, copy, subprocess, os, sys
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(D, "..", "work", "A1_minimax")
def first_W(node, path=()):
    for k, v in node["c"].items():
        if v == "W": return node, k
    for k, v in node["c"].items():
        r = first_W(v); 
        if r: return r
def deepest(node):
    while True:
        nxt = [v for v in node["c"].values() if v != "W"]
        if not nxt: return node
        node = nxt[0]
muts = []
for f, m in [("t_m3.json",3), ("t_m4_17_10.json",4), ("t_m5_17_10.json",5)]:
    T = json.load(open(os.path.join(W, f)))
    a = copy.deepcopy(T); a["p"], a["q"] = a["p"]*1000+1, a["q"]*1000; muts.append((f+":ratio+1e-3/q", a))
    b = copy.deepcopy(T); n = deepest(b["root"]); n["s"] -= 1; muts.append((f+":last job size-1", b))
    c = copy.deepcopy(T); n, k = first_W(c["root"]); del n["c"][k]; muts.append((f+":delete a W child", c))
    d = copy.deepcopy(T); d["m"] = m + 1; muts.append((f+":m+1", d))
    e = copy.deepcopy(T); n = deepest(e["root"]); n["c"] = {k: "W" for k in list(n["c"])+[str(int(x)+1) for x in n["c"]]}; e["root"]["s"] += 0
    # e: the deepest node unchanged in keys but size halved -> W leaves become false
    n["s"] = max(1, n["s"]//2); muts.append((f+":deepest size halved", e))
rej_rt = rej_old = 0
for name, T in muts:
    p = os.path.join(D, "_mut.json"); json.dump(T, open(p, "w"))
    r1 = subprocess.run([sys.executable, os.path.join(D, "rt_check_tree.py"), p], capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, os.path.join(W, "check_tree.py"), p], capture_output=True, text=True)
    rej_rt += r1.returncode != 0; rej_old += r2.returncode != 0
    print(f"{name:40s} rt_check: {'REJECTED' if r1.returncode else 'ACCEPTED'}   check_tree.py: {'REJECTED' if r2.returncode else 'ACCEPTED'}")
os.remove(os.path.join(D, "_mut.json"))
print(f"mutants={len(muts)} rejected by rt_check={rej_rt} rejected by check_tree.py={rej_old}")
