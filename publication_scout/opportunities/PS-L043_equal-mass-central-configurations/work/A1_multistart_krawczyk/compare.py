"""Compare multistart+Krawczyk classes with the published MZ 2019 P values.
Matching: greedy nearest P with relative tolerance 2e-4 (MZ: only 4-5 digits correct)."""
import json, sys, glob
ref = json.load(open("mz2019_P_values.json"))
total = 0
for n in ["3", "4", "5", "6", "7", "8"]:
    files = sorted(glob.glob(f"out/n{n}_s*.json"))
    if not files:
        continue
    # union of classes over seeds (dedupe by P to 1e-8 relative)
    Ps = []
    cert = {}
    asym = {}
    for f in files:
        for c in json.load(open(f))["classes"]:
            if not any(abs(c["P"] - x) < 1e-8 * x for x in Ps):
                Ps.append(c["P"]); cert[c["P"]] = c["krawczyk_ok"]; asym[c["P"]] = (c["axes"] == 0)
    total += len(Ps)
    refl = ref.get(n, ref.get(n + "_asymmetric", []))
    unmatched_ref = list(refl)
    matched = 0
    for P in sorted(Ps):
        best = min(unmatched_ref, key=lambda x: abs(x - P)) if unmatched_ref else None
        if best is not None and abs(best - P) < 2e-4 * P:
            unmatched_ref.remove(best); matched += 1
    print(f"n={n}: classes found={len(Ps)} (Krawczyk-certified {sum(cert.values())}, numerically asymmetric {sum(asym.values())}); "
          f"published reference list size={len(refl)} ({'full MZ list' if n in ref else 'MZ asymmetric list only'}); "
          f"matched={matched}; unmatched published={unmatched_ref}; DZD2020 non-rigorous count={ref['counts_doicu_zhao_doicu_2020_table1_nonrigorous'][n]}")
    if n == "8":
        print("  n=8 P values:", ", ".join("%.6f%s" % (P, "*" if asym[P] else "") for P in sorted(Ps)), "(* = no reflection axis)")
print("checked objects (classes compared):", total)
