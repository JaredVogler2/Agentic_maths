#!/usr/bin/env python3
"""Definition-only verifier for P04 (IRDCS with >= H hits per class).

Certificate format (JSON):
    {"n": <int>, "classes": [[a_1, m_1], [a_2, m_2], ...]}
Each pair means the congruence x == a (mod m).  Residues may be given in any
integer form; they are reduced mod m here.

Acceptance (P04, see research/P04_SOURCE_DOSSIER.md, "Formal P04 acceptance
condition"):
  1. every modulus is an integer >= 2 (m = 1 would make the trivial one-class
     system; it is excluded), and the moduli are pairwise distinct;
  2. every x in {1..n} satisfies exactly one congruence;
  3. every congruence is satisfied by at least H integers of {1..n} (H = 3
     for P04, H = 2 for the ordinary IRDCS definition).

This file deliberately uses nothing but the definition: it loops over every x
and every congruence.  It shares no code with any solver.
"""
import json
import sys


def verify(n, classes, min_hits=3, min_modulus=2):
    """Return (ok, reasons). reasons is a list of human-readable failures."""
    reasons = []
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False, ["n must be a positive integer"]
    if not classes:
        return False, ["no congruences"]
    norm = []
    for idx, pair in enumerate(classes):
        if len(pair) != 2:
            return False, [f"class {idx} is not a pair"]
        a, m = pair
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (a, m)):
            return False, [f"class {idx} has non-integer entries"]
        if m < min_modulus:
            reasons.append(f"class {idx}: modulus {m} < {min_modulus}")
            continue
        norm.append((a % m, m))
    if reasons:
        return False, reasons
    moduli = [m for _, m in norm]
    if len(set(moduli)) != len(moduli):
        dup = sorted({m for m in moduli if moduli.count(m) > 1})
        reasons.append(f"repeated moduli: {dup}")
    hits = [0] * len(norm)
    for x in range(1, n + 1):
        sat = [i for i, (a, m) in enumerate(norm) if (x - a) % m == 0]
        if len(sat) != 1:
            reasons.append(f"x={x} satisfies {len(sat)} congruences")
        for i in sat:
            hits[i] += 1
    for i, h in enumerate(hits):
        if h < min_hits:
            reasons.append(f"congruence x=={norm[i][0]} mod {norm[i][1]} has {h} < {min_hits} hits")
    return (not reasons), reasons


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("certificate", help="JSON certificate file ('-' for stdin)")
    ap.add_argument("--min-hits", type=int, default=3)
    args = ap.parse_args(argv)
    fh = sys.stdin if args.certificate == "-" else open(args.certificate)
    cert = json.load(fh)
    ok, reasons = verify(cert["n"], [list(p) for p in cert["classes"]], args.min_hits)
    if ok:
        print(f"ACCEPT n={cert['n']} r={len(cert['classes'])} min_hits={args.min_hits}")
        return 0
    print("REJECT")
    for r in reasons[:50]:
        print("  " + r)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
