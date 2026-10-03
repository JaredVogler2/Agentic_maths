#!/usr/bin/env python3
"""Check each claimed lower-bound instance (standard library only).
For every entry of CLAIMS: read the plain-text instance, validate it (complete strict lists), count stable matchings
by brute force over all n! perfect matchings with the blocking-pair definition (n <= 9) AND by the rotation-lattice
counter, and assert count == claimed > best published bound (OEIS A357271 + Ong et al. 2025 file, read 2026-10-03).
Also lists the stable matchings to a file next to the instance (one line per matching, man i -> woman, 1-indexed).
"""
import os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import smp
ROOT = os.path.dirname(HERE)

PUBLISHED = {6: 48, 7: 81, 8: 268, 9: 365, 10: 1000, 11: 1690, 12: 6472}
CLAIMS = [
    # (path, n, claimed count)
    ("findings/F03_order7-lower-bound/instance_n7_85.txt", 7, 85),
    ("findings/F03_order7-lower-bound/instance_n7_83_superseded.txt", 7, 83),
    ("findings/F04_order9-lower-bound/instance_n9.txt", 9, None),
]


def brute_list(MP, WP):
    """Independent brute force (re-implemented here, not smp.count_brute): returns all stable matchings."""
    n = len(MP)
    mrank = [[MP[m].index(w) for w in range(n)] for m in range(n)]
    wrank = [[WP[w].index(m) for m in range(n)] for w in range(n)]
    out = []
    for p in itertools.permutations(range(n)):
        inv = [0] * n
        for m in range(n):
            inv[p[m]] = m
        if all(not (mrank[m][w] < mrank[m][p[m]] and wrank[w][m] < wrank[w][inv[w]])
               for m in range(n) for w in range(n)):
            out.append(p)
    return out


fails = 0
checked = 0
for rel, n, claimed in CLAIMS:
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print(f"MISSING {rel}"); fails += 1; continue
    MP, WP = smp.read_instance(path)
    assert len(MP) == n
    L = brute_list(MP, WP)
    cl = smp.count_lattice(MP, WP)
    if claimed is None:
        claimed = int(open(path).readline().split("=")[-1].split()[0])
    ok = len(L) == cl == claimed and claimed > PUBLISHED[n]
    checked += 1
    fails += not ok
    with open(path.replace(".txt", "_stable_matchings.txt"), "w") as f:
        for p in L:
            f.write(" ".join(str(w + 1) for w in p) + "\n")
    print(f"{rel}: n={n} brute(all {sum(1 for _ in itertools.permutations(range(n)))} matchings)={len(L)} "
          f"lattice={cl} claimed={claimed} published_best={PUBLISHED[n]} -> {'OK' if ok else 'FAIL'}")
print(f"checked {checked} claims, {fails} failures")
sys.exit(1 if fails else 0)
