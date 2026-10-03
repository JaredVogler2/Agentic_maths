#!/usr/bin/env python3
"""Red-team template controls and replication of F02(b). Usage: python3 rt_run_templates.py [S7 graph_spec.json]
The S7 spec is read from /tmp (not committed: the S7 repository states no licence); the exact integers used are
echoed into the output JSON so the run can be audited."""
import json, sys, os, copy
from fractions import Fraction as Fr
import mpmath as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_template import certify, canale_template, s7_template

HERE = os.path.dirname(os.path.abspath(__file__))
spec = sys.argv[1] if len(sys.argv) > 1 else "/tmp/l078rt/s7_top_graph_spec.json"
results = []

def run(name, expect, p, W, phi, **kw):
    r = certify(p, W, phi, name=name, **kw)
    r["expect"] = expect
    r["pass"] = None if expect is None else (r["ok"] == expect)
    results.append(r)
    print(f"{'INFO' if expect is None else ('PASS' if r['pass'] else 'FAIL')}  ok={r['ok']!s:5} expect={expect!s:5}  mu={r.get('mu_float')}  "
          f"gap>={r.get('euclid_gap_certified_lower')}  {name}  {r['reason']}")
    return r

# Canale family: accept below the degenerate line c^2 = 2ad, reject at and above it (boundary tests)
for d, exp in [(Fr(499, 1000), True), (Fr(4999, 10000), True), (Fr(1, 2), False), (Fr(501, 1000), False), (Fr(3, 10), True)]:
    run(f"Canale template a=b=c=1, d={d}", exp, *canale_template(d))
# negative: Canale's printed (typo) angle formula alpha = arctan(c/(a-c)) -> alpha = pi/2 for a=c
p, W, _ = canale_template(Fr(499, 1000))
mp.mp.dps = 160
phi_bad = [mp.nstr((j // 2) * mp.pi / 2 + (mp.pi / 2 if j % 2 else 0), 160) for j in range(8)]
run("Canale d=0.499 with printed-typo angle arctan(c/(a-c)) = pi/2 (Newton then lands elsewhere or fails)", None, p, W, phi_bad)
# negative: consensus
run("Canale d=0.499, all phases equal (consensus: must reject)", False, p, W, ["0"] * 8)

# S7 top template, built by the red team directly from S7's graph_spec.json
if os.path.exists(spec):
    p7, W7, phi7, S = s7_template(spec)
    r = run("S7 top weighted point (red-team rationalisation of graph_spec.json)", True, p7, W7, phi7)
    # compare with the discovery agent's committed rationalisation
    disc = json.load(open(os.path.join(HERE, "..", "..", "verification", "spec_s7_top_template.json")))
    same_p = [Fr(x) for x in disc["p"]] == p7
    same_W = [[Fr(x) for x in row] for row in disc["W"]] == W7
    r["matches_discovery_spec_p"] = same_p
    r["matches_discovery_spec_W"] = same_W
    print("   discovery spec_s7_top_template.json identical as exact rationals: p", same_p, " W", same_W)
    # S7's own finite-graph degrees: recompute from the spec (integers) and compare
    N = int(S["vertex_count"]); sizes = [int(c["size"]) for c in S["classes"]]
    m = len(sizes)
    blk = {}
    for b in S["cross_blocks"]:
        blk[tuple(b["classes"])] = b; blk[tuple(b["classes"][::-1])] = b
    degs = []
    for u in range(m):
        dg = sizes[u] - 1
        for v in range(m):
            if v == u: continue
            b = blk[(u, v)]
            if b["type"] == "complete": dg += sizes[v]
            elif b["type"] == "residue_orbits":
                M = int(b["modulus"]); s = int(b["shift_count"])
                assert sizes[u] % M == 0 and sizes[v] % M == 0, "residue-orbit block needs modulus | sizes"
                # biregular: density s/M, so each vertex of u sees s * sizes[v] / M vertices of v
                assert (s * sizes[v]) % M == 0
                dg += s * sizes[v] // M
        degs.append(dg)
    delta = min(degs)
    r["s7_recomputed_class_degrees_match"] = [str(x) for x in degs] == S["construction_screen"]["class_degrees"]
    r["s7_delta_over_N_minus_1"] = f"{delta}/{N-1}"
    r["s7_delta_over_N_minus_1_float"] = float(Fr(delta, N - 1))
    r["s7_delta_plus_1_over_N_equals_template_mu"] = Fr(delta + 1, N) == Fr(r["mu_exact"])
    r["s7_exceeds_11_16"] = 16 * delta - 11 * (N - 1)
    print("   S7 class degrees recomputed match spec:", r["s7_recomputed_class_degrees_match"],
          " delta/(N-1) =", float(Fr(delta, N - 1)), " (delta+1)/N == template mu:", r["s7_delta_plus_1_over_N_equals_template_mu"])
    # boundary: the template gap is tiny; certify robustness to coarser box radius
    run("S7 top weighted point, Krawczyk box radius 1e-40", True, p7, W7, phi7, box_radius="1e-40")
    # negatives on S7
    phi_sw = phi7[:4] + [phi7[5], phi7[4]]
    run("S7 with classes 4/5 phases swapped (not an equilibrium nearby -> Newton moves far or fails)", None, p7, W7, phi_sw)
    run("S7 all phases equal (consensus: must reject)", False, p7, W7, ["0"] * 6)
    # mutation that destroys stability: move along mu by raising W[2][4] from 0 to 1/100 (raises class-4 degree)
    W8 = copy.deepcopy(W7); W8[2][4] = W8[4][2] = Fr(1, 100); W8[3][5] = W8[5][3] = Fr(1, 100)
    run("S7 with W[2][4]=W[3][5]=1/100 (symmetric mutation that raises mu)", None, p7, W8, phi7)
else:
    print("S7 spec not found at", spec, "- S7 checks skipped")

checked = len(results)
assert checked > 0, "no objects checked"
print(f"checked {checked} template instances; controls with an expectation: "
      f"{sum(1 for r in results if r['expect'] is not None)}; failures: {sum(1 for r in results if r['expect'] is not None and not r['pass'])}")
json.dump(results, open(os.path.join(HERE, "rt_template_results.json"), "w"), indent=1, default=str)
