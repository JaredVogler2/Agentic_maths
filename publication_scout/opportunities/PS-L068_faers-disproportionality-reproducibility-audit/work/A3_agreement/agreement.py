"""Agreement metrics M1-M4 and per-signal classes (PREREGISTRATION.md sections 3-5, Amendment 1).
Point estimates in exact rationals; CIs with mpmath (30 digits). Input: ../A1_pilot/extracted_signals.csv and a
counts CSV (P1 or P2) with columns sig_id,pipeline,N,drug_total,event_total,a."""
import csv, sys
from fractions import Fraction as F
import mpmath as mp
mp.mp.dps = 30
Z = mp.mpf("1.96")

def table(N, D, E, a):
    a, b, c = a, D - a, E - a
    d = N - a - b - c
    assert min(a, b, c, d) >= 0, (N, D, E, a)
    return a, b, c, d

def stats(a, b, c, d):
    out = {}
    if min(a, b, c, d) == 0: return None
    ror = F(a * d, b * c); prr = F(a, a + b) / F(c, c + d)
    se = mp.sqrt(mp.mpf(1)/a + mp.mpf(1)/b + mp.mpf(1)/c + mp.mpf(1)/d)
    sep = mp.sqrt(mp.mpf(1)/a - mp.mpf(1)/(a+b) + mp.mpf(1)/c - mp.mpf(1)/(c+d))
    n = a + b + c + d
    chi2 = F(n * (a*d - b*c)**2, (a+b)*(c+d)*(a+c)*(b+d))   # Pearson, no Yates
    lr, lp = mp.log(mp.mpf(ror.numerator)/ror.denominator), mp.log(mp.mpf(prr.numerator)/prr.denominator)
    return dict(ror=ror, ror_lo=mp.e**(lr - Z*se), ror_hi=mp.e**(lr + Z*se), prr=prr,
                prr_lo=mp.e**(lp - Z*sep), prr_hi=mp.e**(lp + Z*sep), chi2=chi2)

def signal(crit, a, st):
    ok = a >= 3 and st["ror_lo"] > 1
    if "ROR>=3" in crit: ok = ok and st["ror"] >= 3
    if "PRR>=2" in crit: ok = ok and st["prr"] >= 2
    if "chi2>4" in crit: ok = ok and st["chi2"] > 4
    return ok

def paper_signal(crit, s):
    a = int(s["a_paper"]); ok = a >= 3 and float(s["ror_lo_paper"]) > 1
    if "ROR>=3" in crit: ok = ok and float(s["ror_paper"]) >= 3
    if "PRR>=2" in crit: ok = ok and float(s["prr_paper"]) >= 2
    if "chi2>4" in crit: ok = ok and float(s["chi2_paper"]) > 4
    return ok

def main(counts_csv, out_csv):
    sigs = {s["sig_id"]: s for s in csv.DictReader(open("../A1_pilot/extracted_signals.csv"))}
    rows = list(csv.DictReader(open(counts_csv)))
    out, n = [], 0
    for r in rows:
        s = sigs[r["sig_id"]]; n += 1
        a, b, c, d = table(int(r["N"]), int(r["drug_total"]), int(r["event_total"]), int(r["a"]))
        st = stats(a, b, c, d)
        ra = F(a, int(s["a_paper"])); rror = st["ror"] / F(s["ror_paper"])
        ci_overlap = not (st["ror_hi"] < float(s["ror_lo_paper"]) or st["ror_lo"] > float(s["ror_hi_paper"]))
        crit = s["criterion_used_for_M4"]
        m4 = signal(crit, a, st) == paper_signal(crit, s)
        if m4 and F(9, 10) <= ra <= F(11, 10) and F(4, 5) <= rror <= F(5, 4): cls = "REPRODUCED"
        elif m4: cls = "QUALITATIVELY_REPRODUCED"
        else: cls = "NOT_REPRODUCED"
        out.append(dict(sig_id=r["sig_id"], pt=s["pt"], pipeline=r["pipeline"], a=a, a_paper=s["a_paper"],
            drug_total=a + b, r_a=f"{float(ra):.3f}", ROR=f"{float(st['ror']):.2f}",
            ROR_CI=f"{float(st['ror_lo']):.2f}-{float(st['ror_hi']):.2f}", ROR_paper=s["ror_paper"],
            ROR_CI_paper=f"{s['ror_lo_paper']}-{s['ror_hi_paper']}", r_ROR=f"{float(rror):.3f}",
            PRR=f"{float(st['prr']):.2f}", chi2=f"{float(st['chi2']):.1f}", M3_CI_overlap=ci_overlap,
            M4_threshold_agree=m4, signal_recomputed=signal(crit, a, st), signal_paper=paper_signal(crit, s), cls=cls))
    w = csv.DictWriter(open(out_csv, "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    assert n == len(rows) and n > 0
    print(f"checked {n} (signal, pipeline) rows from {counts_csv}")
    for o in out: print({k: o[k] for k in ("sig_id","pipeline","a","a_paper","r_a","ROR","ROR_paper","r_ROR","M3_CI_overlap","M4_threshold_agree","cls")})
    return out

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
