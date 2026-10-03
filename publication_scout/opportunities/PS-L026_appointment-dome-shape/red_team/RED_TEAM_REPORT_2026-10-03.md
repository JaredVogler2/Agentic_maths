# PS-L026 red-team and independent-replication report (2026-10-03)

Role: red team + independent replicator (brief §9.4). Automated run, no human input. I did not read the core
search or verifier code (`work/A1_poisson_chain/chain.py`, `work/A3_certify/certify.py`, `work/A2_float_sweep/sweep.py`,
`verification/lindley_symbolic.py`). I read only the problem statement, the data files, the findings, `SPEC.md`, and
the 20 lines of `verification/check_optima.py` / `certify.py` around the `t_n_lt_T` flag (issue 2).
Compute: about 30 CPU-minutes on at most 2 cores. Evidence is still correlated: one model family (§9.4).

**Verdict: SURVIVES.** Every positive claim I could check replicates with an independent evaluator: F01 baseline,
F02 584/584 dome optima, F03 regime counts. An extra valley hunt in regimes the discovery grid did not cover (366
instances) found no valley. Five documentation and coverage issues below (issues 1-5). None changes a conclusion,
the label (`OPENNESS_UNCONFIRMED`) or the ladder level (0). No collision found, but openness is still unconfirmed:
the forward-citation APIs were rate-limited for me too.

## 1. Independent re-implementation (`red_team/rt_eval.py`)
Algorithm, different from the discovery's Poisson-depletion (number-in-system) chain:
- **Recursion.** A forward Lindley recursion on the *law of the waiting time*: W_i = atom a_i at 0 plus density e^{-w} P_i(w).
  - U = W + S has density e^{-u} Q(u).
  - W' = (U - x)^+ gets atom ∫_0^x e^{-u}Q, and density e^{-w} e^{-x} Q(w+x).
- **Costs.** E I' = x - E U + E W'. E(C_n - T)^+ comes from incomplete gammas, with separate branches for t_n ≥ T and t_n < T.
- **Backends.** float64 (scipy), plus mpmath (`F_mp`, and `F_mp2` with positive-term incomplete-gamma series that avoid cancellation).
- **Model** (from SPEC / deep_dive Sec. 1, the BBM eq. (1) wording): F = wW Σ_{i=1}^n E W_i + wI Σ_{i=2}^n E I_i + wO E(C_n - T)^+, with t_1 = 0, x ≥ 0 and Exp(1) services.

Sanity checks (`rt_sanity.py`, `rt_mc.py`, output in `rt_mc.out`):
- Monte Carlo, independent seeds, up to 4e6 replications, 7 cases including both overtime branches and wO = 25: |z| ≤ 1.73 in all cases.
- float vs mp agree to 4e-15.
- `F_mp` vs `F_mp2` agree to 2e-60.

## 2. Re-verification of every positive claim
| claim | red-team check | result |
|---|---|---|
| F01: BBM scv=1 values 34.53/23.40/23.19 need 41 clients | my evaluator, equidistant y=1.2/1.5/1.8, ω=0.5 | 41 clients: 34.5315/23.3955/23.1906 (match); 40 clients: 33.468/22.788/22.608 (no match). The published Stoch. Models 41(4) 2025 version has the same table values (34.53, 23.40, 23.19, 36.17, 22.45) and the indexing R_0 = x_0 = 0, i = 0,1,... with B_1..B_n. That supports reading "n = 40" as 40 gaps or 41 clients. **Confirmed** (still an interpretation; BBM do not say it). |
| F02: 584 certified optima, all DOME | `rt_check_certs.py` on every row of cert_V1 (195), cert_V2 (384), plateau (5). Checks: high-precision gradient (dps 80, FD h = 1e-25), FD Hessian, Newton step, λ_min, F value, x > 0, own dome test, and sign robustness (\|d_i\| > 2(10^6·step + 1e-35)) | 584/584 stationary (max \|∇F\| 3.3e-29); Newton step ≤ 5.0e-30; Hessian PD (min λ_min 9.1e-3); \|F - F_stored\| ≤ 4.9e-28; min x 0.0114 (no active zero gaps); **584/584 dome**; 584/584 sign-robust; plateau sign strings match 5/5; min \|x_{i+1}-x_i\| = 1.47e-13 at (30, ω=0.02), as reported. Results in `rt_check_V1V2.jsonl` and `rt_check_plateau.jsonl`. **Confirmed.** |
| F02: n=10, ω=0.5 optimum found from scratch (not from their midpoint) | float L-BFGS-B from a flat start with my evaluator | matches the stored optimum to 4 decimals |
| F02 convexity argument | re-derived | W_i and C_n are pathwise maxima of affine functions of t; Σ_{i≥2} I_i = C_n - Σ S = t_n + W_n - Σ_{j<n} S_j; (·)^+ of a convex function is convex; nonnegative weights. **Correct.** A stationary point that is isolated in the box, plus convexity, gives the unique global minimiser. Note: F is only C^1 at t_n = T (the second derivative jumps by wO·a_n), so the certificate's "sign of T - t_n fixed on box" condition is necessary, and it is satisfied. |
| F03: monotone non-decreasing regimes | recount from the verified optima | V1 monotone: n=3 at all 15 ω; n=4 at ω ∈ {0.95, 0.98, 0.99}; n=5 at ω = 0.99. V2: 131/384 (83/96 of the wO = 25 rows). **Confirmed.** |

