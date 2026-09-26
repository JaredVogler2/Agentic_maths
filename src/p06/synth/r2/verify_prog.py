#!/usr/bin/env python3
"""R2 held-out verification harness for a candidate (n,k) bijection given as an explicit
forward rule Phi: Magog -> Gog and an explicit inverse rule Psi: Gog -> Magog, both in F1.

For each n: enumerate Magog(n,k) (foundation enumerator, canonical coordinates), apply Phi,
write both certificate formats, and run
  * src/p06/gogmagog.check_certificate(forward=Psi (gog->magog), inverse=Phi, enumerate_sets)
  * verifiers/p06/target/release/p06_verify check CERT --convention zeilberger
Usage (library): verify(phi_f1, psi_f1, k, ns, outjson, certdir, name)
  phi_f1(X_magog_F1, n) -> Y_gog_F1 ;  psi_f1(Y_gog_F1, n) -> X_magog_F1
"""
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from p06 import gogmagog as gm  # noqa: E402  (read-only use)
import f1  # noqa: E402

RUST = os.path.join(ROOT, "verifiers/p06/target/release/p06_verify")


def verify(phi_f1, psi_f1, k, ns, outjson, certdir, name):
    os.makedirs(certdir, exist_ok=True)
    rows = []

    def fwd_can(n, kk, d):          # gog -> magog (Python checker's "forward")
        return f1.f1_to_magog(psi_f1(f1.gog_to_f1(d, n, kk), n))

    def inv_can(n, kk, c):          # magog -> gog
        return f1.f1_to_gog(phi_f1(f1.magog_to_f1(c), n), n, kk)

    for n in ns:
        t0 = time.time()
        pairs = []
        for c in gm.iter_magog_trapezoids(n, k):
            pairs.append((inv_can(n, k, c), c))
        pyc = os.path.join(certdir, f"{name}_n{n}_py.jsonl")
        rsc = os.path.join(certdir, f"{name}_n{n}_rs.jsonl")
        info = gm.write_certificate(pyc, n, k, pairs, name, {"source": "src/p06/synth/r2"})
        h = hashlib.sha256()
        with open(rsc, "w") as f:
            for d, c in pairs:
                line = json.dumps({"n": n, "k": k, "convention": "zeilberger", "gog": [list(r) for r in d],
                                   "magog": [list(r) for r in c]}, separators=(",", ":")) + "\n"
                f.write(line)
                h.update(line.encode())
        del pairs
        rep = gm.check_certificate(pyc, forward=fwd_can, inverse=inv_can, enumerate_sets=True)
        rs = subprocess.run([RUST, "check", rsc, "--convention", "zeilberger"], capture_output=True, text=True)
        row = {"n": n, "count": info["count"], "py_cert_sha256": info["sha256"], "rs_cert_sha256": h.hexdigest(),
               "python_checker_ok": rep["ok"], "python_errors": rep["errors"][:3],
               "rust_exit": rs.returncode, "rust_tail": rs.stdout.strip().splitlines()[-3:],
               "seconds": round(time.time() - t0, 1)}
        print(json.dumps(row), flush=True)
        rows.append(row)
    with open(outjson, "w") as f:
        json.dump({"name": name, "k": k, "rows": rows}, f, indent=1)
    return rows


if __name__ == "__main__":
    # harness self-test on Bettinelli (k = 2), n = 3..6
    def phi(X, n):
        x, y, _ = f1.bett_phi_f1(X[0], X[1])
        return (x, y)

    def psi(Y, n):
        a, b, _ = f1.bett_psi_f1(Y[0], Y[1])
        return (a, b)

    scr = os.environ.get("R2_SCRATCH", "/tmp")
    verify(phi, psi, 2, range(3, 7), os.path.join(scr, "harness_selftest.json"), os.path.join(scr, "certs"),
           "harness_selftest_bettinelli")
