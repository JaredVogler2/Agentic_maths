"""Certificates (L=14) for extra cases; claims compared with exact L=20 and L=30 boxes."""
import json, gzip, sys
from fractions import Fraction as F
from exact_pi import exact_pi, strict_violations, delta
cases = json.load(open("cases.json"))
for name in sys.argv[1:]:
    for cname, alpha in (("avg", None), ("disc1_10", F(1, 10)), ("disc1_100", F(1, 100))):
        rs = {L: exact_pi(cases[name]["par"], L, "block", alpha) for L in (14, 20, 30)}
        vs = {L: strict_violations(r, 8) for L, r in rs.items()}
        r = rs[14]; v1, v2 = vs[14]
        cert = dict(case=name, crit=cname, alpha=None if alpha is None else str(alpha), par=cases[name]["par"], L=14,
                    rule="block", policy="".join(str(a) for a in r["pol"]), g=None if r["g"] is None else str(r["g"]),
                    f=[str(x) for x in r["f"]], claims=[["x1", a, b] for a, b in v1] + [["x2", a, b] for a, b in v2])
        with gzip.open(f"certs/{name}_{cname}_L14.json.gz", "wt") as fh: json.dump(cert, fh)
        dl = {}
        for h, a, b in cert["claims"]:
            y = (a + 1, b) if h == "x1" else (a, b + 1)
            dl[f"{h}@({a},{b})"] = {L: ["%+.6f" % float(delta(rr, a, b)), "%+.6f" % float(delta(rr, *y))] for L, rr in rs.items()}
        print(name, cname, "claims", cert["claims"], "same at L=20,30:", vs[14] == vs[20] == vs[30], json.dumps(dl), flush=True)
