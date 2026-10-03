#!/usr/bin/env python3
"""Negative controls for check_solution.py: take a valid result file, apply mutations that must be rejected, and
confirm the checker accepts the original and rejects every mutant. Usage: negative_controls.py INSTANCE.json RESULT.json"""
import json, sys, copy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_solution import check

inst, rf = sys.argv[1], sys.argv[2]
base = json.load(open(rf))
raw = json.load(open(inst))["data"]
ndd = [k for k, v in raw.items() if v.get("altruistic")]
errs, tot, n = check(inst, base)
assert not errs and n > 0, f"original must pass: {errs}"
print(f"original accepted ({n} exchanges, objective {tot})")
muts = []
s = base["solution"]
if s["cycles"]:
    m = copy.deepcopy(base); m["primal_value"] += 1; muts.append(("objective+1", m))
    m = copy.deepcopy(base); c = m["solution"]["cycles"][0]; c.append(c[0]); muts.append(("repeat vertex in cycle", m))
    m = copy.deepcopy(base); m["solution"]["cycles"][0] = m["solution"]["cycles"][0][::-1]; muts.append(("reverse cycle (arcs missing unless symmetric)", m))
    m = copy.deepcopy(base); m["K"] = len(base["solution"]["cycles"][0]) - 1; muts.append(("K below a used cycle length", m))
    m = copy.deepcopy(base); m["solution"]["cycles"].append(list(base["solution"]["cycles"][0])); m["primal_value"] *= 2; muts.append(("duplicate cycle", m))
    if ndd:
        m = copy.deepcopy(base); m["solution"]["cycles"][0][0] = int(ndd[0]); muts.append(("NDD inside a cycle", m))
if s["chains"]:
    m = copy.deepcopy(base); m["L"] = len(base["solution"]["chains"][0]) - 1; muts.append(("L below a used chain length", m))
    m = copy.deepcopy(base); m["solution"]["chains"][0] = m["solution"]["chains"][0][1:]; muts.append(("chain without its NDD", m))
    m = copy.deepcopy(base); m["weighted"] = not base["weighted"]; muts.append(("objective under the other weighting", m))
rej = 0
for name, m in muts:
    e, _, _ = check(inst, m)
    print(("REJECTED " if e else "ACCEPTED!! ") + name + (f": {e[0]}" if e else ""))
    rej += bool(e)
print(f"{rej}/{len(muts)} mutants rejected")
# a mutant that is legitimately still valid (reversal of a 2-cycle) is not counted as a failure only if it is a 2-cycle
sys.exit(0 if len(muts) >= 5 and rej >= len(muts) - (1 if len(base['solution']['cycles'][0]) == 2 else 0) else 1)
