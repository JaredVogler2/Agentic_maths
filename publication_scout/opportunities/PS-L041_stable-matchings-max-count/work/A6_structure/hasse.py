#!/usr/bin/env python3
"""Print the Hasse diagram of the rotation poset (from rp.c's explicit precedence, transitively reduced),
grouped by level, with each rotation's two men (all record posets have only 2-rotations)."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RP = os.path.join(HERE, "..", "A5_rotation_poset", "rp")
def poset(p):
    out = subprocess.run([RP, "poset", p], capture_output=True, text=True, check=True).stdout.splitlines()
    R = int(re.search(r"R=(\d+)", out[0]).group(1))
    pred, men = [], []
    for line in out[1:]:
        pred.append(set(int(x) for x in line.split("pred:")[1].split()))
        men.append(tuple(int(x) for x in re.findall(r"\(m(\d+) ", line)))
    down = []
    for r in range(R):
        d = set()
        for q in pred[r]: d |= down[q] | {q}
        down.append(d)
    cover = [sorted(q for q in down[r] if not any(q in down[s] for s in down[r])) for r in range(R)]
    h = []
    for r in range(R): h.append(1 + max([h[q] for q in cover[r]] or [0]))
    return R, men, cover, h, down
if __name__ == "__main__":
    for p in sys.argv[1:]:
        R, men, cover, h, down = poset(p)
        print("==", os.path.basename(p), "R", R)
        for L in range(1, max(h) + 1):
            print(f" L{L}: " + "  ".join(f"{r}{men[r]}<{cover[r]}" for r in range(R) if h[r] == L))
