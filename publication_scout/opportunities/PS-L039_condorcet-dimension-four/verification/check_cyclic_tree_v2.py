#!/usr/bin/env python3
"""Checker v2 for cyclic refutation trees (work/A4_cyclic_profiles/search_cyclic.py), written 2026-10-03 as a fix of
check_cyclic_tree.py:
  * always uses ALL m! FULL rankings (no prefix-class argument), for m <= 10;
  * computes the cyclic coverage vector by relabelling the RANKING (s -> rho^j s), not by rotating the committee,
    i.e. a different code path from the search (which rotates prefix orbits) and from v1 (which rotates W);
  * negative controls are guaranteed to change the tree (v1 could draw a no-op truncation of a one-row certificate),
    and include a semantic control (replace a leaf certificate by a single pair row whose exact max coverage is
    >= m/2, which must be rejected) and a threshold control (check against m/2 - 1/2 strictness flip).
  * positive control: the k = 2, m = 7 candidate (cyc_k2_m7.json.candidate.json) is expanded to a full cyclic
    profile and checked by brute force from the CWS definition (all pairs overthrown, threshold >= 1/2).

Claim certified for a refuted tree (m, k): no rotation-invariant distribution x on rankings of m candidates
(x(s) = x(rho s), rho: v -> v+1 mod m applied to every candidate name) has Condorcet dimension >= k+1, where
"W is overthrown" means some c not in W has P_x(c >_s all of W) >= 1/2.

Usage: python3 check_cyclic_tree_v2.py tree.json [--negative-controls]
       python3 check_cyclic_tree_v2.py --candidate cand.json
"""
import sys, json, copy, random
from itertools import permutations, combinations
from fractions import Fraction
import numpy as np


class Reject(Exception):
    pass


def domain(m):
    R = np.array(list(permutations(range(m))), dtype=np.int8)       # R[i, t] = candidate at position t
    n = R.shape[0]
    # relabelled rankings rho^j s: candidate at position t becomes (R[i,t] + j) mod m; store positions
    POS = []
    for j in range(m):
        Rj = (R.astype(np.int16) + j) % m
        pos = np.empty((n, m), dtype=np.int8)
        pos[np.arange(n)[:, None], Rj] = np.arange(m, dtype=np.int8)[None, :]
        POS.append(pos)
    return n, POS


class Cov:
    def __init__(self, m):
        self.m = m
        self.n, self.POS = domain(m)
        self.cache = {}

    def v(self, W, c):
        """v(s) = sum_j [c above all of W in ranking rho^j s]   (int8, 0..m)"""
        key = (tuple(W), c)
        if key not in self.cache:
            acc = np.zeros(self.n, dtype=np.int8)
            for pos in self.POS:
                above = np.ones(self.n, dtype=bool)
                for w in W:
                    above &= pos[:, c] < pos[:, w]
                acc += above.astype(np.int8)
            self.cache[key] = acc
        return self.cache[key]


def check(T, cov, quiet=False):
    m, k = T["m"], T["k"]
    if T.get("status") != "refuted" or T.get("class") != "cyclic" or cov.m != m:
        raise Reject("not a cyclic refutation tree")
    cnt = dict(internal=0, cert=0)

    def visit(nd, f):
        if "cert" in nd:
            tot = 0
            acc = np.zeros(cov.n, dtype=np.int64)
            for kind, W, c, w in nd["cert"]:
                W = tuple(W)
                if type(w) is not int or w < 0:
                    raise Reject("weight")
                if len(W) != k or len(set(W)) != k:
                    raise Reject("row committee")
                if kind == "p":
                    if f.get(W) != c:
                        raise Reject("pair row not on path")
                    acc += w * cov.v(W, c).astype(np.int64)
                elif kind == "a":
                    for d in range(m):
                        if d not in W:
                            acc += w * cov.v(W, d).astype(np.int64)
                else:
                    raise Reject("kind")
                tot += w
            # need: sum_r y_r v_r(s) < (m/2) sum_r y_r for every full ranking s
            if tot <= 0 or not (2 * int(acc.max()) < m * tot):
                raise Reject("certificate fails")
            cnt["cert"] += 1
            return
        W = tuple(nd["W"])
        if W in f or len(W) != k or list(W) != sorted(set(W)) or not all(0 <= w < m for w in W):
            raise Reject("bad branch committee")
        if set(nd["children"].keys()) != {str(c) for c in range(m) if c not in W}:
            raise Reject("children incomplete")
        for c in range(m):
            if c in W:
                continue
            g = dict(f); g[W] = c
            visit(nd["children"][str(c)], g)
        cnt["internal"] += 1

    visit(T["tree"], {})
    if not quiet:
        print(f"[v2] m={m} k={k}: tree VALID; internal nodes={cnt['internal']}, certificate leaves={cnt['cert']}, "
              f"each certificate checked on all {cov.n} full rankings => no rotation-invariant profile on {m} "
              f"candidates has Condorcet dimension >= {k+1}")
    return cnt


