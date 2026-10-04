"""Independent streaming re-derivation (pure Python, no DuckDB) of the full-window paper-40008128 P2 counts for the
variants P2 (PS, exact prod_ai) and P2_indication (PS, whole-word match, IBD indication on the same DRUG row),
case level, 19 quarters 2019Q3-2024Q1. Compares every integer with work/A4_P2_ascii/p2_counts_paper5_full_*.csv."""
import csv, re, sys
A = "/tmp/claude-0/faers/ascii"
Q = [f"{y}Q{q}" for y in range(2019, 2025) for q in range(1, 5)]
Q = Q[Q.index("2019Q3"):Q.index("2024Q1") + 1]
assert len(Q) == 19
IND = {"colitis ulcerative", "crohn's disease", "inflammatory bowel disease"}
PTS = {"S5.1": "semen discolouration", "S5.2": "product residue present", "S5.3": "high density lipoprotein increased",
       "S5.4": "acne cystic", "S5.5": "lipids increased"}
def rows(path):
    with open(path, encoding="latin-1", newline="") as f:
        hdr = f.readline().rstrip("\r\n").split("$")
        for line in f:
            yield dict(zip(hdr, line.rstrip("\r\n").split("$")))
fn = lambda t, q: f"{A}/{t}{q[2:4]}Q{q[-1]}.txt"
deleted = set()
for q in Q:
    for line in open(fn("DELETE", q), encoding="latin-1"):
        if line.strip(): deleted.add(line.strip())
best = {}
for q in Q:
    for r in rows(fn("DEMO", q)):
        c = r["caseid"]
        if c in deleted: continue
        k = (r["fda_dt"], int(r["primaryid"]))
        if c not in best or k > best[c][0]: best[c] = (k, r["primaryid"])
kept = {v[1] for v in best.values()}
print("quarters", len(Q), "kept cases", len(kept), "deleted caseids", len(deleted), flush=True)
pat = re.compile(r"\bUPADACITINIB\b")
exp_exact, cand = set(), {}  # cand: primaryid -> set of drug_seq (PS, whole-word match)
for q in Q:
    for r in rows(fn("DRUG", q)):
        pid = r["primaryid"]
        if pid not in kept or r.get("role_cod") != "PS": continue
        ai = (r.get("prod_ai") or "").strip().upper(); dn = (r.get("drugname") or "").strip().upper()
        if ai == "UPADACITINIB": exp_exact.add(pid)
        if pat.search(ai) or (ai == "" and pat.search(dn)): cand.setdefault(pid, set()).add(r["drug_seq"])
exp_ind = set()
for q in Q:
    for r in rows(fn("INDI", q)):
        pid = r["primaryid"]
        if pid in cand and r.get("indi_drug_seq") in cand[pid] and (r.get("indi_pt") or "").strip().lower() in IND:
            exp_ind.add(pid)
ev = {v: set() for v in PTS.values()}
for q in Q:
    for r in rows(fn("REAC", q)):
        p = (r.get("pt") or "").strip().lower()
        if p in ev and r["primaryid"] in kept: ev[p].add(r["primaryid"])
committed = {(r["sig_id"], r["pipeline"]): r for r in csv.DictReader(open("../work/A4_P2_ascii/p2_counts_paper5_full_2019Q3-2024Q1.csv"))}
checked = bad = 0
for var, exp in (("P2", exp_exact), ("P2_indication", exp_ind)):
    for sid, pt in PTS.items():
        got = dict(N=len(kept), drug_total=len(exp), event_total=len(ev[pt]), a=len(ev[pt] & exp))
        for k, v in got.items():
            checked += 1
            if int(committed[(sid, var)][k]) != v: bad += 1; print("MISMATCH", sid, var, k, committed[(sid, var)][k], v)
print(f"checked {checked} committed integers (10 signal x variant rows); mismatches {bad}")
assert checked == 40
sys.exit(1 if bad else 0)
