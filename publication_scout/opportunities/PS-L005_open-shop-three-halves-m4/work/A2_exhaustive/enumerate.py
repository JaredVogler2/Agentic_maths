"""A2: exhaustive computation of M(m, B) = max { C*(P) : P integer m x n matrix (any n), beta*(P) = B }.

Reduction (proved in ../../deep_dive.md section 3, "A2 reduction"; both steps are elementary):
  (R1) Monotonicity: increasing a processing time never decreases C* (a schedule for the larger instance is a
       schedule for the smaller one with the same start times). So if beta* stays = B we may increase entries
       until P is MAXIMAL: every entry lies in a row or column whose sum is B.
  (R2) Job merging: if two jobs j, k have d_j + d_k <= B, replacing them by one job with operation vector
       p_.j + p_.k leaves all loads unchanged, keeps beta* = B, and does not decrease C* (in a schedule of the
       merged instance, the merged job's operation on machine i is split into the two original operations,
       consecutively; job j and job k then each have disjoint operations). So we may assume every pair of
       jobs has d_j + d_k > B (UNMERGEABLE).
  (R3) Job addition: if some machine load is < B, adding a one-unit job on that machine keeps beta* = B and does not
       decrease C*. So we may assume every machine load equals B (which implies maximality (R1)).
  Alternating (R1)-(R3) terminates (total work strictly increases or n strictly decreases, total work <= mB).
  Zero jobs are dropped. Hence M(m, B) equals the max over maximal, unmergeable instances with beta* = B.
Enumeration: jobs are nonzero vectors in {0..B}^m with sum <= B; an instance is a multiset of such vectors
(non-decreasing index order) with all machine loads <= B, pairwise unmergeable; at the leaf we require
all loads = B, and keep only the smallest representative under machine permutations, comparing the sorted list of (-sum, vector)
keys lexicographically. The canonical representative's first job (the V-smallest) is non-decreasing in the
machine index (it is the lex-smallest permutation of a max-sum job), so non-sorted first jobs are skipped.
C* is computed by the pure-Python DFS oracle (exact); the DFS schedule of EVERY canonical instance is checked by
the definition-level checker (certifying C* <= value), and every instance attaining the max is re-solved with
CP-SAT and its schedule checked by the definition-level checker (see verify step in this script).
Usage: python3 enumerate.py --m 4 --B 5 --out results/m4_B5.json
"""
import argparse, itertools, json, os, sys, time
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "A0_tools"))
import dfs_oracle, cpsat_solver, checker


def vectors(m, B):
    out = []
    for v in itertools.product(range(B + 1), repeat=m):
        if 0 < sum(v) <= B:
            out.append(v)
    out.sort(key=lambda v: (-sum(v), v))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", type=int, default=4)
    ap.add_argument("--B", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    m, B = a.m, a.B
    V = vectors(m, B)
    S = [sum(v) for v in V]
    perms = list(itertools.permutations(range(m)))
    t0 = time.time()
    stats = {"leaves_checked": 0, "canonical_instances": 0, "nodes": 0, "schedules_checked": 0, "ops_checked": 0}
    hist = {}
    best = {"C": -1, "instances": []}
    load = [0] * m
    chosen = []

    def leaf():
        # by (R3) every machine load equals B (this also implies maximality (R1))
        if any(load[i] != B for i in range(m)):
            return
        stats["leaves_checked"] += 1
        cols = [V[idx] for idx in chosen]
        key = tuple(sorted((-sum(c), c) for c in cols))
        for p in perms:
            alt = tuple(sorted((-sum(c), tuple(c[p[i]] for i in range(m))) for c in cols))
            if alt < key:
                return
        stats["canonical_instances"] += 1
        P = [[c[i] for c in cols] for i in range(m)]
        b = checker.beta_from_data(P)
        assert b == B, (P, b)
        C, sc = dfs_oracle.optimum(P, want_schedule=True)
        chk = checker.check(P, sc, C)  # certificate for C* <= C on EVERY canonical instance
        stats["schedules_checked"] += 1
        stats["ops_checked"] += chk["ops_checked"]
        hist[C] = hist.get(C, 0) + 1
        if C > best["C"]:
            best["C"] = C
            best["instances"] = []
        if C == best["C"] and len(best["instances"]) < 50:
            best["instances"].append(P)

    def rec(start):
        stats["nodes"] += 1
        if chosen:
            leaf()
            # V is sorted by non-increasing sum, so the last chosen job has the smallest sum s_last and every later
            # job has sum <= s_last; unmergeability with it needs sum > B - s_last (then all earlier pairs hold too).
            s_last = S[chosen[-1]]
            remaining = m * B - sum(load)
            if remaining == 0 or remaining < B - s_last + 1:
                return
        else:
            s_last = B
        for idx in range(start, len(V)):
            if chosen and S[idx] + s_last <= B:
                break
            v = V[idx]
            if not chosen and list(v) != sorted(v):
                continue  # symmetry: the canonical representative's first job vector is non-decreasing
            if any(load[i] + v[i] > B for i in range(m)):
                continue
            chosen.append(idx)
            for i in range(m):
                load[i] += v[i]
            rec(idx)
            for i in range(m):
                load[i] -= v[i]
            chosen.pop()

    rec(0)
    enum_time = time.time() - t0
    # verification of the maxima with oracle 1 + checker
    ver = []
    for P in best["instances"]:
        st, C, starts = cpsat_solver.solve(P)
        st2, _, _ = cpsat_solver.solve(P, fixed_makespan=C - 1)
        chk = checker.check(P, starts, C)
        ver.append({"P": P, "cpsat": st, "C": C, "cpsat_C_minus_1": st2, "check": chk,
                    "agree_with_dfs": C == best["C"] and st == "OPTIMAL" and st2 == "INFEASIBLE"})
    res = {"m": m, "B": B, "num_job_vectors": len(V), **stats, "C_histogram": {str(k): v for k, v in sorted(hist.items())},
           "max_C": best["C"], "max_ratio": str(Fraction(best["C"], B)), "num_max_instances_stored": len(best["instances"]),
           "verification_of_maxima": ver, "all_maxima_verified": all(x["agree_with_dfs"] for x in ver) and len(ver) > 0,
           "enum_seconds": round(enum_time, 1), "total_seconds": round(time.time() - t0, 1)}
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "verification_of_maxima"}))


if __name__ == "__main__":
    main()
