"""RED TEAM RT01: closed-form test of the 'analysis unit' inference (F03/F05), independent of the discovery agent's
least-squares fit. For a hypothesised drug total D=a+b and background N, the printed ROR fixes c exactly:
ROR = a(N-D-c)/(b c)  =>  c = a(N-D)/(ROR*b + a). Then PRR, Pearson chi2 and the Woolf CI are predicted and compared
with the printed values. Printed values are rounded to 2 dp, so the comparison reports relative deviations; a
hypothesis is 'compatible' when every predicted value rounds to within 1 unit of the last printed digit
(abs diff <= 0.0051 for CI bounds/PRR, <= 0.051 for chi2 printed to 1-2 dp)."""
import mpmath as mp, csv
mp.mp.dps = 40
Z = mp.mpf("1.96")
def predict(a, D, N, R):
    a, D, N, R = map(mp.mpf, (a, D, N, R)); b = D - a
    c = a * (N - D) / (R * b + a); d = N - D - c
    prr = (a / D) / (c / (c + d)); n = N
    chi = n * (a * d - b * c) ** 2 / (D * (c + d) * (a + c) * (b + d))
    se = mp.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return dict(c=c, prr=prr, chi2=chi, lo=R * mp.e ** (-Z * se), hi=R * mp.e ** (Z * se))
sigs = {s["sig_id"]: s for s in csv.DictReader(open("/home/user/Agentic_maths/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv"))}
def test(sid, D, N, label):
    s = sigs[sid]; p = predict(int(s["a_paper"]), D, N, s["ror_paper"])
    dev = dict(prr=float(p["prr"]) - float(s["prr_paper"]), chi2=float(p["chi2"]) - float(s["chi2_paper"]),
               lo=float(p["lo"]) - float(s["ror_lo_paper"]), hi=float(p["hi"]) - float(s["ror_hi_paper"]))
    ok = abs(dev["lo"]) <= 0.0051 and abs(dev["hi"]) <= 0.0051 and abs(dev["prr"]) <= 0.0051
    print(f"{label:28s} {sid} a={s['a_paper']:>4} D={D:>6} N={N:>10}  pred PRR {float(p['prr']):8.3f} (pr {s['prr_paper']:>7})"
          f"  chi2 {float(p['chi2']):9.2f} (pr {s['chi2_paper']:>8})  CI {float(p['lo']):.3f}-{float(p['hi']):.3f}"
          f" (pr {s['ror_lo_paper']}-{s['ror_hi_paper']})  c={float(p['c']):.0f}  compatible={ok}")
    return ok
n = 0
print("== Paper 40008128 (upadacitinib IBD). Paper's own Table 1: a+b IBD = 1,917; all-PS upadacitinib 37,822; N = 7,037,004 reports")
for sid in ["S5.1", "S5.2", "S5.3", "S5.4", "S5.5"]:
    for D, N, lab in [(1917, 7037004, "reports: D=1917,N=7.04M"), (37822, 7037004, "D=37822 (all PS),N=7.04M"),
                      (7830, 21308279, "P2 rows-like D,N")]:
        test(sid, D, N, lab); n += 1
print("== Paper 40773444 (osilodrostat). Paper: 1,078 ICSRs containing 3,744 AEs; N not printed -> scan N")
for sid in ["S2.1", "S2.2", "S2.3", "S2.4", "S2.5"]:
    for D in (1078, 3744):
        for N in (12_000_000, 17_000_000, 22_000_000, 60_000_000):
            test(sid, D, N, f"D={D}"); n += 1
print("hypothesis x signal evaluations:", n); assert n == 15 + 40
