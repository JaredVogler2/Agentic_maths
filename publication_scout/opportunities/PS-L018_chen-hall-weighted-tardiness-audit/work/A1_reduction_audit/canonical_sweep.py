"""Cheap sweep beyond the exact-solve range: for every atlas graph on n vertices (n <= 7), check the structural
claims (Lemma 1 margins, (19), (20), d_j >= r_j + P, N = 2n^2, P even, reference schedule cost = K) and that the
canonical schedule of EVERY x in {0,1}^n is feasible with definition-level cost equal to (29)
(Proposition 2's cost identity for canonical schedules), and (32) consistency. This does NOT check optimality."""
import sys, json
from run_table import atlas_graphs, structural
from construct import graph_delta, build_instance, canonical_schedule, cost, claimed_opt
n = int(sys.argv[1])
ng = nx_ = 0; nok = 0; nsched = 0
for F in atlas_graphs(n):
    D, Gamma = graph_delta(n, F)
    jobs, p = build_instance(n, D)
    ok = all(structural(n, jobs, p).values())
    for mask in range(1 << n):
        x = [(mask >> i) & 1 for i in range(n)]
        val = cost(jobs, p["P"], canonical_schedule(n, x, jobs, p))
        s = sum(1 for a, b in F if x[a-1] != x[b-1]); k = sum(x)
        pred29 = p["K"] - p["P"] // 2 * sum(Dv for (a, b), Dv in D.items() if x[a-1] != x[b-1])
        pred30 = p["K"] - p["P"] // 2 * (Gamma * s + k * (n - k))
        ok &= (val == pred29 == pred30)
        nsched += 1
    ng += 1; nok += ok
print(f"n={n}: graphs={ng} all-checks-ok={nok} canonical schedules evaluated={nsched}")
