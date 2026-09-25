#!/usr/bin/env python3
"""Samples the CPU time of the gate driver's children every 10 s (for the gate report).

For every attempt in progress.json with a live pid, reads /proc/<pid>/stat
(utime + stime + cutime + cstime, in clock ticks) and keeps the last value seen, so that the
CPU of a child is known to within one sampling interval after it exits.  Output:
results/P02/yield_gate/cpu_samples.json  {"<step>|<pid>|<start_utc>": {"cpu_s": ..., "last_utc": ...}}.
Stops when progress.json has finished_utc or septuple set and no sampled child is alive.
"""
import json
import os
import time
from pathlib import Path

GATE = Path(__file__).resolve().parent
PROG = GATE / "progress.json"
OUT = GATE / "cpu_samples.json"
TCK = os.sysconf("SC_CLK_TCK")


def cpu_of(pid):
    try:
        with open("/proc/%d/stat" % pid) as fh:
            s = fh.read()
        rest = s[s.rindex(")") + 2:].split()
        # fields after the comm: state(3) ... utime(14) stime(15) cutime(16) cstime(17)
        ut, st, cut, cst = (int(rest[i]) for i in (11, 12, 13, 14))
        with open("/proc/%d/cmdline" % pid, "rb") as fh:
            cmd = fh.read().replace(b"\0", b" ").decode(errors="replace")
        return (ut + st + cut + cst) / TCK, cmd
    except (OSError, ValueError, IndexError):
        return None, None


def main():
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    while True:
        try:
            p = json.loads(PROG.read_text())
        except (OSError, ValueError):
            time.sleep(10)
            continue
        alive = 0
        for name, st in p.get("steps", {}).items():
            for at in st.get("attempts", []):
                if "rc" in at:
                    continue
                pid = at["pid"]
                cpu, cmd = cpu_of(pid)
                if cpu is None or ("src.p02" not in cmd):
                    continue
                alive += 1
                data["%s|%d|%s" % (name, pid, at["start_utc"])] = {
                    "cpu_s": round(cpu, 2), "last_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=1, sort_keys=True))
        os.replace(tmp, OUT)
        if (p.get("finished_utc") or p.get("septuple")) and not alive:
            return 0
        time.sleep(10)


if __name__ == "__main__":
    main()
