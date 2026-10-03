#!/usr/bin/env python3
"""Second, independent exact computation of KE-Opt optima for small instances (different enumeration code and a
different solver from the search code): enumerate every cycle (2..K RDPs) and every chain (NDD + 1..L-1 RDPs)
straight from the JSON by DFS, then solve the set-packing problem with OR-Tools CP-SAT (exact, integer).
Compares with RESULT.json files' primal_value. Usage: independent_optimum_cpsat.py RESULT.json [...]
Instance path is taken from the result's 'instance' field under --inst-dir (default /tmp/kep/inst)."""
import json, sys, os
from ortools.sat.python import cp_model


def optimum(inst_path, K, L, weighted, tlim=600):
    raw = json.load(open(inst_path))["data"]
    ndd = sorted(k for k, v in raw.items() if v.get("altruistic") is True)
    rdp = sorted((k for k in raw if k not in set(ndd)), key=int)
    succ = {k: [str(m["recipient"]) for m in raw[k].get("matches", [])] for k in raw}
    wt = {(k, str(m["recipient"])): (m["score"] if weighted else 1) for k in raw for m in raw[k].get("matches", [])}
    pos = {k: i for i, k in enumerate(rdp)}
    items = []  # (vertex set, weight)
    for s in rdp:  # cycles whose smallest-index vertex is s
        def dfs(path, w):
            u = path[-1]
            for v in succ[u]:
                if v == s and len(path) >= 2:
                    items.append((tuple(path), w + wt[(u, v)]))
                elif v in pos and pos[v] > pos[s] and v not in path and len(path) < K:
                    dfs(path + [v], w + wt[(u, v)])
        dfs([s], 0)
    ncyc = len(items)
    for n in ndd:
        def dfc(path, w):
            items.append((tuple(path), w))
            if len(path) - 1 >= L - 1:
                return
            for v in succ[path[-1]]:
                if v not in path:
                    dfc(path + [v], w + wt[(path[-1], v)])
        for v in succ[n]:
            dfc([n, v], wt[(n, v)])
    m = cp_model.CpModel()
    x = [m.NewBoolVar("") for _ in items]
    byv = {}
    for i, (vs, _) in enumerate(items):
        for v in vs:
            byv.setdefault(v, []).append(x[i])
    for v, l in byv.items():
        m.AddAtMostOne(l)
    m.Maximize(sum(w * x[i] for i, (_, w) in enumerate(items)))
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = tlim
    st = s.Solve(m)
    return (int(s.ObjectiveValue()) if st == cp_model.OPTIMAL else None), ncyc, len(items) - ncyc, s.StatusName(st)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    d = "/tmp/kep/inst"
    for a in sys.argv[1:]:
        if a.startswith("--inst-dir="): d = a.split("=", 1)[1]
    n = 0; bad = 0
    for f in args:
        r = json.load(open(f))
        if "primal_value" not in r or r.get("mip_status") != "Optimal":
            continue
        opt, nc, nch, st = optimum(os.path.join(d, r["instance"]), r["K"], r["L"], r["weighted"])
        n += 1
        ok = opt == r["primal_value"]
        bad += not ok
        print(f"{'OK ' if ok else 'MISMATCH'} {os.path.basename(f)}: CP-SAT {opt} ({st}; {nc} cycles, {nch} chains) vs search {r['primal_value']}")
    print(f"compared {n} optima, {bad} mismatches")
    if n == 0 or bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
