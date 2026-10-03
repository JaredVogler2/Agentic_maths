"""A2 driver: for every case and criterion, exact PI on the L=20 box (block rule) -> gzip certificate;
exact Delta at L=30 (block) and L=20 (srt); float Delta at L=40, 80, 160 (block) and 80 (srt)."""
import sys, json, gzip, time, os
from fractions import Fraction as F
import numpy as np
from exact_pi import exact_pi, delta, strict_violations, KEYS
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve as fsolve, delta_grid
cases = json.load(open("cases.json"))
crits = {"avg": None, "disc1_10": F(1, 10), "disc1_100": F(1, 100)}
M = 8
os.makedirs("certs", exist_ok=True)
summary = {}
only = sys.argv[1:] or list(cases)
for name in only:
    par = cases[name]["par"]
    for cname, alpha in crits.items():
        t = time.time()
        r20 = exact_pi(par, 20, "block", alpha)
        v1, v2 = strict_violations(r20, M)
        rec = dict(case=name, crit=cname, L=20, exact_iterations=r20["exact_iterations"],
                   v1=v1, v2=v2, n_serve1_interior=sum(1 for a in range(1, M + 1) for b in range(1, M + 1) if delta(r20, a, b) < 0))
        if r20["g"] is not None: rec["g_float"] = float(r20["g"])
        # exact certificate
        cert = dict(case=name, crit=cname, alpha=None if alpha is None else str(alpha), par=par, L=20, rule="block",
                    policy="".join(str(a) for a in r20["pol"]),
                    g=None if r20["g"] is None else str(r20["g"]),
                    f=[str(x) for x in r20["f"]],
                    claims=[["x1", a, b] for a, b in v1] + [["x2", a, b] for a, b in v2])
        # (L=20 certificates are not written to keep the repository small; make_small_certs.py writes the L=14 ones)
        # robustness: exact L=30 block and exact L=20 srt at the claimed states
        rob = {}
        claims = cert["claims"]
        if claims:
            r30 = exact_pi(par, 30, "block", alpha)
            rs = exact_pi(par, 20, "srt", alpha)
            for half, a, b in claims:
                a2, b2 = (a + 1, b) if half == "x1" else (a, b + 1)
                rob[f"{half}@({a},{b})"] = dict(
                    exact_L20=[float(delta(r20, a, b)), float(delta(r20, a2, b2))],
                    exact_L30=[float(delta(r30, a, b)), float(delta(r30, a2, b2))],
                    exact_L20_srt=[float(delta(rs, a, b)), float(delta(rs, a2, b2))])
            fl = {k: float(F(v)) for k, v in par.items()}
            for L, rule in ((40, "block"), (80, "block"), (160, "block"), (80, "srt")):
                fr = fsolve(fl, L, rule=rule, alpha=None if alpha is None else float(alpha))
                Dg = delta_grid(fr)
                for half, a, b in claims:
                    a2, b2 = (a + 1, b) if half == "x1" else (a, b + 1)
                    rob[f"{half}@({a},{b})"][f"float_L{L}_{rule}"] = [float(Dg[a, b]), float(Dg[a2, b2])]
        rec["robustness"] = rob
        rec["seconds"] = round(time.time() - t, 1)
        summary[f"{name}/{cname}"] = rec
        print(json.dumps(rec)); sys.stdout.flush()
json.dump(summary, open("summary_" + "_".join(only) + ".json" if sys.argv[1:] else "summary_all.json", "w"), indent=1)
