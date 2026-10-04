# PS-L018 deep dive: independent computational audit of Chen & Hall (arXiv:2609.28751v1)

Date: 2026-10-04 · Branch: claude/jolly-faraday-q88f9i · Selection: randomized draw 2026-10-04T00:21Z seed
6bd19ff748313cd5 · One work block. Sections 1-2 were written before any solver was run (§8.1); section 3 onward after.

## 1. Frozen statement
Source: Z.-L. Chen, N. G. Hall, "Strong NP-Hardness and Approximation Algorithm for Weighted Tardiness with Release
Dates and Identical Processing Times", arXiv:2609.28751v1 (23 Sep 2026, 38 pp., cs.CC; PDF sha256
f3731e745136329a1ae898ae211fcfc87cfb35f87f3ccce3d646ef60a23c283f; full text read 2026-10-04). Only v1 exists
(arxiv.org/abs/2609.28751v2 returns 404 on 2026-10-04; no withdrawal comment; arXiv comment field: "38 pages, 2
figures, 5 tables").

Problem (Sec. 3, p. 6): N jobs, common processing time p, release r_j, due d_j, weight w_j (positive integers p, w_j;
nonnegative integers r_j, d_j); nonpreemptive, idle allowed; minimize F = sum_j w_j max{0, C_j - d_j}. Decision: is
F <= K for a given K.

Claims audited (quoted):
* **C1 (Theorem 1, p. 26).** "The decision version of 1 | r_j, p_j = p | sum_j w_j T_j is strongly NP-complete, even
  under d_j >= r_j + p for every job. In the reduction, all numerical data, including the decision threshold, are bounded
  by a polynomial in the number of jobs."
* **C2 (Proposition 2, p. 23, eq. (29)/(32)).** For n >= 2 and any positive integer coefficient array (Delta_e) on the
  edges of K_n, the instance built by (3)-(10) and Table 3 has
  "OPT = K - (P/2) max_{x in {0,1}^n} sum_{1<=a<b<=n} Delta_{a,b} |x_a - x_b|."
  With the graph choice (2) (Gamma = floor(n^2/4) + 1, Delta_e = 1 + Gamma 1{e in F}) this is (32):
  "OPT = K - (P/2) max_x (Gamma c_G(x) + s(x)(n - s(x)))", and (31) gives "MAX-CUT is YES iff the instance admits a
  schedule of cost at most K* = K - (P/2) Gamma kappa".
* **C3 (Proposition 1, p. 22).** "Every feasible schedule of cost at most K, including one with noninteger starts,
  admits a canonical schedule of no greater cost." (Canonical: each vertex in A-mode or B-mode, Lemma 5; tail from H in
  nonincreasing weight order.) Intermediate lemmas: Lemma 1 (12)-(15) parameter inequalities; Lemma 2 (guards at
  release, charges at b_i + mP or +1); Lemma 3 (suffix condition (22)); Lemma 4 (exactly one early job per pair);
  Lemma 5 (vertex consistency); the reference schedule of Sec. 3.2 has cost exactly K.
* **C4 (Sec. 3.2, (19)-(20)).** d_j >= r_j + P for every constructed job; N = 2n^2 jobs.
* **C5 (Theorem 2, p. 31, (34)-(35)).** The phase-grid assignment algorithm (Sec. 6.2, steps 1-4) returns S_alg with
  "F_alg <= F* + D(I), D(I) = (p/(2W)) (W^2 - sum_j w_j^2)", hence
  "Phi_alg/Phi* <= 3/2 - sum_j w_j^2/(2W^2) <= 3/2 - 1/(2N) < 3/2", Phi = F + pW. Refinement (p. 32): ratio at most
  3/2 - 1/(2q), q = |A| (number of distinct release residues mod p).
* **C6 (Proposition 3, p. 32-33).** For every N >= 1 the instance p = N, r_i = i(2N+1), d_i = r_i + N, w_i = 1
  (i = 0..N-1) attains ratio exactly 3/2 - 1/(2N).
* **C7 (Lemma 6).** For a fixed phase, the matching gives an optimal phase-grid schedule (candidate slots
  T_a = {R_i(a) + kp : 0 <= k < N}).

Done criterion (from the task): either a certified discrepancy for one of C1-C7 (explicit instance + exact optimum), or
a verified table "paper's formula = exact optimum" for every graph on <= k vertices (state k) plus exhaustive small-N
tests of C5-C7.

Out of scope: the O(N^5) running-time claim, the polynomial-magnitude Table 5 exponents (checked only numerically for the
sizes built), and the MDS-EP corollary (Sec. 2.1).

