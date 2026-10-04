"""P1 on the P2 sub-windows (Amendment 1.3) for pipeline-vs-pipeline comparison; receivedate (pre-registered) and
receiptdate (sensitivity)."""
import csv, p1_openfda as p
jobs = [("paper2", "OSILODROSTAT", ["S2.1","S2.2","S2.3","S2.4","S2.5"], "20231001", "20240930"),
        ("paper5", "UPADACITINIB", ["S5.1","S5.2","S5.3","S5.4","S5.5"], "20230401", "20240331")]
sigs = {s["sig_id"]: s for s in csv.DictReader(open("../A1_pilot/extracted_signals.csv"))}
rows = []
for tag, ing, ids, w0, w1 in jobs:
    for field in ["receivedate", "receiptdate"]:
        win = f"{field}:[{w0} TO {w1}]"; dr = f'patient.drug.openfda.generic_name.exact:"{ing}"'
        N = p.total(win); D = p.total(f"{win} AND {dr}")
        for sid in ids:
            ev = f'patient.reaction.reactionmeddrapt.exact:"{sigs[sid]["pt"]}"'
            rows.append(dict(sig_id=sid, pipeline=f"P1_{field}_{w0}-{w1}", N=N, drug_total=D,
                             event_total=p.total(f"{win} AND {ev}"), a=p.total(f"{win} AND {dr} AND {ev}")))
            print(rows[-1], flush=True)
w = csv.DictWriter(open("p1_subwindow_counts.csv", "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
assert len(rows) == 20; print("rows:", len(rows))
