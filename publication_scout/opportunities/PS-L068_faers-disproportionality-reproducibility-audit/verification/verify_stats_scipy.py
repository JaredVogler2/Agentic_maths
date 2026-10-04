"""Cross-check of ROR and Woolf 95% CI in work/A3_agreement/*.csv against scipy.stats.contingency.odds_ratio
(kind='sample'), recomputing every 2x2 from the committed count files."""
import csv
from scipy.stats.contingency import odds_ratio
files = [("../work/A2_P1_openfda/p1_counts.csv", "../work/A3_agreement/p1_agreement.csv")]
n = bad = 0
for cf, af in files:
    ag = {(r["sig_id"], r["pipeline"]): r for r in csv.DictReader(open(af))}
    for r in csv.DictReader(open(cf)):
        N, D, E, a = (int(r[k]) for k in ("N", "drug_total", "event_total", "a"))
        b, c = D - a, E - a; d = N - a - b - c
        res = odds_ratio([[a, b], [c, d]], kind="sample"); ci = res.confidence_interval(0.95)
        g = ag[(r["sig_id"], r["pipeline"])]; lo, hi = (float(x) for x in g["ROR_CI"].split("-"))
        ok = abs(res.statistic - float(g["ROR"])) <= 0.006 * max(1, res.statistic) and abs(ci.low - lo) <= 0.006 * max(1, lo) and abs(ci.high - hi) <= 0.006 * max(1, hi)
        n += 1; bad += (not ok)
        if not ok: print("MISMATCH", r["sig_id"], r["pipeline"], res.statistic, ci, g["ROR"], g["ROR_CI"])
print(f"checked {n} rows; mismatches {bad}"); assert n > 0 and bad == 0
