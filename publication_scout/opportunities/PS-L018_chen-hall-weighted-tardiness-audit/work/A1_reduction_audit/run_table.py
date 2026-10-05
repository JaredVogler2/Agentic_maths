"""Audit table for Chen-Hall (arXiv:2609.28751v1) Proposition 2 / Theorem 1.

Modes:
  python3 run_table.py <n> exact     all atlas graphs on n vertices; DP (exact) + SCIP + LP-dual certificate
  python3 run_table.py <n> scip      all atlas graphs on n vertices; SCIP + LP-dual certificate only (no DP)
  python3 run_table.py <n> scip_range <lo> <hi>   same, atlas graphs with index lo <= i < hi among the n-vertex graphs
  python3 run_table.py <n> delta <count> <seed> <dmax> [exact|scip]
                                    random positive integer coefficient arrays Delta on K_n (Prop. 2 general form)

Per instance:
  * structural checks: N = 2n^2; d_j >= r_j + P (Thm 1 / (19)-(20)); Lemma 1 exact margins (12),(13)/(17),
    (14)/(18),(15); (19),(20); P even; reference schedule (Sec. 3.2) feasible with cost exactly K;
  * claimed OPT by (29) (brute-force max over x in {0,1}^n); for graph Deltas also the (32) form;
  * canonical schedule of every x evaluated by the definition-level checker equals (29) (C(x) identity);
  * exact OPT by dp_exact3 (generic C++ DP, exact integers, UB = K = verified reference cost) [exact mode];
  * SCIP time-indexed MIP optimum (solver-reported), its schedule re-evaluated exactly;
  * exact LP-dual lower bound (lp_dual_cert.py) and its gap to the claimed value;
  * (31) threshold equivalence for every kappa = 1..|F|: OPT <= K* iff maxcut >= kappa (graph mode).
Output: one JSON line per instance on stdout.
"""
import json
import math
import random
import subprocess
import sys
import time
from itertools import combinations

import networkx as nx

from construct import graph_delta, build_instance, claimed_opt, canonical_schedule, cost
from dump import dump
from lp_dual_cert import lp_certificate
from solve_mip import solve_scip

HERE = __file__.rsplit("/", 1)[0] or "."


def maxcut(n, F):
    best = 0
    for mask in range(1 << n):
        best = max(best, sum(1 for a, b in F if ((mask >> (a - 1)) & 1) != ((mask >> (b - 1)) & 1)))
    return best


def structural(n, jobs, p):
    P, L, M, K, U, Q, V = p["P"], p["L"], p["M"], p["K"], p["U"], p["Q"], p["V"]
    Fsum = sum(p["F"].values())
    fs = sum(p["f"].values())
    out = {}
    out["N_ok"] = len(jobs) == 2 * n * n
    out["d_ge_r_plus_P"] = all(j["d"] >= j["r"] + P for j in jobs)
    out["eq12"] = (P == M * L) and P > 1
    delta = 2 * p["P0"] * p["fmin"] * Q - p["G"]
    out["eq13_17"] = (min(p["F"].values()) * (2 * P + 1) - K == Q * (delta + p["fmin"])) and 1 <= delta <= 2 * p["P0"] * p["fmin"]
    out["eq14_18"] = U * L - V * (2 * M + 1) * P - Fsum == Q * (U + 1)
    out["eq15"] = (P * U - Fsum == Q * (p["P0"] * U - fs)) and P * U > Fsum
    H = p["H"]
    out["eq19"] = max(j["r"] for j in jobs if j["kind"] in "AB") == H - 3 * P
    out["eq20"] = min(j["d"] for j in jobs if j["kind"] in "AB") == H - P + L
    out["P_even"] = P % 2 == 0
    ref = canonical_schedule(n, [1] * n, jobs, p)
    out["ref_cost_eq_K"] = cost(jobs, P, ref) == K
    return out


def dp(jobs, P, ub, timeout):
    t = time.time()
    r = subprocess.run([HERE + "/dp_exact3"], input=dump(jobs, P, ub), capture_output=True, text=True, timeout=timeout)
    tok = r.stdout.split()
    return (None if tok[0] == "NONE" else int(tok[0])), int(tok[1]), time.time() - t


