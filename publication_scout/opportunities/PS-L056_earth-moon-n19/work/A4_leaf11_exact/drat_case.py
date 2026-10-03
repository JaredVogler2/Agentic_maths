"""Dump the CNF of one case (same encoding as solve.py), solve with the CaDiCaL binary writing a DRAT proof, check
the proof with drat-trim, and print one JSON line with sha256 of the CNF and the verdict.
Usage: drat_case.py CASE_INDEX CADICAL DRATTRIM OUTDIR"""
import sys, json, subprocess, hashlib, os, time
import solve
ci = int(sys.argv[1]); cad, dt, out = sys.argv[2], sys.argv[3], sys.argv[4]
case = json.loads([l for l in open("cases.txt") if l.strip()][ci])
cl, x, OE, *_ = solve.build(case["M"])
nv = max(abs(l) for c in cl for l in c)
cnf = os.path.join(out, "case%03d.cnf" % ci); prf = os.path.join(out, "case%03d.drat" % ci)
with open(cnf, "w") as f:
    f.write("p cnf %d %d\n" % (nv, len(cl)))
    for c in cl:
        f.write(" ".join(map(str, c)) + " 0\n")
h = hashlib.sha256(open(cnf, "rb").read()).hexdigest()
t0 = time.time()
r = subprocess.run([cad, "-q", "--binary=false", cnf, prf], capture_output=True, text=True)
t1 = time.time()
d = subprocess.run([dt, cnf, prf, "-t", "20000"], capture_output=True, text=True)
t2 = time.time()
ok = "s VERIFIED" in d.stdout
print(json.dumps({"case": ci, "cnf_sha256": h, "vars": nv, "clauses": len(cl), "cadical_exit": r.returncode,
                  "drat_verified": ok, "solve_sec": round(t1 - t0, 1), "check_sec": round(t2 - t1, 1)}), flush=True)
os.remove(prf)
if ok:
    os.remove(cnf)
