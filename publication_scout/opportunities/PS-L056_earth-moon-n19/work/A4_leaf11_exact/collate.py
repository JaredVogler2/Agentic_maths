"""Collate the A4 shard outputs: every case of cases.txt answered, all UNSAT; write results_A4.jsonl (one line per
case, models dropped) and print totals and hashes."""
import json, glob, hashlib
cases = [json.loads(l) for l in open("cases.txt") if l.strip()]
res = {}
for f in sorted(glob.glob("shard*.jsonl")):
    for l in open(f):
        if not l.strip(): continue
        d = json.loads(l)
        assert d["M"] == cases[d["case"]]["M"], d["case"]
        if d["case"] in res:
            assert res[d["case"]]["sat"] == d["sat"]
        res[d["case"]] = d
missing = [i for i in range(len(cases)) if i not in res]
sat = [i for i in res if res[i]["sat"]]
with open("results_A4.jsonl", "w") as f:
    for i in sorted(res):
        d = dict(res[i]); d.pop("models"); f.write(json.dumps(d) + "\n")
tot = sum(res[i]["sec"] for i in res)
print("cases %d answered %d missing %s sat %s total solve sec %.0f" % (len(cases), len(res), missing, sat, tot))
print("labelled G[O] covered by UNSAT cases:", sum(cases[i]["orbit"] for i in res if not res[i]["sat"]))
for fn in ["cases.txt", "solve.py", "results_A4.jsonl"]:
    print(fn, hashlib.sha256(open(fn, "rb").read()).hexdigest())