Negative controls (`rt_negctl.py`, output in `rt_negctl.out`), on 20 random stored certificates:
- unmutated: stationary, 20/20;
- 1e-6 coordinate perturbation: rejected 20/20;
- weight mutation of ω by 0.01: rejected 20/20;
- objective mutated to n+1 clients (the 40/41 confusion): rejected 20/20;
- dome test: synthetic valleys rejected 4/4, synthetic domes accepted 4/4.

## 3. Attacks on the negative claim: valley hunt outside the discovery grid (`rt_hunt.py`, `rt_refine.py`)
366 new instances, float L-BFGS-B with my evaluator:
- V1 at ω ∈ {0.001, 0.003, 0.005, 0.995, 0.997, 0.999}, n = 3..15 (78 instances);
- V2 with wI ∈ {2, 5}, wO ∈ {0.05, 0.2}, T/n ∈ {0.3, 0.5, 1.5, 2.0}, n = 3..12 (160 instances);
- V2 idle-dominant: wW ∈ {0.05, 0.2}, wI = 1, wO ∈ {1, 5}, T/n ∈ {0.6, 1.0}, n = 3..12 (80 instances);
- V2 large n: n = 11..16 (48 instances).

Results:
- **No valley above 1e-7.** Eight float-level "valleys" (depth ≤ 1.4e-8) appeared, all in V1 at ω ≤ 0.005, n ≥ 11.
- **All eight are float artefacts.** Newton refinement at 80 digits (step < 1e-48) makes every one a dome. The smallest difference is 2.8e-15 at n = 15, ω = 0.001.
- **The hunt's dome result is not certified.** It uses FD Hessians in high-precision floating point, without interval arithmetic. It is evidence, not a §11 certificate.
- **Lesson:** in the waiting-dominant regime, a float-only sweep reports false valleys. Any future sweep there must refine at high precision before it flags anything (as §11 says).

Calibration on a known positive: none exists. No valley is known in V1/V2, so the verifier's power to *detect* a
real valley is shown only on synthetic vectors and mutated certificates. This limits what the negative claim says,
and it should be stated as such (it already is: "negative pilot").

## 4. Issues found (all documentation or coverage; none changes a verdict)
1. **"1e-40 ball around the stored midpoint" is false as written.** The JSON midpoints carry about 30 significant digits.
   The true minimiser sits about 4-5e-30 from the stored midpoint: my Newton step is ≤ 5.0e-30 in all 584 rows, and
   \|∇F\| is about 1e-30. The 1e-40 ball is around the internal 240-bit midpoint, which was not saved. SPEC.md and F02 should say
   "within about 1e-29 of the stored (rounded) midpoint". The sign conclusions are unaffected, since the smallest margin is 1.5e-13.
2. **Misnamed field `t_n_lt_T`.** It is `true` in all 151 V2 rows where t_n > T. In certify.py it means "the sign of
   T - t_n is fixed on the box", not "t_n < T". This is misleading for anyone filtering on it. check_optima.py
   filters on the actual sum, so its skip logic is right.
3. **V2 coverage is inflated.** The 384 rows contain only 283 distinct optima. When t_n > T, the overtime term is affine in
   T, so the optimum does not depend on T. In 151 rows (39%) the overtime truncation is inactive, and V2 there reduces
   to a V1-like objective plus wO·E W_n. Only 233 rows test a binding (nonlinear) overtime term.
