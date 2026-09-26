#!/usr/bin/env python3
"""Septuple screening (Theorem 5.3 of research/P02_ORDER4.md) of the order-4 triples found by the BUILD agent
(results/P02/order4/triples.jsonl, read only).  Runs xt_ranks.analyse (no coset curves) on every triple not already
in xt_ranks.jsonl and writes results/P02/order4_theory/xt_ranks_build.jsonl (resumable).
Usage: nice -n 5 python3 results/P02/order4_theory/screen_build.py"""
import json
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402
import xt_ranks as X  # noqa: E402

SRC = os.path.join(HERE, "..", "order4", "triples.jsonl")
OUT = os.path.join(HERE, "xt_ranks_build.jsonl")


def main():
    pari = L.pari()
    have = {tuple(json.loads(l)["key"]) for l in open(os.path.join(HERE, "xt_ranks.jsonl"))}
    if os.path.exists(OUT):
        have |= {tuple(json.loads(l)["key"]) for l in open(OUT)}
    for line in open(SRC):
        r = json.loads(line)
        if r.get("type") != "triple":
            continue
        T = [Fr(v) for v in r["triple"]]
        labs = L.order4_labels(T)
        if not labs or not L.is_triple(T):
            continue
        key = L.canon(T)
        skey = tuple(L.fmt(v) for v in key)
        if skey in have:
            continue
        # Gamma-family iff uR^2 = k ([H2], section 5.1); the earlier heuristic ("E2_torsion" among the sources)
        # mislabels Gamma members whose curve has rank E'' > 0 (e.g. the third member, imported 2026-09-26)
        ud = L.uline(labs[0])
        kind = "regular" if r.get("regular") else ("gamma" if ud["uR"] * ud["uR"] == ud["k"] else "sporadic")
        t0 = time.time()
        rec = X.analyse(kind, labs[0], "build " + r.get("id", "?"), key, pari, coset_curves=False)
        rec["seconds"] = round(time.time() - t0, 1)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        have.add(skey)
        g = rec["G_T"]
        print(rec["src"], kind, rec["height"], "E_T", rec["rank_E_T"], "G_T", g.get("genus"), g.get("jac_rank"),
              "complete" if g.get("complete") else "", "sept:", len(g.get("septuples", [])) if "septuples" in g else "-",
              "(%.0fs)" % rec["seconds"], flush=True)


if __name__ == "__main__":
    main()
