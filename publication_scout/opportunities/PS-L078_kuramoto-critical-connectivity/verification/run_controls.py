#!/usr/bin/env python3
"""Positive reproductions and negative controls for verify_graph.certify. Exit 1 if any expectation fails."""
import math, random, sys, json
from verify_graph import certify
from families import ring_twisted, canale_spinning
random.seed(7)
cases = []
def chk(name, inst, expect):
    r = certify(*inst, verbose=False)
    good = (r["ok"] == expect)
    cases.append(dict(name=name, expect=expect, ok=r["ok"], pass_=good, n=r["n"], m=r["m"],
                      mu=r.get("mu_delta_over_n_minus_1_float"), mu1=r.get("mu_deltap1_over_n_float"),
                      gap=r.get("gap_certified_at_true_equilibrium"), reason=r.get("reason", "")))
    print(f"{'PASS' if good else 'FAIL'} {name}: certified={r['ok']} expected={expect} n={r['n']} m={r['m']} "
          f"mu=delta/(n-1)={r.get('mu_delta_over_n_minus_1_float')} (d+1)/n={r.get('mu_deltap1_over_n_float')} {r.get('reason','')}")
# positives
chk("ring C_100(1..30), q=1", ring_twisted(100, 30), True)
chk("ring C_200(1..67), q=1", ring_twisted(200, 67), True)
for k in [4, 10, 34, 68]:
    chk(f"Canale S_k(G_p), k={k}", canale_spinning(k), True)
# negatives: known unstable / degenerate / mutated
chk("ring C_100(1..35), q=1 (unstable, k/n > 0.34)", ring_twisted(100, 35), False)
chk("ring C_100(1..30) in-phase state (synchronous, must be rejected)", (100, ring_twisted(100, 30)[1], [0.0]*100), False)
chk("Canale k=10, d=5 (c^2 = 2ad: degenerate)", canale_spinning(10, d=5), False)
chk("Canale k=10, d=6 (c^2 < 2ad: unstable)", canale_spinning(10, d=6), False)
n, E, th = canale_spinning(10)
E2 = list(E); random.shuffle(E2); E2 = E2[:-40]
chk("Canale k=10 with 40 random edges deleted (equilibrium broken)", (n, sorted(E2), th), False)
th2 = [t + random.gauss(0, 1e-2) for t in th]
chk("Canale k=10 with phases perturbed by 1e-2 (crude Kantorovich constant L=4*maxdeg cannot close: rejection expected)", (n, E, th2), False)
th4 = [t + random.gauss(0, 1e-9) for t in th]
chk("Canale k=10 with phases perturbed by 1e-9 (still certifies a nearby true equilibrium)", (n, E, th4), True)
th3 = [t + random.gauss(0, 0.3) for t in th]
chk("Canale k=10 with phases perturbed by 0.3 (not near an equilibrium)", (n, E, th3), False)
print(f"{len(cases)} cases checked; {sum(c['pass_'] for c in cases)} passed")
json.dump(cases, open("controls_result.json", "w"), indent=1)
sys.exit(0 if all(c["pass_"] for c in cases) else 1)
