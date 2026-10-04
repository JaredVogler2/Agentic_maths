# PS-L073 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L073 (scout TCPE-03, tier C, tracks P, O, scout promise 4).

**Question (verbatim from the lead):** "For the standard least-cost pipe-sizing benchmarks of Bragalli et al. (2012),
compute certified global optima or tighter lower bounds for the instances still open after Tasseff et al.:
foss_poly_1 (LB 27,269.65 / UB 28,462.34), pescara (LB 1,708,090.52 / UB about 1,790,000 [Zheng et al. 2017]),
modena (LB 2,206,914.89 [Raghunathan 2013] / UB about 2,560,000 [Artina et al. 2012]); and Balerma (443 nodes), which
is only addressed heuristically to the scout's knowledge."

Lead's strongest known result, verification route, compute scale, quick-reject reasons: see the raw record (free
solvers may be too slow; benchmark definitions differ across papers).

## Comparative-advantage paragraph (§5)
The credible levers are 5 (open benchmark instances) and 6 (transfer of MIP machinery), plus 4 (re-checking fragile
published numbers). Checking an upper bound is cheap and exact-ish (F02: a 50-digit hydraulic re-solve in about a
second). But closing foss_poly_1 or modena needs a strong global B&B: S1 ran Gurobi for two days on a 36-core node and
stopped at 4.2% and 33.8% gaps; MINLPLib's SCIP runs leave modena at 2,135,827 vs 2,580,380. This program has 2 cores,
HiGHS/CP-SAT and no Gurobi; the pilot OA solver needs about 70 s per MILP on the 8-pipe shamir instance (F04). The
field is not blocked by tedium or by a missing certificate idea; it is blocked by solver strength and node throughput,
where an agent has no edge. The one place an agent does have an edge is auditing: independent re-checks of published
bounds exposed tolerance artefacts (F03). Verdict: weak advantage for the original question (criterion 3 = 2),
moderate for an audit reframe.
