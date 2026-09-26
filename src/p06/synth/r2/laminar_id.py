#!/usr/bin/env python3
"""R2 (resumed run): identify the parameters of the recorded laminar TABLE certificates.

results/P06/synth/r2/laminar_table_cert_n{5,6,7}.json store only certificate hashes.  The
greedy of laminar_match.py is deterministic, so rebuilding the table for a candidate
(predicate, offsets, Kend) and re-writing the Python-format certificate with the same name and
metadata reproduces the hash exactly iff the parameters are the ones used.
Result (2026-09-26): pred (d1,d2,eps2) = (1,1,0), offsets (x,y,z) = (-1,-1,-2), Kend = n-2
reproduces the n = 5 and n = 6 hashes; the other candidates do not.
Usage: python3 laminar_id.py            (writes temporary certificates to $R2_SCRATCH or /tmp)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
from p06 import gogmagog as gm  # noqa: E402  (read-only use)
import f1  # noqa: E402
import laminar_match as L  # noqa: E402

TARGET = {5: "de805717f3e05d0898dca2f85cf6d8b459e28ce31f8154d08f3f8d9c106e20b1",
          6: "91f2549fc2d61a5b3e3f08d08d21443600000e9c2560329e56775773057a7b34"}
CANDS = [((1, 1, 0), (-1, -1, -2), -2), ((1, 1, 1), (-1, -1, -2), -2),
         ((1, 1, -1), (-2, -2, -2), -2), ((0, 0, 0), (-1, -2, -2), -1)]


def main():
    scr = os.environ.get("R2_SCRATCH", "/tmp")
    for n in (5, 6):
        for pred, offs, dk in CANDS:
            phi, fail = L.build(n, *pred, offs, dk)
            if phi is None:
                print(n, pred, offs, dk, "greedy fails")
                continue
            pairs = [(f1.f1_to_gog(phi[f1.magog_to_f1(c)], n, 3), c) for c in gm.iter_magog_trapezoids(n, 3)]
            path = os.path.join(scr, f"laminar_id_n{n}.jsonl")
            info = gm.write_certificate(path, n, 3, pairs, f"laminar_table_TABLE_ONLY_n{n}",
                                        {"source": "src/p06/synth/r2"})
            os.remove(path)
            print(n, pred, offs, dk, "MATCH" if info["sha256"] == TARGET[n] else "no match", info["sha256"][:16])


if __name__ == "__main__":
    main()
