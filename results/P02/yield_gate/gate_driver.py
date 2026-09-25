#!/usr/bin/env python3
"""P02 yield gate driver (resumable across VM restarts).

Runs the gate's CPU-heavy steps with wall-clock budgets that survive a restart:

  phase 1 (in parallel): generator dkms (run dkms_fast, extended), generator order3 (run order3, extended)
  phase 2 (in parallel): the miner (search `main`, --resume, all seed files) and generator gibbs
                         (new run gibbs_irr, --quad-mode coset_irregular)

At most two children run at a time, each under `nice -n 5`.  The wall time each step has used is
written to progress.json every 10 s, so after a VM restart the same command
    nohup python3 results/P02/yield_gate/gate_driver.py >> results/P02/yield_gate/logs/driver.log 2>&1 &
relaunches every unfinished step with its remaining budget (generators and the miner resume from
their own checkpoints).  Exit status 2 of any child (SEPTUPLE CANDIDATE) stops the driver: the
other child of the phase is sent SIGTERM (it checkpoints and stops) and progress.json records it.

The light steps (clique search, audits, verification, report) are run afterwards by hand.
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
GATE = REPO / "results" / "P02" / "yield_gate"
PROG = GATE / "progress.json"
LOGS = GATE / "logs"
PY = sys.executable
NICE = ["nice", "-n", "5"]
MIN_REMAINING = 20.0
MAX_ATTEMPTS = 3


def gen_cmd(*args):
    def f(rem):
        return NICE + [PY, "-u", "-m", "src.p02.generators", "run"] + list(args) + [
            "--budget-seconds", "%.0f" % rem, "--unit-timeout", "120"]
    return f


def miner_cmd(rem):
    return NICE + [PY, "-u", "-m", "src.p02.miner", "--search-id", "main", "--resume",
                   "--seeds", "results/P02/seeds", "results/P02/clique/new_sextuples.jsonl",
                   "--budget-seconds", "%.0f" % rem]


STEPS = [
    ("gen_dkms_fast", 1, 600.0, gen_cmd("dkms", "--name", "dkms_fast", "--max-effort", "1", "--no-isogeny-search")),
    ("gen_order3", 1, 600.0, gen_cmd("order3")),
    ("miner_main", 2, 2700.0, miner_cmd),
    ("gen_gibbs_irr", 2, 600.0, gen_cmd("gibbs", "--name", "gibbs_irr", "--quad-mode", "coset_irregular")),
]


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def load():
    if PROG.exists():
        return json.loads(PROG.read_text())
    return {"created_utc": utc(), "steps": {}, "septuple": None}


def save(p):
    tmp = PROG.with_suffix(".tmp")
    tmp.write_text(json.dumps(p, indent=1, sort_keys=True))
    with open(tmp, "rb+") as fh:
        os.fsync(fh.fileno())
    os.replace(tmp, PROG)


def log(msg):
    print("[gate %s] %s" % (utc(), msg), flush=True)


def main():
    os.chdir(REPO)
    LOGS.mkdir(parents=True, exist_ok=True)
    p = load()
    p.setdefault("driver_starts", []).append(utc())
    save(p)
    if p.get("septuple"):
        log("a SEPTUPLE CANDIDATE was recorded earlier: %s; not continuing" % p["septuple"])
        return 2
    for phase in (1, 2):
        running = {}   # name -> (Popen, t0, used_before, logfile)
        while True:
            # launch every unfinished step of this phase that is not running
            for name, ph, budget, cmd in STEPS:
                if ph != phase or name in running:
                    continue
                st = p["steps"].setdefault(name, {"budget": budget, "used": 0.0, "done": False,
                                                  "attempts": [], "failures": 0})
                if st["done"]:
                    continue
                rem = budget - st["used"]
                if rem < MIN_REMAINING:
                    st["done"] = True
                    st["done_reason"] = "budget used (%.0f s left)" % rem
                    save(p)
                    continue
                if st["failures"] >= MAX_ATTEMPTS:
                    st["done"] = True
                    st["done_reason"] = "gave up after %d failures" % st["failures"]
                    save(p)
                    continue
                argv = cmd(rem)
                lf = LOGS / ("%s_%s.log" % (name, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())))
                fh = open(lf, "ab")
                proc = subprocess.Popen(argv, stdout=fh, stderr=subprocess.STDOUT, cwd=str(REPO))
                fh.close()
                st["attempts"].append({"start_utc": utc(), "argv": argv, "log": str(lf.relative_to(REPO)),
                                       "pid": proc.pid, "budget_given": rem})
                running[name] = (proc, time.time(), st["used"], lf)
                save(p)
                log("started %s (pid %d, budget %.0f s): %s" % (name, proc.pid, rem, " ".join(argv)))
            if not running:
                break
            time.sleep(10)
            for name in list(running):
                proc, t0, before, lf = running[name]
                st = p["steps"][name]
                st["used"] = before + (time.time() - t0)
                rc = proc.poll()
                if rc is None:
                    continue
                del running[name]
                at = st["attempts"][-1]
                at["end_utc"] = utc()
                at["rc"] = rc
                at["wall"] = round(time.time() - t0, 1)
                log("%s exited with status %d after %.0f s" % (name, rc, at["wall"]))
                if rc == 2:
                    p["septuple"] = {"step": name, "utc": utc(), "log": str(lf.relative_to(REPO))}
                    st["done"] = True
                    st["done_reason"] = "SEPTUPLE CANDIDATE (exit 2)"
                    save(p)
                    for other, (op, _, _, _) in running.items():
                        log("SEPTUPLE CANDIDATE: stopping %s (SIGTERM)" % other)
                        op.send_signal(signal.SIGTERM)
                    for other, (op, _, _, _) in running.items():
                        op.wait()
                    log("SEPTUPLE CANDIDATE from %s: see results/P02/candidates/" % name)
                    return 2
                if rc == 0:
                    st["done"] = True
                    st["done_reason"] = "exit 0"
                else:
                    st["failures"] += 1
                    time.sleep(5)
            save(p)
    p["finished_utc"] = utc()
    save(p)
    log("all phases finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
