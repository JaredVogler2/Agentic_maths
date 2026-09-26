#!/usr/bin/env python3
"""R2 probe 2: equidistribution of 3-row *global* conflict statistics.

Magog statistics that put more than MAXFRAC of their n = 6 mass on the positions 0, 1
(i.e. are decided in the first two columns) are discarded as degenerate.  A simultaneous first-conflict program on Magog(n,3) uses K_M = min(s1, s2) of two Magog
first-type scan statistics (scanstats.py family, mode 'first'); its inverse must recover
K_M on the Gog side by some scan, e.g. K_G = max(g1, g2) or min(g1, g2) of two Gog scan
statistics (any mode).  This probe lists all (K_M, K_G) pairs whose distributions agree for
n = 5, 6 up to one additive shift (the same for both n), then re-tests them at n = 7.
Usage: python3 scanstats2.py
"""
import itertools
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402
import scanstats as S1  # noqa: E402


def stat_matrix(objs, specs):
    return np.array([[S1.eval_stat(R, sp) for sp in specs] for R in objs], dtype=np.int16)


def sig(v):
    lo = int(v.min())
    cnt = np.bincount(v - lo)
    return lo, tuple(int(c) for c in cnt)


MAXFRAC = 0.5


def main():
    specs = list(S1.stat_specs(3))
    first = [t for t, sp in enumerate(specs) if sp[5] == 'first']
    ns = (5, 6)
    SM = {n: stat_matrix(list(f1.gen_f1(n, 3, 'M')), specs) for n in ns}
    SG = {n: stat_matrix(list(f1.gen_f1(n, 3, 'G')), specs) for n in ns}
    # Magog global stats: min of two distinct first-type stats (non-constant)
    msig = {}
    for a, b in itertools.combinations(first, 2):
        vals = [np.minimum(SM[n][:, a], SM[n][:, b]) for n in ns]
        if all(len(set(v.tolist())) <= 1 for v in vals):
            continue
        (l5, c5), (l6, c6) = sig(vals[0]), sig(vals[1])
        early = sum(cnt for v, cnt in enumerate(c6, start=l6) if v <= 1)
        if early > MAXFRAC * sum(c6):            # degenerate: decided in the first two columns
            continue
        msig.setdefault(c5, []).append((c6, ('min', a, b), l5, l6))
    print("Magog global stats:", sum(len(v) for v in msig.values()), "distinct n=5 signatures", len(msig), flush=True)
    hits = []
    nG = len(specs)
    for a in range(nG):
        for b in range(a, nG):
            for op in ('min', 'max'):
                f = np.minimum if op == 'min' else np.maximum
                v5 = f(SG[5][:, a], SG[5][:, b])
                (l5, c5) = sig(v5)
                lst = msig.get(c5)
                if not lst:
                    continue
                v6 = f(SG[6][:, a], SG[6][:, b])
                (l6, c6) = sig(v6)
                for m6, mstat, ml5, ml6 in lst:
                    if m6 == c6 and l6 - l5 == ml6 - ml5:      # same shift at both n
                        hits.append((mstat, (op, a, b), l5 - ml5))
    print("pairs matching at n=5,6:", len(hits), flush=True)
    # re-test at n = 7
    M7 = list(f1.gen_f1(7, 3, 'M'))
    G7 = list(f1.gen_f1(7, 3, 'G'))
    need = sorted(set([h[0][1] for h in hits] + [h[0][2] for h in hits] + [h[1][1] for h in hits] + [h[1][2] for h in hits]))
    col = {}
    for t in need:
        col[('M', t)] = np.array([S1.eval_stat(R, specs[t]) for R in M7], dtype=np.int16)
        col[('G', t)] = np.array([S1.eval_stat(R, specs[t]) for R in G7], dtype=np.int16)
    good = []
    for (mop, ma, mb), (gop, ga, gb), shift in hits:
        vm = np.minimum(col[('M', ma)], col[('M', mb)])
        f = np.minimum if gop == 'min' else np.maximum
        vg = f(col[('G', ga)], col[('G', gb)])
        if Counter((vm + shift).tolist()) == Counter(vg.tolist()):
            good.append(((mop, specs[ma], specs[mb]), (gop, specs[ga], specs[gb]), shift))
    print("still matching at n=7:", len(good))
    for g in good[:50]:
        print("  M", g[0], " <-> G", g[1], " shift", g[2])
    import json
    with open(os.path.join(os.environ.get("R2_OUT", "."), "scanstats2_matches.json"), "w") as f:
        json.dump({"maxfrac": MAXFRAC, "n56_matches": len(hits), "n7_matches": len(good),
                   "matches": [[list(map(str, g[0])), list(map(str, g[1])), g[2]] for g in good]}, f, indent=0)


if __name__ == "__main__":
    main()
