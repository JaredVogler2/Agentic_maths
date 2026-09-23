#!/usr/bin/env python3
"""Write 6 mutated certificates (one per line) that must all be REJECTED under
--min-modulus 3 --min-hits 2.  They are derived from the construct.py sweep stream.
usage: negative_controls.py SWEEP_17_100000.jsonl OUT.jsonl

For the three with n <= 2000 the rejection is also confirmed here by brute force (definition,
O(n * r)); the script exits 1 if any of them turns out to be a valid P05 cover.
Note: shifting n by +-1 is NOT a safe negative control: e.g. the construct.py cover for n = 1000
is also a valid cover of [1, 999], [1, 1001] and [1, 1002] (brute-force confirmed).
"""
import json
import sys


def valid_p05(n, C):
    if not C or min(m for _, m in C) < 3 or len({m for _, m in C}) != len(C):
        return False
    if any(sum((x - a) % m == 0 for a, m in C) != 1 for x in range(1, n + 1)):
        return False
    return all(sum((x - a) % m == 0 for x in range(1, n + 1)) >= 2 for a, m in C)


def main():
    src, out = sys.argv[1], sys.argv[2]
    want = {50000, 99999, 1000, 60, 77777, 20}
    got = {}
    with open(src) as fh:
        for i, line in enumerate(fh):
            n = 17 + i
            if n in want:
                got[n] = json.loads(line)
                assert got[n]["n"] == n
            if n > max(want):
                break
    muts = []
    d = got[50000]; d["classes"][0][0] += 1; muts.append(("residue of class 0 shifted by +1", d))
    d = got[99999]; d["classes"].pop(); muts.append(("last class dropped", d))
    d = got[1000]; d["classes"][5][1] += 3; muts.append(("modulus of class 5 increased by 3", d))
    d = got[60]; d["classes"].append(list(d["classes"][0])); muts.append(("class 0 duplicated", d))
    d = got[77777]; d["classes"][1][1] = d["classes"][2][1]; muts.append(("modulus of class 1 := modulus of class 2", d))
    d = got[20]; muts.append(("class (1, 2) added", {"n": 20, "classes": [[1, 2]] + d["classes"]}))
    bad = 0
    with open(out, "w") as fh:
        for what, d in muts:
            fh.write(json.dumps({"n": d["n"], "classes": d["classes"], "mutation": what}) + "\n")
            if d["n"] <= 2000:
                v = valid_p05(d["n"], [tuple(c) for c in d["classes"]])
                print(f"n={d['n']} {what}: brute-force valid={v}")
                bad += v
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
