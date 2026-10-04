# PS-L027 deep dive — Ross's second conjecture: small Markov environments

Run claude/jolly-faraday-koc9k0, 2026-10-04 (UTC). Brief §8.1, §8.2, §12. The novelty gate (§1–§2 below) was
written before more than about 15 CPU-minutes of computation had been spent.

## 1. Frozen statement

**Source wording (Leskelä 2022, arXiv:2204.11856v1, §2, full text read 2026-10-04):** "Consider a single server queue
with with a Cox arrival process and IID service times, where the arrival rate λc(t) = λ(ct) is defined in terms of a
modulation rate c ∈ (0, ∞) and a stationary and ergodic random baseline intensity λ(t) for which the queueing system
is stable. Denote by w(c) the mean stationary workload in the system. **Problem 1.** Is it always true that
c1 ≤ c2 ⟹ w(c1) ≥ w(c2), (1) and if not, what is a simple necessary and sufficient condition for λ(t) that is needed
for (1) to be valid?" **Problem 2.** "Does there exist a stationary and ergodic CTMC λ = (λ(t)) which is not
stochastically monotone but satisfies (2)?" where (2) is "c1 ≤ c2 ⟹ λ_{c1} ≥_sm λ_{c2}" (supermodular order).
**Problem 3.** "Describe a simple necessary and sufficient condition for a stationary and ergodic CTMC λ under which
(2) holds."

**Shmalo 2026 (arXiv:2609.25084v1, full text read 2026-10-04)** uses intensity ε F(ct) with F stationary, rate-one
work-conserving server, IID service independent of everything, w_ε(c) = mean workload *at an ordinary time* in the
stationary queue. Theorem 1.1: m = 64 cycle Q_{m,η} = (P_m − I)/sin(2π/m) + η(Π_m − I), η = 1/2048,
g_m(j) = 2 + cos(2πj/m + π/(2m)), B ~ U[0.99, 1.01]: w_ε(3π) − w_ε(2π) > ε²/600 for 0 < ε ≤ 10⁻⁴ (Theorem 1.1, from the HTML alttext). §9: "We do not settle the
deterministic-image question in [26, Problem 2], and do not assert a minimum number of states for a counterexample."
Remark 3.4: "No minimality of 64 states is asserted."

**Quantities frozen for this project.** w(c) = stationary mean workload at an ordinary time (Leskelä's w; Shmalo's
w_ε). By Shmalo Prop. 8.1 (an exact Palm identity) workload, waiting-time and sojourn-time comparisons have the same
sign when only c changes, so the choice does not matter for sign questions. The environment is a finite irreducible
CTMC X with generator Q, F = f(X) with f ≥ 0; c rescales Q to cQ only (mean load fixed). Service law is free in
Problem 1 (any IID law with finite second moment for which the queue is stable).

**Questions attacked here.** (Q1) Is the 2-state case already settled? (Q2) What is the smallest number of environment
states n for which some n-state environment (with some service law and some stable traffic level) violates (1)?
Partial results that count: a certified counterexample with fewer than 64 states; a proof that small n cannot fail
(at second order in light traffic, or at all traffic levels).

**Ambiguities noted.** (a) Leskelä's "stochastically monotone" in Problem 2 is ordering-dependent (strong order on
the real line of intensity values). (b) Problem 1 allows any stable traffic; Shmalo's counterexamples are light
traffic. A light-traffic counterexample is a full counterexample to Problem 1 as worded. (c) Whether "number of
states" counts states of X or distinct values of F: both coincide in every example here (f injective).

## 2. Prior-art audit (§12)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (metadata) | Ross 1978 (JAP 15) via Leskelä's account | 2-state with one zero state proved by Ross |
| strongest current work | yes (full text) | Shmalo arXiv:2609.25084v1 (HTML, all sections, 2026-10-04) | 64/128-state counterexamples; light-traffic expansion; Cor 7.4 reversible ⇒ monotone at 2nd order |
| papers citing the strongest work | yes | Semantic Scholar citations of 2609.25084: none (2026-10-04); of 2204.11856: Shmalo + 1 unrelated 2024 paper | no follow-up found |
| exact equations / distinctive numbers searched | partial | "Ross's second conjecture", "Ross-type conjectures", "speed of modulation" monotone; arXiv search page | nothing beyond S1, S2 |
| equivalent formulations / older terminology | partial | "Markov-modulated queue" + "time scaling"/"modulation rate" monotone; Bäuerle–Rolski 1998, Miyoshi–Rolski 2004, Chang–Chao–Pinedo 1991, Hordijk 2001 (abstract/metadata) | positive results only, under monotonicity / regularity hypotheses |
| recent preprints (last 24 months) | yes | arxiv.org/search "Ross conjecture queue" (newest first); Shmalo author listing (22 papers) | only 2609.25084 |
| theses / dissertations | no | not searched (OpenAlex budget exhausted, S2 429) | gap; do next run |
| code and data repositories | yes (summary) | github.com/yspennstate/Ross-s-second-queueing-conjecture via WebFetch summary | 64-state smallest; no smaller examples; no post-Sept update mentioned |
| author pages / errata | partial | arXiv abs pages (v1 only for both papers) | no revisions |
| negative results that could rule out the idea | yes | Bäuerle–Rolski 1998 (abstract), Leskelä 2022 (full) | rule out: reversible + stochastically monotone chains (all 2-state chains, birth–death chains) at **all** traffic levels |
| source that poses the question verbatim | yes | Leskelä 2022 Problems 1–3 (quoted §1); Shmalo §9 / Remark 3.4 (minimality not asserted) | min-state question is raised implicitly by Shmalo, not posed as a numbered problem |
| competition | yes (2026-10-04) | Shmalo's paper is AI-generated ("Math Brain" project; Claude- and ChatGPT-based agents named in acknowledgments), posted 2026-09-19 (v1; corrected after RT01) | **high**: the same pipeline can trivially rerun its own family at smaller m |
| "assume already solved" | partial | Leskelä full; Shmalo full; Bäuerle–Rolski/CCP only abstracts | 2-state case is settled in the literature (F02) |

