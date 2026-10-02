#!/usr/bin/env python3
"""Parallel, checkpointed driver for the bb_exact.py non-existence search.

Same branching and leaves as bb_exact.prove (and bb_progress.prove).  The tree is expanded breadth-first to depth D;
every frontier node becomes an independent task, solved by bb_progress.prove in a worker process and written to
bb_par_N###_M###/task_#####.json.gz as soon as it finishes, so a restart skips finished tasks.  A progress line
"done/total" is printed after every task.  If a task reaches a cover it is written to certs/ (after
least_length.check) and the run stops.  When all tasks are done the full tree is assembled, re-checked with
bb_exact.check in exact arithmetic, and written to bb_N###_M###.json.gz (the format of bb_progress.py).

Usage: bb_parallel.py N M [DEPTH=2] [WORKERS=3]   (run from this directory)
"""
import gzip, json, sys, time
from multiprocessing import Pool
from pathlib import Path
import bb_exact as b
import bb_progress as bp
from least_length import check as check_cover
HERE = Path(__file__).resolve().parent


def expand(n, M, covered, used, fixes, depth, stats, tasks):
    """Like prove, but stop at the given depth and record a task placeholder instead."""
    if depth == 0:
        tasks.append((covered, used, fixes))
        return {"task": len(tasks) - 1}
    stats["nodes"] += 1
    pts = [x for x in range(1, n + 1) if x not in covered]
    if not pts:
        raise bp.Cover(list(fixes))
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
        children.append({"fix": [a, m], "node": expand(n, M, newc, used | {m}, fixes + ((a, m),), depth - 1,
                                                        stats, tasks)})
    return {"branch_point": x0, "children": children}


def solve(args):
    i, n, M, covered, used, fixes, outdir = args
    f = outdir / f"task_{i:05d}.json.gz"
    if f.exists():
        return i, "cached", None
    sys.setrecursionlimit(100000)
    st = {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
    t0 = time.time()
    try:
        tree = bp.prove(n, M, covered, used, fixes, st)
    except bp.Cover as c:
        return i, "cover", c.args[0]
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt") as g:
        json.dump({"stats": st, "seconds": round(time.time() - t0), "tree": tree}, g)
    tmp.rename(f)
    return i, "done", st


def fill(tree, sub):
    if "task" in tree:
        return sub[tree["task"]]
    if "children" in tree:
        for c in tree["children"]:
            c["node"] = fill(c["node"], sub)
    return tree


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    D = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    outdir = HERE / f"bb_par_N{n:03d}_M{M:03d}"
    outdir.mkdir(exist_ok=True)
    t0 = time.time()
    st = {"nodes": 0, "lp_leaves": 0, "empty_leaves": 0}
    tasks = []
    try:
        top = expand(n, M, frozenset(), frozenset(), (), D, st, tasks)
    except bp.Cover as c:
        sol = c.args[0]
        check_cover(n, sol, M)
        print("COVER (in the top levels)", sol, flush=True)
        sys.exit(0)
    print(f"top levels: {st}, {len(tasks)} tasks", flush=True)
    args = [(i, n, M, cv, us, fx, outdir) for i, (cv, us, fx) in enumerate(tasks)]
    done = 0
    with Pool(W) as pool:
        for i, kind, res in pool.imap_unordered(solve, args):
            if kind == "cover":
                check_cover(n, res, M)
                (HERE / "certs" / f"M{M:03d}_n{n}.json").write_text(json.dumps(
                    {"n": n, "min_modulus": M, "classes": sorted(res, key=lambda x: x[1])}) + "\n")
                print("COVER", n, M, "task", i, round(time.time() - t0), flush=True)
                pool.terminate()
                sys.exit(0)
            done += 1
            print(f"{done}/{len(tasks)} task {i} {kind} {res} {round(time.time() - t0)}s", flush=True)
    sub = {}
    for i in range(len(tasks)):
        d = json.load(gzip.open(outdir / f"task_{i:05d}.json.gz", "rt"))
        sub[i] = d["tree"]
        for k in st:
            st[k] += d["stats"][k]
    tree = fill(top, sub)
    ok = b.check(n, M, tree)
    print("DONE", n, M, st, "exact re-check:", ok, round(time.time() - t0), flush=True)
    with gzip.open(HERE / f"bb_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
        json.dump({"n": n, "M": M, "stats": st, "exact_recheck": ok, "tree": tree}, f)
