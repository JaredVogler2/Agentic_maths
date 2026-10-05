# PS-L022 status

Track(s): P · Ladder level: 4 · Label: `PROOF_DRAFT` (F03, F04); openness of the 2022 statement
`OPEN_CONFIRMED_AS_OF_20261003` (snippet level; see literature/OPENNESS_AUDIT_2026-10-03.md) · Status: active · Role: none · Lead class (brief §5.1): applied-probability / queueing
conjecture, worked as an exact re-check of a published claim (§5 lever 4)
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** Osipova, INRIA RR-6475 / arXiv:0803.2129v4 (2008), Theorem 1,
p. 5, as quoted in `deep_dive.md` §1: "Let the job size distribution for every class be exponential with mean mu_i,
i = 1, ..., M and we enumerate them in the following way mu_1 >= mu_2 >= ... >= mu_M. Let us consider two different
weight policies for the DPS system, which we denote as alpha and beta. Let alpha, beta in G, or alpha_1 >= alpha_2 >=
... >= alpha_M, beta_1 >= beta_2 >= ... >= beta_M. The expected sojourn time of the DPS policies with weight vectors
alpha and beta satisfies T^DPS(alpha) <= T^DPS(beta), (3) if the weights alpha and beta are such that:
alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i, i = 1, ..., M - 1, (4) and the following restriction is satisfied:
mu_{j+1}/mu_j <= 1 - rho (5)". Conjecture KK = this statement with restriction (5) deleted (attributed by Osipova to
Kim-Kim, IEEE Commun. Lett. 10 (2006)); mu read as rates (deep_dive ambiguity 5). The wording of the 2022 open-problem
note (B. Kim, Queueing Syst. 100, 209-211) is NOT known: the note was not readable (deep_dive ambiguity 1).

**Why an agent can win here (§5):** the FMI mean-value system makes E[N] and its derivatives exact rational functions
of the parameters; finite claims are decidable exactly and fixed-M positivity can be certified by computer algebra.

**Strongest prior art (with inspection level):** S2 Osipova 2008 (full text): KK under restriction (5). S3
Verloop-Ayesta-Borst 2010 (full text of §6): M = 2 theorem (Prop. 6.1); broader Conjecture 6.2 (unordered weights,
transient). S4 Kim-Kim-Kim 2013 (abstract only): counterexamples to VAB's conjectures; which hypotheses they violate
is not visible. S1 Kim 2022 (metadata only). Details: `literature/SOURCES.md`.

**Attack strategies:** A0 local reformulation (box + coordinatewise derivatives, adjoint formula): done
(`work/A0_reformulation.md`). A1 exact FMI solver and baseline: done (F01). A2 float/exact searches for a
counterexample: none found (F05). A3 coefficient-sign experiments for the general-M reduction: done (F06). A4
symbolic coefficient positivity: M = 3, 4 done in two implementations (sympy rings, python-flint); M = 5 flint run
incomplete (27 of 81 polynomials, all non-negative, then stopped; sympy-ring M = 5 killed after ~6 CPU-min). A5
(not started) matrix-forest proof of Conjecture R for all M. `work/SEARCH_LEDGER.md` is referenced by F05 but does
not exist (lost in the interrupted run); the search outputs are in `work/A2_search/`.

**Kill criteria (pre-registered 2026-10-03, this repair run; the original run recorded none):**
(a) S1 or S4, once read, contains a proof or refutation of KK for M = 3 (or general M) → `PRIOR_ART_COLLISION` /
`PARTIAL_PRIOR_ART` for the affected findings; (b) S1's wording differs materially from the frozen statement (e.g.
unordered weights, per-class means) and F03/F04 do not cover it → reframe (`RETIRE_OR_REFRAME`) rather than claim;
(c) a red-team finds an unrepairable gap in the shared reduction (PROOF.md Steps 1-4) → F03 and F04 `FALSIFIED`;
(d) an exactly certified rational counterexample to KK for some M → the conjecture is false (publishable as a
counterexample; F06 Conjecture R falsified for that M).

**High-ceiling budget and milestones (brief §8.5; campaigns only):** n/a (not a campaign).

**High-value signal (brief §9.6):** 2026-10-03, F03/F04: proof drafts of the M = 3 and M = 4 cases of a conjecture
posed in print (2006/2008/2010, and again 2022). Next milestone: red team plus the S1/S4 read (statement fidelity).
Portfolio role not changed by this repair run.

**Evidence so far (files in this folder, checkers, CI runs):**
* F01: `work/A1_exact_fmi/validate_fmi.out`, `verification/ctmc_check.out` (committed outputs; scripts need numpy,
  not installed in the repair environment, so not re-run).
* F03: `verification/check_m3_proof_steps.py` re-run 2026-10-03: PASSED (599 instances, 121 with y_1 < y_2;
  149 negative controls).
