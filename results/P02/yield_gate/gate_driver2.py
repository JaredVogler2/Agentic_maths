#!/usr/bin/env python3
"""P02 yield gate driver, version 2 (resumable across VM restarts; continues gate_driver.py's progress.json).

Attempt 1 of the gate (gate_driver.py, 2026-09-25 10:30 UTC) finished the dkms_fast and order3 generator
steps and was killed by a VM restart about 190 s into phase 2 (miner `main`, generator gibbs_irr).
This driver continues from the same progress.json:

  * at most MAX_RUNNING (2) children at a time, each under `nice -n 5`, started in STEPS order;
  * every step has a wall-clock budget; the wall time each step has used is saved every 10 s, so after a
    VM restart the same command relaunches every unfinished step with its remaining budget (the miner and
    the generators resume from their own checkpoints);
  * miner_typeab (the targeted search) waits for its seed file and for a free slot;
  * clique (the global clique search) runs once, after every other step is done and nothing else runs;
  * CPU: /proc/<pid>/stat is sampled every 10 s (utime+stime+cutime+cstime; the only figure for a child
    killed by a restart), and the exact rusage from wait4() is recorded when a child exits;
  * the 1-minute load average is recorded every 60 s;
  * a child exit status 2 (SEPTUPLE CANDIDATE, miner/generators; K7 accepted, clique), or a
    SEPTUPLE_CANDIDATE_* file appearing in results/P02/candidates/, stops the driver: running children get
    SIGTERM (they checkpoint and stop), progress.json records it, and the driver exits 2.

Relaunch after a restart (from the repository root):
    nohup python3 -u results/P02/yield_gate/gate_driver2.py >> results/P02/yield_gate/logs/driver.log 2>&1 &
"""
import calendar
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
R = REPO / "results" / "P02"
GATE = R / "yield_gate"
PROG = GATE / "progress.json"
LOGS = GATE / "logs"
CAND = R / "candidates"
PY = sys.executable
NICE = ["nice", "-n", "5"]
MIN_REMAINING = 20.0
MAX_ATTEMPTS = 3
MAX_RUNNING = 2
TYPEAB_SEEDS = "results/P02/yield_gate/seeds_typeab.jsonl"
TCK = os.sysconf("SC_CLK_TCK")


def gen_cmd(*args):
    def f(rem):
        return NICE + [PY, "-u", "-m", "src.p02.generators", "run"] + list(args) + [
            "--budget-seconds", "%.0f" % rem, "--unit-timeout", "120"]
    return f


def miner_main_cmd(rem):
    return NICE + [PY, "-u", "-m", "src.p02.miner", "--search-id", "main", "--resume",
                   "--seeds", "results/P02/seeds", "--budget-seconds", "%.0f" % rem]


TYPEAB_PARAMS = ["--no-known-seeds", "--r5", "600", "--r4", "480", "--growth", "2", "--max-level", "3"]


def miner_typeab_cmd(rem):
    exists = (R / "miner_state" / "typeab" / "state.sqlite").exists()
    return NICE + [PY, "-u", "-m", "src.p02.miner", "--search-id", "typeab"] + (["--resume"] if exists else []) + [
        "--seeds", TYPEAB_SEEDS] + TYPEAB_PARAMS + ["--budget-seconds", "%.0f" % rem]


def clique_cmd(rem):
    return NICE + [PY, "-u", "-m", "src.p02.clique"]


def ready_typeab(p):
    return (REPO / TYPEAB_SEEDS).exists() and (GATE / "seeds_typeab.READY").exists()


def ready_clique(p):
    return all(p["steps"].get(n, {}).get("done") for n, _, _, _ in STEPS if n != "clique")


# name, budget (s; None = run once to completion), argv builder, start condition
STEPS = [
    ("gen_dkms_fast", 600.0, gen_cmd("dkms", "--name", "dkms_fast", "--max-effort", "1", "--no-isogeny-search"), None),
    ("gen_order3", 600.0, gen_cmd("order3"), None),
    ("miner_main", 2700.0, miner_main_cmd, None),
    ("gen_gibbs_irr", 600.0, gen_cmd("gibbs", "--name", "gibbs_irr", "--quad-mode", "coset_irregular"), None),
    ("miner_typeab", 2100.0, miner_typeab_cmd, ready_typeab),
    ("clique", None, clique_cmd, ready_clique),
]
EXCLUSIVE = {"clique"}      # runs alone


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def boot_time():
    with open("/proc/stat") as fh:
        for line in fh:
            if line.startswith("btime "):
                return int(line.split()[1])
    return 0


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
    print("[gate2 %s] %s" % (utc(), msg), flush=True)


def proc_cpu(pid):
    try:
        with open("/proc/%d/stat" % pid) as fh:
            s = fh.read()
        rest = s[s.rindex(")") + 2:].split()
        ut, st, cut, cst = (int(rest[i]) for i in (11, 12, 13, 14))
        return (ut + st + cut + cst) / TCK
    except (OSError, ValueError, IndexError):
        return None


def septuple_files():
    if not CAND.exists():
        return []
    return sorted(q.name for q in CAND.glob("SEPTUPLE_CANDIDATE_*"))


