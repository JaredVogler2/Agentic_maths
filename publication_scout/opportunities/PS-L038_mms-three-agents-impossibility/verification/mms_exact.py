#!/usr/bin/env python3
"""Definition-level exact checker for MMS gaps (n agents, additive, goods or chores).

MMS_i (goods)  = max over n-partitions P of min_{B in P} v_i(B)
MMS_i (chores) = min over n-partitions P of max_{B in P} c_i(B)
alpha (goods)  = max over all n^m allocations A of min_i v_i(A_i) / MMS_i   (Fraction)
beta  (chores) = min over all n^m allocations A of max_i c_i(A_i) / MMS_i   (Fraction)

Plain itertools.product enumeration of every labelled assignment; no pruning, no symmetry, shares nothing with the
search code (work/A1_*, C). Integers and fractions.Fraction only.
Usage: mms_exact.py instances.json [name ...]
"""
import itertools, json, sys
from fractions import Fraction

def bundle_sums(vals, assign, n):
    s = [0] * n
    for x, b in zip(vals, assign):
        s[b] += x
    return s

def mms(vals, n, kind):
    best = None
    count = 0
    for assign in itertools.product(range(n), repeat=len(vals)):
        s = bundle_sums(vals, assign, n)
        count += 1
        w = min(s) if kind == "goods" else max(s)
        if best is None or (w > best if kind == "goods" else w < best):
            best = w
    assert count == n ** len(vals)
    return best

def gap(V, kind):
    n, m = len(V), len(V[0])
    assert all(len(r) == m for r in V) and all(isinstance(x, int) and x >= 0 for r in V for x in r)
    M = [mms(V[i], n, kind) for i in range(n)]
    assert all(x > 0 for x in M)
    best, arg, count = None, None, 0
    for assign in itertools.product(range(n), repeat=m):
        count += 1
        ratios = []
        for i in range(n):
            vi = sum(V[i][j] for j in range(m) if assign[j] == i)
            ratios.append(Fraction(vi, M[i]))
        r = min(ratios) if kind == "goods" else max(ratios)
        if best is None or (r > best if kind == "goods" else r < best):
            best, arg = r, assign
    assert count == n ** m
    return M, best, arg, count

def main():
    data = json.load(open(sys.argv[1]))
    names = sys.argv[2:] or list(data)
    checked = 0
    for nm in names:
        inst = data[nm]
        M, r, arg, cnt = gap(inst["v"], inst["kind"])
        checked += 1
        claim = inst.get("claimed")
        ok = "" if claim is None else ("MATCH" if Fraction(claim) == r else "MISMATCH")
        print(f"{nm}: kind={inst['kind']} n={len(inst['v'])} m={len(inst['v'][0])} MMS={M} "
              f"best_ratio={r} ({float(r):.6f}) allocations_checked={cnt} witness={arg} claimed={claim} {ok}")
    assert checked == len(names) and checked > 0
    print(f"instances checked: {checked}")

if __name__ == "__main__":
    main()
