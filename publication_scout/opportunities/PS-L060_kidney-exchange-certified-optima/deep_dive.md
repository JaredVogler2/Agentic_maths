# PS-L060 deep dive: certified optima for the open instances of the Barkel et al. KEP benchmark

Run: 2026-10-03, claude/jolly-faraday-7qhvlh, deep-dive agent. Lead class (brief §5.1): rank 2, open benchmark
instances with a certificate route (health-care operations).

## 1. Frozen statement

**Source wording (S1, arXiv:2504.04091v2, Sec. 4.3, p. 39):** "Some instances remain unsolved, in particular weighted
instances with many RDPs, few NDDs and/or high maximum cycle or chain length limits. Nevertheless, the existing
methods are likely to be sufficient for solving current real-life KE-Opt instances." Sec. 5 lists "Dealing with
challenging KE-Opt instances" as a future direction ("there is still scope for new ideas and techniques to emerge").

**Problem (S1 Sec. 3.1, verbatim definitions):** "a feasible solution is defined as a set of exchanges, that is, a
collection of vertex-disjoint cycles and chains respecting their respective length limits. The objective of KE-Opt
is to find a feasible solution of maximum weight." A cycle has 2..K RDPs; "a chain of length l, denoted as
<v0, v1, ..., v_{l-1}, tau> ... The length l of a chain is constrained to be at most L. Note that in our definition of
l and L, we include the donation to the terminal node tau." Arcs to tau have weight 0 (S1 Sec. 4.1.3); weighted
instances use the JSON `score` (1..90 in the released files; S1 says {1,...,91}, see caveat), unweighted use 1.

**Instance set (S1 Sec. 4.1.3):** |R| in {50,100,200,500,750,1000}, |N| in {0.05,0.10,0.20}|R|, 10 graphs each
(180 graphs), x weighted/unweighted x K in {3,4,5,6} x L in {K, K+1, 2K} = 4,320 instances; 3600 s, 1 thread,
Gurobi 10.0.3 / CPLEX 22.1.1, 32 GiB.

**Question for this lead:** which of the 4,320 instances has no method proved optimal within the limit, and can a
few of them be closed with a verified primal solution plus a certified bound (exact LP dual bound, or a certified
branch-and-bound proof)?

**Ambiguities recorded:** (i) the web app reports results per 10-instance group (|R|, |N|, K, L, weighted), not per
instance, so the per-instance open set is not identifiable from public data (only bounds on its size per group);
(ii) S1 says weights are sampled from {1,...,91} but the released files contain scores 1..90 and the released code
reads the score unchanged; the reproduction below matches S1's published averages using the file scores, so the
files are what was solved; (iii) the data README describes a "patients" key, the files have "recipients"
(harmless; unused).

## 2. Prior-art audit (§12) and novelty gate

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | S15 position-indexed formulations (UNVERIFIED_FROM_MEMORY); S8 generator (metadata) | PIEF/PICEF are the base formulations; S1 Sec. 2-3 surveys 2004-2025 in full |
| strongest current work | yes | S1 full text; S5 abstract + detailed results xlsx (2026-10-03) | S1's best weighted method is PIEF-CYCLE+PIEF-CHAIN (Gurobi); S5 (IJOC 2025) BPC is newer and not among S1's 49 methods |
| papers citing the strongest work | yes (S2 API) | 6 citing works of S1, 2025-26 citing works of S6 (S11, S12); OpenAlex blocked (rate limit) | none re-solves S1's instances |
| exact equations / distinctive numbers | yes | "4,320 instances", "4320 instances", "KEP survey instances" web search (extended) | only S1 itself |
| equivalent formulations / older terminology | partly | "kidney exchange" + branch-and-price / long chains searches | BP-MDD (S6), KidneyExchange.jl (S7), BPC (S5) |
| recent preprints (last 24 months) | yes | arXiv API newest 60 kidney-exchange papers to 2026-09-17 (S13) | FPT/fairness/mechanism papers; no exact-benchmark preprint |
| theses / dissertations | no | not searched (time) | gap: Barkel (Tilburg) PhD thesis may exist; check next |
| code and data repositories | yes | S2 (downloaded), S3, S4 (queried), S5 repo | per-instance results of S1 not published as a file |
| author pages / errata | partly | S3 README, S4 page | no errata found; weight-range wording discrepancy (ambiguity ii) |
| negative results | yes | S5 xlsx | the same generator family is hard for the 2025 BPC too: Delorme2023_MB 400 pairs K=5..8: 0/20 solved per K; KEP_hard 500-1000 pairs: most not solved by BPC or HPIEF |
| source that poses the question verbatim | yes | S1 Sec. 4.3 and Sec. 5 (quoted above) | posed as an observation and a direction, not as a named open problem list |
| competition | yes (2026-10-03) | S11-S13; no AI-credited activity; S5 group (Lille/Paris) and S1 group (Glasgow/Tilburg) are active | low AI competition; but expert groups with Gurobi + BPC codes can close instances quickly if they choose |
| "assume it is already solved" | partly | S1 read in full; S5 results read; Barkel thesis not found/read | not solved as of 2026-10-03 as far as found, but the per-instance open list does not exist publicly |

