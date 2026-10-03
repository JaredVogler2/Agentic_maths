"""Write the committed certificates on the L=14 box (block rule); check that their strict violations in [1,8]^2
coincide with those found on the L=20 and L=30 boxes (summary_all.json)."""
import json, gzip, os, sys
from fractions import Fraction as F
from exact_pi import exact_pi, strict_violations
cases = json.load(open("cases.json")); summ = json.load(open("summary_all.json"))
crits = {"avg": None, "disc1_10": F(1, 10), "disc1_100": F(1, 100)}
L = 14
os.makedirs("certs", exist_ok=True)
for name in cases:
    for cname, alpha in crits.items():
        r = exact_pi(cases[name]["par"], L, "block", alpha)
        v1, v2 = strict_violations(r, 8)
        ref = summ[f"{name}/{cname}"]
        same = [list(t) for t in v1] == ref["v1"] and [list(t) for t in v2] == ref["v2"]
        cert = dict(case=name, crit=cname, alpha=None if alpha is None else str(alpha), par=cases[name]["par"], L=L,
                    rule="block", policy="".join(str(a) for a in r["pol"]),
                    g=None if r["g"] is None else str(r["g"]), f=[str(x) for x in r["f"]],
                    claims=[["x1", a, b] for a, b in v1] + [["x2", a, b] for a, b in v2])
        with gzip.open(f"certs/{name}_{cname}_L{L}.json.gz", "wt") as fh: json.dump(cert, fh)
        print(name, cname, "claims", cert["claims"], "same as L=20:", same)
