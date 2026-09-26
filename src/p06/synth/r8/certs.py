#!/usr/bin/env python3
"""P06 / R8: certificates for frozen transducer maps, checked by BOTH project checkers.

Usage: python3 certs.py SPECS.json NAME NMIN NMAX [--reference-bettinelli] [--keep]
SPECS.json: {"forward": spec, "inverse": spec}, where forward is a frozen spec (tcore.Transducer) in
either direction and inverse the frozen spec of the other direction.
For every n: enumerate the source family (foundation enumerator), apply the forward transducer, write
the pairs (gog, magog) in the canonical (Zeilberger) coordinates as a p06-gogmagog-bijection-v1
certificate, then
  1. src/p06/gogmagog.py check_certificate(enumerate_sets=True) with forward and inverse hooks that
     evaluate the two frozen transducers (so inverse o map = id is checked on every pair);
  2. verifiers/p06 (Rust) `check --convention zeilberger`, optionally with `--reference bettinelli`
     (k = 2: every pair satisfies gog = Bettinelli's Phi_n(magog)).
Certificates go to the session scratchpad unless --keep (then results/P06/synth/r8/certs/, gzip if
> 50 MB is left to the caller).  Prints one JSON line per n.  Nothing here is a bijection claim.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
import tcore as T  # noqa: E402
from p06 import gogmagog as gm  # noqa: E402

RUST = os.path.join(ROOT, "verifiers", "p06", "target", "release", "p06_verify")
_SPECS = {}


def _load(path):
    if path not in _SPECS:
        d = json.load(open(path))
        _SPECS[path] = (T.Transducer(d["forward"]), T.Transducer(d["inverse"]))
    return _SPECS[path]


def _apply(Tt, fam_in, obj, n, k):
    X = T.to_f1(fam_in, obj, n, k)
    Y, why = Tt.run(X, n)
    if Y is None:
        raise ValueError("transducer undefined: %r" % (why,))
    return T.from_f1(Tt.tgt, Y, n, k)


def hook_forward(n, k, gog):
    """gog -> magog, whichever of the two frozen transducers has that direction."""
    F, I = _load(os.environ["R8_SPECS"])
    G2M = F if F.src == "gog" else I
    return _apply(G2M, "gog", gog, n, k)


def hook_inverse(n, k, magog):
    F, I = _load(os.environ["R8_SPECS"])
    M2G = F if F.src == "magog" else I
    return _apply(M2G, "magog", magog, n, k)


def main():
    specs, name, nmin, nmax = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    ref = "--reference-bettinelli" in sys.argv
    keep = "--keep" in sys.argv
    os.environ["R8_SPECS"] = os.path.abspath(specs)
    F, I = _load(os.environ["R8_SPECS"])
    k = F.k
    outdir = os.path.join(ROOT, "results", "P06", "synth", "r8", "certs") if keep else os.environ.get(
        "R8_SCRATCH", "/tmp")
    os.makedirs(outdir, exist_ok=True)
    for n in range(nmin, nmax + 1):
        t0 = time.time()
        pairs = []
        for obj in (gm.iter_gog_trapezoids(n, k) if F.src == "gog" else gm.iter_magog_trapezoids(n, k)):
            img = _apply(F, F.src, obj, n, k)
            pairs.append((obj, img) if F.src == "gog" else (img, obj))
        path = os.path.join(outdir, "%s_n%d_k%d.jsonl" % (name, n, k))
        w = gm.write_certificate(path, n, k, pairs, name, {"spec_sha256_forward": F.sha256(),
                                                            "spec_sha256_inverse": I.sha256()})
        del pairs
        t1 = time.time()
        rep = gm.check_certificate(path, forward=hook_forward, inverse=hook_inverse, enumerate_sets=True)
        t2 = time.time()
        cmd = [RUST, "check", path, "--convention", "zeilberger"]
        if ref:
            cmd += ["--reference", "bettinelli"]
        pr = subprocess.run(cmd, capture_output=True, text=True)
        t3 = time.time()
        row = {"n": n, "k": k, "count": w["count"], "sha256": w["sha256"], "python_ok": rep.get("ok"),
               "python_errors": rep.get("errors", [])[:3], "rust_exit": pr.returncode,
               "rust_tail": (pr.stdout.strip().splitlines() or [""])[-1][:300],
               "reference_bettinelli": ref, "write_s": round(t1 - t0, 1), "python_s": round(t2 - t1, 1),
               "rust_s": round(t3 - t2, 1), "path": path if keep else None}
        print(json.dumps(row), flush=True)
        if not keep:
            os.remove(path)


if __name__ == "__main__":
    main()
