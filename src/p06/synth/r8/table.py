#!/usr/bin/env python3
"""P06 / R8: run a grid of synthesis configurations, one subprocess per configuration (hard
timeout), appending one JSON record per configuration to a JSONL file (resumable).

Usage: python3 table.py GRID.json OUT.jsonl [--timeout S]
GRID.json: list of configurations (runs.py format) each with a unique "id".
The record keeps: id, cfg, status (SAT / UNSAT / TIMEOUT / ERROR), solve time, iterations, sizes,
key predicates, held-out results, inverse results.  The frozen spec of every SAT solution is kept
in OUT.specs.jsonl.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    grid = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    timeout = 1800
    if "--timeout" in sys.argv:
        timeout = int(sys.argv[sys.argv.index("--timeout") + 1])
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            if line.strip():
                done.add(json.loads(line)["id"])
    specp = outp.replace(".jsonl", "") + ".specs.jsonl"
    for cfg in grid:
        if cfg["id"] in done:
            continue
        tl = cfg.get("time_limit", timeout)
        with tempfile.TemporaryDirectory() as td:
            cf = os.path.join(td, "cfg.json")
            of = os.path.join(td, "out.json")
            lf = os.path.join(td, "log.txt")
            json.dump([cfg], open(cf, "w"))
            t0 = time.time()
            status = None
            try:
                with open(lf, "w") as lg:
                    subprocess.run([sys.executable, os.path.join(HERE, "runs.py"), cf, of], stdout=lg,
                                   stderr=subprocess.STDOUT, timeout=tl + 120, check=False)
            except subprocess.TimeoutExpired:
                status = "TIMEOUT(hard)"
            wall = time.time() - t0
            log_tail = open(lf).read().splitlines()[-12:] if os.path.exists(lf) else []
            if status is None and os.path.exists(of):
                recs = json.load(open(of))
                rec = recs[0] if recs else {"status": "ERROR"}
            else:
                rec = {"status": status or "ERROR"}
        rec_out = {"id": cfg["id"], "cfg": {k: v for k, v in cfg.items() if k != "preds"},
                   "status": rec.get("status"), "wall_s": round(wall, 1)}
        for key in ("time", "iters", "pairs_added", "nodes", "distinct_pv", "vars", "clauses", "encode_s",
                    "exc_bound", "table_cells", "key_preds", "train_ok", "heldout", "heldout_ok",
                    "agreement_with_bettinelli", "npreds", "nrules", "reason"):
            if key in rec:
                rec_out[key] = rec[key]
        if "inverse" in rec:
            inv = rec["inverse"]
            rec_out["inverse"] = {k: inv.get(k) for k in ("status", "time", "key_preds", "table_cells",
                                                          "heldout", "heldout_ok", "reason")}
        if rec_out["status"] in ("ERROR", "TIMEOUT(hard)"):
            rec_out["log_tail"] = log_tail
        with open(outp, "a") as f:
            f.write(json.dumps(rec_out) + "\n")
        if "spec" in rec:
            with open(specp, "a") as f:
                f.write(json.dumps({"id": cfg["id"], "spec": rec["spec"],
                                    "inverse_spec": rec.get("inverse", {}).get("spec")}) + "\n")
        print("%-40s %-8s %7.1fs %s" % (cfg["id"], rec_out["status"], wall,
                                        ("heldout_ok=%s" % rec_out.get("heldout_ok")) if rec_out["status"] == "SAT" else ""),
              flush=True)


if __name__ == "__main__":
    main()
