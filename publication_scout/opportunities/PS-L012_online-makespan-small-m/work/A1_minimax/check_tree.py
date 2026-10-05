#!/usr/bin/env python3
"""Independent checker for PS-L012 adversary trees (shares no code with game.cpp).

Tree JSON: {"m":m,"p":p,"q":q,"root":node}; node = {"s": job size, "c": {"<load before>": node | "W"}}.
Replays the tree against EVERY algorithm choice (all m machines, duplicates included) from the empty
schedule. At each request the checker verifies: the child for the chosen machine exists, and a "W" leaf
is accepted only if  q * makespan >= p * OPT(jobs so far), with OPT recomputed by a forward dynamic
program over sorted machine-load vectors (a different algorithm from the C++ branch-and-bound).
Any non-"W" child must be another request node. Exits nonzero on any failure.
"""
import json, sys
from functools import lru_cache

def opt_dp(jobs, m):
    """Exact P||Cmax by forward DP over sorted load vectors (jobs in descending order)."""
    states = {tuple([0] * m)}
    for x in sorted(jobs, reverse=True):
        nxt = set()
        for st in states:
            for i in range(m):
                if i > 0 and st[i] == st[i - 1]:
                    continue
                l = list(st); l[i] += x
                nxt.add(tuple(sorted(l)))
        # dominance-free but bounded: keep all (instances are tiny)
        states = nxt
    return min(max(s) for s in states)

def main(path):
    T = json.load(open(path))
    m, p, q = T["m"], T["p"], T["q"]
    cache = {}
    def OPT(jobs):
        k = tuple(sorted(jobs))
        if k not in cache:
            cache[k] = opt_dp(k, m)
        return cache[k]
    stats = {"request_nodes": 0, "leaves": 0, "alg_branches": 0, "max_jobs": 0}
    def visit(node, loads, jobs):
        assert isinstance(node, dict), "expected request node"
        s = node["s"]
        assert isinstance(s, int) and s >= 1
        stats["request_nodes"] += 1
        nj = jobs + [s]
        stats["max_jobs"] = max(stats["max_jobs"], len(nj))
        o = OPT(nj)
        for i in range(m):                      # ALL algorithm choices
            stats["alg_branches"] += 1
            child = node["c"].get(str(loads[i]))
            assert child is not None, f"missing child for load {loads[i]} at jobs {nj}"
            nl = list(loads); nl[i] += s
            if child == "W":
                assert q * max(nl) >= p * o, f"false W leaf: loads {nl} jobs {nj} OPT {o}"
                stats["leaves"] += 1
            else:
                visit(child, sorted(nl), nj)
    visit(T["root"], [0] * m, [])
    assert stats["leaves"] > 0 and stats["request_nodes"] > 0
    print(f"VALID {path}: m={m} ratio {p}/{q}={p/q:.6f}; request nodes={stats['request_nodes']}, "
          f"algorithm branches checked={stats['alg_branches']}, winning leaves={stats['leaves']}, "
          f"max jobs={stats['max_jobs']}, distinct OPT instances={len(cache)}")

if __name__ == "__main__":
    ok = True
    for f in sys.argv[1:]:
        try:
            main(f)
        except AssertionError as e:
            ok = False
            print(f"INVALID {f}: {e}")
    sys.exit(0 if ok else 1)
