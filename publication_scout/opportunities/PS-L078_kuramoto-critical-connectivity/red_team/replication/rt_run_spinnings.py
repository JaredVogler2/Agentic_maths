#!/usr/bin/env python3
"""Red-team replication of F02(a) and the normalisation remark, with negative controls and boundary tests."""
import json, math, os, sys, random
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rt_spinning import certify, gp_weighted_edges, spinning, phase_classes

HERE = os.path.dirname(os.path.abspath(__file__))
res = []
def run(name, expect, **kw):
    r = certify(name=name, **kw); r["expect"] = expect; r["pass"] = (r["ok"] == expect); res.append(r)
    print(f"{'PASS' if r['pass'] else 'FAIL'} ok={r['ok']!s:5} n={r['n']:4d} delta={r['delta']:4d} "
          f"d/(n-1)={r['mu_dnm1']:.6f} (d+1)/n={r['mu_d1n']:.6f} gap>={r.get('min_eig_certified_lower')} "
          f"exact={r.get('exact_rational_ldl_pd')}  {name} {r['reason']}")

for k in (4, 10, 34, 68):
    d = math.ceil(k / 2) - 1
    run(f"Canale S_k(G_pk), k={k}", True, k=k, a=k, b=k, c=k, d=d, exact_dense=(k <= 10))
# boundary: d = k/2 is the degenerate line c^2 = 2ad (k even) -> zero eigenvalue -> reject
run("k=10, d=5 (c^2 = 2ad, degenerate)", False, k=10, a=10, b=10, c=10, d=5)
run("k=34, d=17 (c^2 = 2ad, degenerate)", False, k=34, a=34, b=34, c=34, d=17)
run("k=10, d=6 (c^2 < 2ad, unstable)", False, k=10, a=10, b=10, c=10, d=6)
# odd k: d = ceil(k/2)-1 = (k-1)/2 ; boundary k odd
run("k=11, d=5 (odd k, Thm 2 choice)", True, k=11, a=11, b=11, c=11, d=5, exact_dense=False)
# consensus state
run("k=10 consensus phases", False, k=10, a=10, b=10, c=10, d=4, phases=[(0, 0)] * 8)
# Canale's printed (typo) angle formula alpha = arctan(c/(a-c)): with a = c the torque cannot vanish
run("k=10 with printed-typo angle ratio (a-c):c", False, k=10, a=10, b=10, c=10, d=4, alpha_ratio=(10 - 10, 10))
# mutated edge set: one d-orbit removed for a single d edge only (graph keeps Z_k symmetry, torque breaks)
k = 10; we = gp_weighted_edges(k, k, k, 4); we2 = [(u, v, (w - 1 if (tag == "d" and u == 0) else w), tag) for (u, v, w, tag) in we]
run("k=10, d-weight of edge (0,5) lowered to 3 (mutation)", False, k=10, a=10, b=10, c=10, d=4, adj=spinning(10, we2))
# mutated edge set breaking Z_k symmetry: delete one edge between classes with w = k (torque still breaks, but test the guard)
adj = spinning(10, we); x = (0, 0); y = sorted(adj[x])[-1]; adj[x].discard(y); adj[y].discard(x)
run("k=10 with one edge deleted", False, k=10, a=10, b=10, c=10, d=4, adj=adj)
# mutated: swap one class phase pattern (class 1 gets e = -1, i.e. alpha -> -alpha)
ph = phase_classes(); ph[1] = (0, -1)
run("k=10 with phi_1 = -alpha (mutated phase)", False, k=10, a=10, b=10, c=10, d=4, phases=ph)

# normalisation remark of F02: first k exceeding 0.6838 / 0.6874 under three normalisations (delta = 5k + d - 1)
def first_k(th, f):
    for k in range(2, 20000):
        d = math.ceil(k / 2) - 1; delta = 5 * k + d - 1; n = 8 * k
        if f(delta, n) > th:
            return k
norms = {"delta/(n-1) [Canale's definition]": lambda dl, n: Fr(dl, n - 1),
         "delta/n [Canale's Thm-2 display]": lambda dl, n: Fr(dl, n),
         "(delta+1)/n [Lepsveridze-Zhang]": lambda dl, n: Fr(dl + 1, n)}
fk = {nm: {str(th): first_k(th, f) for th in (Fr(6838, 10000), Fr(6874, 10000))} for nm, f in norms.items()}
print(json.dumps(fk, indent=1))
k34 = {"delta": 5 * 34 + 16 - 1, "n": 272}
checked = len(res); assert checked > 0
print(f"checked {checked} finite graphs; failures {sum(not r['pass'] for r in res)}")
json.dump({"cases": res, "first_k": fk}, open(os.path.join(HERE, "rt_spinning_results.json"), "w"), indent=1, default=str)

# odd-k members that already exceed 0.6838 (found by the red team): certify them too
extra = []
for k in (17, 29):
    d = math.ceil(k / 2) - 1
    r = certify(name=f"Canale S_k(G_pk), odd k={k}", k=k, a=k, b=k, c=k, d=d)
    r["expect"] = True; r["pass"] = r["ok"]; extra.append(r)
    print(f"{'PASS' if r['pass'] else 'FAIL'} odd k={k}: n={r['n']} delta={r['delta']} d/(n-1)={r['mu_delta_over_n_minus_1']}={r['mu_dnm1']:.6f} (d+1)/n={r['mu_delta_plus_1_over_n']}={r['mu_d1n']:.6f} gap>={r['min_eig_certified_lower']}")
res += extra
print(f"total checked {len(res)} finite graphs; failures {sum(not r['pass'] for r in res)}")
json.dump({"cases": res, "first_k": fk}, open(os.path.join(HERE, "rt_spinning_results.json"), "w"), indent=1, default=str)
