#!/usr/bin/env python3
"""The twelve x-line "coset curves" of section 4.2 of research/P02_ORDER4.md for the first N triples of
xt_ranks.jsonl (ranks, torsion, and the orders of the natural points coming from the degenerate
4-cycle through S).  Output: results/P02/order4_theory/coset_curves.jsonl.
Usage: nice -n 5 python3 results/P02/order4_theory/coset_curves.py N"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402
import xt_ranks as X  # noqa: E402

OUT = os.path.join(HERE, "coset_curves.jsonl")


def main():
    n = int(sys.argv[1])
    pari = L.pari()
    done = set()
    if os.path.exists(OUT):
        done = {tuple(json.loads(l)["key"]) for l in open(OUT)}
    recs = [json.loads(l) for l in open(os.path.join(HERE, "xt_ranks.jsonl"))][:n]
    for r in recs:
        if tuple(r["key"]) in done:
            continue
        lab = [Fr(v) for v in r["labelled"]]
        key = tuple(Fr(v) for v in r["key"])
        full = X.analyse(r["kind"], lab, r["src"], key, pari, coset_curves=True)
        out = {"key": r["key"], "src": r["src"], "kind": r["kind"], "labelled": r["labelled"],
               "coset_curves": full["coset_curves"]}
        with open(OUT, "a") as fh:
            fh.write(json.dumps(out) + "\n")
        cc = full["coset_curves"]
        print(r["src"], r["kind"], {k: (v.get("rank"), [p.get("order") for p in v.get("natural_points", [])]) for k, v in cc.items()}, flush=True)


if __name__ == "__main__":
    main()