**Openness label:** `OPEN_CONFIRMED_AS_OF_20261004` for the minimum-state question (Q2) — as far as found, no
counterexample with fewer than 64 states is published and no lower bound beyond the reversible/monotone classes is
known. **Q1 is closed in the literature** (`PRIOR_ART_COLLISION`, literature identification, F02).

## 3. Feasibility pilot (what was run)

All code under `work/`, outputs next to the scripts; ledger `work/SEARCH_LEDGER.md`.

1. **Baseline (F03).** `work/A0_baseline/reproduce_shmalo.py`: 7 stated rational identities re-checked exactly;
   closed form G(d*) = 0.0044081451157 > 1/320; the same gap from the 64×64 generator via our spectral formula agrees
   to 1.5e-15. → `REPRODUCED_BASELINE`.
2. **Reduction (F06, proof draft).** At second order the service law is WLOG deterministic: H_B(s) is linear in the
   law of B and H_b(s) = b² H_1(bs), so a second-order reversal exists for some service law iff one exists for unit
   deterministic service, i.e. iff c ↦ Var(F̄_c) is not nonincreasing (Shmalo Prop. 7.1).
3. **Threshold for Shmalo's family (F05).** For K(t) = e^{−d|t|}cos t the coefficient I_d(c) is non-monotone iff
   d < d* ≈ 0.133482 (float bisection; re-confirmed in `verification/int01_dstar_closedform.out` after RT01
   proposed 0.1334670, which was rejected because of a grid artifact). Pure cycles have d = tan(π/m) (+η), so the cycle family works iff m ≥ 24.
4. **Certified 24-state counterexample (F04).** Directed 24-cycle with rate-1 forward jumps and uniform refresh
   η = 1/10000 (all off-diagonal rates positive, all rational), f rational (6-decimal cosine), deterministic unit
   service: Δ = A(152/5) − A(29) ∈ [1.012142245609679e-5 ± 3e-30] (arb, 256 bits) ⇒ by Shmalo Cor. 2.4,
   w_ε(30.4) > w_ε(29) for every 0 < ε ≤ 2⁻²². Extension to continuous service U[0.995, 1.005] (Shmalo Lemma 3.3):
   Δ ≥ 5.95e-6 > 0, valid for ε ≤ 2⁻²³. Independent recomputation by quadrature (mpmath, different algorithm)
   agrees to < 1e-18. Fully rational variant with continuous Erlang-200 service on a 28-cycle: Δ = 8.6492e-5 exactly
   rational, ε ≤ 2⁻¹⁹; an independent definition-level CTMC solve (no expansion used) shows w(35.94) > w(32.82) at
   ε = 1e-2, 3e-3, 1e-3 with (w2−w1)/ε² = 4.02e-5, 7.27e-5, 8.19e-5 → extrapolates to 8.65e-5. Those CTMC speeds differ from the certificate's, and the light-traffic
   Δ at the CTMC speeds is 8.6507e-5 (RT01). RT01's truncation-free G-matrix gives 8.6446e-5 at ε = 1e-5, at the
   certificate speeds. Fragility (RT01): the 24-state example needs almost deterministic service (Erlang-1000 gives
   Δ < 0).
5. **Search below 24 (F05).** Light-traffic searches over general n-state generators (n = 3, 4, 6 random restarts +
   Nelder–Mead/Powell on a c-grid; n = 19–23 L-BFGS-B with free c1, c2; n = 20–23 non-uniform directed cycles):
   no second-order reversal found below n = 24. Exploration only, not a proof.
6. **3-state second order (F07, proof draft).** Real-spectrum case by an elementary Bochner + L(y)/y argument;
   complex case by the elementary 3×3 sector bound b ≤ a/√3, Bochner |T| ≤ d, an analytic small-x region, a 439-box
   arb branch-and-bound on 9/5 ≤ x ≤ 20 and an explicit tail bound. So the minimal state count for a second-order
   counterexample is in [4, 24]. A two-mode 4-state covariance family (sector d ≥ 1) showed no reversal numerically.
