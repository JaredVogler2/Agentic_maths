#!/usr/bin/env python3
"""Independent checker for the branch-and-Farkas refutation trees produced by
work/A3_farkas_branch_search/search2.py.

Claim certified by a valid tree for m:  every profile on m candidates (any number of voters; equivalently
any rational distribution x over the m! strict rankings) has a Condorcet winning set of size 3,
i.e. Condorcet dimension <= 3.

Logic (all arithmetic exact, in Python/numpy integers):
 * dimension >= 4 iff exists x and a map f: (3-sets W) -> (c not in W) with P_x(f(W),W) >= 1/2 for all W,
   where P_x(c,W) = mass of rankings with c above every member of W ("c overthrows W" at >= 1/2).
 * Root: WLOG f({0,1,2}) = 3 (rename the overthrower of {0,1,2} to 3, and {0,1,2} is renamed
   by a bijection fixing the set).
 * Internal node (map f, committee W not in dom f): children must be exactly the c not in W, child map f+{W->c}.
 * Certificate leaf: integer weights y_r >= 0 on rows r; a row is either ('p', W, c) with f(W) = c, meaning
   the constraint P_x(c,W) >= 1/2, or ('a', W) meaning sum_{c not in W} P_x(c,W) >= 1/2 (implied by
   max_c P_x(c,W) >= 1/2 for EVERY W).  Valid iff for every one of the m! rankings s,
       2 * sum_r y_r * a_r(s) < sum_r y_r,
   which makes the system infeasible (average over x of the left side would be >= sum y / 2).
 * Iso leaf: refers to a node validated EARLIER in DFS order with map f_ref, and a permutation sigma of the
   candidates with sigma(f) ⊇ f_ref; then any completion of f maps to a completion of f_ref.
Coverage matrices are recomputed here from full rankings (not from prefixes as in the search code).

Usage: python3 check_tree.py tree.json [--negative-controls]
"""
import sys, json, copy, random
from itertools import combinations, permutations
import numpy as np


class Reject(Exception):
    pass


def build(m, k):
    perms = np.array(list(permutations(range(m))), dtype=np.int8)       # rankings, best first
    pos = np.argsort(perms, axis=1)                                         # pos[s, v] = position of v
    cov = {}
    for W in combinations(range(m), k):
        minpos = pos[:, list(W)].min(axis=1)
        for c in range(m):
            if c not in W:
                cov[(W, c)] = (pos[:, c] < minpos).astype(np.int64)
    agg = {W: sum(cov[(W, c)] for c in range(m) if c not in W) for W in combinations(range(m), k)}
    return len(perms), cov, agg


def check(tree, quiet=False):
    m = tree["m"]
    k = tree["k"]
    nR, cov, agg = build(m, k)
    counts = dict(internal=0, cert=0, iso=0)
    validated = {}          # id -> frozenset of pairs

    root = {tuple(range(k)): k}
    if [[list(W), c] for W, c in root.items()] != tree["root_assign"]:
        raise Reject("root assignment")

    def visit(nd, f):
        if "candidate" in nd:
            raise Reject("tree contains an unrefuted candidate leaf")
        fs = frozenset(f.items())
        if "cert" in nd:
            tot = 0
            v = np.zeros(nR, dtype=np.int64)
            for kind, W, c, w in nd["cert"]:
                W = tuple(W)
                if not (isinstance(w, int) and w >= 0):
                    raise Reject("bad weight")
                if kind == "p":
                    if f.get(W) != c:
                        raise Reject("pair row not in map")
                    v += w * cov[(W, c)]
                elif kind == "a":
                    if len(W) != k or len(set(W)) != k:
                        raise Reject("bad agg row")
                    v += w * agg[W]
                else:
                    raise Reject("row kind")
                tot += w
            if tot <= 0 or not (2 * int(v.max()) < tot):
                raise Reject(f"certificate fails at node {nd['id']}")
            counts["cert"] += 1
        elif "iso" in nd:
            ref = nd["iso"]
            if ref not in validated:
                raise Reject("iso reference not validated earlier")
            s = nd["sigma"]
            if sorted(s) != list(range(m)):
                raise Reject("sigma not a permutation")
            img = frozenset((tuple(sorted(s[x] for x in W)), s[c]) for W, c in f.items())
            if not validated[ref] <= img:
                raise Reject(f"iso mapping fails at node {nd['id']}")
            counts["iso"] += 1
        else:
            W = tuple(nd["W"])
            if W in f or len(W) != k or list(W) != sorted(set(W)) or max(W) >= m:
                raise Reject("bad branching committee")
            need = {c for c in range(m) if c not in W}
            got = {int(k) for k in nd["children"]}
            if need != got:
                raise Reject(f"children do not cover all challengers at node {nd['id']}")
            for c in sorted(got):
                g = dict(f); g[W] = c
                visit(nd["children"][str(c)], g)
            counts["internal"] += 1
        validated[nd["id"]] = fs

    sys.setrecursionlimit(10000)
    visit(tree["tree"], dict(root))
    if not quiet:
        print(f"m={m}: tree VALID. internal nodes={counts['internal']}, certificate leaves={counts['cert']}, "
              f"iso leaves={counts['iso']}, rankings per certificate check={nR}")
        print(f"=> every profile on {m} candidates has a Condorcet winning set of size {k} (dimension <= {k})")
    return counts


