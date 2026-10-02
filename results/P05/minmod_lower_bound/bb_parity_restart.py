#!/usr/bin/env python3
"""Construction heuristic: bb_parity.py's branching with randomized child order and restarts.

Same node rule as bb_parity.prove (branch on the uncovered point with the fewest usable classes; close a node by an
exact parity certificate or an uncovered point with no class), but children are visited in a random order and each
attempt is abandoned after NODE_LIMIT nodes.  It proves nothing: it is used only to *find* covers at a parity
threshold.  A cover found is checked against the literal definition (least_length.check) and written to
certs/M###_n###_bbr.json; the verifiers re-check it independently.

Usage: bb_parity_restart.py N M TIME_LIMIT [NODE_LIMIT=2000] [SEED=1]
"""
import json, random, sys, time
from pathlib import Path
import bb_exact as b
import bb_parity as bp
from least_length import check as check_cover
HERE = Path(__file__).resolve().parent


class Abort(Exception):
    pass


def search(n, M, rng, limit, st, covered=frozenset(), used=frozenset(), fixes=()):
    st["nodes"] += 1
    if st["nodes"] > limit:
        raise Abort
    pts = [x for x in range(1, n + 1) if x not in covered]
    if not pts:
        raise bp.Cover(list(fixes))
    cls = b.usable(n, M, covered, used)
    cand = {x: [] for x in pts}
    for a, m in cls:
        for p in range(a, n + 1, m):
            cand[p].append((a, m))
    x0 = min(pts, key=lambda x: (len(cand[x]), rng.random()))
    if not cand[x0] or bp.leaf(n, pts, cls) is not None:
        return
    ch = cand[x0][:]
    rng.shuffle(ch)
    for a, m in ch:
        search(n, M, rng, limit, st, covered | frozenset(range(a, n + 1, m)), used | {m}, fixes + ((a, m),))


if __name__ == "__main__":
    sys.setrecursionlimit(100000)
    n, M, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else 2000
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    rng = random.Random(seed)
    t0 = time.time()
    tries = 0
    while time.time() - t0 < tl:
        tries += 1
        st = {"nodes": 0}
        try:
            search(n, M, rng, limit, st)
            print(json.dumps({"n": n, "M": M, "result": "attempt_exhausted", "try": tries}), flush=True)
        except Abort:
            continue
        except bp.Cover as c:
            sol = c.args[0]
            check_cover(n, sol, M)
            out = HERE / "certs" / f"M{M:03d}_n{n}_bbr.json"
            out.write_text(json.dumps({"n": n, "min_modulus": M, "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
            print(json.dumps({"n": n, "M": M, "result": "COVER", "try": tries, "seed": seed, "node_limit": limit,
                              "secs": round(time.time() - t0, 1), "cert": str(out.relative_to(HERE))}), flush=True)
            sys.exit(0)
    print(json.dumps({"n": n, "M": M, "result": "TIMEOUT", "tries": tries, "secs": round(time.time() - t0, 1)}), flush=True)
