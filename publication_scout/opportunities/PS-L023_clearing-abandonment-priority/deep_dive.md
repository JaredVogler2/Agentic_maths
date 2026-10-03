# PS-L023 deep dive (2026-10-03)

Sources are numbered as in `literature/SOURCES.md` (S1 = Chen–Gayon–Lemaire, author version hal-03824928).

## 1. Frozen statement

**Model (S1 §1, quoted).** "jobs can be categorized into two types, with ni jobs of type i = 1, 2 waiting for service.
All jobs are available at time zero and there are no arrivals. The lifetime of type i jobs is a random variable Di
exponentially distributed (with mean 1/γi). The service time of type i jobs is a random variable Xi (with mean
1/µi > 0). [...] A job abandons the system if its waiting time in the queue is larger than its lifetime and can not
abandon once in service. A positive reward wi is earned when a job of type i is taken into service. The service is
performed in a nonpreemptive manner. The decision epochs [...] are time zero and service completion instants. The
objective is to maximize the expected total reward in the set of non-idling and nonpreemptive dynamic scheduling
policies." SPi gives priority to type i "in any system state and decision epoch". The question is when SP1 "is
optimal for every initial state (n1, n2)".

**Theorem 1 (S1 §2, proved; homogeneous service X1 =st X2).** SP1 is optimal for every initial state iff
w1 ≥ w2 and w1 P(D1 < X) ≥ w2 P(D2 < X); for exponential X this is w1γ1/(µ+γ1) ≥ w2γ2/(µ+γ2).

**Conditions (C) (S1 §3, Xi ~ Exp(µi)).**
(C1) w1 µ1 ≥ w2 µ2 ("many jobs in the system"); (C2) w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2) ("two jobs in the system").

**Conjecture 1 (S1 §3, verbatim).** "Consider two types of jobs with exponentially distributed service times.
(i) The set of conditions (C) is necessary for SP1 to be optimal for every initial state;
(ii) The set of conditions (C) is sufficient for SP1 to be optimal for every initial state if the two types of jobs
share at least one common parameter (µ1 = µ2 or γ1 = γ2 or w1 = w2)."

**Further claims in S1 §3 (numerical observations, not conjectures):** (O1) "if both w1 ≥ w2 and µ1 ≥ µ2, then (C) is
still a set of sufficient conditions for SP1 to be optimal"; (O2) Table 1 gives three parameter vectors (four
decimals) where (C) holds "yet SP1 is not optimal" (cases w1 > w2, µ1 > µ2, γ1 > γ2).

**Equivalent finite criterion used here.** With R the optimal value and Wu(m) the optimal value just after a type-u
job enters service with m waiting, let Δ(m) = [w1 + W1(m − e1)] − [w2 + W2(m − e2)] for m1, m2 ≥ 1. SP1 is optimal
for every initial state in a downward-closed box B iff Δ ≥ 0 on B. If Δ(m) < 0, SP1 is strictly suboptimal from
the initial state m (exact witness). C2 holds iff Δ(1,1) ≥ 0, so the necessity of C2 is immediate. C1 is the
asymptotic ("many jobs") part.

**What counts as a result.** Refuting (ii): a rational parameter vector with a common parameter, (C) true, and a state
m with Δ(m) < 0, certified exactly. Refuting (i) needs SP1 optimal at **all** states while (C) fails. A finite box
cannot certify that, so a refutation of (i) requires a proof. Support: exact verification that Δ ≥ 0 on a stated box for
every point of a stated rational grid (`VERIFIED_FINITE_RESULT`), never a claim for all states.

**Ambiguities noted.** (a) The VoR (OR 71(5)) could not be opened (HTTP 403), so the frozen wording is the HAL author
version. (b) "optimal for every initial state" includes ties (Δ = 0 counts as SP1 optimal). (c) The paper's
"µ1 = µ2" case of (ii) is its proved Theorem 1, so only the γ1 = γ2 and w1 = w2 cases are open. (d) The w1 = w2 case
is the 2008 Argon–Ziya–Righter Conjecture 1 (S3, p. 317) after swapping labels. AZR proved it for states with
min(n1, n2) ≤ 1 (their Prop. 7) and when γi ≥ µi-type conditions hold (their Prop. 5: in S1 labels µ2 < µ1 ≤ γ1,
µ2 ≤ γ2, γ1µ1 ≥ γ2µ2).