def leaves(nd, acc):
    if "children" in nd:
        for c in nd["children"].values():
            leaves(c, acc)
    acc.append(nd)
    return acc


if __name__ == "__main__":
    tree = json.load(open(sys.argv[1]))
    check(tree)
    if "--negative-controls" in sys.argv:
        rnd = random.Random(1)
        rejected = 0
        tried = 0
        nodes = leaves(tree["tree"], [])
        certs = [n for n in nodes if "cert" in n]
        internals = [n for n in nodes if "children" in n]
        isos = [n for n in nodes if "iso" in n]
        muts = []
        for _ in range(5):
            if internals:
                muts.append(("drop_child", rnd.randrange(len(internals))))
            muts.append(("zero_cert_row_heaviest", rnd.randrange(len(certs))))
            muts.append(("swap_pair_challenger", rnd.randrange(len(certs))))
            if isos:
                muts.append(("perturb_sigma", rnd.randrange(len(isos))))
        for kind, i in muts:
            T = copy.deepcopy(tree)
            ns = leaves(T["tree"], [])
            if kind == "drop_child":
                nd = [n for n in ns if "children" in n][i]
                nd["children"].pop(sorted(nd["children"])[0])
            elif kind == "zero_cert_row_heaviest":
                nd = [n for n in ns if "cert" in n][i]
                j = max(range(len(nd["cert"])), key=lambda r: nd["cert"][r][3])
                nd["cert"][j][3] = 0
                if all(r[3] == 0 for r in nd["cert"]):
                    nd["cert"].append(["a", [0, 1, 2], -1, 1])
                # replace by one row of a single pair -> coverage 1 of 1 -> must fail
                nd["cert"] = [r for r in nd["cert"] if r[3] > 0][:1]
            elif kind == "swap_pair_challenger":
                nd = [n for n in ns if "cert" in n][i]
                prs = [r for r in nd["cert"] if r[0] == "p"]
                if not prs:
                    continue
                r = prs[0]
                r[2] = [c for c in range(T["m"]) if c not in r[1] and c != r[2]][0]
            elif kind == "perturb_sigma":
                nd = [n for n in ns if "iso" in n][i]
                s = nd["sigma"]; s[0], s[1] = s[1], s[0]
                if any(True for _ in [0]):
                    s[2], s[5 % len(s)] = s[5 % len(s)], s[2]
            tried += 1
            try:
                check(T, quiet=True)
                print(f"  negative control {kind}#{i}: ACCEPTED (!)")
            except (Reject, KeyError) as e:
                rejected += 1
        print(f"negative controls: {rejected}/{tried} mutated trees rejected")
