#!/usr/bin/env python3
"""Least length L(M) with parity-strengthened LP exclusions (parity_cut.py) and bb_parity.py covers.

For each M, scan n upward from Theorem LB's bound.  At each n, try an exact parity certificate (this subsumes the
plain LP-dual certificate of lp_exact.py: when the LP is infeasible the certificate has U < L).  The first n with no
certificate is the "parity threshold"; there bb_parity.py searches for a cover with a time limit.  If it finds one,
L(M) = that n.  One JSON line per M in least_length_parity.jsonl; certificates of the n where the plain LP is
feasible but the parity certificate excludes n (integrality gaps) are written as parity_N###_M###.json.

Usage: least_length_parity.py M_LO M_HI BB_TIME_LIMIT
"""
import json, multiprocessing as mp, sys, time
from fractions import Fraction as Fr
from pathlib import Path
import parity_cut as pc
from verify_lb import first_unexcluded_n
HERE = Path(__file__).resolve().parent


def bb_worker(n, M, q):
    import bb_parity as bp
    sys.setrecursionlimit(100000)
    st = {"nodes": 0, "parity_leaves": 0, "empty_leaves": 0}
    try:
        bp.prove(n, M, stats=st)
        q.put(("EXCLUDED_BY_TREE", None, st))
    except bp.Cover as c:
        q.put(("COVER", c.args[0], st))


if __name__ == "__main__":
    lo, hi, tl = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    for M in range(lo, hi + 1):
        t0 = time.time()
        n = first_unexcluded_n(M)
        row = {"M": M, "theoremLB_excludes_n_below": n, "excluded": {}, "parity_gaps": []}
        while True:
            cls = pc.all_classes(n, M)
            pts = list(range(1, n + 1))
            wu, U = pc.best_exact(n, pts, cls, 1)
            wl, L = pc.best_exact(n, pts, cls, -1)
            if not pc.excluded(n, L, U):
                break
            row["excluded"][n] = [str(L), str(U)]
            if L <= U:   # the plain LP is (numerically) feasible here: a parity gap
                row["parity_gaps"].append(n)
                d = {"n": n, "M": M, "claim": f"no IRDCS of [1,{n}] has every modulus >= {M}",
                     "upper": {"U": str(U), "w": {str(x): str(v) for x, v in wu.items()}},
                     "lower": {"L": str(L), "w": {str(x): str(v) for x, v in wl.items()}}, "excluded": True}
                (HERE / f"parity_N{n:03d}_M{M:03d}.json").write_text(json.dumps(d) + "\n")
            n += 1
        row["parity_threshold"] = n
        row["L_U_at_threshold"] = [float(L), float(U)]
        q = mp.Queue()
        p = mp.Process(target=bb_worker, args=(n, M, q))
        p.start()
        p.join(tl)
        if p.is_alive():
            p.terminate()
            row["bb"] = "TIMEOUT"
        else:
            status, sol, st = q.get()
            row["bb"] = status
            row["bb_stats"] = st
            if sol:
                from least_length import check as check_cover
                check_cover(n, sol, M)
                out = HERE / "certs" / f"M{M:03d}_n{n}.json"
                if out.exists():
                    out = out.with_name(f"M{M:03d}_n{n}_bbpar.json")
                out.write_text(json.dumps({"n": n, "min_modulus": M,
                                           "classes": sorted(sol, key=lambda c: c[1])}) + "\n")
                row["cert"] = str(out.relative_to(HERE))
        row["least_length"] = n if row["bb"] == "COVER" else None
        row["4M-3"] = 4 * M - 3
        row["secs"] = round(time.time() - t0, 1)
        with open(HERE / "least_length_parity.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps({k: v for k, v in row.items() if k != "excluded"}), flush=True)
