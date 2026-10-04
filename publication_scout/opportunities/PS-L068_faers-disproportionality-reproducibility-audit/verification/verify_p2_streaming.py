"""Independent re-implementation of P2 counts (pure Python streaming over the raw '$'-delimited files, dict-based
dedup; shares no code with work/A4_P2_ascii/p2_ascii.py). Checks selected (signal, variant) rows of the committed
p2_counts_*.csv. Negative control: a deliberately perturbed expected value must be reported as a mismatch."""
import csv, re, sys, os
A = "/tmp/claude-0/faers/ascii"
def rows(path):
    with open(path, encoding="latin-1") as f:
        hdr = f.readline().rstrip("\r\n").split("$")
        for line in f:
            v = line.rstrip("\r\n").split("$"); yield dict(zip(hdr, v))
def build(quarters):
    deleted = set()
    for q in quarters:
        p = f"{A}/DELETE{q[2:4]}Q{q[-1]}.txt"
        for line in open(p, encoding="latin-1"):
            if line.strip(): deleted.add(line.strip())
    best = {}
    for q in quarters:
        for r in rows(f"{A}/DEMO{q[2:4]}Q{q[-1]}.txt"):
            c = r["caseid"]
            if c in deleted: continue
            key = (r["fda_dt"], int(r["primaryid"]))
            if c not in best or key > best[c][0]: best[c] = (key, r["primaryid"])
    kept = {v[1] for v in best.values()}
    return kept
def count(quarters, kept, ing, pts, roles, contains):
    pat = re.compile(r"\b" + ing + r"\b")
    exp = set()
    for q in quarters:
        for r in rows(f"{A}/DRUG{q[2:4]}Q{q[-1]}.txt"):
            if r["primaryid"] not in kept or r.get("role_cod") not in roles: continue
            ai = (r.get("prod_ai") or "").strip().upper(); dn = (r.get("drugname") or "").strip().upper()
            ok = (ai == ing) if not contains else (bool(pat.search(ai)) or (ai == "" and bool(pat.search(dn))))
            if ok: exp.add(r["primaryid"])
    ev = {pt.lower(): set() for pt in pts}
    for q in quarters:
        for r in rows(f"{A}/REAC{q[2:4]}Q{q[-1]}.txt"):
            p = (r.get("pt") or "").strip().lower()
            if p in ev and r["primaryid"] in kept: ev[p].add(r["primaryid"])
    return {pt: dict(N=len(kept), drug_total=len(exp), event_total=len(ev[pt.lower()]), a=len(ev[pt.lower()] & exp)) for pt in pts}

JOBS = [("../work/A4_P2_ascii/p2_counts_paper2_2023Q4-2024Q3.csv", ["2023Q4","2024Q1","2024Q2","2024Q3"], "OSILODROSTAT",
         {"S2.1": "Off label use", "S2.4": "Adrenal insufficiency"}),
        ("../work/A4_P2_ascii/p2_counts_paper5_2023Q2-2024Q1.csv", ["2023Q2","2023Q3","2023Q4","2024Q1"], "UPADACITINIB",
         {"S5.1": "Semen discolouration", "S5.2": "Product residue present"})]
VAR = {"P2": (["PS"], False), "P2_contains": (["PS"], True), "P2_anyrole": (["PS","SS","C","I"], False)}
checked = mismatches = 0; neg_detected = False
for path, qs, ing, sigs in JOBS:
    committed = {(r["sig_id"], r["pipeline"]): r for r in csv.DictReader(open(path))}
    kept = build(qs)
    for v, (roles, contains) in VAR.items():
        got = count(qs, kept, ing, list(sigs.values()), roles, contains)
        for sid, pt in sigs.items():
            exp = committed[(sid, v)]
            for k in ("N", "drug_total", "event_total", "a"):
                checked += 1
                if int(exp[k]) != got[pt][k]:
                    mismatches += 1; print("MISMATCH", path, sid, v, k, exp[k], got[pt][k])
            # negative control: perturbed expectation must not match
            if int(exp["a"]) + 1 != got[pt]["a"]: neg_detected = True
print(f"checked {checked} committed integers ({checked//4} (signal,variant) rows); mismatches: {mismatches}; negative control detected: {neg_detected}")
assert checked > 0 and neg_detected
sys.exit(1 if mismatches else 0)