7. **3-state finite traffic (F08).** Truncated-CTMC scan of random 3-state environments at peak loads 0.3/0.6/0.9;
   v1 produced spurious "rises" that were a truncation artifact (top-k mass up to 0.19; discarded and kept on file);
   v2 with peak load < 1 and adaptive truncation: see F08.

## 4. Scores (0–5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Shmalo §9/Remark 3.4 leave minimality open and no smaller example was found (2026-10-04), but the 24-state example is a parameter instance of Shmalo's own family. |
| Significance (§8.2 scale) | 3 | A smaller certified counterexample (24 vs 64 states) is a "verification pushed past the published one"; only an exact minimum or a small-n impossibility proof would answer the question Shmalo leaves open (would be 4). |
| Agent comparative advantage | 4 | Certificates (ball/rational) and searches over generators are cheap for an agent; the remaining lower-bound question is a finite-dimensional inequality problem. |
| Verification strength | 4 | Δ is certified in ball and in exact rational arithmetic and recomputed independently; the finite-traffic step uses Shmalo's (unrefereed) Thm 2.1, cross-checked by a definition-level CTMC at ε ≥ 1e-3. |
| Compute feasibility | 5 | Every certificate runs in under a minute on one core. |
| Data accessibility | 5 | Synthetic only. |
| Time to first falsifiable result | 5 | Certified 24-state example obtained in this run. |
| Path to minimum publishable unit | 3 | With F07 (n = 3 never reverses at second order) and F04 (24 states suffice) a short note "bounds on the minimal environment size" is conceivable; it becomes convincing only if the gap [4, 24] narrows (n = 4 proof or a smaller example). |
| Prior-art saturation / competition (5 = low) | 2 | Tiny literature, but the only active group is an AI pipeline that posted 16 days ago and owns the construction. |
| Venue fit | 3 | Queueing Systems "100 views" follow-ups, J. Appl. Probab., Oper. Res. Lett. — only with the lower-bound result. |
| Reproducibility | 5 | One-command scripts, seconds to a minute. |
| Human-expert dependency (5 = low) | 4 | Statement fidelity (light traffic counts for Problem 1) is clear from Leskelä's wording; an expert should check reliance on Shmalo Thm 2.1. |

Lead class (§5.1): rank 4 (applied probability / queueing conjecture) with a rank-1 certificate component.
Gates for track P: comparative advantage 4 ≥ 3, verification 4 ≥ 3 — pass. EV per run: modest; P(correct) high for
F04, P(novel and valued) low-to-moderate (parameter instance of S1, competition), so value hinges on a lower bound.

## 5. Decision

Gates: safety pass (pure mathematics); data ethics n/a; IP n/a; licences: arXiv texts not committed.

High-ceiling test: posed in print (partly; Shmalo's non-claim of minimality), finite certificate (yes), verifier in one
run (yes), small cases computable (yes), small community (yes) but active AI competitor in the last 30 days (fails),
stepping stone publishable alone (doubtful). Not added to the high-ceiling shortlist.

**Decision: KEEP_SCOUTING** — one more work block. The n = 3 second-order proof (F07) was obtained in this run, so
the remaining value hinges on narrowing [4, 24]: (i) red-team F04/F07; (ii) n = 4 at second order (multi-mode Bochner
analysis; numerics suggest no reversal); (iii) a search for 17 ≤ n ≤ 23 with non-normal generators where a
phase-shifted mode might lower the threshold (single-mode analysis: feasible damping up to ≈ 0.19, i.e. n ≥ 17);
(iv) a certified moderate-traffic search for n = 3..6 (F08). Competition (an AI pipeline that owns the construction)
keeps this below GO. Kill criteria are in STATUS.md.

## 6. Red team outcome and final decision (integrator, 2026-10-04)

**Red team.** RT01 (`red_team/RT01_20261004.md`) returned **SURVIVES_WITH_CORRECTIONS**. It independently
recomputed:
- Δ by a DFT closed form;
- finite traffic by a truncation-free G-matrix method;
- F07 by a different interval formulation (25,461 boxes).

It found no mathematical error.

**Corrections applied:**
- the Remark 3.4 quotation;
- tan(π/23) = 0.137447;
- Shmalo v1 date 2026-09-19;
- the CTMC speed mismatch;
- the F04 fragility caveat;
- the high-value-signal flag, withdrawn;
- F01 wording changed to "unaddressed, not posed", with the search gaps listed.

**Rejected:** RT01's d* = 0.1334670 is a grid artifact, and d* = 0.133482 stands
(`red_team/RT01_integrator_response.md`).

**Scores after RT01.** All §4 scores are unchanged, except one revision: Novelty opportunity drops from 3 to 2. The
24-state object can be read off Shmalo's Lemma 3.1 with a one-variable check, so the only novel component is F07.

**Ladder.** Level 3 is kept, now resting mainly on F07.

**Final decision: KEEP_SCOUTING** (one more block, then K3).

**Reason:** the evidence is correct but small.
- F04 alone is not a publishable unit.
- F07 (n = 3 never reverses at second order) is a genuine small new result, but leaves the gap [4, 24].
- A note becomes plausible only if the next block narrows that gap or finds a finite-traffic reversal with n ≤ 6.
- Otherwise K3 → PARK.