## 2. Prior-art / openness audit (§12; written before the pilot)
| step | done? | what was searched / read (inspection level, date 2026-10-04) | finding |
|---|---|---|---|
| earliest relevant work | yes | Brucker-Knust classification page, single machine (full text of the page, sha256 e86ee142...; "last update: 03.07.06") | lists "1 \| p_i=p;r_i \| sum w_iT_i" as both "minimal open" and "maximal open" |
| strongest current work | yes | Chen-Hall arXiv:2609.28751v1 (full text, all 38 pp. read) | claims strong NP-completeness + 3/2 - 1/(2N) phase-grid algorithm |
| papers citing the strongest work | yes | OpenAlex (0 citations of the arXiv record); Semantic Scholar API returned 429 | none (paper is 11 days old) |
| prior statements of openness | yes | van den Akker, Diepen, Hoogeveen, J. Sched. 13 (2010) 561-576 (abstract, OpenAlex); Gafarov, Lazarev, Werner, Autom. Remote Control 81 (2020) 853-868 (abstract, OpenAlex) | Gafarov et al. abstract: "This problem is mentioned as a minimal open problem ... its complexity status is still open." |
| papers citing van den Akker 2010 / Gafarov 2020 | yes | OpenAlex cites: lists (32 and 4 works, titles read) | no title claims a complexity resolution; one 2026 survey (Vakhania, Werner, Ramirez-Fuentes, Algorithms 19(1):38, doi:10.3390/a19010038) could state the status - **full text blocked (MDPI 403)**, owner task |
| exact equations / distinctive numbers | yes | arXiv API: "identical processing times" AND tardiness; "equal-length" AND tardiness; "weighted tardiness" AND "NP-hard" (abstract) | only Chen-Hall on this problem |
| equivalent formulations / older terminology | partly | "equal-length jobs", "identical jobs", "p_j = p"; MDS-EP (Kuehn et al. 2024, metadata) | no other resolution claim found |
| recent preprints (24 months) | yes | arXiv API queries above; OpenAlex search (2024+) | none besides Chen-Hall |
| theses / dissertations | no | - | not searched (low value for a fresh-claim audit) |
| code and data repositories | blocked | GitHub search API blocked in this session (403); paper states "it does not include supplementary implementation code" | no public implementation known |
| author pages / errata | partly | arXiv listing: v1 only, v2 404, no withdrawal | - |
| negative results / prior refutations | yes | arXiv + OpenAlex searches; no comment/rebuttal found | none |
| source posing the question verbatim | yes | Gafarov et al. 2020 abstract (quoted above); Brucker-Knust page | open before 2026-09-23 |
| competition | yes | Paper acknowledges "Generative artificial-intelligence tools assisted with proof development, computational checks..." (p. 34); no independent audit found | auditing is uncontested so far |
| "assume it is already solved" | partly | read Chen-Hall in full; the 2026 MDPI survey is blocked | no independent check of Chen-Hall exists as of 2026-10-04 (as far as searchable) |

Openness label for the audit question ("is the Chen-Hall reduction / algorithm analysis correct?"):
`OPEN_CONFIRMED_AS_OF_20261004` in the narrow sense that no independent verification or refutation of arXiv:2609.28751
was found. The underlying complexity question is "claimed resolved (unrefereed)".

Pre-pilot reading of the proof (agent, not independent): every step of Lemmas 1-5, Proposition 1, the algebra
(25)-(28) of Proposition 2, and the proofs of Theorem 2 and Proposition 3 were re-derived by hand on 2026-10-04 and no gap
was found. The prior for finding a discrepancy computationally is therefore low (~5 %); the pilot is designed so that
both outcomes are recorded.

## 3. Feasibility pilot (run after §1-2 were written)
All arithmetic that decides acceptance is exact (Python int, C++ __int128, Fractions).

**A0 reading.** Every proof step of Sections 3-6 was re-derived by hand, including the (25)-(28) cancellation, the Lemma 4
exchange bound and the Theorem 2 phase-averaging identity. No gap was found (F05). The only remark: the Table 5 exponents
are loose upper bounds (observed K ~ n^18.9 vs the stated O(n^28)), which is harmless.

**A1 reduction audit** (`work/A1_reduction_audit/`):
- `construct.py` transcribes (2)-(10) and Table 3 literally.
- Three solution methods, none using the paper's lemmas:
  1. `dp_exact3.cpp`: generic exact DP over (job set, last completion) with Pareto dominance, two valid lower bounds
     and an exact Hungarian closure. Validated against brute force on 300 random instances.
  2. SCIP time-indexed MIP on the standard candidate grid {r_i + kP} (`solve_mip.py`, floating point, solver-reported).
  3. An exact LP-dual lower bound (`lp_dual_cert.py`, rational, dual-feasible by construction).
- CP-SAT, both the interval model and the boolean time-indexed model, found the optimum as an incumbent but could not prove
  a bound in 300 s at n = 3. It was dropped (dead end recorded in the ledger).

Results:
- n <= 4, all 17 graphs: exact OPT equals (29) and (32) in every case. The equality is certified, because the canonical
  schedule attains the value and the DP with UB = value - 1 returns NONE (`verification/verify_all.py` V2). (31) holds for
  all 40 (graph, kappa) pairs (F02).
