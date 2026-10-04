"""EXPLORATORY (not pre-registered; M5 extension): recover the paper's implied 2x2 (b, c, d) from its printed
a, ROR, PRR and chi-square by least squares on relative error, to learn the analysis unit (reports vs report-PT rows)
and the implied drug total a+b and background N. Rounding of printed values limits precision."""
import csv, numpy as np
from scipy.optimize import least_squares
sigs = list(csv.DictReader(open("../A1_pilot/extracted_signals.csv")))
out = []; n = 0
for s in sigs:
    if not s["prr_paper"] or not s["chi2_paper"]: continue
    a = float(s["a_paper"]); R, P, X = float(s["ror_paper"]), float(s["prr_paper"]), float(s["chi2_paper"])
    lo, hi = float(s["ror_lo_paper"]), float(s["ror_hi_paper"])
    def res(z):
        b, c, d = np.exp(z)
        n_ = a + b + c + d
        ror = a*d/(b*c); prr = (a/(a+b))/(c/(c+d)); chi = n_*(a*d-b*c)**2/((a+b)*(c+d)*(a+c)*(b+d))
        se = np.sqrt(1/a+1/b+1/c+1/d)
        return [np.log(ror/R), np.log(prr/P), np.log(chi/X), np.log(ror*np.exp(-1.96*se)/lo), np.log(ror*np.exp(1.96*se)/hi)]
    best = None
    for b0 in [1e2, 1e3, 1e4, 1e5]:
        for c0 in [1e3, 1e5, 1e6]:
            r = least_squares(res, np.log([b0, c0, 2e7]), bounds=(np.log([1, 1, 1e4]), np.log([1e7, 1e8, 1e10])), xtol=1e-14, ftol=1e-14)
            if best is None or r.cost < best.cost: best = r
    b, c, d = np.exp(best.x); n += 1
    o = dict(sig_id=s["sig_id"], a=int(a), implied_drug_total=round(a+b), implied_event_total=round(a+c),
             implied_N_weakly_identified=round(a+b+c+d), max_rel_residual=float(np.max(np.abs(best.fun))))
    out.append(o); print(o)
w = csv.DictWriter(open("paper_implied_tables.csv", "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
assert n > 0; print("signals solved:", n)
