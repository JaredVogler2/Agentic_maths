#!/usr/bin/env python3
"""T2-N01 (session 2): E1 sweep -- is there an odd IRDCS of length n containing the modulus q (q = 3 by default)?

For every n in the range and every residue r (1 <= r <= q, up to the reversal x -> n + 1 - x, which maps the class
(r, q) to (r', q) with r' = (n + 1 - r) mod q), the class (r, q) is forced and the odd model is handed to cadical
(--unsat configuration, hard time limit).  Classes that meet the forced class are removed before encoding (they could
not be used anyway).  UNSAT for all residues => no odd IRDCS of length n uses the modulus q (solver claim; no DRAT
proof is stored, so the label is EXPERIMENTAL / solver-verified, not a certificate).  One ledger line per run.

    python3 t2n01_e1_sweep.py 3 83 130 5
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t2n01_multi import attempt, LEDGER  # noqa: E402

q, lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
opts = sys.argv[5].split() if len(sys.argv) > 5 else ["--unsat"]
summary = {}
for n in range(lo, hi + 1):
    done = set()
    res = []
    for r in range(1, q + 1):
        rr = ((n + 1 - r) - 1) % q + 1
        if rr in done:
            continue
        done.add(r)
        classes, recs = attempt(n, ["odd"], 1, tl, 0, opts, label=f"E1 sweep q={q}", force=[(r, q)])
        rec = recs[-1]
        with open(LEDGER, "a") as f:
            f.write(json.dumps({"n": n, "families": ["odd"], "force": [[r, q]], "try_time": tl, "opts": " ".join(opts),
                                "method": "E1 sweep (t2n01_e1_sweep.py, cadical 1.7.3)", **rec,
                                "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
        res.append((r, rec["status"], rec["time"]))
        if classes is not None:
            path = os.path.join(HERE, "certs", "odd_smallmod", f"n{n:04d}_m{q}_r{r}.json")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            json.dump({"n": n, "classes": classes, "family": ["odd"], "forced": [r, q],
                       "found_by": "t2n01_e1_sweep.py"}, open(path, "w"))
            print("FOUND", path, flush=True)
    summary[n] = res
    print(n, res, flush=True)
