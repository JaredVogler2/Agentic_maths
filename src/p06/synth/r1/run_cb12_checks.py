#!/usr/bin/env python3
"""P06 R1 task 1: regenerate CB12 (k = 2) certificates for n = 3..NMAX and check them with BOTH
checkers (Python gogmagog.check_certificate with --enumerate + forward + inverse callables; Rust
verifiers/p06 p06_verify check --convention zeilberger).  Writes results/P06/synth/r1/cb12_checks.json."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cb12  # noqa: E402
import certtools  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.path.join(REPO, "results", "P06", "synth", "r1")
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
certdir = os.path.join(OUT, "certs")
os.makedirs(certdir, exist_ok=True)
fw = os.path.join(HERE, "cb12.py") + ":gog_to_magog"
iv = os.path.join(HERE, "cb12.py") + ":magog_to_gog"
rows = []
for n in range(3, NMAX + 1):
    v = cb12.verify(n, certdir)
    r = certtools.run_checks(v["cert"], fw, iv)
    r.update({"n": n, "k": 2, "rule_usage": v["rule_usage"], "X11_preserved_all": v["X11_preserved"] == v["count"],
              "count": v["count"]})
    r["cert"] = os.path.relpath(r["cert"], REPO)
    r["rust_cert"] = os.path.relpath(r["rust_cert"], REPO)
    print(json.dumps(r), flush=True)
    rows.append(r)
with open(os.path.join(OUT, "cb12_checks.json"), "w") as fh:
    json.dump(rows, fh, indent=1)
