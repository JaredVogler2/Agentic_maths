# PS-L059 deep dive: global structural identifiability of the hard cases of the Rey Barreiro-Villaverde (2023) benchmark

Date: 2026-10-03 · Agent: PS-L059 discovery agent (randomized draw seed 38d739bc2577a3f6) · Brief §8.1, §9.1, §10-§12.

## 1. Frozen statement
Benchmark: Rey Barreiro & Villaverde, Bioinformatics 39(2) btad065 (2023) (S1), inputs in Benchmarking_files
(commit 914ab262, S2). Hard cases named by the lead: JAK-STAT 2 and A. thaliana (no clear majority, S1 Sec. 3.3.1 —
S1 also lists HIV 1b, which the lead omits), NFkB 1, PK 2, Competition (OoM / OoT / few tools).
Question: for each hard case, a per-parameter verdict in {globally identifiable, locally-not-globally (SLING),
non-identifiable} for generic unknown initial conditions and generic known inputs, plus generators of the field of
identifiable parameter functions; with the evidence type stated (exact proof / probabilistic algorithm / local only).
A solution for a model = a verdict for every parameter backed by >= 2 independent methods that agree under the
implication rules (global => local; local non-id => global non-id), with the probabilistic nature stated.
The model definitions are part of the statement: where tool inputs differ, each variant is a separate question.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partial | S1 full text (Europe PMC XML, 2026-10-03); model sources only as cited in S1 | S1 gives runtimes and wrong/unclear marks, no per-parameter verdicts in main text |
| strongest current work | yes | Demin & Pogudin arXiv:2602.10878 v4 (Sep 2026), full text | settles PK 2 ("Pharm": all 7 params); its "JAK-STAT" is JAK-STAT 1 (22 params) |
| papers citing the strongest work | partial | Semantic Scholar: 59 citers of S1 screened by title | only S3 reports models from this set; 2025 Villaverde-group tool assessment (observability/accessibility) not read |
| exact equations / distinctive numbers | yes | grep of S3, S5, SI.jl benchmarks.jl v0.5.18 for model names/equations | PK2 equations identical to SI.jl "Pharm"; SI.jl "NFkB" = NFkB 2 with fixed numeric values |
| equivalent formulations / older terminology | partial | "SLING", "locally but not globally identifiable" (S7 abstract) | S7 (IEEE Access 2023) analysed 102 models incl. benchmark ones; full text not read (gap) |
| recent preprints (24 months) | yes | arXiv full texts S3, S5; web search | no 2024-2026 re-benchmark of JAK-STAT 2, A. thaliana, NFkB 1 found |
| theses / dissertations | no | — | Rey Barreiro PhD thesis (Vigo) plausible, not searched (gap) |
| code and data repositories | yes | Benchmarking_files, Local-Global-Models (git clone), SI.jl benchmarks | no result files for the hard cases |
| author pages / errata | no | — | gap |
| negative results | yes | S1 Sec 3.3.1 | ProbObsTest wrong on Competition; EAR/ProbObsTest wrong on JAK-STAT 1 (prime choice) |
| source that poses the question verbatim | yes | S1: "in three cases (HIV 1b, JAK-STAT 2 and Arabidopsis thaliana) there was not a clear majority; in these cases, we did not make any assumptions about correctness" | quoted |
| competition (AI-assisted preprints) | partial | arXiv/web search 2026-10-03 | none found |
| "assume it is already solved" | partial | S3 read in full; S7 not accessible quickly | PK 2 solved (S3); others not found solved |

Openness label: PK 2 `PRIOR_ART_COLLISION` (F01); JAK-STAT 2, NFkB 1, A. thaliana, Competition:
`OPENNESS_UNCONFIRMED` (S7 full text and the thesis not read; the Competition answer is elementary, F04).
Compute spent before this audit was written: < 5 CPU-minutes (Julia install + 1 s of local tests).

## 3. Feasibility pilot
* A1 StructuralIdentifiability.jl 0.5.34 (Julia 1.11.7), prob_threshold 0.99, 1 thread per model, 15-20 min wall limits,
  driver `work/A1_SIjl_global/run_si.jl`, outputs `work/A1_SIjl_global/<model>.txt`.
