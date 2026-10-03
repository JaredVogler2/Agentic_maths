"""Negative controls for the DRAT step: (1) the proof of case 157 checked against the CNF of case 158 must be rejected;
(2) the proof of case 157 checked against case 157 with all colouring clauses (the length-8 clauses) deleted, a
satisfiable formula, must be rejected;
(3) the genuine pair (157, 157) must verify."""
import sys, subprocess, json, os
import solve
cad, dt = sys.argv[1], sys.argv[2]
cases = [json.loads(l) for l in open("cases.txt") if l.strip()]
def dump(cl, fn):
    nv = max(abs(l) for c in cl for l in c)
    with open(fn, "w") as f:
        f.write("p cnf %d %d\n" % (nv, len(cl)))
        for c in cl: f.write(" ".join(map(str, c)) + " 0\n")
cl157 = solve.build(cases[157]["M"])[0]; cl158 = solve.build(cases[158]["M"])[0]
os.makedirs("drat", exist_ok=True)
dump(cl157, "drat/nc157.cnf"); dump(cl158, "drat/nc158.cnf")
# mutated: drop every clause of length 8 (the colouring clauses: 5 W literals + 3 z literals); without them the
# formula has models (any graph meeting the degree/edge/K9 constraints), so no valid refutation exists
mut = [c for c in cl157 if len(c) != 8]
from pysat.solvers import Solver
with Solver(name="cadical153", bootstrap_with=mut) as s_:
    assert s_.solve(), "mutated formula should be satisfiable"
dump(mut, "drat/nc157mut.cnf")
subprocess.run([cad, "-q", "--binary=false", "drat/nc157.cnf", "drat/nc157.drat"])
def check(cnf):
    r = subprocess.run([dt, cnf, "drat/nc157.drat", "-t", "2000"], capture_output=True, text=True)
    return "s VERIFIED" in r.stdout
res = {"genuine": check("drat/nc157.cnf"), "other_case": check("drat/nc158.cnf"), "mutated": check("drat/nc157mut.cnf")}
print(res)
assert res == {"genuine": True, "other_case": False, "mutated": False}
print("DRAT negative controls OK (3 checks)")
for f in ["nc157.cnf", "nc158.cnf", "nc157mut.cnf", "nc157.drat"]: os.remove("drat/" + f)
