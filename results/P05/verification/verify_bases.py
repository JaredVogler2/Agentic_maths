#!/usr/bin/env python3
"""Mass verification of every P05 base certificate with BOTH independent verifiers.

For every file results/P05/base/{P,N3,M3}/nNNNN.json:
  * C verifier  (verifiers/p05_verify.c, compiled to $CBIN)   --min-hits 2 --min-modulus M
  * Python verifier (verifiers/p05_verify.py) definition mode  --min-hits 2 --min-modulus M
  * Python verifier --fast                                      --min-hits 2 --min-modulus M
  with M = 3 for family P and M = 2 for N3 / M3 (as instructed); plus, as an extra,
  M3 files through C with --min-modulus 3 (M3 covers are P covers).
  * family predicate checked here from the parsed JSON (this script, not src/p05):
      P : every modulus >= 3;  N3 : no modulus divisible by 3;  M3 : every modulus divisible by 3
  * metadata: filename number == "n", directory == "family" field, "min_hits" == 2.
Each verifier run is a separate subprocess on the file as stored (no re-serialisation).
usage: verify_bases.py C_VERIFIER_BINARY OUT.json
Writes a JSON summary (per-file rows) to OUT.json and prints a one-line summary.
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[3])
CBIN = sys.argv[1]
OUT = sys.argv[2]
PYV = os.path.join(REPO, "verifiers", "p05_verify.py")


def no_dup_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate keys {keys}")
    return dict(pairs)


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    first = p.stdout.split(" ", 1)[0] if p.stdout else ""
    return p.returncode, first, p.stdout.strip()[:300], p.stderr.strip()[:300]


def main():
    files = sorted(glob.glob(os.path.join(REPO, "results/P05/base/*/n*.json")))
    all_json = sorted(glob.glob(os.path.join(REPO, "results/P05/base/**/*.json"), recursive=True))
    assert files == all_json, "unexpected file layout under results/P05/base"
    t0 = time.time()
    rows, fails = [], []
    counts = {}
    n3_with_mod2 = 0
    for f in files:
        fam = os.path.basename(os.path.dirname(f))
        mm = 3 if fam == "P" else 2
        rel = os.path.relpath(f, REPO)
        problems = []
        with open(f, "rb") as fh:
            raw = fh.read()
        sha = hashlib.sha256(raw).hexdigest()
        d = json.loads(raw.decode("utf-8"), object_pairs_hook=no_dup_keys)
        n = d["n"]
        mods = [c[1] for c in d["classes"]]
        num = int(re.fullmatch(r"n(\d+)\.json", os.path.basename(f)).group(1))
        if num != n:
            problems.append(f"filename n={num} != json n={n}")
        if d.get("family") != fam:
            problems.append(f"family field {d.get('family')!r} != directory {fam}")
        if d.get("min_hits") != 2:
            problems.append(f"min_hits field {d.get('min_hits')!r}")
        if fam == "P":
            pred = all(m >= 3 for m in mods)
        elif fam == "N3":
            pred = all(m % 3 != 0 for m in mods)
            n3_with_mod2 += (2 in mods)
        elif fam == "M3":
            pred = all(m % 3 == 0 for m in mods)
        else:
            pred = False
            problems.append(f"unknown family directory {fam}")
        if not pred:
            problems.append(f"family predicate {fam} fails")
        checks = {
            "c": [CBIN, "--min-hits", "2", "--min-modulus", str(mm), f],
            "py_def": [sys.executable, PYV, "--min-hits", "2", "--min-modulus", str(mm), f],
            "py_fast": [sys.executable, PYV, "--fast", "--min-hits", "2", "--min-modulus", str(mm), f],
        }
        if fam == "M3":
            checks["c_M3_minmod3"] = [CBIN, "--min-hits", "2", "--min-modulus", "3", f]
        res = {}
        for k, cmd in checks.items():
            rc, verdict, out, err = run(cmd)
            ok = rc == 0 and verdict == "ACCEPT" and not err
            res[k] = ok
            if not ok:
                problems.append(f"{k}: rc={rc} out={out!r} err={err!r}")
        c = counts.setdefault(fam, {"files": 0, "pass": 0, "fail": 0})
        c["files"] += 1
        if problems:
            c["fail"] += 1
            fails.append({"file": rel, "problems": problems})
        else:
            c["pass"] += 1
        rows.append({"file": rel, "family": fam, "n": n, "classes": len(mods),
                     "min_modulus_option": mm, "sha256": sha, "ok": not problems})
    secs = round(time.time() - t0, 1)
    ns = {fam: sorted(r["n"] for r in rows if r["family"] == fam) for fam in ("P", "N3", "M3")}
    summary = {"total_files": len(files), "counts": counts, "failures": fails,
               "n3_certificates_using_modulus_2": n3_with_mod2, "seconds": secs,
               "n_values": ns, "rows": rows}
    with open(OUT, "w") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps({"total_files": len(files), "counts": counts, "num_failures": len(fails),
                      "first_failure": fails[0] if fails else None,
                      "n3_using_mod2": n3_with_mod2, "seconds": secs}))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