4. **Statement fidelity (strict vs weak).** The lead asks whether the optimum is "always dome-shaped (increasing then
   decreasing)". The frozen statement uses the weak "no valley" reading. Under the literal strict reading, F03 already
   answers "no" at extreme weights: V1 n = 4 at ω ≥ 0.95, n = 5 at ω = 0.99, and 131/384 V2 rows are monotone with
   no decreasing part. The discovery records this in F03, but the summary's "all 584 optima are dome-shaped" holds only
   for the weak definition, and the report should say so wherever the result is quoted. Novelty class for F03 stays
   "likely rediscovery" (monotone allowances under high idle or overtime weight are plausibly visible in published figures).
5. **Weights as binary64 (attack target 3).** These are harmless for the stated claim, which is about the stored
   doubles; my checks use exactly those doubles. Read as statements about the decimal ω (e.g. 0.99), the optimum moves by
   about \|Δω\|·\|∂_ω ∇F\|/λ_min, roughly 1e-16/0.017, which is about 1e-14. The smallest margin is 1.5e-13 (n = 30, ω = 0.02), so the decimal reading
   is also safe, but only by about 10x there (estimate, not certified).

No off-by-one in gap indexing (n - 1 gaps, I summed from i = 2, W_1 = 0); the 40/41 question is settled as above.

## 5. Literature-collision search (about 25 minutes; web search and full-text grep)
- **Vink 2011 MSc thesis** (VU, Mandjes group), "Utility-based appointment scheduling in continuous time", full text grepped. It calls the dome "the optimal shape" without proof. Its future work asks "Is there a relation between the Bailey-Welch rule ... and the dome shape of the optimal schedule?" No proof.
- **Zacharias-Yunes 2020** (Mgmt Sci, author PDF, full text grepped). Multimodularity and local-to-global optimality in discrete epochs. No dome or unimodality statement.
- **Bekker-Bharti-Mandjes**, Stoch. Models 41(4) 2025 (published version of S4, full text grepped). The dome is "known ... cf. Hassin and Mendel"; convexity is cited to [15] (Kuiper et al.). No proof.
- **Kaandorp-Koole 2007** (VU repository PDF, grepped). The dome is observed; multimodularity proves local search optimality, **not** the dome. A web-search summarizer conflated the two; I checked the text.
- **Other papers.**
  - arXiv 2609.27016: no dome result.
  - Luo-Kulkarni-Ziya 2012: non-dome under interruptions, a different model.
  - J. Mgmt Analytics 2014 (no-shows + overtime, exponential): no-shows change the dome, a different model. This is relevant to the reopen criterion (ii) and not read.
- **Not obtained.** Kuiper-Kemper-Mandjes 2015 (dare.uva.nl has metadata only, no PDF) and Wang 1997 (abstract only). The Mendel MSc thesis was not located: the TAU "sharon.pdf" link is the 2008 Mgmt Sci paper.
- **Forward citations.** OpenAlex returned "daily budget exhausted" and Semantic Scholar returned 429 on 2026-10-03. The forward-citation step is still **blocked, not passed** (§12).

No collision found: no proof and no counterexample of the dome in V1/V2. Openness remains `OPENNESS_UNCONFIRMED`.

## 6. Recommendation
- Keep level 0 and `OPENNESS_UNCONFIRMED`, and keep the PARK decision.
- Keep the F01/F02/F03 labels, with the wording corrections in issues 1-4. A dated note has been added to STATUS.md and F02 FINDING.md.
- Not edited: `verification/SPEC.md` (the 1e-40 wording) and the `t_n_lt_T` field name. These are outside the files the red team may change; the next discovery run should fix them.

## Rerun
```
cd red_team
python3 rt_sanity.py; python3 rt_mc.py; python3 rt_negctl.py
cd .. && python3 red_team/rt_check_certs.py red_team/rt_check_plateau.jsonl work/A4_large_n_plateau/plateau.jsonl   # ~6 min, 2 cores
HESS=float python3 red_team/rt_check_certs.py red_team/rt_check_V1V2.jsonl work/A3_certify/cert_V1.jsonl work/A3_certify/cert_V2.jsonl  # ~3 min
cd red_team && python3 rt_hunt.py rt_hunt.jsonl && python3 rt_refine.py   # ~4 + ~5 min
```
