#!/usr/bin/env python3
"""A3 extra: build covers from ONLY the regenerated (H) certificates with the clone's src/p05/construct.py
and dump them as JSONL for the external verifiers.  Family label: M3 for n >= 109 (build_P returns the
M3 recursion there) and N3 for the --family N3 dump; P otherwise.
Usage: dump_constructed.py BASE_DIR FAMILY LO HI OUT.jsonl"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a3/clone")
from pathlib import Path
from src.p05.construct import Construction, load_bases
base, fam, lo, hi, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
c = Construction(load_bases(Path(base), strict=True), prefer="base")
with open(out, "w") as fh:
    for n in range(lo, hi + 1):
        cov = c.build(n, fam)
        label = fam
        if fam == "P" and n >= 109:
            label = "M3"   # the proof's claim: for n >= 109 the built cover is an M3 cover
        fh.write(json.dumps({"n": n, "family": label, "classes": [list(x) for x in cov]}) + "\n")