* A2 own exact modular local test `work/A2_modp_local/local_id_modp.py` (power series + dual numbers over Z/pZ,
  p < 2^25, 2 independent (seed, prime) runs, N = n + l + 2 coefficients; controls in `controls/` behave as expected).
* A3 exact symbolic transcription diff `work/A3_transcription_audit/diff_models.py`.
* Verdict consistency table: `python3 verification/verdict_table.py` (see `verification/verdict_table.md`).

Results (details in findings and `verification/verdict_table.md`):
| model | A2 local (mod p) | SI.jl local | SI.jl global / identifiable functions | status |
|---|---|---|---|---|
| PK 2 (7 params) | all identifiable (rank 11/11) | all | all globally (393 s); generators n, ka, kc, b1, b2, a1, a2 (378 s) | agrees with S3 (F01) |
| Competition (6) | all NON-id (rank 5/8) | all NON-id | all non-id; b11+b22, b11 b22-b12 b21, a1 b22-a2 b12 | + exact proof sketch (F04) |
| JAK-STAT 2, SG/RORC-DF reference (27) | NON-id: t8, t25 | same | OOM-killed in global step (12.6 GB) | F02, F03 |
| JAK-STAT 2, SIAN/SI.jl text (27) | NON-id: t8, t9, t12, t21, t22, t25 | — | not run to completion (stopped to free memory) | F02 |
| NFkB 1 (29) | NON-id: c4, k2, c_1c, c_2c, c_3c (quotient model: rank 39/39) | same | OOM-killed 3x (up to 13.9 GB), also on the quotient | F03 |
| A. thaliana, rational lift (28 + w) | 12 identifiable: a, k1, k4, m1, m4, n1, n2, q2, r1-r4 (chain rule to original: same, rank 32/35) | same on lift | timed out (20 min, 10.6 GB) | F05; 16 non-id by exact scalings |

Setting mismatches found (each is a different identifiability question): STRIKE-GOLDD NFkB 1 and A. thaliana use known
initial conditions (zeros), SI.jl/SIAN use generic unknown ones; [corrected after red team I3: STRIKE-GOLDD A. thaliana DOES list p2,
and the three scalings survive the zero ICs]; PK 2 exists in two variants (a2 absent in STRIKE-GOLDD/ORC-DF/ObservabilityTest/SIAN-Maple/webapp; red team I1);
the JAK-STAT 2 reference set depends on the input convention ({t8,t25} time-varying; {t8,t11,t14,t25,t26} constant; red team I2);
the SIAN A. thaliana input has a syntax error (missing comma after y1) and a symbolic exponent; the ObservabilityTest
JAK-STAT 2 input fixes init_STAT5; DAISY's "JAK-STAT 2" is a different model.

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | PK 2 settled in S3; Competition elementary; F02 (input mismatch) is new as far as searched, NFkB 1/JAK-STAT 2 reference verdicts not found in print, but S7 unread. |
| Significance | 2 | A ground-truth/correction note for a widely used benchmark (59 citers of S1) helps tool developers; no conjecture, no record. |
| Agent comparative advantage | 4 | All results came from tedious cross-file reconciliation and cheap compute (minutes), exactly the scout's argument. |
| Verification strength | 3 | Transcription diff exact; verdicts probabilistic (SI.jl 0.99, mod-p rank) with two independent algorithms agreeing; no certificates for global claims. |
| Compute feasibility | 4 | Everything ran on 1-2 cores in < 20 min per model so far. |
| Data accessibility | 5 | Public repositories, symbolic only. |
| Time to first falsifiable result | 5 | Hours (done today). |
| Path to MPU | 3 | "Benchmark erratum + ground-truth table for all 25 cases" is a narrow publishable note (Bioinformatics letter / app note) even without a census. |
| Prior-art saturation risk (5 = low) | 3 | Active groups (Pogudin, Villaverde) could publish the same table any time; S7 may already contain much of it. |
| Venue fit | 3 | Bioinformatics (letter/application note), J. Math. Biol., Math. Biosci. |
| Reproducibility | 5 | One command per script, pinned SI.jl version, hashed inputs. |
| Human-expert dependency (5 = low) | 3 | Deciding which JAK-STAT 2 variant is "the" Bachmann model needs a check against the original SBML/paper. |

