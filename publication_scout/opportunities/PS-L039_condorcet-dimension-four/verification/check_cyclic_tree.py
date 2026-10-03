#!/usr/bin/env python3
"""Independent checker for refutation trees of work/A4_cyclic_profiles/search_cyclic.py.

Certified claim for (m,k): no CYCLIC profile (x(s) = x(rho s), rho: v -> v+1 mod m) on m candidates has
Condorcet dimension >= k+1.
For cyclic x, P_x(c,W) = (1/m) sum_j P_x(c+j, W+j) = (1/m) <x, v_{W,c}> with v_{W,c}(s) = sum_j [c+j >_s W+j].
A tree branches on committees W (children = all c not in W, map f extended by W -> c). A leaf certificate
(integer y_r >= 0 on rows 'p' (W,f(W)) or 'a' (W, sum over c)) is valid iff for every full ranking s:
     2 * sum_r y_r v_r(s) < m * sum_r y_r.
Coverage is recomputed from all m! full rankings (the search used prefix-orbit classes).
Usage: python3 check_cyclic_tree.py tree.json [--negative-controls]
"""
import sys, json, copy, random
from itertools import combinations, permutations
import numpy as np


class Reject(Exception):
    pass


def build(m, k):
    """Lazy coverage over a ranking domain.  m <= 8: all m! full rankings.  m >= 9: all ordered (m-k)-prefixes
    (each prefix class = k! full rankings with identical coverage, since c >_s W for |W| = k needs c in the top
    m-k positions or else some member of W is above c; so max over rankings = max over prefixes)."""
    if m <= 8:
        dom = np.array(list(permutations(range(m))), dtype=np.int8)
        L = m
    else:
        L = m - k
        dom = np.array(list(permutations(range(m), L)), dtype=np.int8)
    n = dom.shape[0]
    pos = np.full((n, m), L, dtype=np.int16)
    r = np.arange(n)
    for t in range(L):
        pos[r, dom[:, t]] = t
    del dom
    def rot(W, j):
        return tuple(sorted((w + j) % m for w in W))
    cache = {}
    def sym(W, c):
        key = (W, c)
        if key not in cache:
            v = np.zeros(n, dtype=np.int32)
            for j in range(m):
                Wj = rot(W, j); cj = (c + j) % m
                mp = pos[:, list(Wj)].min(axis=1)
                v += (pos[:, cj] < mp)
            cache[key] = v
        return cache[key]
    def agg(W):
        return sum(sym(W, c) for c in range(m) if c not in W)
    return n, sym, agg


def check(T, quiet=False):
    m, k = T["m"], T["k"]
    if T.get("status") != "refuted" or T.get("class") != "cyclic":
        raise Reject("not a refutation tree")
    nR, sym, agg = build(m, k)
    cnt = dict(internal=0, cert=0)

    def visit(nd, f):
        if "cert" in nd:
            tot = 0; v = np.zeros(nR, dtype=np.int64)
            for kind, W, c, w in nd["cert"]:
                W = tuple(W)
                if not (isinstance(w, int) and w >= 0):
                    raise Reject("weight")
                if kind == "p":
                    if f.get(W) != c:
                        raise Reject("pair row not on path")
                    v += w * sym(W, c).astype(np.int64)
                elif kind == "a":
                    v += w * agg(W).astype(np.int64)
                else:
                    raise Reject("kind")
                tot += w
            if tot <= 0 or not (2 * int(v.max()) < m * tot):
                raise Reject("certificate fails")
            cnt["cert"] += 1
            return
        W = tuple(nd["W"])
        if W in f or len(W) != k or list(W) != sorted(set(W)):
            raise Reject("bad branch committee")
        if {int(c) for c in nd["children"]} != {c for c in range(m) if c not in W}:
            raise Reject("children incomplete")
        for c in sorted(int(c) for c in nd["children"]):
            g = dict(f); g[W] = c
            visit(nd["children"][str(c)], g)
        cnt["internal"] += 1

    visit(T["tree"], {})
    if not quiet:
        print(f"m={m} k={k} cyclic: tree VALID; internal={cnt['internal']} certificate leaves={cnt['cert']}, "
              f"domain size per check={nR} ({'full rankings' if m <= 8 else 'top-(m-k) prefixes'}) => no cyclic profile on {m} candidates has dimension >= {k+1}")
    return cnt


def nodes(nd, acc):
    if "children" in nd:
        for c in nd["children"].values():
            nodes(c, acc)
    acc.append(nd); return acc


if __name__ == "__main__":
    T = json.load(open(sys.argv[1]))
    check(T)
    if "--negative-controls" in sys.argv:
        rnd = random.Random(2); rej = 0; tried = 0
        for t in range(12):
            U = copy.deepcopy(T); ns = nodes(U["tree"], [])
            certs = [n for n in ns if "cert" in n]; ints = [n for n in ns if "children" in n]
            if t % 3 == 0 and ints:
                n = rnd.choice(ints); n["children"].pop(sorted(n["children"])[0])
            elif t % 3 == 1:
                n = rnd.choice(certs); n["cert"] = n["cert"][:1]
                if n["cert"][0][0] == "a":
                    n["cert"] = [["p", n["cert"][0][1], [c for c in range(U["m"]) if c not in n["cert"][0][1]][0], 1]]
            else:
                cands_ = [n for n in certs if any(r[0] == "p" for r in n["cert"])]
                if not cands_:
                    continue
                n = rnd.choice(cands_)
                r = [r for r in n["cert"] if r[0] == "p"][0]
                r[2] = [c for c in range(U["m"]) if c not in r[1] and c != r[2]][0]   # challenger not on path
            tried += 1
            try:
                check(U, quiet=True); print("  mutation ACCEPTED (!)", t)
            except (Reject, KeyError):
                rej += 1
        print(f"negative controls: {rej}/{tried} mutated trees rejected")