**Openness result (A0, `work/A0_benchmark_data/`).** The full "Number solved optimally" table was retrieved from
the web app for all 432 groups (`opt_groups.jsonl`, parsed by `analyze_open.py` into `open_groups.csv`). Per group,
10 minus the best single-method count is an upper bound on the instances no method solved. See §3 and finding F01
for the numbers. Openness label: `OPEN_CONFIRMED_AS_OF_20261003` at group level (some weighted instances with
|R| >= 500 have no proven optimum from any of the 49 methods, and no later paper re-solves them); the exact
per-instance list is not public.

## 3. Feasibility pilot

See §3a below (written after the pilot).

## 3a. Feasibility pilot (what was run)

All on 1 core, highspy 1.15.1 (threads = 1), OR-Tools 9.15; instances unzipped to /tmp/kep/inst (not committed).

1. **A0 census** (`work/A0_benchmark_data/`): 432 websocket queries of the S1 app (about 1 h wall clock, negligible
   CPU). Result: finding F01. Between 296 and 371 of the 2,160 weighted instances have no proven optimum from any of
   the 48 methods tested on weighted instances; no unweighted instance is open; all possibly-open instances have
   |R| >= 500; 25 groups (250 instances) were solved by no method.
2. **A1 reproduction** (`work/A1_cf_pief_highs/`, `reproduction/`): 50 instances in 5 fully-solved groups; mean optima
   match S1's published LP value minus LP gap within the app's rounding (F02). Checker 84/84 feasible; negative
   controls 9/9 rejected; CP-SAT second computation 20/20 equal; 42/50 optima certified by an exact LP dual bound.
3. **A2 pilot on the smallest possibly-open group** (`work/A2_open_group_attempt/`): group (500, 0.10|R|, K = 4,
   L = 8, weighted), in which the best single method solved 9/10 (so at most 1 instance is open, and which one is not
   public). Instance 0: plain HiGHS MIP found only 6,260 in 200 s against a bound of 24,024; with an LP dive
   (23,830 in 97 s), floating-point reduced-cost fixing and HiGHS MIP, HiGHS reported optimal value 24,000 after
   569 s. Certified: the solution (24,000) passes the checker; the exact LP dual bound is 24,025.58 -> 24,025.
   So the certified interval is [24,000, 24,025]; the claim "24,000 is optimal" rests on HiGHS branch-and-bound and on
   float reduced costs and is `EXPERIMENTAL_SIGNAL` only. Instance 1 (same method, 900 s): primal 26,576, certified LP bound 26,802, time limit; gap 226 (F03).

