# PS-L073 deep dive (brief §8.1, §8.2, §12) — 2026-10-04, claude/jolly-faraday-yp0iq0

## 1. Frozen statement
Lead question (verbatim in `lead.md`): certified global optima or tighter lower bounds for the Bragalli et al. (2012)
least-cost pipe-sizing instances still open after Tasseff et al. (S1): foss_poly_1, pescara, modena (and balerma).

Definitions used here (MINLPLib waternd_* model, read from the .gms files): choose one diameter option per pipe
(cost table per pipe); the unique hydraulic state must satisfy junction head bounds and |q_a| ≤ v_a·A_a; head loss
h_i - h_j = q|q|^0.852 / (K_a D^4.87) with K_a = C_a^1.852/(10.7 L_a) (constant 10.7 confirmed to all printed
digits on shamir). S1 states the same law with D^4.8704 (Eq. 7); S1 Table 3 values for the five closed instances
coincide with MINLPLib, but its pescara UB (1,798,252.52) is below MINLPLib's closed optimum (1,837,440.41), so at
least pescara differs between sources. Ambiguity: "the benchmark" is not one object; any claim must name the file.

A solution = a design + its verified hydraulic state; a partial result = a lower bound with a certificate, or an
upper bound that passes an independent checker at a strict tolerance.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Bragalli et al. 2012 (metadata via MINLPLib), book chapter S5 (full text skim) 2026-10-04 | instance origin |
| strongest current work | yes | S1 Tasseff et al. arXiv:2010.03422 (full text); MINLPLib pages (full) | five instances closed; pescara closed in MINLPLib |
| papers citing the strongest work | partial | Semantic Scholar citations API (metadata): 1 citer (pump scheduling, IJOC 2024); OpenAlex blocked (budget) | no design-bound follow-up indexed |
| exact equations / distinctive numbers searched | yes | "27,269.65"-style searches via instance names + "fosspoly1"; MINLPLib bound tables | S2 found via search |
| equivalent formulations / older terminology | partial | "least-cost design", "water distribution network design MINLP", "waternd" | MINLPLib names waternd_* |
| recent preprints (last 24 months) | yes | WebSearch x5 (two extended) | S2 Choudhary-Dey-Sahinidis, Optimization Online 2026-03 (full text) |
| theses / dissertations | partial | "Rajagopalan 2018 dissertation" (cited in S2) not found | owner task |
| code and data repositories | partial | MINLPLib (CC-BY 4.0) used; WaterModels.jl not reachable (GitHub scope) | owner task |
| author pages / errata | partial | Dey's page (S2 PDF) | — |
| negative results that could rule out the idea | yes | S1 Table 2 (2-day Gurobi runs stop at 4.2-41.7% gaps); MINLPLib SCIP/COUENNE/LINDO dual bounds | instances are hard for strong solvers |
| source that poses the question verbatim | yes | S1 §7.2: large instances "cannot be solved, even given substantial time (i.e., days)" | question is implicit, not posed as an open problem |
| competition (date checked) | yes, 2026-10-04 | S2 (2026) works on UBs; MINLPLib SCIP updates | low competition on LBs; active on UBs |
| "assume it is already solved" | yes | MINLPLib page read in full; S1 and S2 read in full | pescara (MINLPLib version) closed: PARTIAL_PRIOR_ART |

Openness label: `PARTIAL_PRIOR_ART` (pescara closed in MINLPLib); foss_poly_1 and modena
`OPEN_CONFIRMED_AS_OF_20261004` at web-search level. Written before the pilot passed 1 CPU-hour.

Current best bounds (F01): foss_poly_1 LB 27,269.65 (S1) / UB 28,462.34 (S1, unverified); pescara 1,837,440.41 =
1,837,440.41 (MINLPLib definition); modena LB 2,206,914.89 (Raghunathan 2013 via S1) / UB 2,580,379.53 (MINLPLib,
re-checked; S2 claims 2,529,012 at tol 1e-5, unverified).

## 3. Feasibility pilot
- `work/A1_oa_micp/checker.py`: independent definition-level checker (unique hydraulic state via convex dual +
  50-digit Newton). Reproduces feasibility and cost of 8 MINLPLib reference designs including shamir 419,000 and hanoi
  6,109,620.9 (F02); rejects 3 fosspoly1 points that sit 5-7 m below the head bounds (F03).
