"""Integrator check of pre-registered M5 (internal consistency), exact rationals, interval form.
Independent of red_team_RT01/rt_implied_unit.py (which solves at the printed ROR point value in mpmath).
For a hypothesised drug total D and total N: for printed ROR r (rounded to 2 dp, so true ROR in [r-0.005, r+0.005]),
  ROR = a*d/(b*c), b=D-a, d=N-D-c  =>  c = a*(N-D)/(ROR*b + a)  (decreasing in ROR)
  PRR = (a/D) / (c/(N-D))                                      (increasing in ROR)
A hypothesis (D,N) is PRR-compatible iff the PRR interval implied by the ROR rounding interval intersects the printed
PRR rounding interval [p-0.005, p+0.005]. Both endpoints computed exactly (fractions.Fraction)."""
import csv
from fractions import Fraction as F
rows={r['sig_id']:r for r in csv.DictReader(open('../../work/A1_pilot/extracted_signals.csv'))}
h=F(5,1000)
def prr_interval(a,D,N,r):
    out=[]
    for R in (r-h,r+h):
        b=D-a; c=F(a)*(N-D)/(R*b+a)
        out.append((F(a)/D)/(c/(N-D)))
    return min(out),max(out)
hyps=[]
for sid in ['S2.1','S2.2','S2.3','S2.4','S2.5']:
    for D in (1078,3744):
        for N in (12_000_000,17_000_000,22_000_000,60_000_000):
            hyps.append((sid,D,N))
for sid in ['S5.1','S5.2','S5.3','S5.4','S5.5']:
    for D,N in ((1917,7_037_004),(37822,7_037_004)):
        hyps.append((sid,D,N))
n=0; summary={}
for sid,D,N in hyps:
    r=rows[sid]; a=int(r['a_paper']); R=F(r['ror_paper']); P=F(r['prr_paper'])
    lo,hi=prr_interval(a,D,N,R)
    ok = not (hi < P-h or lo > P+h)
    n+=1
    summary.setdefault((sid[:2],D),[]).append(ok)
    print(f"{sid} a={a} D={D} N={N:>10} PRR_pred=[{float(lo):.4f},{float(hi):.4f}] printed={float(P)} compatible={ok}")
print()
for k,v in summary.items(): print(f"paper {k[0]} D={k[1]}: compatible {sum(v)}/{len(v)}")
assert n==len(hyps)==50
print(f"hypothesis x signal evaluations checked: {n}")

# ---- Literal pre-registered M5 (CI form): recompute the Woolf ROR 95% CI from a, D, N and the cell c implied by the
# printed ROR (scanned over the ROR rounding interval, 201 grid points, mpmath 30 digits for exp/log), and flag the row
# if no grid point gives a CI whose endpoints both round (2 dp) to the printed endpoints within +-0.005 (+1e-9).
import mpmath as mp
mp.mp.dps=30
def ci_ok(a,D,N,r,lo_p,hi_p):
    for k in range(201):
        R=r-h+F(k,200)*2*h
        b=D-a; c=F(a)*(N-D)/(R*b+a); d=N-D-c
        se=mp.sqrt(mp.mpf(1)/a+mp.mpf(1)/b+1/mp.mpf(c.numerator)/1*c.denominator+1/mp.mpf(d.numerator)*d.denominator)
        lr=mp.log(mp.mpf(R.numerator)/R.denominator)
        lo=mp.e**(lr-mp.mpf('1.96')*se); hi=mp.e**(lr+mp.mpf('1.96')*se)
        if abs(lo-mp.mpf(str(lo_p)))<=0.005+1e-9 and abs(hi-mp.mpf(str(hi_p)))<=0.005+1e-9: return True
    return False
print("\n== literal M5 (ROR CI form)")
m=0; s2={}
for sid,D,N in hyps:
    r=rows[sid]; ok=ci_ok(int(r['a_paper']),D,N,F(r['ror_paper']),float(r['ror_lo_paper']),float(r['ror_hi_paper']))
    m+=1; s2.setdefault((sid[:2],D),[]).append(ok)
    print(f"{sid} D={D} N={N:>10} CI-compatible={ok}")
for k,v in s2.items(): print(f"CI form: paper {k[0]} D={k[1]}: compatible {sum(v)}/{len(v)}")
assert m==50
print(f"CI-form evaluations checked: {m}")
