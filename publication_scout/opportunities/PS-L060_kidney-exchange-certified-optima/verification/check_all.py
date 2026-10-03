#!/usr/bin/env python3
"""Run check_solution.check on every RESULT.json given, locating the instance by its 'instance' field in
--inst-dir (default /tmp/kep/inst). Fails if nothing was checked or anything failed."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_solution import check
d = "/tmp/kep/inst"; files = []
for a in sys.argv[1:]:
    if a.startswith("--inst-dir="): d = a.split("=", 1)[1]
    else: files.append(a)
n = bad = 0
for f in files:
    r = json.load(open(f))
    if "solution" not in r: continue
    e, tot, k = check(os.path.join(d, r["instance"]), r)
    n += 1
    if e: bad += 1; print("FAIL", f, e[:3])
print(f"checked {n} solutions from {len(files)} files, {bad} failed")
sys.exit(1 if n == 0 or bad else 0)
