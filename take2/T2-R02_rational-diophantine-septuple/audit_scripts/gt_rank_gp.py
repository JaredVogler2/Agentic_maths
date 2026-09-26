"""T2-R02 audit: recompute Jac(G_T) rank bounds / torsion with command-line gp for the stored rank-0 records."""
import json, subprocess
from fractions import Fraction as Fr
REPO = "/home/user/Agentic_maths/"
def uline(A, B, C):  # transcribed from results/P02/order4_theory/o4lib.py uline()
    kappa = A*B*C + A - B - C; P = A*B*C
    d2 = P*P; d1 = -2*(P*kappa + 2*B*B*C*C)
    uR = 1 + 1/(P*P); uRp = -d1/d2 - uR; uL = 1 + 1/(B*C)
    return uR, (uR - uRp)*(uR - uL)
recs = [json.loads(l) for l in open(REPO + "results/P02/order4_theory/gt_selmer_rank0.jsonl") if l.strip()]
lines = ["default(parisize, 256000000);"]
for i, r in enumerate(recs):
    A, B, C = (Fr(v) for v in r["labelled"])
    uR, k = uline(A, B, C)
    lines.append(f"E=ellinit(ellfromeqn(y^2-(x^2-({uR}))*(({uR})*x^2-(({uR})^2-({k})))));"
                 f"R=ellrank(E);T=elltors(E);print({i},\" \",R[1],\" \",R[2],\" \",T[1],\" \",T[2],\" \",ellglobalred(E)[1]);")
open(__file__.replace(".py", ".gp"), "w").write("\n".join(lines) + "\nquit;\n")
out = subprocess.run(["gp", "-q", "-f", __file__.replace(".py", ".gp")], capture_output=True, text=True, timeout=500).stdout
ok = 0
for line in out.split("\n"):
    if not line.strip(): continue
    i, lo, up, tor, struct, cond = line.split(None, 5)
    r = recs[int(i)]
    good = (up == "0" and tor == "8")
    ok += good
    print(r["labelled"], "lower", lo, "upper", up, "tors", tor, struct, "stored_upper", r["J"]["upper"], "s_sha", r["J"]["s_sha"], "OK" if good else "MISMATCH")
print(f"{ok}/{len(recs)} records reproduce upper bound 0 and torsion of order 8")
