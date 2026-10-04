"""Pipeline-vs-pipeline comparison on the P2 sub-windows (Amendment 1.3). Reference = P2_contains (case level, FDA
dedup, PS, whole-word ingredient match); for benserazide (never PS in the window) P2_contains_suspect (PS or SS). Every other pipeline's a and ROR is divided by the reference's."""
import csv
from fractions import Fraction as F
from agreement import table, stats
rows = []
for f in ["../A4_P2_ascii/p2_counts_paper2_2023Q4-2024Q3.csv", "../A4_P2_ascii/p2_counts_paper5_2023Q2-2024Q1.csv",
          "../A4_P2_ascii/p2_counts_paper3bsz_2023Q3-2024Q2.csv", "../A4_P2_ascii/p2_counts_paper3cd_2023Q3-2024Q2.csv",
          "../A2_P1_openfda/p1_subwindow_counts.csv", "../A2_P1_openfda/p1_subwindow_paper3_counts.csv"]:
    rows += list(csv.DictReader(open(f)))
ref = {r["sig_id"]: r for r in rows if r["pipeline"] == "P2_contains" and int(r["a"]) > 0}
# reference fallback (paper 3, benserazide never PS in the window): PS-or-SS whole-word match
for r in rows:
    if r["pipeline"] == "P2_contains_suspect" and r["sig_id"] not in ref: ref[r["sig_id"]] = r
out, n = [], 0
for r in rows:
    t = table(int(r["N"]), int(r["drug_total"]), int(r["event_total"]), int(r["a"])); st = stats(*t); n += 1
    rt = table(int(ref[r["sig_id"]]["N"]), int(ref[r["sig_id"]]["drug_total"]), int(ref[r["sig_id"]]["event_total"]), int(ref[r["sig_id"]]["a"]))
    rs = stats(*rt)
    o = dict(sig_id=r["sig_id"], pipeline=r["pipeline"], a=t[0], drug_total=t[0] + t[1], N=sum(t),
             ROR="undefined" if st is None else f"{float(st['ror']):.2f}",
             ROR_CI="" if st is None else f"{float(st['ror_lo']):.2f}-{float(st['ror_hi']):.2f}",
             ref_pipeline=ref[r["sig_id"]]["pipeline"], a_ratio_vs_ref=f"{float(F(t[0], rt[0])):.3f}",
             ROR_ratio_vs_ref="n/a" if st is None else f"{float(st['ror'] / rs['ror']):.3f}",
             signal_ROR_lo_gt1_a_ge3=(st is not None and t[0] >= 3 and st["ror_lo"] > 1))
    out.append(o)
w = csv.DictWriter(open("pipeline_compare.csv", "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
assert n == len(rows) == 30 + 45 + 27 + 18 + 20 + 14, n
print("rows compared:", n)
for o in out: print(o["sig_id"], o["pipeline"][:34].ljust(34), o["a"], o["drug_total"], o["ROR"], o["ROR_CI"], o["a_ratio_vs_ref"], o["ROR_ratio_vs_ref"], o["signal_ROR_lo_gt1_a_ge3"])