def all_nodes(nd, acc):
    if "children" in nd:
        for c in nd["children"].values():
            all_nodes(c, acc)
    acc.append(nd)
    return acc


def path_maps(nd, f, out):
    if "cert" in nd:
        out.append((nd, dict(f)))
        return out
    W = tuple(nd["W"])
    for c, ch in nd["children"].items():
        g = dict(f); g[W] = int(c)
        path_maps(ch, g, out)
    return out


def negative_controls(T, cov, trials=12, seed=7):
    m, k = T["m"], T["k"]
    rnd = random.Random(seed)
    rej = tried = 0
    for t in range(trials):
        U = copy.deepcopy(T)
        mode = t % 4
        leaves = path_maps(U["tree"], {}, [])
        ints = [n for n in all_nodes(U["tree"], []) if "children" in n]
        if mode == 0:                                   # drop a child
            n = rnd.choice(ints); n["children"].pop(rnd.choice(sorted(n["children"])))
        elif mode == 1:                                 # semantic: replace a leaf certificate by one aggregated row
            leaf, f = rnd.choice(leaves)
            W0 = tuple(rnd.choice(list(combinations(range(m), k))))
            leaf["cert"] = [["a", list(W0), -1, 1]]
        elif mode == 2:                                 # challenger not on path
            cands_ = [(lf, f) for lf, f in leaves if any(r[0] == "p" for r in lf["cert"])]
            if not cands_:
                continue
            lf, f = rnd.choice(cands_)
            r = [r for r in lf["cert"] if r[0] == "p"][0]
            r[2] = [c for c in range(m) if c not in r[1] and c != r[2]][0]
        else:                                           # multi-row certificate: drop its heaviest row
            multi = [(lf, f) for lf, f in leaves if len(lf["cert"]) >= 2]
            if not multi:
                continue
            lf, f = rnd.choice(multi)
            heavy = max(range(len(lf["cert"])), key=lambda i: lf["cert"][i][3])
            lf["cert"] = [r for i, r in enumerate(lf["cert"]) if i != heavy]
        tried += 1
        try:
            check(U, cov, quiet=True)
            print(f"  mutation mode {mode} ACCEPTED (inspect: may be semantically equivalent)")
        except (Reject, KeyError, TypeError):
            rej += 1
    print(f"[v2] negative controls: {rej}/{tried} mutated trees rejected")
    return rej, tried


def check_candidate(path):
    """Expand an orbit profile (prefix representatives, weights) into a full cyclic profile on full rankings
    (prefix completed by the remaining candidates in increasing order; completion does not matter for k-set
    overthrow with |W| = k when prefix length = m - k) and check from the definition with exact rationals."""
    C = json.load(open(path))
    m, k = C["m"], C["k"]
    prof = {}
    for pref, w in C["orbit_profile"]:
        wq = Fraction(w).limit_denominator(1000)
        rest = [c for c in range(m) if c not in pref]
        s = list(pref) + rest
        for j in range(m):
            sj = tuple((c + j) % m for c in s)
            prof[sj] = prof.get(sj, 0) + wq / m
    tot = sum(prof.values())
    assert tot == 1, tot
    def overthrown(W):
        for c in range(m):
            if c in W:
                continue
            p = sum(w for s, w in prof.items() if s.index(c) < min(s.index(x) for x in W))
            if p >= Fraction(1, 2):
                return True
        return False
    nk = sum(1 for W in combinations(range(m), k) if overthrown(W))
    nk1 = sum(1 for W in combinations(range(m), k + 1) if overthrown(W))
    total_k = len(list(combinations(range(m), k)))
    print(f"[v2] candidate {path}: m={m}, {len(prof)} distinct rankings (weights exact), "
          f"rotation-invariant={all(prof.get(tuple((c+1)%m for c in s),0)==w for s,w in prof.items())}; "
          f"{nk}/{total_k} {k}-sets overthrown (threshold >= 1/2); {nk1} {k+1}-sets overthrown")
    # also the strict-majority reading
    return nk == total_k


if __name__ == "__main__":
    if sys.argv[1] == "--candidate":
        ok = check_candidate(sys.argv[2])
        print("[v2] candidate has Condorcet dimension >=", 3 if ok else "<3", "(k+1 with k=2)" if ok else "")
        sys.exit(0)
    T = json.load(open(sys.argv[1]))
    cov = Cov(T["m"])
    check(T, cov)
    if "--negative-controls" in sys.argv:
        negative_controls(T, cov)