- Proposition 2 with general positive Delta: 40 random arrays on K_3 and 12 on K_4 all match (F02).
- n = 5, all 34 graphs, and n = 6, all 156 graphs: SCIP optimum (solver-reported) equals (29), and (31) holds for 1340
  (graph, kappa) pairs (F03).
- The DP does not scale to n = 5 (50 jobs). It was stopped at layer 20 with 9.7M job sets and 2.4 GB of memory, so K2
  applies to the certified range.
- Every graph with n <= 6 (11,288 canonical schedules) satisfies the canonical identity (29) = (30) = definition-level
  cost, together with the Lemma 1 margins, (19), (20), d_j >= r_j + P and reference cost = K.
- Negative control NC2 (B jobs released with their A partner) makes the exact optimum fall below the formula, so the
  pipeline does detect a broken construction.

**A2 phase-grid audit** (`work/A2_phase_grid_audit/`):
- 14,313,963 instances, exhaustive for N <= 4 over small ranges and random for N = 5..7.
- 0 violations of (34), (35), 3/2 - 1/(2N), 3/2 - 1/(2q) or Lemma 6.
- The ratio bound is attained for N = 1, 2, 3, and Proposition 3's family attains it exactly for N = 1..9.
- An independent Python implementation, with brute-force F* over all integer start vectors, agrees.
- Negative controls (a single-phase mutant, a false strengthened bound) are caught (F04).

Compute: about 1.2 CPU-hours in total, slightly above the 1 CPU-hour guide. The main items:
- the optional n = 6 SCIP sweep: 15.4 min, plus a partial duplicate run;
- the CP-SAT dead end: about 21 CPU-min;
- DP runs: about 15 CPU-min;
- the phase-grid audit: under 1 CPU-min.
Every single run stayed under 25 min wall-clock. At most 2 cores were used, apart from a few minutes of 3-process overlap.

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 1 | No independent audit exists (F01), but our audit confirms the paper on every instance (F02-F04), so there is nothing new to report beyond "it checks out". |
| Significance | 2 | The underlying question (Brucker-Knust "minimal open" since 2006) is significant (4), but a confirmation of a preprint by finite checks is not. Only a refutation would have scored 4-5. |
| Agent comparative advantage | 4 | Literal instantiation plus exact solving was done in hours (n <= 4 certified, n <= 6 solver-reported, 14.3M algorithm instances). |
| Verification strength | 4 | Certificates for n <= 4 (feasible schedule plus DP infeasibility below the value); exact checkers with negative controls. |
| Compute feasibility | 4 | n <= 4 is exact in seconds; n = 5, 6 by MIP in at most 7 s per graph; exact certification beyond n = 4 needs a better DP or exact MIP (not attempted). |
| Data accessibility | 5 | Synthetic instances. |
| Time to first falsifiable result | 5 | Hours. |
| Path to minimum publishable unit | 0 | No flaw was found, and a confirmation of finitely many cases is not publishable. |
| Prior-art saturation (5 = low risk) | 4 | Nobody else has audited it yet (as far as searchable). |
| Venue fit | 1 | Only a comment would fit, and only if a flaw had been found. |
| Reproducibility | 5 | `verification/verify_all.py` (2.5 min) plus per-attack commands. |
| Human-expert dependency | 3 | Settling correctness needs an expert referee's reading of Prop. 1 / Lemma 4. |

Lead class (§5.1): verification of a fresh, unrefereed claim. Track-P gates: comparative advantage 4 >= 3 and verification
strength 4 >= 3 pass, but the path to an MPU is 0. EV per further run: P(flaw found by larger n) is about 0.02 given the
clean reading and n <= 6 agreement, times the value of a refutation (high), times P(terminal) (low), giving very low EV.

## 5. Decision
Gates: safety PASS (pure mathematics); data ethics n/a; IP none; licences: arXiv paper not redistributed.
High-ceiling test: fails, because the only high-value outcome (a refutation) is now unlikely.

**Decision: KILL** as a publication lead, under kill criterion K1 (pre-registered 2026-10-04): the exact optimum equals
Proposition 2's formula for every graph on <= 4 vertices by two independent methods, Theorem 2 holds on the exhaustive
grid, and no lemma-level gap was found. The verification is banked as findings F02-F04. An optional owner action (a public
action that needs authorization): tell the authors that an independent computational check agrees (n <= 4 certified,
n <= 6 solver-reported), or offer the scripts to referees.

What would reopen it: a v2 of the preprint that changes the construction; an expert-reported gap in Proposition 1 or
Lemma 4; or a request to push the certified range to n = 5-6 (needs a stronger exact method, e.g. exact SCIP / VIPR
certificates; budget about 2 CPU-hours).

## Post-decision update (salvage run claude/jolly-faraday-yp0iq0, 2026-10-04)
The q88f9i red team (never integrated because the run died) reproduced every computation and found missed prior art: an
unrefereed 2009 master's thesis (Bouma, Groningen) claiming polynomial solvability (snippet level), recorded as F06.
Decision unchanged: KILL under K1.
