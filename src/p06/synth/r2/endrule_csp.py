#!/usr/bin/env python3
"""R2 probe: uniform end rules for the doubly bug-free (no-conflict) Magog objects.

By the prefix-feasibility frontier (prefixfeas.py), a first-conflict program with Bettinelli's
bug predicates on both adjacent pairs keeps at most the crossed prefixes
x[1..n-3] = c[1..n-3], y[1..n-3] = b[1..n-3], z[1..n-4] = a[1..n-4] on the objects without a
conflict, and must fill the 7 window cells  z_{n-3}, z_{n-2}, y_{n-2}, y_{n-1}, x_{n-2},
x_{n-1}, x_n  by an end rule.  This probe searches single-case affine end rules
      output cell = source + const,   source in {a_{n-4..n}, b_{n-4..n-1}, c_{n-4..n-2}, n},
      const in {-2..2},
that make every image a valid Gog object for all doubly bug-free Magog objects at the given
n (vectorised backtracking), then tests injectivity.  Optional: split into 2 cases by one
end equality (a_{n-1} = a_n, b_{n-2} = b_{n-1}, a_{n-2} = a_{n-1}) and search each case.
Usage: python3 endrule_csp.py [--split]
"""
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402

NS = (5, 6)
CONSTS = (-2, -1, 0, 1, 2)


def data(n):
    rows = []
    for X in f1.gen_f1(n, 3, 'M'):
        a, b, c = X
        if all(b[j + 1] <= a[j] + 1 for j in range(n - 2)) and all(c[j + 1] <= b[j] + 1 for j in range(n - 3)):
            rows.append(X)
    return rows


def sources(rows, n):
    """dict name -> vector (relative names, uniform in n)"""
    S = {}
    for r, nm, L in ((0, 'a', n), (1, 'b', n - 1), (2, 'c', n - 2)):
        for back in range(0, 5):
            idx = L - 1 - back            # 0-based index; name relative to the row end
            if idx < 0:
                continue
            S[f"{nm}[end-{back}]"] = np.array([X[r][idx] for X in rows], dtype=np.int64)
    S["n"] = np.full(len(rows), n, dtype=np.int64)
    return S


WINDOW = ["c[end-0]", "b[end-1]", "b[end-0]", "a[end-3]", "a[end-2]", "a[end-1]", "a[end-0]"]


def search(case_filter=None, maxsol=50, perm=False):
    D = {}
    for n in NS:
        rows = data(n)
        if case_filter is not None:
            rows = [X for X in rows if case_filter(X, n)]
        D[n] = (rows, sources(rows, n))
    names = sorted(set.intersection(*(set(D[n][1]) for n in NS)))
    if perm:
        names = WINDOW          # box-rearrangement hypothesis: each window input cell used exactly once
    opts = [(s, k) for s in names for k in CONSTS]

    def val(n, opt):
        s, k = opt
        return D[n][1][s] + k

    # prefix boundary values per n (0-based): z_{n-4} = a[n-5], y_{n-3} = b[n-4], x_{n-3} = c[n-4]
    B = {}
    for n in NS:
        rows = D[n][0]
        B[n] = dict(z4=np.array([X[0][n - 5] for X in rows]), y3=np.array([X[1][n - 4] for X in rows]),
                    x3=np.array([X[2][n - 4] for X in rows]), z5=np.array([X[0][n - 6] if n >= 6 else 1 for X in rows]))
    order = ["z3", "z2", "y2", "y1", "x2", "x1", "x0"]   # zK = z_{n-K}, yK = y_{n-K}, xK = x_{n-K}
    sols = []
    stats = {"nodes": 0}

    def ok(n, name, V):
        v = V[name]
        b = B[n]
        # positions (1-based) of cells: z_{n-3}, z_{n-2}, y_{n-2}, y_{n-1}, x_{n-2}, x_{n-1}, x_n
        pos = {"z3": n - 3, "z2": n - 2, "y2": n - 2, "y1": n - 1, "x2": n - 2, "x1": n - 1, "x0": n}[name]
        if np.any(v < 1) or np.any(v > pos):
            return False
        if name == "z3":
            return np.all(v >= b["z4"]) and np.all(b["y3"] <= v)            # y_{n-3} <= z_{n-3}
        if name == "z2":
            return np.all(v >= V["z3"])
        if name == "y2":
            return (np.all(v >= b["y3"]) and np.all(v <= V["z2"]) and np.all(v <= V["z3"] + 1)
                    and np.all(b["x3"] <= v))                                 # x_{n-3} <= y_{n-3}? (prefix) ; here x_{n-2} later
        if name == "y1":
            return np.all(v >= V["y2"]) and np.all(v <= V["z2"] + 1)
        if name == "x2":
            return (np.all(v >= b["x3"]) and np.all(v <= V["y2"]) and np.all(v <= b["y3"] + 1))
        if name == "x1":
            return np.all(v >= V["x2"]) and np.all(v <= V["y1"]) and np.all(v <= V["y2"] + 1)
        if name == "x0":
            return np.all(v >= V["x1"]) and np.all(v <= V["y1"] + 1)
        return True

    def rec(i, choice, VV):
        stats["nodes"] += 1
        if len(sols) >= maxsol:
            return
        if i == len(order):
            # injectivity (per n) of the full window
            inj = True
            for n in NS:
                rows = D[n][0]
                keys = set()
                for t, X in enumerate(rows):
                    key = (X[0][:n - 4], X[1][:n - 3], X[2][:n - 3]) + tuple(int(VV[n][nm][t]) for nm in order)
                    if key in keys:
                        inj = False
                        break
                    keys.add(key)
                if not inj:
                    break
            sols.append((dict(choice), inj))
            return
        name = order[i]
        used = set(o[0] for o in choice.values())
        for opt in opts:
            if perm and opt[0] in used:
                continue
            good = True
            for n in NS:
                v = val(n, opt)
                VV[n][name] = v
                if not ok(n, name, VV[n]):
                    good = False
                    break
            if good:
                choice[name] = opt
                rec(i + 1, choice, VV)
                del choice[name]
        for n in NS:
            VV[n].pop(name, None)

    rec(0, {}, {n: {} for n in NS})
    return sols, stats, {n: len(D[n][0]) for n in NS}


