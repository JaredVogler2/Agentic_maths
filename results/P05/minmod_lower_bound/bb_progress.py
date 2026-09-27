#!/usr/bin/env python3
"""Driver for the bb_exact.py search with a progress line every 300 s.

Same branching and leaves as bb_exact.prove, but the classes fixed along the current branch are tracked, so that if
the search reaches a node with every point covered the cover is written to certs/M###_n###.json (after
least_length.check).  If the search finishes, the tree is re-checked with bb_exact.check and written to
bb_N###_M###.json.gz.
Usage: bb_progress.py N M   (run from this directory)
"""
import sys, threading, time, json, gzip
from pathlib import Path
import bb_exact as b
from least_length import check as check_cover
HERE = Path(__file__).resolve().parent


class Cover(Exception):
    pass


def prove(n, M, covered=frozenset(), used=frozenset(), fixes=(), stats=None):
    stats["nodes"] += 1
    pts = [x for x in range(1, n + 1) if x not in covered]
    if not pts:
        raise Cover(list(fixes))
    cls = b.usable(n, M, covered, used)
    cand = {x: [] for x in pts}
    for a, m in cls:
        for p in range(a, n + 1, m):
            cand[p].append((a, m))
    x0 = min(pts, key=lambda x: len(cand[x]))
    if not cand[x0]:
        stats["empty_leaves"] += 1
        return {"leaf": "no_class_for_point", "point": x0}
    cert = b.leaf_certificate(n, pts, cls)
    if cert is not None:
        stats["lp_leaves"] += 1
        return {"leaf": "exact_lp_dual", "w": cert}
    children = []
    for a, m in cand[x0]:
        newc = covered | frozenset(range(a, n + 1, m))
        children.append({"fix": [a, m], "node": prove(n, M, newc, used | {m}, fixes + ((a, m),), stats)})
    return {"branch_point": x0, "children": children}


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    st = {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
    t0 = time.time()

    def rep():
        while True:
            time.sleep(300)
            print(round(time.time() - t0), st, flush=True)
    threading.Thread(target=rep, daemon=True).start()
    try:
        tree = prove(n, M, stats=st)
    except Cover as c:
        sol = c.args[0]
        check_cover(n, sol, M)
        (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
            {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda x: x[1])}) + "\n")
        print("COVER", n, M, st, round(time.time() - t0), flush=True)
        sys.exit(0)
    ok = b.check(n, M, tree)
    print("DONE", n, M, st, "exact re-check:", ok, round(time.time() - t0), flush=True)
    with gzip.open(HERE / f"bb_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
        json.dump({"n": n, "M": M, "stats": st, "exact_recheck": ok, "tree": tree}, f)