def audit(n, D, F=None, Gamma=None, timeout=1500, exact=True):
    jobs, p = build_instance(n, D)
    rec = dict(n=n, edges=F, Gamma=Gamma, Delta=None if F is not None else {f"{a}-{b}": v for (a, b), v in D.items()},
               N=len(jobs), P=p["P"], K=p["K"])
    rec["structural"] = structural(n, jobs, p)
    rec["structural_all_ok"] = all(rec["structural"].values())
    cl, best = claimed_opt(n, D, p)
    rec["claimed_opt"] = cl
    if Gamma is not None:
        alt = 0
        for mask in range(1 << n):
            x = [(mask >> i) & 1 for i in range(n)]
            s = sum(x)
            c = sum(1 for a, b in F if x[a - 1] != x[b - 1])
            alt = max(alt, Gamma * c + s * (n - s))
        rec["eq32_consistent"] = (cl == p["K"] - p["P"] // 2 * alt)
    ok = True
    for mask in range(1 << n):
        x = [(mask >> i) & 1 for i in range(n)]
        val = cost(jobs, p["P"], canonical_schedule(n, x, jobs, p))
        pred = p["K"] - p["P"] // 2 * sum(Dv for (a, b), Dv in D.items() if x[a - 1] != x[b - 1])
        ok &= (val == pred)
    rec["canonical_eq29_all_x"] = ok
    t0 = time.time()
    sr = solve_scip(jobs, p["P"], p["K"], time_limit=timeout)
    rec["scip_status"] = sr["status"]
    rec["scip_opt_exact_eval"] = cost(jobs, p["P"], sr["start"]) if "start" in sr else None
    rec["scip_match"] = (sr["status"] == "optimal" and rec["scip_opt_exact_eval"] == cl)
    rec["scip_wall"] = round(time.time() - t0, 2)
    lc = lp_certificate(jobs, p["P"], p["K"])
    rec["lp_cert_LB_ceil"] = math.ceil(lc["LB"])
    rec["lp_cert_gap"] = cl - math.ceil(lc["LB"])
    if exact:
        opt, states, wall = dp(jobs, p["P"], p["K"], timeout)
        rec.update(exact_opt=opt, dp_states=states, dp_wall=round(wall, 2), match=(opt == cl))
    else:
        opt = rec["scip_opt_exact_eval"] if sr["status"] == "optimal" else None
    if Gamma is not None and opt is not None:
        mc = maxcut(n, F)
        rec["maxcut"] = mc
        rec["n_kappa"] = len(F)
        rec["threshold_equiv_all_kappa"] = all(
            (opt <= p["K"] - p["P"] // 2 * Gamma * kap) == (mc >= kap) for kap in range(1, len(F) + 1))
    return rec


def atlas_graphs(n):
    for G in nx.graph_atlas_g():
        if G.number_of_nodes() == n:
            yield sorted((a + 1, b + 1) if a < b else (b + 1, a + 1) for a, b in G.edges())


if __name__ == "__main__":
    n = int(sys.argv[1])
    mode = sys.argv[2]
    if mode in ("exact", "scip", "scip_range"):
        lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if mode == "scip_range" else (0, 10**9)
        for gi, F in enumerate(atlas_graphs(n)):
            if not (lo <= gi < hi):
                continue
            D, Gamma = graph_delta(n, F)
            rec = audit(n, D, F=F, Gamma=Gamma, exact=(mode == "exact"))
            rec["atlas_index_within_n"] = gi
            print(json.dumps(rec), flush=True)
    elif mode == "delta":
        count, seed, dmax = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        exact = (len(sys.argv) <= 6 or sys.argv[6] == "exact")
        rng = random.Random(seed)
        for it in range(count):
            D = {e: rng.randint(1, dmax) for e in combinations(range(1, n + 1), 2)}
            if it == 0:
                D = {e: 1 for e in D}            # all-ones (K_n only)
            if it == 1:
                D = {e: dmax for e in D}         # all-max
            print(json.dumps(audit(n, D, exact=exact)), flush=True)
