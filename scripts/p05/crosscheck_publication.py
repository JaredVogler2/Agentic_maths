#!/usr/bin/env python3
"""Verifier cross-checks; crashes/partial negative rejection never pass."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from check_h351 import ROOT, MANIFEST, manifest_rows, expected_paths, require


def execute(command, *, rejected=0, total=None):
    result = subprocess.run([str(x) for x in command], capture_output=True, text=True)
    require(result.returncode == (1 if rejected else 0),
            f"bad exit {result.returncode}: {command}\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}")
    require(not result.stderr.strip(), f"unexpected stderr: {command}: {result.stderr[:2000]}")
    if total is None:
        require(result.stdout.split()[0] == "ACCEPT", f"missing ACCEPT: {command}")
    else:
        summaries = [s for s in result.stdout.splitlines() if s.startswith("SUMMARY ")]
        require(len(summaries) == 1, f"missing/ambiguous summary: {command}")
        values = dict(re.findall(r"(\w+)=(\d+)", summaries[0]))
        for key, value in {"certificates": total, "accept": total - rejected, "reject": rejected,
                           "malformed": 0, "cannot_verify": 0}.items():
            require(values.get(key) == str(value), f"wrong {key}: {summaries[0]}")
        require(values.get("internal_error", "0") == "0", summaries[0])
        print(summaries[0], flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--c", type=Path, required=True)
    p.add_argument("--rust", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    py = [sys.executable, ROOT / "verifiers/p05_verify.py"]
    paths, counts = expected_paths(), dict.fromkeys(("N3", "M3", "P"), 0)
    for _, path in manifest_rows((ROOT / MANIFEST).read_text()):
        family, n = paths[path]
        opts = ["--min-hits", "2", "--min-modulus", "2" if family == "N3" else "3"]
        execute(py + opts + [ROOT / path])
        execute([a.c] + opts + [ROOT / path])
        execute([a.rust] + opts + ["--path-check", "--family-check", "--require-normalized",
                "--methods-required", "3", "--expect-family", family, "--expect-n", str(n), ROOT / path])
        counts[family] += 1
    print("H351_PYTHON_C_RUST_PASS", counts, flush=True)
    opts = ["--min-hits", "2", "--min-modulus", "3"]
    sweep = a.out / "sweep.jsonl"
    execute([a.c, "--stream", "--quiet"] + opts + [sweep], total=99984)
    execute([a.rust, "--jsonl", "--quiet", "--expect-family", "P", "--methods-required", "2"]
            + opts + [sweep], total=99984)
    for command in (py + ["--stream", "--quiet"], [a.c, "--stream", "--quiet"],
                    [a.rust, "--jsonl", "--quiet"]):
        execute(command + opts + [a.out / "negative.jsonl"], total=6, rejected=6)
    for n in (1000000, 10000000):
        cert = a.out / f"large_{n}.json"
        with cert.open("w") as f:
            subprocess.run([sys.executable, "-m", "src.p05.construct", "--base-dir", os.environ["P05_BASE_DIR"],
                            "--n", str(n)], check=True, stdout=f)
        execute(py + ["--fast"] + opts + [cert])
        execute([a.c] + opts + [cert])
        execute([a.rust, "--expect-n", str(n), "--expect-family", "P", "--methods-required", "2"] + opts + [cert])
    summary = {"status": "PASS", "H351_each_verifier": counts, "sweep_each_C_Rust": 99984,
               "sweep_and_large_n_bases": "H351 only (" + os.environ["P05_BASE_DIR"] + ")",
               "sweep_range": [17, 100000], "negative_reject_each_Python_C_Rust": 6,
               "large_n_each_Python_fast_C_Rust": [1000000, 10000000]}
    (a.out / "crosscheck.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