## 2. Prior-art audit (§12), written before any computation beyond the ~2 CPU-minute pilot
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | S3 AZR 2008, full text of §§1, 3–4 (2026-10-03) | equal-reward version conjectured in 2008; partial proofs (Props. 5, 7) |
| strongest current work | yes | S1 author version, full text; S2 ROADEF abstract, full text (2026-10-03) | conjecture stated 2022/2023; S2 claims unpublished proofs of "necessity when allowing preemption" and "sufficiency for three jobs" |
| papers citing the strongest work (OpenAlex/Semantic Scholar list checked) | yes (S2 API); OpenAlex list blocked (rate limit) | 5 citers (S5–S9): three read at full-text level for the citation context, two at metadata/abstract level | all citations are in passing; no resolution |
| exact equations / distinctive numbers searched | partial | web searches for the conjecture wording, "rμ rule agreeable with SEPT", Table 1 values not searched (numbers only in S1) | nothing beyond S1/S3 |
| equivalent formulations / older terminology | yes | "scheduling impatient jobs", "clearing system", "patient triage", "sequential selection with expirations", "IBS (impatience to the beginning of service)" (S4) | S3 lineage; S4 thesis; S5 approximation algorithms; S13 Whittle heuristics |
| recent preprints (last 24 months) | yes | arXiv API: abs:abandonment AND scheduling; abs:impatient AND scheduling; abs:"clearing system" (2026-10-03) | no preprint on this conjecture |
| theses / dissertations | partial | S4 Salch 2013 (full text, targeted chapters); Jacobson 2010 (UNC) and Mills 2012 not accessed | gap: Jacobson thesis |
| code and data repositories | no | — | none expected (analytic paper) |
| author pages / errata | partial | HAL records of Gayon, Lemaire, Chen, Salch (all HAL documents listed); Ziya publications page | no erratum, no follow-up note found |
| negative results that could rule out the idea | yes | S1 Table 1 (counterexamples without a common parameter) | consistent with (ii) needing the common-parameter restriction |
| source that poses the question verbatim (quote it) | yes | S1 §3 Conjecture 1 (quoted in §1); S3 p. 317 Conjecture 1 | posed twice, 2008 and 2022/23 |
| competition: forum/AI pages, recent AI-assisted preprints (date checked) | yes (2026-10-03) | not on any heavily targeted list (§5); no AI-assisted preprint found | low competition; only the original groups are active nearby |
| "assume it is already solved": 2–3 most likely sources read in full | partial | S1, S2, S3 read; S4 targeted; S15 (Jacobson et al. 2012 / thesis) NOT read | main remaining gap |

**Openness label: `OPEN_CONFIRMED_AS_OF_20261003`** for Conjecture 1(ii) in the γ1 = γ2 and w1 = w2 cases and for
1(i). Recorded gaps: VoR wording (403), Jacobson et al. 2012 and the 2010 thesis, OpenAlex citer list, S2 citation
contexts. This is a statement about the conjecture being open. It is not a novelty claim for anything computed here.

## 3. Feasibility pilot and attacks (2026-10-03)
Total compute today: about 1 CPU-hour on one core. The exact grids took ~33 min (954 + 659 + 355 s). A first exact
witness search was killed after ~17 min and redone in ball arithmetic in ~1 min. The symbolic check took ~3 min;
everything else ran in seconds.
* **A1 exact DP** (`work/A1_exact_dp/clearing_dp.py`): the optimal-index recursion in gmpy2 rationals. It costs
  0.01–0.3 s for a 100×100 box with small-denominator parameters. It reproduces Table 1 exactly and agrees with
  Theorem 1 at 220 homogeneous points (F01). Grids G, W, O cover 8,017 distinct parameter points and 51,142,320 exact Δ values (F02, F03, F05).
* **Independent verifier** (`verification/verify_independent.py`): SP1 policy evaluation with the paper's
  service-period transition law, an inclusion–exclusion closed form, in Python `Fraction`. It is a different
  algorithm and shares no code with A1. Cross-check: 120 random points, 1,870 exact comparisons, 0 mismatches.
* **A2 necessity bound** (`work/A2_necessity_bound/`): the closed-form single-type value gives
  Δ(1,n) ≤ w1 − w2 L(n) → (w1µ1 − w2µ2)/µ1, a proof draft of Conjecture 1(i) (F04).
* **A3 random boundary search** (`work/A3_random_boundary_search/`): seeded random rational parameters placed on or
  just inside the (C) boundary, screened in float64 (box 30² plus strips to n = 2000), every flagged point re-checked
  exactly (F06).
