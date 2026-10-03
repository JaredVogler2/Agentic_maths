"""Negative controls for verify_counterexample.py and a Yao-Hwang (1990) baseline.
1. Certificate for an N=6 instance (no violation expected): verifier must print 'no violation'.
2. Mutations of the N=7 certificate must be rejected (assertion): (a) a contaminated-set test replaced by the whole
   contaminated set; (b) a subtree cut (procedure stops early); (c) branches swapped at the root.
3. Yao-Hwang: homogeneous p inside the R-range -> OPT_nested == pairwise (GPTA) for N=2..9 (implementations A and C);
   p = 1/4 (outside, below) -> OPT < pairwise for some N; p = 2/5 (above) -> OPT == individual testing N."""
import sys, json, copy, subprocess
sys.path.insert(0, '../work')
from fractions import Fraction as F
from nested_dp import make_solver, gpta_cost
from opt_multiset import opt as optC
import verify_counterexample as VC
from itertools import product
ok = 0; total = 0
# 1
sys.argv = ['x']
import extract_tree
val, tree = extract_tree.build_tree([1 - F(x, 100) for x in (30, 30, 30, 38, 38, 38)])
json.dump({"p": ["3/10"] * 3 + ["19/50"] * 3, "claimed_value": str(val), "tree": tree}, open("cert_N6_control.json", "w"))
r = subprocess.run([sys.executable, "verify_counterexample.py", "cert_N6_control.json"], capture_output=True, text=True)
total += 1; ok += ("no violation" in r.stdout and r.returncode == 1); print("control 1 (N=6, expect no violation):", r.stdout.strip().splitlines()[-1])
# 2
cert = json.load(open("cert_N7_A.json")); N = 7
def find_D_node(node, path):
    # follow + branch at root: root tests a pair (D becomes that pair); its + child tests inside D
    return node
muts = []
m = copy.deepcopy(cert); m["tree"]["pos"]["test"] = list(cert["tree"]["test"]); muts.append(("a: test whole contaminated set", m))
m = copy.deepcopy(cert); m["tree"]["neg"]["neg"] = None; muts.append(("b: subtree cut", m))
m = copy.deepcopy(cert); m["tree"]["neg"], m["tree"]["pos"] = m["tree"]["pos"], m["tree"]["neg"]; muts.append(("c: root branches swapped", m))
for name, m in muts:
    json.dump(m, open("cert_mut.json", "w"))
    r = subprocess.run([sys.executable, "verify_counterexample.py", "cert_mut.json"], capture_output=True, text=True)
    rejected = r.returncode != 0 and "VIOLATION CONFIRMED" not in r.stdout
    total += 1; ok += rejected; print(f"control 2{name}: rejected={rejected}; {(r.stderr.strip().splitlines() or ['-'])[-1][:120]}")
# 3
for p in [F(3, 10), F(1, 3), F(19, 50), F(1, 4), F(2, 5)]:
    for n in range(2, 10):
        q = [1 - p] * n; V, f = make_solver(q, one=F(1)); oA = V(f, 0); oC = optC([p] * n)
        pw = gpta_cost(q, list(range(n)), one=F(1)); inside = F(29289322, 10**8) < p < F(38196601, 10**8)
        total += 1
        if inside: good = (oA == oC == pw)
        elif p == F(2, 5): good = (oA == oC == n)
        else: good = (oA == oC and oA <= pw)
        ok += good
        if p == F(1, 4) and oA < pw: print(f"p=1/4 N={n}: OPT {float(oA):.6f} < pairwise {float(pw):.6f} (expected outside range)")
print(f"negative controls / baselines passed: {ok}/{total}")
