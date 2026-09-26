#!/usr/bin/env python3
"""P06 / R8: run a grid of synthesis configurations, one subprocess per configuration (hard
timeout), appending one JSON record per configuration to a JSONL file (resumable).

Usage: python3 table.py GRID.json OUT.jsonl [--timeout S]
GRID.json: list of configurations (runs.py format) each with a unique "id".
Per configuration: log in results/P06/synth/r8/logs/<id>.log; improving solutions are checkpointed in
results/P06/synth/r8/ckpt/<id>.jsonl; after a hard timeout the best checkpointed solution is post-processed
(validation, held-out, inverse) by `runs.py --from-checkpoint`.
The record keeps: id, cfg, status (SAT / UNSAT / TIMEOUT / ERROR), solve time, iterations, sizes,
key predicates, exceptions, validation and held-out results, inverse results.  The frozen spec of every
SAT solution is kept in OUT.specs.jsonl.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
RES = os.path.join(ROOT, "results", "P06", "synth", "r8")


def main():
    grid = json.load(open(sys.argv[1]))
    outp = sys.argv[2]
    timeout = 1200
    if "--timeout" in sys.argv:
        timeout = int(sys.argv[sys.argv.index("--timeout") + 1])
    done = set()
    if os.path.exists(outp):
        for line in open(outp):
            if line.strip():
                done.add(json.loads(line)["id"])
    specp = outp.replace(".jsonl", "") + ".specs.jsonl"
    os.makedirs(os.path.join(RES, "logs"), exist_ok=True)
    os.makedirs(os.path.join(RES, "ckpt"), exist_ok=True)
    for cfg in grid:
        if cfg["id"] in done:
            continue
        cfg = dict(cfg)
        tl = cfg.get("time_limit", timeout)
        lf = os.path.join(RES, "logs", cfg["id"] + ".log")
        ck = os.path.join(RES, "ckpt", cfg["id"] + ".jsonl")
        if os.path.exists(ck):
            os.remove(ck)
        cfg["checkpoint"] = ck
        with tempfile.TemporaryDirectory() as td:
            cf = os.path.join(td, "cfg.json")
            of = os.path.join(td, "out.json")
            json.dump([cfg], open(cf, "w"))
            t0 = time.time()
            status = None
            try:
                with open(lf, "w") as lg:
                    subprocess.run([sys.executable, os.path.join(HERE, "runs.py"), cf, of], stdout=lg,
                                   stderr=subprocess.STDOUT, timeout=tl + 60, check=False)
            except subprocess.TimeoutExpired:
                status = "TIMEOUT(hard)"
                with open(lf, "a") as lg:
                    lg.write("HARD TIMEOUT after %.0fs; post-processing the best checkpointed solution\n" % (
                        time.time() - t0))
                    lg.flush()
                    try:
                        subprocess.run([sys.executable, os.path.join(HERE, "runs.py"), "--from-checkpoint", cf, ck,
                                        of], stdout=lg, stderr=subprocess.STDOUT, timeout=1800, check=False)
                    except subprocess.TimeoutExpired:
                        pass
            wall = time.time() - t0
            log_tail = open(lf).read().splitlines()[-12:] if os.path.exists(lf) else []
            if os.path.exists(of):
                recs = json.load(open(of))
                rec = recs[0] if recs else {"status": "ERROR"}
                if status and rec.get("status") == "SAT":
                    rec["status"] = "SAT(timeout-best)"
                elif status:
                    rec["status"] = status
            else:
                rec = {"status": status or "ERROR"}
        rec_out = {"id": cfg["id"], "cfg": {k: v for k, v in cfg.items() if k not in ("preds", "checkpoint")},
                   "status": rec.get("status"), "wall_s": round(wall, 1)}
        for key in ("time", "iters", "pairs_added", "seeded_pairs", "nodes", "distinct_pv", "vars", "clauses",
                    "encode_s", "exceptions", "exc_min_proved", "history", "table_cells", "key_preds", "train_ok",
                    "validation", "validation_ok", "heldout", "heldout_ok", "agreement_with_bettinelli", "npreds",
                    "nrules", "reason", "spec_sha256", "note"):
            if key in rec:
                rec_out[key] = rec[key]
        if "inverse" in rec:
            inv = rec["inverse"]
            rec_out["inverse"] = {k: inv.get(k) for k in ("status", "time", "key_preds", "table_cells", "exceptions",
                                                          "heldout", "heldout_ok", "reason", "spec_sha256", "cfg")}
        if rec_out["status"] in ("ERROR", "TIMEOUT(hard)"):
            rec_out["log_tail"] = log_tail
        with open(outp, "a") as f:
            f.write(json.dumps(rec_out) + "\n")
        if "spec" in rec:
            with open(specp, "a") as f:
                f.write(json.dumps({"id": cfg["id"], "spec": rec["spec"],
                                    "inverse_spec": rec.get("inverse", {}).get("spec")}) + "\n")
        print("%-40s %-18s %7.1fs %s" % (cfg["id"], rec_out["status"], wall,
                                         ("val=%s heldout_ok=%s inv=%s" % (
                                             rec_out.get("validation_ok"), rec_out.get("heldout_ok"),
                                             (rec_out.get("inverse") or {}).get("heldout_ok")))
                                         if str(rec_out["status"]).startswith("SAT") else ""),
              flush=True)


if __name__ == "__main__":
    main()
