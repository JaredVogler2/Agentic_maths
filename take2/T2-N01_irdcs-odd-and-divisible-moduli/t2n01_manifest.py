#!/usr/bin/env python3
"""T2-N01: re-verify EVERY certificate under certs/ with two independent checkers and write MANIFEST.tsv.

  checker 1: t2n01_check.check (definition + stepping algorithms must agree; family predicate by folder:
             odd for certs/emanuel, certs/odd*, and div:4 for certs/div4*, certs/mo344);
  checker 2: the repository verifier verifiers/p05_verify.py (IRDCS definition + minimum modulus; --min-modulus 3 for
             odd covers, 4 for div-4 covers; it does not check parity/divisibility, checker 1 does).
Columns: path, n, family, classes, min modulus, heft (float), sha256, checker1, checker2 (exit code).
Exit code 0 iff every certificate passes both checkers."""
import glob
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from t2n01_check import check  # noqa: E402

rows, bad = [], 0
for f in sorted(glob.glob(os.path.join(HERE, "certs", "**", "*.json"), recursive=True)):
    rel = os.path.relpath(f, HERE)
    sub = rel.split(os.sep)[1]
    fam = "div:4" if (sub.startswith("div4") or sub == "mo344") else "odd"
    d = json.load(open(f))
    ok1, msg = check(d["n"], d["classes"], [fam])
    mm = "4" if fam == "div:4" else "3"
    pr = subprocess.run([sys.executable, os.path.join(REPO, "verifiers", "p05_verify.py"), "--min-modulus", mm, f],
                        capture_output=True, text=True, timeout=120)
    ok2 = pr.returncode == 0
    bad += (not ok1) + (not ok2)
    h = sum(Fraction(1, m) for _, m in d["classes"])
    rows.append([rel, str(d["n"]), fam, str(len(d["classes"])), str(min(m for _, m in d["classes"])),
                 f"{float(h):.6f}", hashlib.sha256(open(f, "rb").read()).hexdigest(),
                 "ACCEPT" if ok1 else "REJECT:" + msg, f"exit={pr.returncode}"])
with open(os.path.join(HERE, "MANIFEST.tsv"), "w") as g:
    g.write("path\tn\tfamily\tclasses\tmin_modulus\theft\tsha256\tt2n01_check\tp05_verify\n")
    for r in rows:
        g.write("\t".join(r) + "\n")
print(f"certificates={len(rows)} failures={bad}")
sys.exit(0 if bad == 0 else 1)
