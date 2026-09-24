#!/usr/bin/env python3
"""Index check for a construct.py --range JSONL stream (independent of src/p05).

The verifiers check each line as a cover of ITS OWN n; this script checks that the stream holds
exactly one certificate for every n in [LO, HI], in order, with no "error" lines, and records
(as side statistics) how many covers have all moduli divisible by 3 (M3 shape), the minimum
modulus seen and the largest class count.
usage: index_check.py FILE LO HI
"""
import json
import sys


def main():
    path, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    expect = lo
    problems = []
    m3_shape = 0
    m3_shape_ns_non = []
    min_mod = None
    max_cls = (0, None)
    lines = 0
    with open(path) as fh:
        for line in fh:
            if not line.strip():
                problems.append(f"blank line after n={expect - 1}")
                continue
            lines += 1
            d = json.loads(line)
            if "error" in d or "classes" not in d:
                problems.append(f"error line: {line[:200]}")
                expect += 1
                continue
            if d["n"] != expect:
                problems.append(f"line {lines}: n={d['n']} expected {expect}")
                if len(problems) > 20:
                    break
            expect = d["n"] + 1
            mods = [c[1] for c in d["classes"]]
            mm = min(mods)
            min_mod = mm if min_mod is None else min(min_mod, mm)
            if all(m % 3 == 0 for m in mods):
                m3_shape += 1
            else:
                m3_shape_ns_non.append(d["n"])
            if len(mods) > max_cls[0]:
                max_cls = (len(mods), d["n"])
    if expect != hi + 1:
        problems.append(f"stream ended at n={expect - 1}, expected {hi}")

    def rng(ns):
        out, i = [], 0
        while i < len(ns):
            j = i
            while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
                j += 1
            out.append(f"{ns[i]}" if i == j else f"{ns[i]}-{ns[j]}")
            i = j + 1
        return ", ".join(out) or "(none)"

    print(json.dumps({"file": path, "range": [lo, hi], "lines": lines, "expected_lines": hi - lo + 1,
                      "problems": problems[:20], "num_problems": len(problems),
                      "all_moduli_div_by_3": m3_shape,
                      "n_not_all_moduli_div_by_3": rng(m3_shape_ns_non),
                      "min_modulus_seen": min_mod, "max_classes": max_cls[0], "max_classes_at_n": max_cls[1]}))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
