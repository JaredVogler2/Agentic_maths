#!/usr/bin/env python3
"""Budget-limited BFS over the 'sextuple flip graph'.

Nodes: rational Diophantine sextuples.  Two sextuples are adjacent if they share
a quintuple.  For every sextuple X in the queue and every sub-quintuple
Q' = X minus {w}, we search extensions z of Q' (extsearch.extensions_of_quintuple).
Each new z gives a new sextuple Q' u {z} and an 'almost septuple'
(Q'; w, z) satisfying 20 of 21 conditions; the 21st condition w z + 1 = square
would give a septuple.  All extensions of one quintuple are also tested pairwise,
and each new sextuple is tested against the regular extensions of its triples and
quadruples (a 7th element compatible with all six => septuple).

Every reported object is re-verified with BOTH verifiers before being written.

Usage: python3 flipbfs.py --budget 240 --B 2 --out OUT.json
"""

import argparse
import json
import sys
import time
from fractions import Fraction
from itertools import combinations

try:
    from .extsearch import extensions_of_quintuple, compatible
    from .regular import triple_ext, quad_ext
    from .verify_frac import check_tuple, parse_rational
    from . import verify_int
except ImportError:
    from extsearch import extensions_of_quintuple, compatible
    from regular import triple_ext, quad_ext
    from verify_frac import check_tuple, parse_rational
    import verify_int


def key(xs):
    return tuple(sorted(xs))


def s(x):
    return "%d/%d" % (x.numerator, x.denominator) if x.denominator != 1 else str(x.numerator)


def both_verify(xs):
    ok1, _ = check_tuple(list(xs))
    ok2, _ = verify_int.verify_strings([s(x) for x in xs])
    if ok1 != ok2:
        raise RuntimeError("VERIFIER DISAGREEMENT on %s" % [s(x) for x in xs])
    return ok1


def regular_seventh(sext):
    """Regular extensions of sub-triples/quadruples of a sextuple; return list of
    (z, n_compatible_with_sextuple)."""
    out = {}
    for T in combinations(sext, 3):
        for z in triple_ext(*T):
            if z != 0 and z not in sext:
                out[z] = None
    for U in combinations(sext, 4):
        if U[0] * U[1] * U[2] * U[3] != 1:
            for z in quad_ext(*U):
                if z != 0 and z not in sext:
                    out[z] = None
    return [(z, sum(compatible(z, e) for e in sext)) for z in out]


def run(seeds, budget, B, max_height_digits=400):
    t_end = time.time() + budget
    seen_sext = set()
    queue = []
    for sx in seeds:
        k = key(sx)
        if k not in seen_sext:
            seen_sext.add(k)
            queue.append(k)
    searched_quint = set()
    pool = set()
    almost = {}      # key(quintuple) -> set of extensions
    septuples = []
    best_regular = 0
    stats = {"points": 0, "quintuples_searched": 0, "sextuples_expanded": 0}
    qi = 0
    while qi < len(queue) and time.time() < t_end:
        sext = queue[qi]
        qi += 1
        stats["sextuples_expanded"] += 1
        pool.update(sext)
        for z, n in regular_seventh(sext):
            best_regular = max(best_regular, n)
            if n == 6 and both_verify(list(sext) + [z]):
                septuples.append([s(v) for v in list(sext) + [z]])
            if n == 5:  # z extends the sub-quintuple it is compatible with
                Qp = key([v for v in sext if compatible(z, v)])
                almost.setdefault(Qp, set()).add(z)
                nk = key(list(Qp) + [z])
                if nk not in seen_sext and both_verify(list(nk)):
                    seen_sext.add(nk)
                    queue.append(nk)
        for w in sext:
            Qp = key([v for v in sext if v != w])
            if Qp in searched_quint:
                almost.setdefault(Qp, set()).add(w)
                continue
            if time.time() > t_end:
                break
            searched_quint.add(Qp)
            stats["quintuples_searched"] += 1
            extra = [v for v in pool if v not in Qp and all(compatible(v, q) for q in Qp)]
            exts = extensions_of_quintuple(list(Qp), extra_known=extra, B=B,
                                           deadline=t_end, stats=stats)
            exts.add(w)
            almost.setdefault(Qp, set()).update(exts)
            for z in exts:
                nk = key(list(Qp) + [z])
                if nk not in seen_sext and max(len(str(v)) for v in nk) <= max_height_digits:
                    if both_verify(list(nk)):
                        seen_sext.add(nk)
                        queue.append(nk)
    # pairwise tests inside each quintuple's extension set
    n_pairs = 0
    for Qp, exts in almost.items():
        for z1, z2 in combinations(sorted(exts), 2):
            n_pairs += 1
            if compatible(z1, z2) and both_verify(list(Qp) + [z1, z2]):
                septuples.append([s(v) for v in list(Qp) + [z1, z2]])
    multi = {Qp: e for Qp, e in almost.items() if len(e) >= 2}
    stats.update({"sextuples_found": len(seen_sext), "quintuples_with_ge2_ext": len(multi),
                  "quintuples_with_ge3_ext": sum(1 for e in multi.values() if len(e) >= 3),
                  "pair_tests_21st_condition": n_pairs, "best_regular_7th_compat_of_6": best_regular,
                  "septuples": len(septuples)})
    return stats, seen_sext, multi, septuples


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=float, default=120)
    ap.add_argument("--B", type=int, default=2)
    ap.add_argument("--seeds", default=__file__.rsplit("/", 1)[0] + "/seeds.json")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    d = json.load(open(a.seeds))
    seeds = []
    for sx in d.get("sextuples", []):
        seeds.append([parse_rational(t) for t in sx["elems"]])
    for aa in d.get("almost_septuples", []):
        Q = [parse_rational(t) for t in aa["quintuple"]]
        for z in aa["extensions"]:
            seeds.append(Q + [parse_rational(z)])
    t0, c0 = time.time(), time.process_time()
    stats, sexts, multi, septs = run(seeds, a.budget, a.B)
    stats["wall_s"] = round(time.time() - t0, 1)
    stats["cpu_s"] = round(time.process_time() - c0, 1)
    stats["B"] = a.B
    print(json.dumps(stats, indent=1))
    if a.out:
        with open(a.out, "w") as fh:
            json.dump({"stats": stats,
                       "sextuples": sorted([[s(v) for v in k] for k in sexts]),
                       "almost_septuples": [{"quintuple": [s(v) for v in Qp],
                                             "extensions": [s(z) for z in sorted(e)]}
                                            for Qp, e in sorted(multi.items())],
                       "septuples": septs}, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
