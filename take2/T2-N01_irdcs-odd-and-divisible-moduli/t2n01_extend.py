#!/usr/bin/env python3
"""Solver-free extension: read a certificate's classes as residue classes of Z and test every interval [s, e]
(s in [1-W, 1+W], e in [n-W, n+W]) for exactness with >= 2 points per class.  Each hit, translated to [1, e-s+1] and
normalised, is a certificate of length e-s+1 (checked with t2n01_check.check).  Usage: t2n01_extend.py W out_dir certs..."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2n01_check import check

def windows(classes, n, W):
    for s in range(1 - W, 2 + W):
        for e in range(n - W, n + W + 1):
            if e - s + 1 < 2:
                continue
            cnt = {}
            ok = True
            hits = [0] * len(classes)
            for x in range(s, e + 1):
                c = [i for i, (a, m) in enumerate(classes) if (x - a) % m == 0]
                if len(c) != 1:
                    ok = False
                    break
                hits[c[0]] += 1
            if ok and min(hits) >= 2:
                L = e - s + 1
                sh = [[((a - s) % m) + 1, m] for a, m in classes]   # x -> x - s + 1
                yield s, e, L, sh

if __name__ == "__main__":
    W = int(sys.argv[1]); outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    for path in sys.argv[3:]:
        d = json.load(open(path)); n = d["n"]; fam = d.get("family", "odd")
        fam = fam if isinstance(fam, list) else [fam]
        got = set()
        for s, e, L, sh in windows(d["classes"], n, W):
            ok, msg = check(L, sh, fam)
            assert ok, msg
            if L != n and L not in got:
                got.add(L)
                out = os.path.join(outdir, f"n{L:04d}_from_{os.path.basename(path).replace('.json','')}_s{s}.json")
                json.dump({"n": L, "classes": sorted(sh, key=lambda c: c[1]), "family": fam,
                           "derived_from": path, "interval_in_source_coordinates": [s, e]}, open(out, "w"))
        print(os.path.basename(path), n, "->", sorted(got))
