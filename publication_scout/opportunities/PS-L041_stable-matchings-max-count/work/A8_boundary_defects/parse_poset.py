#!/usr/bin/env python3
"""Parse `rp poset` output; man chains, per-man move counts, Hasse diagram (transitive reduction)."""
import subprocess, sys, re, os
RP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "A5_rotation_poset", "rp")
def poset(path):
    out = subprocess.run([RP, "poset", path], capture_output=True, text=True).stdout.splitlines()
    n, R, ideals = map(int, re.findall(r"\d+", out[0]))
    rots, pred = [], []
    for line in out[1:]:
        a, b = line.split("|")
        rots.append([tuple(int(x) - 1 for x in t) for t in re.findall(r"\(m(\d+) w(\d+)->w(\d+)\)", a)])
        pred.append([int(x) for x in b.split(":")[1].split()])
    return n, R, ideals, rots, pred
def closure(R, pred):
    down = [set() for _ in range(R)]
    for r in range(R):
        for q in pred[r]: down[r] |= down[q] | {q}
    return down
def hasse(R, pred):
    down = closure(R, pred)
    H = []
    for r in range(R):
        cov = [q for q in down[r] if not any(q in down[p] for p in down[r] if p != q)]
        H.append(sorted(cov))
    return H
if __name__ == "__main__":
    for p in sys.argv[1:]:
        n, R, I, rots, pred = poset(p)
        H = hasse(R, pred)
        print(f"== {p}: n={n} R={R} ideals={I}")
        moves = [[r for r in range(R) if any(m == x[0] for x in rots[r])] for m in range(n)]
        for m in range(n):
            print(f" man {m+1}: {len(moves[m])} moves, rotations {moves[m]}, partners", end=" ")
            seq = [x for r in moves[m] for x in rots[r] if x[0] == m]
            print([seq[0][1] + 1] + [x[2] + 1 for x in seq] if seq else "-")
        wm = [0]*n
        for r in range(R):
            for x in rots[r]: wm[x[1]] += 1
        print(" woman move counts", wm)
        print(" Hasse covers:", {r: H[r] for r in range(R)})
        print(" #Hasse edges", sum(map(len, H)), " minimal", [r for r in range(R) if not H[r]],
              " maximal", [r for r in range(R) if not any(r in H[s] for s in range(R))])
