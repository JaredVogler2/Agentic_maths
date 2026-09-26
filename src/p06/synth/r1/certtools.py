#!/usr/bin/env python3
"""P06 R1: certificate helpers.

* `to_rust(py_cert, out)`: convert a `p06-gogmagog-bijection-v1` certificate (header line + pair
  lines, src/p06/gogmagog.py format) into the per-line format of the Rust verifier
  (verifiers/P06_VERIFIERS.md): {"n":N,"k":K,"convention":"zeilberger","gog":G,"magog":M}.
* `run_checks(py_cert, forward_spec, inverse_spec)`: run BOTH checkers and return their verdicts:
  the Python checker (gogmagog.check_certificate with --enumerate, forward and inverse callables)
  and the Rust verifier binary (verifiers/p06/target/release/p06_verify, used read-only).

CLI:  python3 certtools.py CERT.jsonl FORWARD_SPEC INVERSE_SPEC
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
RUST = os.path.join(REPO, "verifiers", "p06", "target", "release", "p06_verify")


def to_rust(py_cert, out):
    with open(py_cert, "r", encoding="utf-8") as f, open(out, "w", encoding="utf-8") as g:
        header = json.loads(f.readline())
        n, k = header["n"], header["k"]
        pre = '{"n":%d,"k":%d,"convention":"zeilberger",' % (n, k)
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            assert ln[0] == "{"
            g.write(pre + ln[1:] + "\n")
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_checks(py_cert, forward_spec=None, inverse_spec=None, enumerate_sets=True):
    fwd = core.gm._load_callable(forward_spec) if forward_spec else None
    inv = core.gm._load_callable(inverse_spec) if inverse_spec else None
    rep = core.gm.check_certificate(py_cert, forward=fwd, inverse=inv, enumerate_sets=enumerate_sets)
    rust_path = py_cert.replace(".jsonl", ".rust.jsonl")
    to_rust(py_cert, rust_path)
    proc = subprocess.run([RUST, "check", rust_path, "--convention", "zeilberger"],
                          capture_output=True, text=True)
    out = {
        "cert": py_cert,
        "cert_sha256": sha256_file(py_cert),
        "python_ok": rep["ok"],
        "python_errors": rep["errors"][:5],
        "python_forward_checked": rep.get("forward_checked"),
        "python_inverse_checked": rep.get("inverse_checked"),
        "python_enumerated": rep.get("enumerated", False),
        "rust_exit": proc.returncode,
        "rust_stdout_tail": proc.stdout.strip().splitlines()[-3:],
        "rust_cert": rust_path,
        "rust_cert_sha256": sha256_file(rust_path),
    }
    return out


if __name__ == "__main__":
    cert = sys.argv[1]
    fw = sys.argv[2] if len(sys.argv) > 2 else None
    iv = sys.argv[3] if len(sys.argv) > 3 else None
    print(json.dumps(run_checks(cert, fw, iv), indent=1))
