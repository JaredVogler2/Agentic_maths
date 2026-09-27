#!/usr/bin/env python3
"""Driver for bb_exact.prove with a progress line every 300 s; writes bb_N###_M###.json.gz on success.
Usage: bb_progress.py N M   (run from this directory)."""
import sys, threading, time, json, gzip
sys.path.insert(0, '.')
sys.setrecursionlimit(100000)
import bb_exact as b
n, M = int(sys.argv[1]), int(sys.argv[2])
st = {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
t0 = time.time()
def rep():
    while True:
        time.sleep(300); print(round(time.time()-t0), st, flush=True)
threading.Thread(target=rep, daemon=True).start()
try:
    tree = b.prove(n, M, stats=st)
    ok = b.check(n, M, tree)
    print("DONE", n, M, st, "check", ok, round(time.time()-t0), flush=True)
    with gzip.open(f"bb_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
        json.dump({"n": n, "M": M, "stats": st, "tree": tree}, f)
except RuntimeError as e:
    print("COVER", e, flush=True)
