"""Policy pictures (exact signs of Delta from the committed L=14 certificates' data recomputed by exact PI) and
simple indices: c~_c = h_c + b_c K_c; 'c mu' indices mu1 (c~1 - p c~2) vs mu2 c~2 and their '/beta' versions."""
import json
from fractions import Fraction as F
from exact_pi import exact_pi, delta
cases = json.load(open("cases.json"))
for name, cs in cases.items():
    P = {k: F(v) for k, v in cs["par"].items()}
    c1 = P["h1"] + P["b1"] * P["K1"]; c2 = P["h2"] + P["b2"] * P["K2"]
    i1 = P["mu1"] * (c1 - P["p"] * c2); i2 = P["mu2"] * c2
    print(f"== {name}: {cs['note']}\n   par {cs['par']}")
    print(f"   c~1={float(c1):.3f} c~2={float(c2):.3f}  mu1(c~1-p c~2)={float(i1):.3f} mu2 c~2={float(i2):.3f}  "
          f"/beta: {float(i1/P['b1']):.3f} vs {float(i2/P['b2']):.3f}")
    for cname, alpha in (("avg", None), ("disc1_10", F(1, 10))):
        r = exact_pi(cs["par"], 14, "block", alpha)
        print(f"   criterion {cname}: optimal action (exact sign of Delta), rows x2 = 8..1, columns x1 = 1..9")
        for b in range(8, 0, -1):
            print("     x2=%d  " % b + "".join("1" if delta(r, a, b) < 0 else ("2" if delta(r, a, b) > 0 else "=") for a in range(1, 10)))
