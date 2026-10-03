#!/usr/bin/env python3
"""Level profile of the rotation poset (elements by height) and the rank sizes of the stable-matching lattice
(number of ideals of each cardinality), via rp.c's poset output (cross-checked with poset_structure.py counts)."""
import os, re, subprocess, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.join(HERE, "..", "A5_rotation_poset", "rp")
for p in sys.argv[1:]:
    out = subprocess.run([RP, "poset", p], capture_output=True, text=True, check=True).stdout.splitlines()
    R = int(re.search(r"R=(\d+)", out[0]).group(1)); tot = int(re.search(r"ideals=(\d+)", out[0]).group(1))
    pred = []
    for line in out[1:]:
        pred.append([int(x) for x in line.split("pred:")[1].split()])
    h = []
    for r in range(R):
        h.append(1 + max([h[q] for q in pred[r]] or [0]))
    lev = collections.Counter(h)
    # rank sizes of the lattice by DP enumeration of ideals
    sizes = collections.Counter()
    def rec(i, I, k):
        while i < R and not all(q in I for q in pred[i]): i += 1
        if i >= R: sizes[k] += 1; return
        rec(i + 1, I, k); rec(i + 1, I | {i}, k + 1)
    rec(0, frozenset(), 0)
    assert sum(sizes.values()) == tot
    print(os.path.basename(p), "R", R, "ideals", tot, "levels", [lev[i] for i in sorted(lev)],
          "lattice ranks", [sizes[i] for i in range(R + 1)])
