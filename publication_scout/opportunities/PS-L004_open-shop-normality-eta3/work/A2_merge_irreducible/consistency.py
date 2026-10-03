"""Merge-lemma consistency check: for every abnormal instance in A1's summaries, for EVERY mergeable pair (j,k),
the merged instance must be abnormal (both oracles) with the same Lmax, omax and T. Writes consistency_report.json."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "verification"))
from common import parse, fmt, lmax, omax, target  # noqa
import oracle_cpsat, oracle_milp  # noqa
abn = set()
for f in glob.glob(os.path.join(HERE, "..", "A1_exhaustive", "results", "*.summary.json")):
    for r in json.load(open(f))["abnormal_instances"]: abn.add(r["inst"])
rep = {"checked_instances": 0, "irreducible": 0, "merges_tested": 0, "violations": []}
for s in sorted(abn):
    I = parse(s); T, om, L = target(I), omax(I), lmax(I); rep["checked_instances"] += 1; anym = False
    for j in range(len(I)):
        for k in range(j + 1, len(I)):
            m = tuple(a + b for a, b in zip(I[j], I[k]))
            if max(m) <= om and sum(m) <= T:
                anym = True
                J = [I[x] for x in range(len(I)) if x not in (j, k)] + [m]
                a = oracle_cpsat.normal(J)[0]; b = oracle_milp.normal(J)[0]; rep["merges_tested"] += 1
                if not (a is False and b is False and target(J) == T and omax(J) == om and lmax(J) == L):
                    rep["violations"].append({"inst": s, "merged": fmt(J), "cpsat": a, "milp": b})
    if not anym: rep["irreducible"] += 1
json.dump(rep, open(os.path.join(HERE, "consistency_report.json"), "w"), indent=1)
print({k: (v if k != "violations" else len(v)) for k, v in rep.items()})
