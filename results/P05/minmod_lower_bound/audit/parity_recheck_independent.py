#!/usr/bin/env python3
"""Independent re-check of parity certificates parity_N###_M###.json (written without importing parity_cut.py).

Statement checked, from the literal definition.  An IRDCS of [1, n] with all moduli >= M is a set of residue classes
x = r (mod m), with pairwise distinct m in [M, n - 1], each meeting [1, n] in >= 2 points, partitioning [1, n].
Let S = number of classes meeting [1, n] in an odd number of points.  Since the class sizes sum to n, S = n (mod 2).
For weights w and sign s in {+1, -1}, put z_m = max(0, max over residues r of (sum of w over the class) + s*[odd]).
Every IRDCS gives  sum_x w(x) + s*S <= sum_m z_m.  The upper weights give S <= U, the lower weights give S >= L; the
certificate is valid when no integer in [max(L, 0), U] has the parity of n.
"""
import glob, json, sys
from fractions import Fraction
from pathlib import Path


def side(n, M, wmap, s):
    w = [Fraction(0)] * (n + 1)
    for k, v in wmap.items():
        w[int(k)] = Fraction(v)
    zsum = Fraction(0)
    for m in range(M, n):
        best = Fraction(0)
        for r in range(m):
            xs = [x for x in range(1, n + 1) if x % m == r]
            if len(xs) < 2:
                continue
            best = max(best, sum(w[x] for x in xs) + (s if len(xs) % 2 else 0))
        zsum += best
    total = sum(w[1:])
    return s * (zsum - total)   # s=+1: U = zsum - total;  s=-1: L = total - zsum


def main(files):
    bad = 0
    for f in files:
        d = json.load(open(f))
        n, M = d["n"], d["M"]
        assert sorted(map(int, d["upper"]["w"])) == list(range(1, n + 1))
        assert sorted(map(int, d["lower"]["w"])) == list(range(1, n + 1))
        U = side(n, M, d["upper"]["w"], 1)
        L = side(n, M, d["lower"]["w"], -1)
        lo = max(L, 0)
        ints = []
        k = int(lo) if lo == int(lo) else int(lo) + 1
        while k <= U:
            ints.append(k)
            k += 1
        ok = not any(k % 2 == n % 2 for k in ints)
        bad += not ok
        print(Path(f).name, n, M, f"L={float(L):.6f}", f"U={float(U):.6f}", "VALID" if ok else "INVALID")
    print(f"{len(files)} certificates, {bad} invalid")
    return bad


if __name__ == "__main__":
    fs = sys.argv[1:] or sorted(glob.glob(str(Path(__file__).resolve().parents[1] / "parity_N*_M*.json")))
    sys.exit(1 if main(fs) else 0)