Lead class (§5.1): blocked by tedium/scale (reconciliation). Gates for track P: comparative advantage 4 >= 3, verification
3 >= 3: pass. EV per run: P(correct and novel) ~ 0.4 (F02 likely novel; verdict table may partially collide with S7) x value
low-moderate (benchmark erratum note) x P(terminal) ~ 0.5 / ~3 remaining runs: moderate-low.

## 5. Decision
Gates: safety PASS (symbolic, no human data, no medical claims); data ethics PASS; IP none; licenses: Benchmarking_files has
no license file (cite, do not redistribute beyond hashed excerpts already in work/models for verification).
High-ceiling test: fails (significance 2).

**Decision: KEEP_SCOUTING** (one more block), because the novelty gate is not closed (S7 full text, Rey Barreiro thesis,
the 2025 tool-assessment paper unread) and the main candidate contribution (F02 + a complete ground-truth table for the
25 cases with every input variant made explicit) needs the remaining 20 benchmark models run through the same two-method
pipeline.

Pre-registered kill criteria (2026-10-03):
* K1: S7 (IEEE Access 2023), the Rey Barreiro thesis or any 2024-2026 paper already reports the JAK-STAT 2 input
  discrepancy or per-parameter global verdicts for JAK-STAT 2 (reference model) and NFkB 1 -> PARK as literature identification.
* K2: A check against Bachmann et al. (2011) / BioModels shows the SI.jl/SIAN JAK-STAT 2 text is the faithful model and the
  STRIKE-GOLDD text the erroneous one, AND tools given the same input agree -> F02 shrinks to a minor note; PARK.
* K3: after one more block, fewer than 3 of the 25 cases show an input mismatch or a tool-verdict disagreement that our
  two-method pipeline resolves -> KILL (no publishable unit beyond F02; offer F02 to the owner as a track-O erratum).
* K4: global SI.jl runs for JAK-STAT 2 (reference) and NFkB 1 do not finish within 4 CPU-hours total at 2 threads and SIAN
  also fails -> mark those two INFEASIBLE_WITH_CURRENT_RESOURCES and decide on the remaining table alone.

## 6. Final decision after red team (finalizer, 2026-10-03)
Red team (`red_team/RED_TEAM_2026-10-03.md`): **SURVIVES_WITH_CORRECTIONS**.
* Blind re-implementation reproduced the F02 diff (43 objects), all symmetries (9/9 with 3 negative controls) and all rank
  verdicts (3 primes, N = 30/60/64). This is a second agent implementation, so the evidence is correlated (same model family).
* Corrections applied:
  * I1: F01 restricted to the Pharm variant; the PK 2 variant mismatch was added to F02.
  * I2: input assumption stated in F02/F03; the causal claim was weakened.
  * I3: the F05 p2 error was corrected.
  * I4: F03 marked as a likely partial collision with S7 for NFkB 1, and F04's novelty class set to probable rediscovery.
  * I5: ladder 2 -> 1.
  * Negative result recorded as F06.
* Kill criteria:
  * K2 did not fire (the Bachmann SBML favours the STRIKE-GOLDD text).
  * K1 is not cleared (S7 full text blocked: HTTP 418, retried 2026-10-03).
  * K3 is pending (2/25 cases with an input mismatch; decide by 2026-10-17 or at the next block).
  * K4 has not fired (SIAN not tried).

**Final decision: KEEP_SCOUTING → status parked, ladder level 1, label EXPERIMENTAL_SIGNAL, portfolio role none.**
Novelty classes:
* F01: literature identification.
* F02: correction of a published claim (audit incomplete).
* F03: stronger verification at best, OPENNESS_UNCONFIRMED.
* F04: probable rediscovery.
* F05: stronger verification or possibly new (S7 unread).
* F06: none.
