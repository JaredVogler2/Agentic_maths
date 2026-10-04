"""P1 on the paper-3 P2 sub-window 2023Q3-2024Q2 (receiptdate and receivedate); drug match per Amendment A1.2
(benserazide: activesubstance; carbidopa: generic_name.exact) plus exploratory tokenised generic_name for carbidopa."""
import csv, p1_openfda as p
sigs = {s["sig_id"]: s for s in csv.DictReader(open("../A1_pilot/extracted_signals.csv"))}
spec = {"S3.1": "BENSERAZIDE", "S3.3": "BENSERAZIDE", "S3.5": "BENSERAZIDE", "S3.2": "CARBIDOPA", "S3.4": "CARBIDOPA"}
rows = []
for field in ["receivedate", "receiptdate"]:
    win = f"{field}:[20230701 TO 20240630]"; N = p.total(win)
    for sid, ing in spec.items():
        drs = {"P1": f'patient.drug.activesubstance.activesubstancename:"{ing}"' if ing == "BENSERAZIDE" else f'patient.drug.openfda.generic_name.exact:"{ing}"'}
        if ing == "CARBIDOPA": drs["P1x_tokenized_generic"] = "patient.drug.openfda.generic_name:carbidopa"
        ev = f'patient.reaction.reactionmeddrapt.exact:"{sigs[sid]["pt"]}"'
        for name, dr in drs.items():
            rows.append(dict(sig_id=sid, pipeline=f"{name}_{field}_20230701-20240630", N=N, drug_total=p.total(f"{win} AND {dr}"),
                             event_total=p.total(f"{win} AND {ev}"), a=p.total(f"{win} AND {dr} AND {ev}")))
            print(rows[-1], flush=True)
w = csv.DictWriter(open("p1_subwindow_paper3_counts.csv", "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
assert len(rows) == 14; print("rows:", len(rows))
