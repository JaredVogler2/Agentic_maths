#!/usr/bin/env python3
"""R2 step 1: re-verify Bettinelli's (n,2) bijection, as re-implemented in F1 (f1.py), with
both project checkers.

For each n: enumerate Magog(n,2) with the foundation enumerator, apply bett_phi_f1, write
  * a p06-gogmagog-bijection-v1 certificate (Python checker format, header line), and
  * a Rust-verifier certificate (one {"n","k","convention":"zeilberger","gog","magog"} per line),
then run
  * src/p06/gogmagog.check_certificate(..., forward=Psi, inverse=Phi, enumerate_sets=True)
  * verifiers/p06/target/release/p06_verify check CERT --convention zeilberger --reference bettinelli
Usage: python3 bett_verify.py NMIN NMAX OUTDIR CERTDIR
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from p06 import gogmagog as gm  # noqa: E402  (read-only use)
import f1  # noqa: E402

RUST = os.path.join(ROOT, "verifiers/p06/target/release/p06_verify")


def main():
    nmin, nmax, outdir, certdir = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(certdir, exist_ok=True)
    summary = []
    for n in range(nmin, nmax + 1):
        t0 = time.time()
        pairs = []
        cases = Counter()
        for c in gm.iter_magog_trapezoids(n, 2):
            x, y, case = f1.bett_phi_f1(tuple(c[0]), tuple(c[1]))
            d = f1.f1_to_gog((x, y), n, 2)
            pairs.append((d, c))
            cases[case] += 1
        pyc = os.path.join(certdir, f"bett_f1_n{n}_py.jsonl")
        rsc = os.path.join(certdir, f"bett_f1_n{n}_rs.jsonl")
        info = gm.write_certificate(pyc, n, 2, pairs, "bettinelli-F1-reimplementation (R2)",
                                    {"source": "src/p06/synth/r2/f1.py"})
        h = hashlib.sha256()
        with open(rsc, "w") as f:
            for d, c in pairs:
                line = json.dumps({"n": n, "k": 2, "convention": "zeilberger",
                                   "gog": [list(r) for r in d], "magog": [list(r) for r in c]},
                                  separators=(",", ":")) + "\n"
                f.write(line)
                h.update(line.encode())
        del pairs
        rep = gm.check_certificate(pyc, forward=f1.bett_gog_to_magog, inverse=f1.bett_magog_to_gog,
                                   enumerate_sets=True)
        rs = subprocess.run([RUST, "check", rsc, "--convention", "zeilberger", "--reference", "bettinelli"],
                            capture_output=True, text=True)
        row = {"n": n, "count": info["count"], "cases": dict(sorted(cases.items())),
               "py_cert_sha256": info["sha256"], "rs_cert_sha256": h.hexdigest(),
               "python_checker_ok": rep["ok"], "python_checker_errors": rep["errors"][:3],
               "python_forward_checked": rep.get("forward_checked"),
               "python_inverse_checked": rep.get("inverse_checked"),
               "python_enumerated": rep.get("enumerated", False),
               "rust_exit": rs.returncode, "rust_stdout_tail": rs.stdout.strip().splitlines()[-3:],
               "seconds": round(time.time() - t0, 1)}
        print(json.dumps(row), flush=True)
        summary.append(row)
    with open(os.path.join(outdir, f"bettinelli_f1_verify_n{nmin}-{nmax}.json"), "w") as f:
        json.dump({"command": " ".join(sys.argv), "rows": summary}, f, indent=1)


if __name__ == "__main__":
    main()
