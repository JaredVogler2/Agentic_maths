#!/usr/bin/env python3
"""Definition-level checker for KE-Opt solutions (independent of the search code: own parser, no shared data
structures). Definition (Barkel, Colley, Delorme, Manlove, Pettersson, EJOR 2025, Sec. 3.1):
  * a cycle <v1..vk,v1> with 2 <= k <= K distinct RDPs, every arc (vi,vi+1) and (vk,v1) present;
  * a chain <v0,v1,..,v_{l-1},tau>, v0 an NDD, v1.. RDPs, arcs present, length l (arcs incl. the one to tau) <= L,
    i.e. at most L-1 RDPs; arcs to tau have weight 0;
  * all cycles and chains vertex-disjoint; objective = sum of arc 'score' (weighted) or number of real arcs (unweighted).
Usage: check_solution.py INSTANCE.json RESULT.json [more RESULT.json ...]
  RESULT.json must contain K, L, weighted, primal_value, solution{cycles,chains} (vertex ids = JSON keys).
Exit code 1 on any violation or if nothing was checked.
"""
import json, sys


def check(inst_path, res):
    raw = json.load(open(inst_path))["data"]
    ndd = {k for k, v in raw.items() if v.get("altruistic") is True}
    w = {}
    for k, v in raw.items():
        for m in v.get("matches", []):
            w[(k, str(m["recipient"]))] = m["score"]
    K, L, weighted = res["K"], res["L"], res["weighted"]
    used = set(); total = 0; errs = []
    cyc = res["solution"]["cycles"]; chs = res["solution"]["chains"]
    for c in cyc:
        c = [str(x) for x in c]
        if not (2 <= len(c) <= K): errs.append(f"cycle length {len(c)} not in [2,{K}]: {c}")
        if len(set(c)) != len(c): errs.append(f"repeated vertex in cycle {c}")
        for i in range(len(c)):
            u, v = c[i], c[(i + 1) % len(c)]
            if u in ndd: errs.append(f"NDD {u} in cycle")
            if (u, v) not in w: errs.append(f"missing arc {u}->{v}"); continue
            total += w[(u, v)] if weighted else 1
        for x in c:
            if x in used: errs.append(f"vertex {x} used twice")
            used.add(x)
    for ch in chs:
        ch = [str(x) for x in ch]
        if ch[0] not in ndd: errs.append(f"chain does not start at an NDD: {ch}")
        if any(x in ndd for x in ch[1:]): errs.append(f"NDD inside chain {ch}")
        if len(ch) > L: errs.append(f"chain {ch} has {len(ch)} arcs incl. tau > L={L}")
        if len(ch) < 2: errs.append(f"empty chain {ch}")
        for i in range(len(ch) - 1):
            u, v = ch[i], ch[i + 1]
            if (u, v) not in w: errs.append(f"missing arc {u}->{v}"); continue
            total += w[(u, v)] if weighted else 1
        for x in ch:
            if x in used: errs.append(f"vertex {x} used twice")
            used.add(x)
    if total != res["primal_value"]:
        errs.append(f"objective mismatch: recomputed {total} vs claimed {res['primal_value']}")
    return errs, total, len(cyc) + len(chs)


def main():
    inst = sys.argv[1]; files = sys.argv[2:]
    nchecked = 0; bad = 0
    for f in files:
        res = json.load(open(f))
        if "solution" not in res:
            print(f"SKIP {f}: no solution"); continue
        errs, total, nobj = check(inst, res)
        nchecked += 1
        if errs:
            bad += 1; print(f"FAIL {f}: {errs[:5]}")
        else:
            print(f"OK {f}: {nobj} exchanges, objective {total}")
    print(f"checked {nchecked} solutions, {bad} failed")
    if nchecked == 0 or bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
