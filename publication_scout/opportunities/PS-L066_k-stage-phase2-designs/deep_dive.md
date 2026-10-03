# PS-L066 deep dive — certified optimal / minimax K-stage single-arm phase II designs

Date: 2026-10-03. Run role: discovery (health / biostatistics). Computational biostatistics only (§3.2).

## 1. Frozen statement

**Design class (from Chen et al. 2026 JCGS supplement §S1; Chen 1997 per NCSS PASS ch.130; Simon 1989).**
Single arm, binary response, H0: p <= p0 vs H1: p >= p1. A K-stage design is (N_1 < ... < N_K; R_1 <= ... <= R_K)
with cumulative sample sizes N_k and cumulative futility boundaries R_k (the JCGS paper writes it with stage sizes
n_k = N_k − N_{k−1} >= 1 and *incremental* critical values r_k = R_k − R_{k−1} with **0 <= r_k <= n_k**). After stage k
the trial stops ("drug rejected") if X_k <= R_k, X_k = cumulative responses. H0 is rejected iff X_k > R_k for all k.
- Type I error alpha(design) = P_{p0}(never stopped) must satisfy **alpha(design) <= alpha** (inclusive).
- Power = P_{p1}(never stopped) must satisfy **power >= 1 − beta** (inclusive; JCGS code: t2e <= beta).
- EN(p0) = N_1 + sum_{k>=2} n_k P_{p0}(X_j > R_j, j < k).
- *Optimal*: minimise EN(p0). *Minimax*: minimise N_K, then EN(p0) (Simon's convention; JCGS code objective
  en/nMax + nMax encodes the same lexicographic order since en/nMax < 1).
- Early stopping for efficacy: none (futility-only).

**Classes we certify.** Class C = the JCGS parameterisation (R_1 >= 0, 0 <= R_k − R_{k−1} <= n_k, n_k >= 1).
Class U = drop the increment cap (R_1 >= 0, R_k non-decreasing, R_k <= N_k − 1). C ⊂ U. Vacuous looks
(R_k = R_{k−1}) are allowed in both, as in the JCGS paper (its Table S2 contains such designs).

**Range conventions.** Optimal designs: certified over all designs with N_K <= Nmax, where Nmax = published N + 25
for the K = 4/5 comparisons (recorded per row) and Nmax = 100 for the K = 3 grid. Minimax: certified over all N_K
(scan from N_K = K upward; the Neyman–Pearson bound rejects infeasible N quickly), so minimax certificates have
no range caveat. JCGS conventions that we do NOT impose: first-stage minimum m1 (code default 10; Table S1 contains
n1 = 2, 5, 8, so the tables did not use m1 = 10 throughout), range OmegaL..OmegaU on N (default 30..70; Table S1
contains N up to 119, so the tables used other ranges, unknown to us), q_k >= 0 (default, same as ours).

**What counts.** (a) a published design that is exactly infeasible (correction); (b) a published "optimal" or
"minimax" design for which a design in the same class with strictly smaller EN(p0) (same or smaller N_K for
minimax) exists (correction, with the better design as certificate); (c) certified optimum where none was
published (new result, modest); (d) confirmation that a published design is the certified optimum (stronger
verification).

## 2. Prior-art audit (§12)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Simon 1989 (values via Qin et al. 2020 Table 1, PMC, 2026-10-03); Ensign et al. 1994 (title/abstract); Chen 1997 (via NCSS PASS ch.130 full text) | K = 2 exhaustive (Simon); K = 3 exhaustive (Chen 1997, Ensign 1994 restricted first stage) |
| strongest current work | partly | Chen P.-Y. et al. 2026 JCGS 35(3):1291–1304: supplement + code read in full; main article NOT accessible (Cloudflare 403); abstract via Semantic Scholar | PSO, no certificate; claims exhaustive search infeasible for K >= 3; Tables S1/S2 = 112 four-/five-stage designs |
| papers citing the strongest work | yes | OpenAlex / Crossref: is-referenced-by-count 0 (2026-10-03) | none |
| exact equations / distinctive numbers searched | yes | "2/19" "1/13" "0/8"; Simon numbers; PSO design strings not searched individually | only the known sources |
| equivalent formulations / older terminology | partly | "group sequential single-arm binary exact" (BinGSD, OptGS), "few-stage designs" (Hardwick & Stout 2002, two-population allocation — different problem), "curtailed designs" (Law et al.) | no certified K >= 4 Simon-class optima found |
| recent preprints (last 24 months) | yes | arXiv API and WebSearch for multi-stage / swarm / exhaustive four-/five-stage | none found |
| theses / dissertations | weak | WebSearch only; Bacanli 2006 "Optimal three stage design" (Hacettepe J. Math. Stat. 35:227–234, title only) | not inspected |
| code and data repositories | yes | figshare (JCGS code kStageSimon.zip, read), CRAN listings (clinfun, mtdesign, OneArmPhaseTwoStudy two-stage only — snippet level), PASS three-stage module (doc) | PASS: exhaustive three-stage search exists commercially |
| author pages / errata | no | — | not checked |
| negative results that could rule out the idea | yes | — | none; JCGS states exhaustive K >= 3 search infeasible |
| source that poses the question verbatim | yes | JCGS abstract: "Traditional exhaustive search methods lack scalability and quickly become computationally infeasible when the number of stages is three or more." | implicit open question: are the PSO designs optimal? |
| competition / AI-assisted preprints | yes | WebSearch 2026-10-03 | none found |
| "assume it is already solved" | partly | PASS (exhaustive K = 3), JCGS main text (not readable) | the JCGS main-text K = 3 comparison against Chen 1997 could not be read |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for certified K = 4, 5 optima at the published points (agent search;
main JCGS text unread — residual risk that the main text itself reports exhaustive checks for some K = 4 cells).

