"""Re-certify every row of the discovery agent's exact tables (their vertex labelling / Delta) with the red-team solver and
compare their recorded K, P, claimed_opt and exact_opt with red-team values."""
import json, itertools, subprocess, re, glob
from driver import RT
base = "../../work/A1_reduction_audit/results/"
tot = agree = 0
for f in ["table_graphs_n2.jsonl", "table_graphs_n3.jsonl", "table_graphs_n4.jsonl", "table_delta_n3.jsonl", "table_delta_n4.jsonl"]:
    for line in open(base + f):
        d = json.loads(line); n = d["n"]; pairs = list(itertools.combinations(range(1, n + 1), 2))
        if d.get("Delta"):
            D = [d["Delta"][f"{a}-{b}"] for a, b in pairs]
        else:
            G = n * n // 4 + 1; Es = {tuple(e) for e in d["edges"]}; D = [1 + G * ((a, b) in Es) for a, b in pairs]
        out = subprocess.run([RT, "decide", str(n), "0", "30"] + list(map(str, D)), capture_output=True, text=True).stdout
        hdr = subprocess.run([RT, "build", str(n), "0", "1"] + list(map(str, D)), capture_output=True, text=True).stdout.split("\n")[0].split()
        par = {hdr[i]: int(hdr[i + 1]) for i in range(0, len(hdr), 2)}
        V = int(re.search(r"formula=(\d+)", out).group(1))
        ok = ("OPT_EQUALS_FORMULA" in out and V == d["claimed_opt"] == d["exact_opt"] and par["K"] == d["K"] and par["P"] == d["P"])
        tot += 1; agree += ok
        if not ok: print("DISAGREE", f, d.get("edges"), D, out.strip()[:200], d["claimed_opt"], d["exact_opt"])
print(f"crosscheck: {tot} recorded rows re-certified, {agree} agree on (K, P, formula, certified OPT)")
