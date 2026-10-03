#!/usr/bin/env python3
"""Test whether an instance's rotation poset is isomorphic to the helix poset H(R; a, b) (t covers t-a, t-b), by
backtracking over labellings t -> rotation that match the Hasse diagram exactly. Prints the labelling (helix
position, the two men of the rotation, the women they move between)."""
import os, sys, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hasse import poset
RP = os.path.join(HERE, "..", "A5_rotation_poset", "rp")

def iso(cover, R, a, b):
    covers = [frozenset(c) for c in cover]
    phi = [None] * R; used = set()
    def rec(t):
        if t == R: return True
        want = frozenset(phi[s] for s in (t - a, t - b) if s >= 0)
        for x in range(R):
            if x not in used and covers[x] == want:
                phi[t] = x; used.add(x)
                if rec(t + 1): return True
                used.discard(x)
        return False
    return list(phi) if rec(0) else None

if __name__ == "__main__":
    p, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    R, men, cover, h, down = poset(p)
    phi = iso(cover, R, a, b)
    print(os.path.basename(p), f"R={R} isomorphic to H({R};{a},{b}):", phi is not None)
    if phi:
        out = subprocess.run([RP, "poset", p], capture_output=True, text=True, check=True).stdout.splitlines()[1:]
        for t, x in enumerate(phi):
            print(f"  t={t:2d} rot {x:2d}: {out[x].split(':',1)[1].split('|')[0].strip()}")
