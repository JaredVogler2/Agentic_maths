#!/usr/bin/env python3
"""bb_exact.py branching with parity-strengthened leaves (parity_cut.py).

Same exhaustive branching as bb_exact.prove: at each node, branch on the uncovered point with the fewest usable
classes, one child per class.  A node is closed when some uncovered point has no usable class, or when an exact
parity certificate for the residual instance (uncovered points P, usable classes) exists: rational weights giving
L <= S <= U for the number S of odd-size classes, with no integer of the parity of |P| in [L, U].  A plain LP-dual
leaf is the special case where U < L.  If the search reaches a node with every point covered, the cover is written to
certs/M###_n###.json (or
certs/M###_n###_bbpar.json if that file exists).  A finished tree is re-checked in exact arithmetic and written to bbpar_N###_M###.json.gz.

Usage: bb_parity.py N M            (progress line every 300 s)
       bb_parity.py --check FILE
"""
import gzip, json, os, random, sys, threading, time
from fractions import Fraction as Fr
from pathlib import Path
import bb_exact as b
import parity_cut as pc
from least_length import check as check_cover
HERE = Path(__file__).resolve().parent
# Optional: BBPAR_SEED=k shuffles the order in which children are explored (the tree stays exhaustive).
_SEED = os.environ.get("BBPAR_SEED")
_RNG = random.Random(int(_SEED)) if _SEED else None


class Cover(Exception):
    pass


def leaf(n, pts, cls):
    wu, U = pc.best_exact(n, pts, cls, 1)
    if U < 0 or (U < 1 and len(pts) % 2 == 1):
        return {"U": str(U), "wu": {str(x): str(v) for x, v in wu.items()}}
    wl, L = pc.best_exact(n, pts, cls, -1)
    if pc.excluded(len(pts), L, U):
        return {"U": str(U), "wu": {str(x): str(v) for x, v in wu.items()},
                "L": str(L), "wl": {str(x): str(v) for x, v in wl.items()}}
    return None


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
    cert = leaf(n, pts, cls)
    if cert is not None:
        stats["parity_leaves"] += 1
        return {"leaf": "parity", **cert}
    order = list(cand[x0])
    if _RNG:
        _RNG.shuffle(order)
    children = []
    for a, m in order:
        newc = covered | frozenset(range(a, n + 1, m))
        children.append({"fix": [a, m], "node": prove(n, M, newc, used | {m}, fixes + ((a, m),), stats)})
    return {"branch_point": x0, "children": children}


def check_leaf(n, pts, cls, t):
    """Exact check of a parity leaf; the lower certificate defaults to L = -infinity."""
    wu = {int(k): Fr(v) for k, v in t["wu"].items()}
    if set(wu) != set(pts):
        return False
    U = pc.bound(n, cls, wu, 1)
    if U != Fr(t["U"]):
        return False
    if "wl" not in t:
        return U < 0 or (U < 1 and len(pts) % 2 == 1)
    wl = {int(k): Fr(v) for k, v in t["wl"].items()}
    if set(wl) != set(pts):
        return False
    L = pc.bound(n, cls, wl, -1)
    return L == Fr(t["L"]) and pc.excluded(len(pts), L, U)


def check(n, M, tree, covered=frozenset(), used=frozenset()):
    pts = [x for x in range(1, n + 1) if x not in covered]
    cls = b.usable(n, M, covered, used)
    if "leaf" in tree:
        if tree["leaf"] == "no_class_for_point":
            x = tree["point"]
            return x in pts and not any((x - a) % m == 0 and x >= a for a, m in cls)
        return tree["leaf"] == "parity" and check_leaf(n, pts, cls, tree)
    x0 = tree["branch_point"]
    if x0 not in pts:
        return False
    need = sorted((a, m) for a, m in cls if x0 >= a and (x0 - a) % m == 0)
    got = sorted(tuple(c["fix"]) for c in tree["children"])
    if need != got:
        return False
    return all(check(n, M, c["node"], covered | frozenset(range(c["fix"][0], n + 1, c["fix"][1])),
                     used | {c["fix"][1]}) for c in tree["children"])


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    if sys.argv[1] == "--check":
        f = sys.argv[2]
        d = json.load(gzip.open(f, "rt") if f.endswith(".gz") else open(f))
        print(d["n"], d["M"], d["stats"], "exact re-check:", check(d["n"], d["M"], d["tree"]))
        sys.exit(0)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    st = {"nodes": 0, "parity_leaves": 0, "empty_leaves": 0}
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
        out = HERE / "certs" / f"M{M:03d}_n{n}.json"
        if out.exists():
            out = out.with_name(f"M{M:03d}_n{n}_bbpar.json")
        out.write_text(json.dumps(
            {"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda x: x[1])}) + "\n")
        print("COVER", n, M, st, round(time.time() - t0), flush=True)
        sys.exit(0)
    ok = check(n, M, tree)
    print("DONE", n, M, st, "exact re-check:", ok, round(time.time() - t0), flush=True)
    with gzip.open(HERE / f"bbpar_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
        json.dump({"n": n, "M": M, "stats": st, "exact_recheck": ok, "tree": tree}, f)