- `work/A1_oa_micp/oa_solve.py`: exact MICP (Fenchel-Young content/co-content constraint, cf. S1) with tangent outer
  approximation in HiGHS + no-good cuts. Shamir: relaxation bound 383,000 → 418,000 after 16 MILPs (1,283 s, one thread), known
  optimum 419,000 not reached (F04). The aggregated convex constraint gives a weak LP relaxation; this route is not competitive.
- `work/A1_oa_micp/fp1_root_bound.py`: one OA relaxation of fosspoly1, 1,200 s: HiGHS dual bound 25,670.64, valid as a
  relaxation but uncertified and below S1's 27,269.65 and MINLPLib's SCIP 26,582.04 (F04).
Pilots are exploratory, never results.

## 4. Scores (0–5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | foss_poly_1 and modena still open on 2026-10-04 (F01) but pescara is already closed in MINLPLib and UB work is active (S2 2026). |
| Significance if correct | 3 | Closing a library instance is a table entry the community tracks (MINLPLib open instances), but S1 poses it only implicitly ("cannot be solved ... days", S1 §7.1), not as a named open problem. |
| Agent comparative advantage | 2 | 2 cores and HiGHS vs S1's 2-day 36-core Gurobi runs; our OA pilot did not close the 8-pipe shamir in 21 minutes (F04). |
| Verification strength | 3 | UBs verify in about a second with an exact-ish checker (F02); LBs need B&B certificates (VIPR-style) that do not exist for MINLP at this size. |
| Compute feasibility | 1 | Strong solvers left 4-34% gaps after days (S1 Table 2); HiGHS is weaker. |
| Data accessibility | 5 | MINLPLib CC-BY 4.0 files for all eight instances downloaded (F02). |
| Time to first falsifiable result | 4 | Baseline reproduction took under an hour (F02). |
| Path to minimum publishable unit | 2 | Without a closure there is no paper; an audit note (F03) is thin on its own. |
| Prior-art saturation (5 = low) | 3 | Exact-method literature is small (S1, Raghunathan), but MINLPLib's SCIP runs and S2 cover the same instances. |
| Venue fit | 3 | INFORMS JoC / Optim. Eng. / MPC accept closures; an audit would fit a short note or a library update. |
| Reproducibility | 4 | One-command re-runs with public CC-BY data (F02, F03). |
| Human-expert dependency (5 = low) | 4 | Reviewable by MINLP people without field work. |

Lead class (§5.1): rank 2 (open benchmark instances with a certificate route), but the certificate route for lower
bounds is weak here. Track-P gate: comparative advantage 2 < 3 → fails. EV per run: low — P(correct and novel) for a
closure ≈ small (solver-bound problem, no edge), value moderate, P(terminal) low on this hardware.

## 5. Decision
Gates: safety PASS; data ethics n/a; IP none; licenses PASS (MINLPLib CC-BY 4.0, attribution recorded).
High-ceiling test: fails (no named open problem quoted verbatim; no finite reformulation within reach).

**PARK.** Reason: the track-P comparative-advantage gate fails (criterion 3 = 2): the remaining instances are blocked
by global-solver strength, not by tedium or a missing certificate; pescara is already closed in MINLPLib; our
HiGHS-based OA pilot is far too slow even on shamir. Reopen triggers: (i) an academic Gurobi or a parallel SCIP route
becomes available to the program; (ii) the owner wants the audit reframe — a verified bound table for the eight
instances with tolerance-robust re-checks (F02, F03), including the S1-vs-MINLPLib pescara discrepancy and S2's
sub-lower-bound fosspoly1 claim. That reframe would be a separate lead (lever 4), not promoted today.
Kill criteria (pre-registered 2026-10-04, apply if reopened): K1 foss_poly_1 or modena closed by others before
2027-04-04 → PRIOR_ART_COLLISION; K2 a SCIP (pyscipopt) run of 20 CPU-minutes on fosspoly1 fails to beat MINLPLib's
dual 26,582 → KILL for track P; K3 the S2 authors publish feasible designs that pass the checker at 1e-8 relative
head-loss tolerance below 27,269.65 → S1's LB is wrong, reopen as correction.
