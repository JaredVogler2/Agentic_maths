#!/usr/bin/env python3
"""DRAT certificates for "no IRDCS of [1, n] has every modulus >= M" (the CP-SAT-infeasible steps of
least_length.jsonl).  Reuses the audited encoder scripts/p05/drat/p05_cnf.py with the family m >= M, then runs
CaDiCaL (rel-3.0.0) and drat-trim (the commits pinned in scripts/p05/drat/run.sh).

Usage: drat_minmod.py CADICAL DRAT_TRIM least_length.jsonl   (or: ... N M)
Writes drat.jsonl (one line per instance: CNF SHA-256, solver status, drat-trim verdict).  Proof files are deleted
after checking (they are large); rerun to regenerate.
"""
import hashlib, json, subprocess, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts" / "p05" / "drat"))
import p05_cnf  # noqa: E402


def run(cadical, drat, n, M):
    fam = f"GE{M}"
    p05_cnf.FAMILIES[fam] = lambda m, M=M: m >= M
    cl, clauses = p05_cnf.encode(n, fam)
    txt = f"p cnf {len(cl)} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
    sha = hashlib.sha256(txt.encode()).hexdigest()
    with tempfile.TemporaryDirectory() as td:
        cnf, prf = Path(td) / "f.cnf", Path(td) / "f.drat"
        cnf.write_text(txt)
        t0 = time.time()
        r = subprocess.run([cadical, "-q", "--unsat", str(cnf), str(prf)], capture_output=True, text=True)
        solve = round(time.time() - t0, 1)
        status = "UNSAT" if r.returncode == 20 else ("SAT" if r.returncode == 10 else f"rc{r.returncode}")
        verdict = None
        if status == "UNSAT":
            t1 = time.time()
            d = subprocess.run([drat, str(cnf), str(prf), "-t", "40000"], capture_output=True, text=True)
            verdict = "VERIFIED" if "s VERIFIED" in d.stdout else "NOT_VERIFIED"
            check = round(time.time() - t1, 1)
        else:
            check = 0
    row = {"n": n, "M": M, "vars": len(cl), "clauses": len(clauses), "cnf_sha256": sha, "cadical": status,
           "drat_trim": verdict, "solve_s": solve, "check_s": check}
    with open(HERE / "drat.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


if __name__ == "__main__":
    cadical, drat = sys.argv[1], sys.argv[2]
    if len(sys.argv) == 5:
        run(cadical, drat, int(sys.argv[3]), int(sys.argv[4]))
    else:
        for line in open(sys.argv[3]):
            r = json.loads(line)
            for k, v in r["steps"].items():
                if v == "CPSAT_INFEASIBLE":
                    run(cadical, drat, int(k), r["M"])