* **A4 edge reduction** (`work/A4_strip_reduction/`): for γ1 = γ2 the two edges n1 = 1 and n2 = 1 reduce to explicit
  one-variable sequences (F07). The edge n2 = 1 is proved by induction on a first-order recursion. The edge n1 = 1 is
  proved symbolically for n ≤ 16 and all parameters (31 identities) and screened in float64 for n ≤ 600 over 380
  (µ1, µ2) pairs.
Pilots are exploratory; only the exact computations count as results.

## 4. Scores (0–5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Conjecture 1 is posed as open in S1 §3 (OR 2023), and its w1 = w2 part since S3 p. 317 (2008). No citing work resolves it (S5–S9 read for context, 2026-10-03). The unread Jacobson et al. 2012 keeps this below 5. |
| Significance / impact if correct | 5 | F04 answers Conjecture 1(i), a part named in print by Chen–Gayon–Lemaire (OR 71(5), 2023, §3), and F07 settles (ii) on the edge n2 = 1 for γ1 = γ2. (i) is the easier half; full (ii) remains open. |
| Agent comparative advantage | 4 | The exact DP made the asymptotic mechanism visible within hours. F04 and F07 came from explicit formulas checked exactly against the DP at hundreds of states. Proving (ii) in the interior needs a structural idea. |
| Verification strength | 4 | Exact rational certificates checked by a second algorithm (0 mismatches on 1,870 comparisons), symbolic identities, and short elementary proofs. The proofs still need human review. |
| Compute feasibility | 5 | Every result ran on one core: three exact grids of 8,017 points (~33 min in total), everything else in seconds to minutes. |
| Data accessibility | 5 | Synthetic model; no data needed. |
| Time to first falsifiable result | 5 | Table 1 was reproduced exactly within the first hour of the run. |
| Path to minimum publishable unit | 4 | A note giving (i), the γ-common edge results and exact verification of (ii) is publishable without a full proof of (ii); F04 and F07 are separable findings. |
| Prior-art saturation risk (5 = low) | 4 | Small community (Gayon/Lemaire, Argon/Ziya). Risks: unpublished proofs by the authors (S2 mentions three-job sufficiency and necessity with preemption) and the unread Jacobson 2012. |
| Venue fit | 4 | Operations Research Letters, PEIS, Queueing Systems, or an OR technical note answering the OR note. |
| Reproducibility | 5 | Every result regenerates with one command in seconds to ~16 minutes (`work/*/`, `verification/`); no CI gate yet. |
| Human-expert dependency (5 = low) | 3 | An applied-probability expert must check F04 and F07 and judge whether (i) alone is worth a note. |

Competition (last 24 months, checked 2026-10-03): only passing citations of S1 (S5–S7); nothing on any AI-targeted
list. Lead class (brief §5.1): rank 4 (queueing conjecture), but the finite parts are rank-1 style exact re-checks.
Gates for track P pass (comparative advantage 4 ≥ 3, verification 4 ≥ 3).
EV per run (ordinal): P(correct and novel) for F04/F07 is moderate-high (~0.6; short proofs, small community), value is
a short note (medium), P(terminal) ~0.5, and 3–5 further runs are expected (red team, edge A for all n, write-up). EV is
above that of a typical rank-4 lead because the finite parts are already certified.

## 5. Decision
Gates: safety pass (§3.1, pure applied probability); data ethics n/a (§3.2); IP/employment none apparent (§3.5);
licences: S1/S3/S4 PDFs read from the scratchpad only, not stored (HAL licence `hal-authorisation-v1`).

High-ceiling test (§5.1): posed verbatim in print by outside researchers (yes); finite witness for "no" (yes: a
counterexample would be a finite certificate); exact verifier in one run (yes); small community (yes); stepping
stones publish (yes: F04, F07). The "yes" direction of (ii) needs a proof for all states, not a finite object, so the
lead is a reasonable but not ideal high-ceiling target. Not added to the shortlist by this run; the orchestrator
decides.

**GO** (track P; portfolio role left as `none` for the orchestrator; this run recommends `secondary`). Reason:
conjecture part (i) has a proof draft (F04). Part (ii) holds on 8,017 exact grid points and 4,000 random rational
boundary points with no counterexample (F02, F03, F05, F06). Its γ1 = γ2 case reduces on the edges to explicit
sequences, with one edge proved (F07). The next steps are well-defined and cheap.
Kill criteria: (a) prior published resolution of (i) or of the γ1 = γ2 edge results → PRIOR_ART_COLLISION for that
finding; (b) a red-team error in F04/F07 that cannot be repaired → FALSIFIED for that finding; (c) no progress on
edge A for all n, or on any interior structure, within 3 further runs → PARK the proof attempt and package F04 + F07 +
the grids as a note.
