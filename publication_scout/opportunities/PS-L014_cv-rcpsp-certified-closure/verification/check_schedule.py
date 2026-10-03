#!/usr/bin/env python3
"""Definition-level RCPSP schedule checker (standard library only; shares no code with the solver).

Instance format (OR&S .rcp / Patterson): tokens: n K; capacities R_1..R_K; then for each activity j=1..n:
duration d_j, demands r_j1..r_jK, number of successors s_j, successor ids (1-based).
Schedule file: JSON {"instance": path, "starts": [S_1..S_n]} (1-based activity order, list index 0 = activity 1).
Checks: integer starts >= 0; for every arc (i,j): S_i + d_i <= S_j; for every resource k and every integer time t in
[0, makespan): sum of r_jk over activities with S_j <= t < S_j + d_j is <= R_k. Makespan = max_j S_j + d_j.
"""
import json, sys

def read_rcp(path):
    tok = open(path).read().split()
    v = [int(x) for x in tok]
    p = 0
    n, K = v[0], v[1]; p = 2
    cap = v[p:p + K]; p += K
    dur, dem, succ = [], [], []
    for j in range(n):
        dur.append(v[p]); p += 1
        dem.append(v[p:p + K]); p += K
        s = v[p]; p += 1
        succ.append(v[p:p + s]); p += s
    assert p == len(v), (path, p, len(v))
    return n, K, cap, dur, dem, succ

def check(inst_path, starts):
    n, K, cap, dur, dem, succ = read_rcp(inst_path)
    assert len(starts) == n, "wrong number of start times"
    for s in starts:
        assert isinstance(s, int) and s >= 0, "start not a non-negative integer"
    narcs = 0
    for i in range(n):
        for j in succ[i]:
            narcs += 1
            if starts[i] + dur[i] > starts[j - 1]:
                return False, "precedence %d->%d violated" % (i + 1, j), None
    ms = max(starts[i] + dur[i] for i in range(n))
    ntime = 0
    for t in range(ms):
        for k in range(K):
            use = sum(dem[j][k] for j in range(n) if starts[j] <= t < starts[j] + dur[j])
            ntime += 1
            if use > cap[k]:
                return False, "resource %d over capacity at t=%d (%d>%d)" % (k + 1, t, use, cap[k]), None
    return True, "ok: %d activities, %d arcs, %d (time,resource) points checked" % (n, narcs, ntime), ms

if __name__ == "__main__":
    nchecked = 0; nbad = 0
    for f in sys.argv[1:]:
        d = json.load(open(f))
        ok, msg, ms = check(d["instance"], d["starts"])
        claimed = d.get("makespan")
        if ok and claimed is not None and claimed != ms:
            ok, msg = False, "claimed makespan %s != recomputed %s" % (claimed, ms)
        nchecked += 1; nbad += (not ok)
        print(("PASS" if ok else "FAIL"), f, "makespan=%s" % ms, msg)
    print("CHECKED %d schedule files, %d FAIL" % (nchecked, nbad))
    if nchecked == 0: print("ERROR: nothing checked"); sys.exit(2)
    sys.exit(1 if nbad else 0)
