#!/usr/bin/env python3
"""Positive and negative controls for verify_template.check. Exit 1 on any unexpected outcome."""
import json, sys
from fractions import Fraction as Fr
import verify_template as vt
cases = []
def chk(name, spec, expect):
    r = vt.check(spec["p"], spec["W"], spec["phi"], verbose=False)
    cases.append(dict(name=name, expect=expect, ok=r["ok"], mu=r.get("mu_float"), gap=r.get("gap_lower_at_true_equilibrium"), reason=r.get("reason", "")))
    print(f"{'PASS' if r['ok'] == expect else 'FAIL'} {name}: ok={r['ok']} expected={expect} mu={r.get('mu_float')} gap>={r.get('gap_lower_at_true_equilibrium')} {r.get('reason','')}")
S = lambda f: json.load(open(f))
chk("Canale template d=0.499 (c^2 > 2ad)", S("spec_canale_d499.json"), True)
chk("Canale template d=0.5 (degenerate, c^2 = 2ad)", S("spec_canale_d500.json"), False)
chk("Canale template d=0.501 (unstable)", S("spec_canale_d501.json"), False)
s7 = S("spec_s7_top_template.json")
chk("S7 top weighted point (rationalised from its graph_spec.json)", s7, True)
import copy
for (i, j, dw) in [(0, 2, "1/1000"), (0, 1, "1/100"), (2, 3, "-1/100")]:
    t = copy.deepcopy(s7); w = Fr(t["W"][i][j]) + Fr(dw); w = min(max(w, Fr(0)), Fr(1))
    t["W"][i][j] = t["W"][j][i] = str(w)
    r = vt.check(t["p"], t["W"], t["phi"], verbose=False)
    print(f"INFO S7 mutated W[{i}][{j}] += {dw}: ok={r['ok']} mu={r.get('mu_float')} {r.get('reason','')}")
    cases.append(dict(name=f"S7 mutated W[{i}][{j}]+={dw} (informational)", expect=None, ok=r["ok"], mu=r.get("mu_float")))
t = copy.deepcopy(s7); t["phi"] = ["0"]*6
chk("S7 template with all phases equal (synchronous; must be rejected)", t, False)
n = sum(1 for c in cases if c["expect"] is not None)
good = sum(1 for c in cases if c["expect"] is not None and c["ok"] == c["expect"])
print(f"{n} controlled cases checked; {good} passed")
json.dump(cases, open("template_controls_result.json", "w"), indent=1)
sys.exit(0 if good == n and n > 0 else 1)