* F04: `work/A4_symbolic/positivity_ring_M{3,4}.log` and `positivity_flint_M{3,4}.log` (13 and 37 polynomials each,
  0 negative coefficients in both implementations; not re-run here: sympy and python-flint not installed).
  `verification/check_certificate_consistency.py 3` and `4` re-run 2026-10-03: PASSED (M = 3: 96 cases, 20 cuts;
  M = 4: 108 cases, 30 cuts; about 6 minutes).
* F05: `verification/grid_check.py 3` and `4` re-run 2026-10-03: output JSON identical to the committed
  `grid_M3.json` / `grid_M4.json` (same SHA-256 of values, 0 violations; only the timing field differs for M = 4).
* Independent re-check 2026-10-03 (`verification/recheck_2026-10-03.py`, output `recheck_2026-10-03.out`, written
  from the definitions, no project imports, exact derivatives by implicit differentiation instead of the adjoint
  formula): FMI vs own truncated CTMC on 3 instances (worst rel. err 3.3e-11); Osipova Fig. 2 T^PS = 3.8752 and
  priority T = 3.7229 (textbook preemptive-priority formula); VAB Ex. 6.3 values at r = 200 (7.106, 5.642, 6.038);
  F01's M = 2 closed-form derivative equal to the exact derivative on 200 random rational instances; F02's three
  y_1 - y_2 values and positive derivatives exactly; F03's Step-6 polynomial identity (64-point grid, a proof for a
  degree-3 identity); 300 / 150 / 40 random exact instances for M = 3 / 4 / 5 with all 1,210 partial derivatives >= 0;
  F05 grids recomputed (M = 3: 120 instances, 4,320 values, 7,200 adjacent comparisons, 0 violations; M = 4: 300,
  37,500, 90,000, 0); F06 Conjecture R float spot check M = 5, 24,000 values, minimum relative value 0.047.
  Caveat: same model family (Claude) as the original agent, so this is correlated evidence; it re-checks claims,
  not the logic of PROOF.md.
* No CI workflow.

**Next gate:** (1) statement fidelity. Google Scholar snippets of S1 (Kim 2022) show no ordering requirement on the
weights g, g′ (`literature/OPENNESS_AUDIT_2026-10-03.md`), so S1's Conjecture 1 is probably the unordered-weight variant
V2. F03, F04 and F07 would then settle only the ordered sub-case. Next step: an exact search for an unordered-weight
counterexample at M = 3, where a certified counterexample would be a signal (§9.6). (2) Level 5: a blind independent
reproduction of F03, and a second CAS for F07 (M = 5). (3) Owner: read S1/S4.
**Red team 2026-10-03 (49ssgh):** PROOF.md Steps 1–6 SURVIVE (`red_team/REDTEAM_PROOF_2026-10-03.md`): own exact
dual-number checker, about 9,000 cuts, M = 2–5, negative controls. M = 3 and 4 certificates re-run identically with
sympy 1.14.0 and python-flint 0.9.0. M = 5 complete: 81/81 polynomials non-negative (F07, one implementation).

**Human-only items:** download S1 (doi:10.1007/s11134-022-09779-2, 3 pages) and S4 (doi:10.1016/j.orl.2013.05.007,
3 pages) through an institutional login and transcribe the conjecture statements into `HUMAN_INPUT.md`; later expert
review; authorship and AI-disclosure decision.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness gate written (deep_dive §2): KK unresolved in every readable source, searches to 2026-10-03; passed provisionally, label `OPENNESS_UNCONFIRMED` because S1 (2022) and S4 (2013) are unread. Revert if S1/S4 show a resolution |
| 2026-10-03 | 1 → 2 | baseline reproduced: FMI validated against a CTMC, published figures and M = 2 theorem reproduced (F01); re-confirmed by an independent implementation in the repair run |
| 2026-10-03 | 2 → 3 | new signal: proof draft for M = 3 (F03), certificate for M = 4 (F04), exact grids (F05). Recorded by the repair run (claude/jolly-faraday-49ssgh) from the stranded run's findings |
| 2026-10-03 | 3 → 4 | hostile red team of PROOF.md (shared reduction for F03/F04): SURVIVES; certificates re-run in two CAS for M = 3, 4; M = 5 flint certificate complete (F07). Caveats: correlated evidence; S1 fidelity open |


**2026-10-05 F08 refresh:** current-literature/statement-fidelity gate remains unresolved because the 2022 three-page body is not web-accessible; 2013 prior art explicitly contains counterexamples to the broader VAB conjectures. Level remains 4. Defer unordered-M=3 compute until the exact 2022 statement is frozen and compared to the 2013 examples. See `findings/F08_2026-10-05_statement-fidelity-refresh/FINDING.md`.
