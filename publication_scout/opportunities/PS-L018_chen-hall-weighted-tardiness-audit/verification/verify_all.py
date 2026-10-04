"""One-command verification for PS-L018 (run from this folder: python3 verify_all.py).

V1  DP correctness on generic instances: dp_exact3 (UB = cost of a verified schedule) vs brute-force permutation
    enumeration on random instances with N <= 8 (exact integers).
V2  Reduction table re-check: for every graph on n <= 4 vertices, rebuild the instance, re-evaluate with
    check_schedule.py (a) the canonical schedule of the best x (cost must equal the claimed (29) value), and
    (b) re-run dp_exact3 with UB = claimed - 1: it must report NONE (no schedule cheaper than claimed exists).
    Together (a)+(b) certify OPT = claimed exactly.
V3  Negative controls:
    NC1 mutated schedules (release violation, overlap, missing job) are rejected by check_schedule.py;
    NC2 mutated instance (every B_g released together with A_g, i.e. the "+1" removed) -> dp finds a
        schedule cheaper than the paper formula for the unmutated construction (the audit pipeline detects
        a discrepancy when one exists);
    NC3 mutated formula (P/2 -> P/2 + 1) is rejected against the exact optimum;
    NC4 dp with UB = OPT - 1 returns NONE and with UB = OPT returns OPT (on V1 instances).
Prints the number of objects checked for each part. Exit code 0 iff everything passes.
"""
import itertools
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A1 = os.path.join(HERE, "..", "work", "A1_reduction_audit")
sys.path.insert(0, A1)
sys.path.insert(0, HERE)

from check_schedule import check  # noqa: E402
from construct import graph_delta, build_instance, claimed_opt, canonical_schedule  # noqa: E402
import networkx as nx  # noqa: E402

DP = os.path.join(A1, "dp_exact3")
if not os.path.exists(DP):
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", DP, DP + ".cpp"], check=True)


def run_dp(p, jobs, ub):
    inp = f"{len(jobs)} {p} {ub}\n" + "".join(f"{r} {d} {w}\n" for r, d, w in jobs)
    out = subprocess.run([DP], input=inp, capture_output=True, text=True, timeout=1500).stdout.split()
    return None if out[0] == "NONE" else int(out[0])


def perm_opt(p, jobs):
    best = None
    for perm in itertools.permutations(range(len(jobs))):
        C, F = 0, 0
        starts = [0] * len(jobs)
        for j in perm:
            r, d, w = jobs[j]
            s = max(r, C)
            starts[j] = s
            C = s + p
        F = check(p, jobs, starts)
        best = F if best is None else min(best, F)
    return best


def main():
    ok = True
    # V1 + NC4
    rng = random.Random(4242)
    n1 = n4 = 0
    for it in range(300):
        N = rng.randint(1, 7)
        p = rng.randint(1, 6)
        jobs = [(rng.randint(0, 20), rng.randint(0, 30), rng.randint(1, 9)) for _ in range(N)]
        opt = perm_opt(p, jobs)
        ub = opt + rng.randint(0, 50)
        got = run_dp(p, jobs, ub)
        n1 += 1
        if got != opt:
            ok = False
            print("V1 FAIL", p, jobs, opt, got)
        if opt > 0:
            n4 += 1
            if run_dp(p, jobs, opt - 1) is not None or run_dp(p, jobs, opt) != opt:
                ok = False
                print("NC4 FAIL", p, jobs)
    print(f"V1: dp_exact3 == permutation brute force on {n1} random instances (N<=7): {'PASS' if ok else 'FAIL'}")
    print(f"NC4: dp(UB=OPT-1)=NONE and dp(UB=OPT)=OPT on {n4} instances")
    # V2
    n2 = 0
    for n in (2, 3, 4):
        for G in nx.graph_atlas_g():
            if G.number_of_nodes() != n:
                continue
            F = sorted((min(a, b) + 1, max(a, b) + 1) for a, b in G.edges())
            D, Gamma = graph_delta(n, F)
            jb, par = build_instance(n, D)
            cl, best = claimed_opt(n, D, par)
            jobs = [(j["r"], j["d"], j["w"]) for j in jb]
            # best x
            bx = None
            for mask in range(1 << n):
                x = [(mask >> i) & 1 for i in range(n)]
                s = sum(D[e] for e in D if x[e[0] - 1] != x[e[1] - 1])
                if s == best:
                    bx = x
                    break
            st = canonical_schedule(n, bx, jb, par)
            val = check(par["P"], jobs, [st[j["name"]] for j in jb])
            none_below = run_dp(par["P"], jobs, cl - 1) is None
            n2 += 1
            if val != cl or not none_below:
                ok = False
                print("V2 FAIL", n, F, val, cl, none_below)
    print(f"V2: OPT == Chen-Hall (29) certified (feasible schedule at claimed cost + DP proves none cheaper) "
          f"for {n2} graphs (all graphs on 2..4 vertices): {'PASS' if ok else 'FAIL'}")
    # NC1
    p = 3
    jobs = [(0, 3, 1), (2, 6, 2), (4, 9, 1)]
    good = [0, 3, 6]
    assert check(p, jobs, good) == 1 * 0 + 2 * 0 + 1 * 0
    bad = [[0, 2, 6], [-1, 3, 6], [0, 3], [0, 3, 5]]
    rej = 0
    for s in bad:
        try:
            check(p, jobs, s)
        except ValueError:
            rej += 1
    print(f"NC1: {rej}/{len(bad)} mutated schedules rejected")
    ok &= rej == len(bad)
    # NC2: remove the +1 offset of B releases for the n=3 path graph
    n = 3
    F = [(1, 2), (1, 3)]
    D, Gamma = graph_delta(n, F)
    jb, par = build_instance(n, D)
    cl, best = claimed_opt(n, D, par)
    jobs_mut = [(j["r"] - (1 if j["kind"] == "B" else 0), j["d"], j["w"]) for j in jb]
    opt_mut = run_dp(par["P"], jobs_mut, par["K"])
    det = opt_mut is not None and opt_mut != cl
    print(f"NC2: mutated instance (B released with A): exact OPT={opt_mut} vs formula {cl} -> discrepancy detected: {det}")
    ok &= det
    # NC3: wrong formula rejected
    jobs = [(j["r"], j["d"], j["w"]) for j in jb]
    wrong = par["K"] - (par["P"] // 2 + 1) * best
    opt = run_dp(par["P"], jobs, par["K"])
    rejected = (opt != wrong)
    print(f"NC3: mutated formula value {wrong} vs exact {opt}: rejected={rejected}")
    ok &= rejected
    print("ALL PASS" if ok else "SOME CHECK FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
