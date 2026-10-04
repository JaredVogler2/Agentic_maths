# PS-L064 deep dive: exact optimal policies for the published platelet ADP benchmarks

Run 2026-10-04 (claude/jolly-faraday-7vsbpx). Template: `../../templates/deep_dive.md`. Sources: `literature/SOURCES.md`.
The novelty gate (§1-2) was written before any compute beyond a 0.1 CPU-hour pilot; total compute this stage was about
1 CPU-hour, on one core at a time.

## 1. Frozen statement
Source S1 (arXiv:2307.09395v2 = IJOC doi:10.1287/ijoc.2023.0245), Sec. 3, 6.1 and the authors' code S2 (commit b9c4b01):
periodic-review platelet inventory, weekly-periodic demand D_τ ~ NegBin(n_τ, q_τ) truncated at M = 20 (Table 1, code
values n = 3.497361, ..., δ = 5.660569, ...), zero lead time, multinomial remaining shelf life on arrival with multinomial
logit p_k(z) (eq. 26, Table 2), OUFO issuing, lost sales, expiry of life-1 units, cost
κ·1{z>0} + h(S-D)^+ + l(D-S)^+ + θ(x_1+Y_1-D)^+ (eq. 6), α = 0.95 (Sec. 6.1.3), h = 1, l = 20, κ ∈ {10, 100},
θ ∈ {5, 20, 80}. Action set as coded: z ∈ {0, ..., 20 - Σx} (orders() = order-up-to <= 20). The paper text says
z ∈ {0..z̄} and counts "7×21^4 = 1,361,367 states" with "maximum 20 units for each x_i". Under the coded action set the
reachable inventory states are {x ∈ Z^{m-1}_+ : Σx <= 20}.

