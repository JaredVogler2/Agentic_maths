#!/usr/bin/env python3
"""Direct CP-SAT search for an IRDCS of [1, n] with every modulus >= 4 (P05 side result).

Usage: python3 results/P05/minmod4/search_q4.py LO HI [TIME_LIMIT]
Writes certs/n####.json for every SAT n (checked by the literal definition) and appends a
line per n to search_log.jsonl. INFEASIBLE means CP-SAT proved non-existence (no certificate).
"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from src.p05.base_search import solve
from src.p05.families import definition_check

lo, hi = int(sys.argv[1]), int(sys.argv[2])
tl = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
for n in range(lo, hi + 1):
    out = HERE / "certs" / f"n{n:04d}.json"
    if out.exists():
        continue
    st, classes, secs, info = solve(n, lambda m: m >= 4, time_limit=tl, workers=1, seed=0)
    row = {"n": n, "status": st, "secs": round(secs, 2), "time_limit": tl, **info}
    if st == "SAT":
        ok, reasons = definition_check(n, [tuple(c) for c in classes])
        assert ok and min(m for _, m in classes) >= 4, (n, reasons)
        out.write_text(json.dumps({"n": n, "min_modulus": 4, "classes": classes}) + "\n")
        row["classes"] = len(classes)
    with open(HERE / "search_log.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
