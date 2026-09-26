#!/usr/bin/env python3
"""Run a sequence of hub-driver runs ("steps") one after the other, resumably, and log CPU.

    nice -n 5 python3 results/P02/hub/s2/lane.py LANE [--only RUN_ID ...] [--budget-scale X]

A lane is a fixed list of steps (STEPS below).  For each step, if results/P02/hub/runs/<run_id>/state.json
exists the driver is resumed (python3 -m src.p02.hub run --run-id ID --resume), otherwise the run is created
from the step's hub list and parameters.  After a VM restart, the same command continues where it stopped
(the driver repeats only the hub that was in flight).  The lane stops at a septuple candidate (driver exit 2)
and writes results/P02/hub/s2/SEPTUPLE_CANDIDATE_<run>.flag.  One heavy process at a time per lane (the
driver runs one hub process at a time).  CPU = getrusage(RUSAGE_CHILDREN) deltas (the driver and every hub
process, hubsieve and verifier it waited for), appended to results/P02/hub/s2/cpu_log.jsonl.
"""
import argparse
import datetime
import json
import os
import resource
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
S2 = REPO / "results" / "P02" / "hub" / "s2"
RUNS = REPO / "results" / "P02" / "hub" / "runs"

# (run_id, hub list, parameters, session budget seconds)
T0 = ["--height-cap", "12000", "--hub-seconds", "300", "--save-graph"]
STEPS = {
    "o4k":        ("s2_o4k",        "hubs_o4k.jsonl",      ["--height", "50000", "--hub-seconds", "600", "--save-graph"], 1500),
    "t0_n200k":   ("s2_t0_n200k",   "hubs_t0_n200k.jsonl", ["--points", "200000"] + T0, 1500),
    "t0_n150k":   ("s2_t0_n150k",   "hubs_t0_n150k.jsonl", ["--points", "150000"] + T0, 2000),
    "t0_n125k":   ("s2_t0_n125k",   "hubs_t0_n125k.jsonl", ["--points", "125000"] + T0, 1000),
    "t0_n100k":   ("s2_t0_n100k",   "hubs_t0_n100k.jsonl", ["--points", "100000"] + T0, 1500),
    "t0_n75k":    ("s2_t0_n75k",    "hubs_t0_n75k.jsonl",  ["--points", "75000"] + T0, 700),
    "t0_r3":      ("s2_t0_r3",      "hubs_t0_r3.jsonl",    ["--points", "400000", "--height-cap", "7000",
                                                            "--hub-seconds", "400", "--save-graph"], 700),
    "miner_r4":   ("s2_miner_r4",   "hubs_miner_r4.jsonl", ["--points", "100000", "--height-cap", "12000",
                                                            "--hub-seconds", "300", "--save-graph"], 700),
    "miner_r3":   ("s2_miner_r3",   "hubs_miner_r3x.jsonl", ["--points", "300000", "--height-cap", "5000",
                                                             "--hub-seconds", "300", "--save-graph"], 500),
    "p4r3":       ("s2_p4r3",       "hubs_p4r3.jsonl",     ["--points", "200000", "--height-cap", "2500",
                                                            "--hub-seconds", "300", "--save-graph"], 900),
    # second phase: the rank-1 order-4 triples, then the deepening of the most productive hubs
    # (lists written by make_deep2.py after the first phase)
    "o4k1":       ("s2_o4k1",       "hubs_o4k1.jsonl",     ["--height", "100000", "--hub-seconds", "600", "--save-graph"], 900),
    "deep2_r4":   ("s2_deep2_r4",   "hubs_deep2_r4.jsonl", ["--points", "300000", "--height-cap", "12000",
                                                            "--hub-seconds", "900", "--save-graph"], 1200),
    "deep2_r5":   ("s2_deep2_r5",   "hubs_deep2_r5.jsonl", ["--points", "500000", "--height-cap", "12000",
                                                            "--hub-seconds", "900", "--save-graph"], 1500),
    # phase 3b (2026-09-26): breadth with the budget left; corpus2 with the parameters of the first campaign's
    # corpus run (N = 5e4, cap 3000), no graph sidecars
    "corpus2":    ("s2_corpus2",    "hubs_corpus2.jsonl",  ["--points", "50000", "--height-cap", "3000",
                                                            "--hub-seconds", "300"], 900),
    # the two rank-2 order-4 triples that the order-4 workflow added to hubs_order4k.jsonl at 2026-09-26 00:48 UTC,
    # with the parameters of o4k
    "o4k2":       ("s2_o4k2",       "hubs_o4k2.jsonl",     ["--height", "50000", "--hub-seconds", "600", "--save-graph"], 900),
}
LANES = {
    "A": ["o4k", "t0_n200k", "t0_n150k", "miner_r4"],
    "B": ["t0_n75k", "t0_n100k", "t0_n125k", "t0_r3", "miner_r3", "p4r3"],
    "C": ["o4k1", "deep2_r4"],
    "D": ["deep2_r5"],
}


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def log(lane, msg):
    line = "%s [lane %s] %s" % (utc(), lane, msg)
    print(line, flush=True)
    with open(S2 / "lanes.log", "a") as fh:
        fh.write(line + "\n")


def run_step(lane, key, budget_scale=1.0):
    run_id, lst, params, budget = STEPS[key]
    budget = int(budget * budget_scale)
    state = RUNS / run_id / "state.json"
    base = [sys.executable, "-u", "-m", "src.p02.hub", "run", "--run-id", run_id]
    if state.exists():
        cmd = base + ["--resume", "--budget-seconds", str(budget)]
    else:
        cmd = base + ["--hubs", str((S2 / lst).relative_to(REPO))] + params + ["--budget-seconds", str(budget)]
    logf = S2 / "logs" / ("%s.log" % run_id)
    logf.parent.mkdir(parents=True, exist_ok=True)
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.time()
    log(lane, "step %s: %s" % (key, " ".join(cmd[2:])))
    with open(logf, "ab") as fh:
        code = subprocess.call(cmd, cwd=str(REPO), stdout=fh, stderr=subprocess.STDOUT)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    rec = {"utc_end": utc(), "lane": lane, "step": key, "run_id": run_id, "exit": code,
           "wall_s": round(time.time() - t0, 1), "cpu_user_s": round(r1.ru_utime - r0.ru_utime, 1),
           "cpu_sys_s": round(r1.ru_stime - r0.ru_stime, 1), "maxrss_kb": r1.ru_maxrss,
           "argv": cmd[2:], "loadavg": list(os.getloadavg())}
    with open(S2 / "cpu_log.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    log(lane, "step %s: exit %s, wall %.0f s, cpu %.0f s" % (key, code, rec["wall_s"],
                                                              rec["cpu_user_s"] + rec["cpu_sys_s"]))
    return code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lane")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--budget-scale", type=float, default=1.0)
    a = ap.parse_args()
    keys = a.only if a.only else LANES[a.lane]
    for key in keys:
        if (S2 / "STOP").exists():
            log(a.lane, "STOP file present: stopping before step %s" % key)
            return 0
        code = run_step(a.lane, key, a.budget_scale)
        if code == 2:
            (S2 / ("SEPTUPLE_CANDIDATE_%s.flag" % STEPS[key][0])).write_text(utc() + "\n")
            log(a.lane, "SEPTUPLE CANDIDATE in step %s: lane stops" % key)
            return 2
    log(a.lane, "lane done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