Question: for the published m = 5 settings (36 = 6 cost combinations × 6 shelf-life scenarios, Fig. 7 data), compute
V*(τ=0, x=0) with certified bounds and the optimal policy, and give the true optimality gaps of the published Myopic and
ADP policies and of the information-relaxation (IR) lower bound. Counts as a solution: certified two-sided bounds on
V* narrower than 1e-6 plus an independent residual check. Counts as partial: exact values for a subset, or for m = 3 only.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Nahmias (1975, 1977), Fries (1975), as cited in S1 §2 (citations only, UNVERIFIED_FROM_MEMORY beyond S1's text) | exact DP for perishables known; random shelf life with non-crossing (Nahmias 1977) |
| strongest current work | yes | S1 full text (arXiv HTML, 2026-10-04); S2 code read; S3 Farrington et al. arXiv v1 full text | S3 solved **2 of the 36** m = 5 settings exactly by GPU VI (κ = 10, θ = 5; exogenous and baseline endogenous) under a **per-age capacity** model (|S| = 1,361,367, 49.5 GPU-hours) and compared only with (s,S) heuristics |
| papers citing the strongest work | partial | Semantic Scholar citations of S3 (6 items, titles; 2026-10-04); S1 citations lookup failed (S8) | no title indicates exact solution of S1's m = 5 instances; MDPax (S5) packages the problem; COOL-MC (S6) is a different model. Owner tasks T2, T3 |
| exact equations / distinctive numbers searched | yes | "1,361,367"/"21^4" (S1), "1,120,000" (S4 thesis), Table 3 values | only S1, S3, S4 |
| equivalent formulations / older terminology | partial | "random remaining shelf life on arrival", "endogenous shelf-life uncertainty", "age-dependent arrivals" (web search snippets) | no exact solution of these instances found |
| recent preprints (last 24 months) | partial | arXiv abstract pages for S3, S6; web search 2026-10-04 | none collides |
| theses / dissertations | partial | Mirjalili 2022 thesis S4 (PDF, grep + Sec. 6.2-6.3 read) | thesis states VI intractable for m > 3 ("7×20^4 = 1,120,000") |
| code and data repositories | yes | S2 (cloned, read), MDPax (cloned, header read) | S2 gives code-level model; MDPax implements the problem with max_order_quantity = 20 (capacity rule not audited) |
| author pages / errata | no | — | owner task (low priority) |
| negative results that could rule out the idea | yes | S3 Table 6 | S3 reports m = 8 infeasible under per-age capacity (12.6e9 states) |
| source that poses the question verbatim | yes | S1 §5: "In the absence of structural properties, the large state-space of our problem makes using exact approaches for m>3 computationally intractable." S1 §6.3: "for m=5 with the lower-bound obtained from the partial information relaxation approach; and for m=8 with an (approximate) Myopic policy." | the question is implicit (the gap to the true optimum at m = 5 is unknown in S1) |
| competition: forum / AI-contribution pages, recent AI-assisted preprints (date checked) | yes, 2026-10-04 | web search, S3 citation list | none found |
| "assume it is already solved": 2-3 most likely sources read in full | partial | S3 (full arXiv v1), S1 (full), S4 (partial) | S3 is the near-collision (2 settings, different capacity convention) |

Openness label: `PARTIAL_PRIOR_ART` (S3 solved 2/36 m = 5 settings under a different capacity convention). For the
remaining 34 settings, the true gaps of ADP/Myopic/IR in all 36, and the authors' own (order-up-to-20) model, the gap is
`OPEN_CONFIRMED_AS_OF_20261004`, but only to the depth of the audit above. Owner tasks T1-T4 are still open.

## 3. Feasibility pilot and results
- Pilot (0.05 CPU-h): `work/A1_exact_vi/platelet_mdp.py` (numpy, explicit multinomial enumeration). The m = 5 model
  built from the authors' code has 10,626 states per weekday and 10,015,005 (x, z, Y) triples per weekday. One Bellman
  step takes 0.09 s; one certified solve (weekly MacQueen bounds, width < 1e-9) takes about 4 s. The paper's
  "1,361,367 states" is a box count that ignores the coded order-up-to-20 rule.
- m = 3 reproduction (36 settings, about 2 min): F02.
- m = 5 (36 settings, about 25 min including pure-Python replicas of the authors' simulation estimator): F03, F04.
- Second implementation `work/A2_recursive_convolution/platelet_rec.py` (numba, one-unit recursion). It agrees with A1
  on 36/36 m = 5 settings to 2.7e-10. It also makes m = 8 feasible on one core: 6,216,210 states, about 80 s per
  exogenous setting; an endogenous m = 8 Bellman step takes 2.2 s per weekday (F06).
- Independent plain-Python residual verifier from the paper's equations, with a negative control: `verify_m3.txt`,
  `verify_m5.txt`.

## 4. Scores (0-5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | S3 solved 2/36 m = 5 settings under another capacity rule (F01); the other 34, the coded model and all true gaps were not found published (deep_dive §2, audit partial: T1-T4 open). |
| Significance / impact | 2 | A benchmark/reproducibility contribution: true gaps (F04) and a partial correction of S1's reading of its worst case; no open problem posed in print is answered beyond S1's implicit "exact m > 3 intractable" (S1 §5). |
| Agent comparative advantage (§5) | 4 | The decisive step was reading the authors' `orders()` and writing two certified solvers plus bit-exact replicas of their estimator, all in under an hour (F03). |
| Verification strength | 4 | Certified two-sided bounds, two algorithms, an independent residual check with a negative control, and exact (2.3e-13) agreement with 36 published numbers (F03); all agent-only so far. |
| Compute feasibility | 5 | m = 5 solves in 1-4 s per setting and m = 8 exogenous in about 80 s on one core (A2 log). |
| Data accessibility | 5 | Parameters are in S1 Tables 1-2 and the MIT-licensed repository S2; no patient data needed (demand is parametric). |
| Time to first falsifiable result | 5 | The first exact match with a published number came within the first hour (F02/F03). |
| Path to minimum publishable unit | 3 | F02-F04 already form a reproducibility/benchmark note; a stronger unit needs m = 8 (where S1 has only Myopic comparisons and S3 found VI infeasible). |
| Prior-art saturation risk (5 = low) | 3 | Small community, but S3 and MDPax (S5) are active on exactly this model; a 2026 follow-up could exist (T2, T3). |
| Venue fit | 3 | IJOC (reproducibility / computational note), Operations Research Letters, or Health Care Management Science short paper; track O: issue/PR to the authors' repo or MDPax (public action, owner approval needed). |
| Reproducibility | 5 | `reproduction/REPRODUCTION.md`: public code + data + our scripts, minutes on one core. |
| Human-expert dependency (5 = low) | 4 | Reviewable by any OR reader; deciding whether the code model or the text model is "the" model needs a short author/expert check. |

Lead class (§5.1): unreproduced computational claim (pattern 4) plus computation stopped early (pattern 3).
Track-P gates: comparative advantage 4 >= 3 and verification 4 >= 3, so both pass. EV per run (ordinal): moderate.
P(correct) is high, given exact replication of 72 published numbers. P(novel) is moderate (partial prior art). Value
is modest unless m = 8 adds a clear story. About 1-2 more runs to a packet.

## 5. Decision
Gates: safety PASS (benchmark computation only). Data ethics PASS (§3.2): only parametric demand, no patient data,
results are methods benchmarks and never recommendations about real patients. IP/employment: none. Licenses: S2 is
MIT and S1 (arXiv) is CC BY 4.0; we store no third-party code, only a CC BY text copy of S1.

High-ceiling test: no. Significance is 2, so the problem is not added to the high-ceiling shortlist.

**GO** (narrow scope). Reason: the core claims are already verified to level 3 at small cost, and the remaining steps
are cheap and falsifiable: red team, novelty owner tasks, m = 8 exact for all 36 settings, true m = 8 gaps. The output
would be a short reproducibility/benchmark note (track P) and/or a contribution to the authors' repository (track O,
needs owner approval). Kill criteria K1-K3 are in STATUS.md (pre-registered 2026-10-04).