## 3. Feasibility pilot (and correctness argument)

See `work/A1_exact_bnb/` and `STATUS.md` evidence list. Summary of the method:

1. **Candidate generation (float, `kstage.c`).** Depth-first over stage sizes and boundaries; running
   sub-distributions of the cumulative count under p0 and p1 are propagated by convolution with Bin(1, p).
   Feasibility is tested with slack TOL = 1e-9 (alpha <= a + TOL, power >= 1 − b − TOL) so that float rounding
   (< 1e-12 here) can never discard an exactly feasible design. A top-M list (M = 50, enlarged if needed) is kept.
2. **Pruning rules, each valid for exact arithmetic up to the slack:**
   - P1: power <= P_{p1}(running after the current boundary), which is non-increasing in the boundary and in all
     later choices → break.
   - P2: EN >= en_k + P_{p0}(running after boundary k) (the next stage has >= 1 patient); en_k itself is
     non-decreasing in the stage size → break.
   - P3: in the last stage EN = en_{K−1} + m·cont0 is increasing in m → break.
   - P4: for the last boundary only the smallest R_K with alpha <= a + TOL is recorded (larger R_K have the same EN
     and no more power). Consequence: tie sets are complete only up to the choice of R_K.
   - P5 (Neyman–Pearson): every continuation rejects H0 on a subset of the running paths; on the running set the
     path likelihood ratio is monotone in the final total, so the randomised test rejecting for large totals is
     most powerful among all tests supported there; if even its power (with all remaining patients up to Nmax)
     is < 1 − b, no continuation is feasible → break (monotone in the boundary).
   - Bound: prune when the lower bound exceeds the M-th best float EN + 1e-9, or a supplied upper bound UB
     (the exact EN of the published design, which `A2_published_check` shows is exactly feasible and in class C).
3. **Exact decision (`certify.py`).** Candidates are re-evaluated with Fractions; the optimum is the minimum exact
   EN among exactly feasible candidates whose float EN is within 1e-7 of the first exactly feasible one;
   certified iff the list was not truncated at that level.
4. **Independent checks (`verification/`).** (i) two exact evaluators (DP and explicit path enumeration) agree on
   300 random designs and reproduce published values (Simon 1989 ×4 via Qin et al. 2020, Chen 1997 ×2 via PASS,
   JCGS PSO example); (ii) an unpruned exhaustive search with integer arithmetic (`brute_force.py`, separate code)
   agrees with the B&B on optimum, minimax, and full tie sets in 6 small instances (K = 2, 3, 4; both classes);
   (iii) `verify_results.py` re-evaluates every certified design and every published design with the integer
   evaluator and checks that no one-step mutation (±1 on any R_k or N_k, staying in class) is feasible with smaller
   EN (negative controls / local optimality). All are agent-written: correlated evidence.

RESULTS_PLACEHOLDER

## 4. Scores (0–5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | No certified K >= 4 Simon-class optima found in print; the JCGS paper (2026) explicitly calls exhaustive search infeasible; but the main JCGS text was unread. |
| Significance / impact if correct | 2 | Corrects a minority of entries in a 2026 JCGS supplementary catalogue (EN gains 0.03–7.4 patients) and supplies certificates; practical use of K >= 4 single-arm designs is limited (scale: correction of a published table, not an open problem). |
| Agent comparative advantage (§5) | 4 | Discovery-expensive/verification-cheap; OR-style bounds made the "infeasible" search take seconds to minutes per cell on one core. |
| Verification strength | 5 | Every claim is a handful of integers whose alpha, power and EN are exact rationals checkable in milliseconds by any third party. |
| Compute feasibility | 5 | All K = 4 cells in class C ran in under ~1 h on one core. |
| Data accessibility | 5 | No data; published tables are open (figshare, CC BY-NC-ND article). |
| Time to first falsifiable result | 5 | First improved design found within the first hour. |
| Path to minimum publishable unit | 3 | A short communication / letter with certified tables and corrections is plausible; may be judged incremental. |
| Prior-art saturation risk (5 = low) | 3 | Large design literature, but the specific certified K >= 4 search appears absent. |
| Venue fit | 3 | Pharmaceutical Statistics, Contemporary Clinical Trials Communications, Statistics in Medicine (letter), JCGS (comment). |
| Reproducibility | 5 | One C file + Python, minutes on a laptop. |
| Human-expert dependency (5 = low) | 4 | A biostatistician should confirm the class conventions against the unread main text before any external use. |

Lead class (§5.1): verification-cheap computational correction / certification. Gates for track P: comparative
advantage 4 >= 3 and verification strength 5 >= 3 — pass. EV per run: moderate value, high P(correct), modest
novelty; one more run could complete K = 5 and class U and write the note.

## 5. Decision

Gates: safety (§3.1) pass — design operating characteristics only; data ethics (§3.2) pass — no human data, no
clinical recommendation; IP (§3.5) none; licences: JCGS article CC BY-NC-ND 4.0 — we cite and compare, we do not
redistribute the article (the supplement copy in `literature/sources/` is for internal audit; the owner should decide
whether to keep it in a public repository).

High-ceiling test: significance 2 — not high-ceiling.

DECISION_PLACEHOLDER
