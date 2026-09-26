#!/usr/bin/env python3
"""Split the tail of a running driver run onto a second lane (VALIDATION.md, section 1).

    python3 results/P02/public/validation/lane_split.py write-tail --run pub_almost --n N --out TAIL.jsonl
        writes the last N pending hubs of <run> (in list order) as a hub list for a second driver run;
    python3 results/P02/public/validation/lane_split.py watch --run pub_almost --pid PID --tail TAIL.jsonl
        polls <run>/state.json twice a second; when the driver PID (a driver started by this
        validation) starts a hub of TAIL, sends it SIGTERM.  The driver then kills that hub
        process (started < 1 s earlier; it writes nothing before its end) and stops; the hub and
        the rest of the tail stay pending in <run> and are run by the second lane.
"""
import argparse
import json
import os
import signal
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RUNS = REPO / "results/P02/hub/runs"


def state(run):
    return json.loads((RUNS / run / "state.json").read_text())


def write_tail(a):
    st = state(a.run)
    pending = [h for h in st["hubs"] if st["status"].get(h["hub_id"], {}).get("status") != "done"]
    tail = pending[-a.n:]
    src = {}
    for line in open(REPO / st["hub_list"]):
        rec = json.loads(line)
        if "hub_id" in rec:
            src[rec["hub_id"]] = rec
    meta = {"type": "hub_list_meta", "created_utc": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()),
            "derived_from": st["hub_list"], "derived_from_sha256": st["hub_list_sha256"], "run": a.run,
            "rule": "the last %d pending hubs of run %s, in list order (second lane)" % (a.n, a.run),
            "pending_at_split": len(pending), "written": len(tail)}
    with open(a.out, "w") as fh:
        fh.write(json.dumps(meta) + "\n")
        for h in tail:
            fh.write(json.dumps(src[h["hub_id"]], separators=(",", ":")) + "\n")
    print("pending %d, tail %d written to %s (first %s)" % (len(pending), len(tail), a.out, tail[0]["hub_id"]))


def watch(a):
    tail = set()
    for line in open(a.tail):
        rec = json.loads(line)
        if "hub_id" in rec:
            tail.add(rec["hub_id"])
    while True:
        try:
            os.kill(a.pid, 0)
        except ProcessLookupError:
            print("driver %d has ended" % a.pid, flush=True)
            return
        try:
            run = state(a.run).get("running") or {}
        except (json.JSONDecodeError, FileNotFoundError):
            run = {}
        if run.get("hub_id") in tail:
            os.kill(a.pid, signal.SIGTERM)
            print("%s driver %d started tail hub %s: SIGTERM sent" % (time.strftime("%H:%M:%S"), a.pid, run["hub_id"]),
                  flush=True)
            return
        time.sleep(0.5)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write-tail")
    w.add_argument("--run", required=True)
    w.add_argument("--n", type=int, required=True)
    w.add_argument("--out", required=True)
    x = sub.add_parser("watch")
    x.add_argument("--run", required=True)
    x.add_argument("--pid", type=int, required=True)
    x.add_argument("--tail", required=True)
    a = ap.parse_args()
    (write_tail if a.cmd == "write-tail" else watch)(a)


if __name__ == "__main__":
    sys.exit(main())
