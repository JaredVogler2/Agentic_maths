"""Convert the JSON certificates to PARI/GP input (pure data conversion; no computation).
Finite-n: DEEP_DIVES/pilots/chen_whitt/certificates/cw_counterexamples.json -> certificates/finite.gpdata
Steady:   DEEP_DIVES/pilots/chen_whitt/certificates/cw_steady_*.json + cw_steady_check.json -> certificates/steady.gpdata
Each record: [tag, n (0 = steady state), k, sense (+1 upper / -1 lower), F, G, Fext, Gext] with laws as [x, p] matrices."""
import json, glob, os
src = "../../DEEP_DIVES/pilots/chen_whitt/certificates"
def law(D): return "[" + ";".join(f"{x},{p}" for x, p in D.items()) + "]"
rows = []
for r in json.load(open(f"{src}/cw_counterexamples.json")):
    sense = 1 if r["tag"][0] == "U" else -1
    rows.append(f'["{r["tag"]}",{r["n"]},{r["k"]},{sense},{law(r["F"])},{law(r["G"])},{law(r["F_ext"])},{law(r["G_ext"])}]')
extra = f"{src}/cw_counterexamples_n2_extra.json"
if os.path.exists(extra):
    for r in json.load(open(extra)):
        sense = 1 if r["tag"].endswith("upper") else -1
        rows.append(f'["{r["tag"]}",{r["n"]},{r["k"]},{sense},{law(r["F"])},{law(r["G"])},{law(r["F_ext"])},{law(r["G_ext"])}]')
open("certificates/finite.gpdata", "w").write("\n".join(rows) + "\n")
rows = []
for fn in sorted(glob.glob(f"{src}/cw_steady_*.json")):
    if fn.endswith("cw_steady_check.json"): continue
    for r in json.load(open(fn)):
        sense = 1 if r["pair"].startswith("upper") else -1
        L = r["law"]
        F = L if r["dir"] == "F" else r["F_ext"]; G = L if r["dir"] == "G" else r["G_ext"]
        rows.append(f'["{r["pair"]}-{r["dir"]}",0,{r["k"]},{sense},{law(F)},{law(G)},{law(r["F_ext"])},{law(r["G_ext"])}]')
# finite-n certificates whose violation was shown (rigorously) to persist at n = oo
fin = {(r["tag"], r["n"], r["k"]): r for r in json.load(open(f"{src}/cw_counterexamples.json"))}
if os.path.exists(f"{src}/cw_steady_check.json"):
    for c in json.load(open(f"{src}/cw_steady_check.json")):
        if c["persists"]:
            r = fin[(c["tag"], c["n"], c["k"])]
            sense = 1 if r["tag"][0] == "U" else -1
            rows.append(f'["{r["tag"]}-persist",0,{r["k"]},{sense},{law(r["F"])},{law(r["G"])},{law(r["F_ext"])},{law(r["G_ext"])}]')
open("certificates/steady.gpdata", "w").write("\n".join(rows) + "\n")
print("finite records:", len(open("certificates/finite.gpdata").read().splitlines()),
      "steady records:", len(open("certificates/steady.gpdata").read().splitlines()))
