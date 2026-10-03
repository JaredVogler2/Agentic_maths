#!/usr/bin/env python3
"""2026-10-03 (red-team L041-defects item 2): list run files in runs/ whose (n, tag, seed) has no line in
ALL_RUNS.log, and print a log line for each, reconstructed from the file itself (L = number of rotation lines,
best = the '# ideals' trailer written by sa/sa3 at the last improvement). Run parameters (iters, T0, T1, P3,
freeze window) are NOT recoverable from the files and are marked '?'. Usage: python3 regen_missing_log.py [--append]"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
logp = os.path.join(H, "ALL_RUNS.log")
log = open(logp).read().splitlines()
keys = set()
for l in log:
    m = re.match(r'n=(\d+) (\S+) .*seed (\d+):', l)
    if m: keys.add((m[1], m[2], m[3]))
out = []
for f in sorted(os.listdir(H)):
    m = re.match(r'n(\d+)_(\w+?)_(\d+)\.(s3|sch)$', f)
    if not m or (m[1], m[2], m[3]) in keys: continue
    lines = open(os.path.join(H, f)).read().split("\n")
    n, L = map(int, lines[0].split())
    rot = [x for x in lines[1:] if x.strip() and not x.startswith("#")]
    tr = [x for x in lines if x.startswith("# ideals")]
    assert len(rot) == L, f
    best = tr[-1].split()[-1] if tr else "?"
    k3 = sum(1 for x in rot if len(x.split()) == 3 and x.split()[2] != "-1")
    out.append(f"n={m[1]} {m[2]} P3=? seed {m[3]}: final best {best} L {L} [reconstructed from {f}; 3-rotations {k3}; iters/T0/T1/freeze unknown]")
PAT = r'n\d+_\w+?_\d+\.(s3|sch)$'
nfiles = sum(1 for f in os.listdir(H) if re.match(PAT, f))
print(f"run files checked: {nfiles}; log lines: {len(log)}; missing: {len(out)}")
for l in out: print(l)
if "--append" in sys.argv and out:
    with open(logp, "a") as fh:
        fh.write("# ---- appended 2026-10-03 by regen_missing_log.py (red-team item 2): runs absent from this log, "
                 "reconstructed from the run files' trailers; parameters not recoverable ----\n")
        for l in out: fh.write(l + "\n")
    print("appended", len(out))