What the pilot shows: (i) the model semantics are right; (ii) on the easiest open-candidate group an open-source
solver on one core can reach a solver-claimed optimum in about 10 minutes, but we cannot tell whether that instance
was one of S1's unsolved ones, and we cannot certify the MIP proof (the LP gap is 25, so a branch-and-bound
certificate, e.g. VIPR from exact SCIP, would be needed); (iii) the bulk of the open set (|R| = 750-1000, K >= 4,
few NDDs) is where Gurobi-based PIEF, three branch-and-price codes and, on the same generator family, the 2025
branch-price-and-cut of S5 all fail, and nothing here suggests a single HiGHS core would do better.

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | F01: 296-371 weighted instances lack a proven optimum and no 2025-2026 work re-solves them (S11-S13), but the per-instance open list is not public. |
| Significance / impact if correct | 2 | S1 Sec. 4.3 states "Some instances remain unsolved" as an observation, not a maintained open-instance table (unlike MIPLIB), so closures are extra table entries plus a status census (scale: between 1 and 3). |
| Agent comparative advantage | 2 | Tedium lever is real, but our toolchain (HiGHS, 1 core) is weaker than S1's Gurobi runs and S5's BPC, which already fail on this regime (S5 xlsx: 0/20 at 400 pairs, K >= 5). |
| Verification strength | 3 | Primal solutions verify in milliseconds and LP bounds certify exactly (42/50 LP-certified in F02), but the open instances have LP gaps (25 on the pilot instance) that need branch-and-bound certificates HiGHS does not emit. |
| Compute feasibility | 2 | About 10 minutes of one core for one |R| = 500 instance with a solver-claimed optimum; |R| = 750-1000 with K >= 5 defeat 1-hour Gurobi runs and are unlikely in 30-minute HiGHS runs. |
| Data accessibility and license | 5 | Instances downloaded (CC BY 4.0, synthetic, no patient data); code GPL-3.0; results app queryable. |
| Time to first falsifiable result | 4 | Census, reproduction and a pilot solve were all obtained within one run. |
| Path to minimum publishable unit | 2 | A certified open/closed status table is a short data note only if a meaningful fraction closes with certificates; the census alone is a track-O contribution to the benchmark authors at most. |
| Prior-art saturation risk (5 = low) | 3 | Mature exact-methods field with two active expert groups (S1, S5) who hold per-instance logs and Gurobi codes; no AI competition found (2026-10-03). |
| Venue fit | 2 | EJOR short communication / Optimization Letters / INFORMS JoC data note only with substantial certified closures. |
| Reproducibility | 4 | Public data and one-command scripts; HiGHS is deterministic; the app could change. |
| Human-expert dependency (5 = low) | 3 | Identifying which instances are open needs S1's per-instance logs (owner contact with the authors), and certified MIP proofs need an exact-solver toolchain decision. |

Lead class (§5.1): rank 2 (open benchmark instances, health-care operations). Track-P gates: comparative advantage 2
< 3 -> fails the gate (verification strength 3 passes). EV per run: low. P(correct and novel) moderate for a few
|R| = 500 instances, but value is small (table entries) and P(terminal) is low without per-instance status, an exact
MIP certificate route, or a commercial solver; expected remaining runs for a publishable closure table are many.

## 5. Decision

Gates: safety PASS (synthetic data, methods only); data ethics PASS (§3.2: no patient data; results are bounds and
benchmarks, never allocation recommendations); IP/employment PASS (no track I; NO_PATENT_ANGLE); licences PASS
(CC BY 4.0 data, GPL-3.0 code not redistributed, MIT S5 repo read only).

High-ceiling test: fails (significance 2; no named open problem; the hard regime needs a new method, not a finite
check). Not added to the high-ceiling shortlist.

**Decision: PARK.** Reason: the openness gap is real and now measured (F01), and the reproduction is solid (F02), but
the track-P gate fails on comparative advantage (2 < 3): the open set is the weighted |R| >= 500 regime where every
published exact method, including a 2025 branch-price-and-cut not in S1's study, fails; the per-instance open list is
not public; and the open-source single-core toolchain cannot certify MIP optimality beyond the LP bound.

**Re-open conditions (any one):** (a) the owner obtains S1's per-instance results (the authors invite questions via
the app page; contacting them is the owner's decision, §3.4), making a targeted attack on the few |R| = 500 open
instances possible; (b) an exact MIP toolchain with proof logs (exact SCIP + VIPR checker) is installed and shown to
work on a |R| = 500 instance; (c) a new formulation idea with a much stronger LP bound for weighted instances
appears (the LP gap is the obstacle).

If re-opened, pre-registered kill criteria: kill if, within 3 runs, no instance listed as unsolved by S1 is closed
with a checker-verified primal and a certified bound (LP floor or verified proof log); kill if S1's or S5's groups
publish closures first.