def main():
    if "--perm-split" in sys.argv:
        conds = {"a_{n-1}=a_n": lambda X, n: X[0][n - 2] == X[0][n - 1],
                 "a_{n-2}=a_{n-1}": lambda X, n: X[0][n - 3] == X[0][n - 2],
                 "a_{n-3}=a_{n-2}": lambda X, n: X[0][n - 4] == X[0][n - 3],
                 "b_{n-2}=b_{n-1}": lambda X, n: X[1][n - 3] == X[1][n - 2],
                 "b_{n-1}=a_{n-1}": lambda X, n: X[1][n - 2] == X[0][n - 2],
                 "b_{n-1}=a_{n-2}+1": lambda X, n: X[1][n - 2] == X[0][n - 3] + 1,
                 "c_{n-2}=b_{n-2}": lambda X, n: X[2][n - 3] == X[1][n - 3],
                 "c_{n-2}=b_{n-3}+1": lambda X, n: X[2][n - 3] == X[1][n - 4] + 1}
        for nm, flt in conds.items():
            r = []
            for sign, f in (("", flt), ("not ", lambda X, n, flt=flt: not flt(X, n))):
                sols, st, sizes = search(f, maxsol=10 ** 9, perm=True)
                r.append(f"{sign}{nm}: sizes {sizes} valid {len(sols)} injective {sum(1 for _, i in sols if i)}")
            print("  split on", nm, "|", " || ".join(r))
        return
    if "--perm" in sys.argv:
        sols, st, sizes = search(maxsol=10 ** 9, perm=True)
        ninj = [s for s, inj in sols if inj]
        print(f"permutation (box-rearrangement) end rules, n in {NS} (sizes {sizes}): {len(sols)} valid, "
              f"{len(ninj)} injective; nodes {st['nodes']}")
        for s_ in ninj[:10]:
            print("   ", s_)
        return
    sols, st, sizes = search()
    ninj = sum(1 for s, inj in sols if inj)
    print(f"single-case affine end rules on doubly bug-free objects, n in {NS} (sizes {sizes}): "
          f"{len(sols)} valid rules found (search capped at 50), {ninj} also injective; nodes {st['nodes']}")
    for s, inj in sols[:5]:
        print("   ", inj, s)
    if "--split" in sys.argv:
        for nm, flt in (("a_{n-1}=a_n", lambda X, n: X[0][n - 2] == X[0][n - 1]),
                        ("b_{n-2}=b_{n-1}", lambda X, n: X[1][n - 3] == X[1][n - 2]),
                        ("a_{n-2}=a_{n-1}", lambda X, n: X[0][n - 3] == X[0][n - 2])):
            for sign, f in (("", flt), ("not ", lambda X, n, flt=flt: not flt(X, n))):
                sols, st, sizes = search(f)
                print(f"  case {sign}{nm} (sizes {sizes}): {len(sols)} valid rules (cap 50), "
                      f"{sum(1 for s, inj in sols if inj)} injective; nodes {st['nodes']}")


if __name__ == "__main__":
    main()
