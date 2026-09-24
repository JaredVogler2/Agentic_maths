#!/usr/bin/env python3
"""A3 audit driver: run every (H) certificate in BASE_DIR/{N3,M3,P}/nNNNN.json through
  (1) the C verifier      verifiers/p05_verify.c   (compiled from the clone)  --min-hits 2 --min-modulus M
  (2) the Python verifier verifiers/p05_verify.py  (clone copy, definition-only mode, no --fast)
  (3) the Rust verifier   verifiers/p05_verify_rs  (cargo build --release in the clone)
        --min-hits 2 --min-modulus M --family-check --path-check --require-normalized --methods-required 3 --expect-family F --expect-n N
  (4) the A3 fresh checker fresh_check.py (three internal algorithms, family predicate, normalisation)
with M = 3 for P and M3 and M = 2 for N3 (the family predicates of N3/M3 are enforced by (3) and (4)).
Writes a JSON report (per file: sha256, k, each checker's exit code and verdict line).
Usage: verify_set.py BASE_DIR OUT_JSON
"""
import hashlib
import json
import os
import subprocess
import sys
import time

A3 = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3"
CLONE = f"{A3}/clone"
CBIN = f"{A3}/bin/p05_verify_c"
PYV = f"{CLONE}/verifiers/p05_verify.py"
RSBIN = f"{CLONE}/verifiers/p05_verify_rs/target/release/p05_verify_rs"
sys.path.insert(0, A3)
import fresh_check  # noqa: E402

MINMOD = {"P": 3, "N3": 2, "M3": 3}


def first_line(s: str) -> str:
    s = s.strip()
    return s.splitlines()[0] if s else ""


def main():
    base, out = sys.argv[1], sys.argv[2]
    t0 = time.time()
    rows = []
    tally = {"C": 0, "PY": 0, "RS": 0, "FRESH": 0, "ALL4": 0}
    per_tool_time = {"C": 0.0, "PY": 0.0, "RS": 0.0, "FRESH": 0.0}
    for fam, n in fresh_check.H_LIST:
        p = os.path.join(base, fam, f"n{n:04d}.json")
        raw = open(p, "rb").read()
        mm = str(MINMOD[fam])
        row = {"family": fam, "n": n, "file": p, "sha256": hashlib.sha256(raw).hexdigest()}
        s = time.time()
        c = subprocess.run([CBIN, "--min-hits", "2", "--min-modulus", mm, p], capture_output=True, text=True)
        per_tool_time["C"] += time.time() - s
        row["C"] = [c.returncode, first_line(c.stdout + c.stderr)]
        s = time.time()
        py = subprocess.run([sys.executable, PYV, "--min-hits", "2", "--min-modulus", mm, p],
                            capture_output=True, text=True)
        per_tool_time["PY"] += time.time() - s
        row["PY"] = [py.returncode, first_line(py.stdout + py.stderr)]
        s = time.time()
        rs = subprocess.run([RSBIN, "--min-hits", "2", "--min-modulus", mm, "--family-check", "--path-check",
                             "--require-normalized", "--methods-required", "3", "--expect-family", fam, "--expect-n", str(n), p],
                            capture_output=True, text=True)
        per_tool_time["RS"] += time.time() - s
        row["RS"] = [rs.returncode, first_line(rs.stdout + rs.stderr)]
        s = time.time()
        ok, reasons, info = fresh_check.check_cert(raw, fam, n)
        per_tool_time["FRESH"] += time.time() - s
        row["FRESH"] = [0 if ok else 1, "ACCEPT" if ok else "; ".join(reasons)]
        row["k"] = info.get("k")
        row["min_mod"] = info.get("min_mod")
        row["family_predicate_ok"] = ok and info.get("family") == fam
        acc = {
            "C": c.returncode == 0 and c.stdout.startswith("ACCEPT"),
            "PY": py.returncode == 0 and py.stdout.startswith("ACCEPT") and "mode=definition" in py.stdout,
            "RS": rs.returncode == 0 and rs.stdout.startswith("ACCEPT ") and "accept=1 reject=0" in rs.stdout and "methods=array+crt+literal" in rs.stdout,
            "FRESH": ok,
        }
        for k, v in acc.items():
            tally[k] += int(v)
        tally["ALL4"] += int(all(acc.values()))
        row["accepted"] = acc
        rows.append(row)
        if not all(acc.values()):
            print("NOT ACCEPTED:", fam, n, row, flush=True)
    by_fam = {}
    for fam in ("P", "N3", "M3"):
        rr = [r for r in rows if r["family"] == fam]
        by_fam[fam] = {"count": len(rr), "ALL4": sum(all(r["accepted"].values()) for r in rr),
                       "n_range": [min(r["n"] for r in rr), max(r["n"] for r in rr)],
                       "max_k": max(r["k"] for r in rr), "min_modulus_seen": min(r["min_mod"] for r in rr)}
    manifest = "".join(f"{r['family']}/n{r['n']:04d}.json:{r['sha256']}\n" for r in rows)
    rep = {"base_dir": base, "total": len(rows), "tally": tally, "by_family": by_fam,
           "manifest_sha256": hashlib.sha256(manifest.encode()).hexdigest(),
           "seconds_total": round(time.time() - t0, 2),
           "seconds_per_tool": {k: round(v, 2) for k, v in per_tool_time.items()}, "rows": rows}
    with open(out, "w") as fh:
        json.dump(rep, fh, indent=1)
    print(json.dumps({k: rep[k] for k in ("base_dir", "total", "tally", "by_family", "manifest_sha256",
                                          "seconds_total", "seconds_per_tool")}, indent=1))
    return 0 if tally["ALL4"] == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