def main():
    os.chdir(REPO)
    LOGS.mkdir(parents=True, exist_ok=True)
    p = load()
    p.setdefault("driver_starts", []).append(utc() + " (gate_driver2)")
    bt = boot_time()
    # attempts left without an exit status by an earlier driver: killed by a VM restart (or a driver crash)
    for name, st in p["steps"].items():
        for at in st.get("attempts", []):
            if "rc" not in at and "end_utc" not in at:
                at["rc"] = None
                at["end_utc"] = None
                started = calendar.timegm(time.strptime(at["start_utc"], "%Y-%m-%dT%H:%M:%SZ"))
                at["killed"] = "VM restart (boot %s)" % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(bt)) \
                    if started < bt else "driver lost the child (no exit status)"
    p["septuple_files_at_start"] = septuple_files()
    save(p)
    if p.get("septuple"):
        log("a SEPTUPLE CANDIDATE was recorded earlier: %s; not continuing" % p["septuple"])
        return 2
    running = {}     # name -> dict(proc, t0, before, lf)
    last_load = 0.0
    while True:
        # ---------------- launch
        for name, budget, cmd, cond in STEPS:
            if name in running:
                continue
            st = p["steps"].setdefault(name, {"budget": budget, "used": 0.0, "done": False,
                                              "attempts": [], "failures": 0})
            if st["done"]:
                continue
            if len(running) >= MAX_RUNNING:
                break
            if name in EXCLUSIVE and running:
                break
            if cond is not None and not cond(p):
                continue
            rem = (budget - st["used"]) if budget is not None else 0.0
            if budget is not None and rem < MIN_REMAINING:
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
                                   "pid": proc.pid, "budget_given": rem if budget is not None else None,
                                   "driver": "gate_driver2"})
            running[name] = {"proc": proc, "t0": time.time(), "before": st["used"], "lf": lf}
            save(p)
            log("started %s (pid %d, budget %s): %s" % (
                name, proc.pid, "%.0f s" % rem if budget is not None else "none", " ".join(argv)))
            if name in EXCLUSIVE:
                break
        if not running:
            if all(p["steps"].get(n, {}).get("done") for n, _, _, _ in STEPS):
                break
            # a step is waiting for its start condition
            time.sleep(10)
            continue
        time.sleep(10)
        # ---------------- monitor
        now = time.time()
        if now - last_load >= 60:
            last_load = now
            p.setdefault("load_samples", []).append([utc(), round(os.getloadavg()[0], 2), sorted(running)])
        sf = septuple_files()
        new_sf = [f for f in sf if f not in p.get("septuple_files_at_start", [])]
        for name in list(running):
            r = running[name]
            proc = r["proc"]
            st = p["steps"][name]
            at = st["attempts"][-1]
            st["used"] = r["before"] + (now - r["t0"])
            c = proc_cpu(proc.pid)
            if c is not None:
                at["cpu_sampled"] = round(c, 2)
                at["cpu_sampled_utc"] = utc()
            try:
                pid, status, ru = os.wait4(proc.pid, os.WNOHANG)
            except ChildProcessError:
                pid, status, ru = proc.pid, 0, None
            if pid == 0:
                continue
            rc = os.waitstatus_to_exitcode(status) if ru is not None else None
            proc.returncode = rc if rc is not None else -1
            del running[name]
            at["end_utc"] = utc()
            at["rc"] = rc
            at["wall"] = round(now - r["t0"], 1)
            if ru is not None:
                at["cpu_rusage"] = round(ru.ru_utime + ru.ru_stime, 2)
                at["maxrss_kb"] = ru.ru_maxrss
            log("%s exited with status %s after %.0f s (cpu %s s)" % (name, rc, at["wall"], at.get("cpu_rusage")))
            if rc == 2:
                p["septuple"] = {"step": name, "utc": utc(), "log": str(r["lf"].relative_to(REPO)),
                                 "files": septuple_files()}
                st["done"] = True
                st["done_reason"] = "SEPTUPLE CANDIDATE (exit 2)"
            elif rc == 0 or (name == "clique" and rc in (0, 1)):
                st["done"] = True
                st["done_reason"] = "exit %s" % rc
            else:
                st["failures"] += 1
        if new_sf and not p.get("septuple"):
            p["septuple"] = {"step": "file watch", "utc": utc(), "files": new_sf}
        save(p)
        if p.get("septuple"):
            for other, r in running.items():
                log("SEPTUPLE CANDIDATE: stopping %s (SIGTERM)" % other)
                r["proc"].send_signal(signal.SIGTERM)
            for other, r in running.items():
                r["proc"].wait()
                p["steps"][other]["attempts"][-1].update({"end_utc": utc(), "rc": r["proc"].returncode,
                                                          "stopped": "SIGTERM after SEPTUPLE CANDIDATE"})
            save(p)
            log("SEPTUPLE CANDIDATE: %s; see results/P02/candidates/" % p["septuple"])
            return 2
    p["finished_utc"] = utc()
    save(p)
    log("all steps finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
