# Deep dive PS-L022 — Monotonicity of the mean sojourn time in the DPS weights (Kim–Kim conjecture)

**Date:** 2026-09-27 (orchestrator). **Decision:** `PARK` (conjecture numerically robust; the publishable unit would be
a proof, which computation does not supply). Status: `OBSERVED_PATTERN` (no counterexample in exact search).

## 1. Frozen statement (from the accessible source)

M/M/1 discriminatory processor sharing with K classes, Poisson arrivals λ_k, exponential sizes with rates
μ_1 ≥ μ_2 ≥ … ≥ μ_K, weights g_k > 0. Conjecture (Kim & Kim, as stated in N. Osipova, *Comparison of the
Discriminatory Processor Sharing Policies*, INRIA RR-6475, arXiv:0803.2129, full text; text layer partly garbled): if
α and β are non-increasing and α_{i+1}/α_i ≤ β_{i+1}/β_i for all i, then the mean sojourn time satisfies
T(α) ≤ T(β). Osipova proves it under μ_{j+1}/μ_j ≤ 1 − ρ. **Not read:** B. Kim, *Monotonicity of the mean queue size
in DPS systems*, Queueing Systems 100 (2022) 209–211 (paywalled; only metadata visible), so the exact form posed as open
in 2022 is unverified.

## 2. Prior art (partial)

| step | finding (inspection, date) |
|---|---|
| strongest work | Osipova 2008 (full text), restricted proof; Kim–Kim–Kim 2013 ORL counterexamples to the *different* Verloop–Ayesta–Borst Conjecture 6.2 (snippet) |
| 2022 open-problem note | metadata only (paywall, 2026-09-27) |
| citing works of the 2022 note | one (Fiems–Prabhu 2025, user equilibria), per the scout's Semantic Scholar check |
| two-class case | plausibly known (Avrachenkov et al. 2005 treat two classes; UNVERIFIED_FROM_MEMORY) |

## 3. Pilots (`pilots/dps/`)

* `dps.py`: exact mean sojourn times from the Fayolle–Mitrani–Iasnogorodski linear system
  T_k(1 − Σ_j λ_j g_j/(μ_j g_j + μ_k g_k)) − Σ_j λ_j g_j T_j/(μ_j g_j + μ_k g_k) = 1/μ_k.
  Checked by hand to reduce to M/M/1-PS for equal weights, and **independently** against a truncated CTMC
  (`ctmc_check.py`, N = 120): agreement to 6 decimals in three K = 2 cases including unequal weights.
* `kimkim_search.py 1 20000`: 20,000 exact random instances (K = 2..4): 0 violations.
* `kimkim_climb.py` (float-built parameters): reported a relative violation 1.4e-4 (K = 5, ρ ≈ 0.94), which
  `kimkim_exact_recheck.py` shows to be an **artifact** (a weight rounded towards 0 / ratio condition broken); with the
  hypotheses enforced exactly the conjecture holds there (T(α) − T(β) = −0.0066).
* `kimkim_climb_exact.py` (exact construction from rational ratios), seeds 7 and 8, 60 restarts each: best
  (T(α) − T(β))/T(β) = 0 (trivial ρ → 0 limit); no violation.

## 4. Scores

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | A 2022 open-problem note is devoted to it, but its exact wording is unverified. |
| Publication significance | 3 | A proof for all K would close a stated open problem in a niche; K = 2 is probably known. |
| LLM/coding-agent tractability | 2 | Exact search is easy but finds nothing; a proof for K ≥ 3 needs an analytic idea (about 9 free parameters for K = 3). |
| Verification strength | 4 | Means are exact rational functions; any counterexample would be checkable in seconds. |
| Compute feasibility | 4 | Searches are cheap; symbolic proof is not. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 4 | Hours (done: no counterexample). |
| Path to minimum publishable unit | 1 | Without a counterexample the only unit is a proof. |
| Prior-art saturation risk (5 = low) | 4 | Few papers (Kim group, Ayesta/Verloop group). |
| Venue fit | 3 | ORL / Queueing Systems note if proved. |
| Reproducibility | 5 | Deterministic exact code. |
| Human-expert dependency (5 = low) | 3 | The open statement must be read from the paywalled note. |

## 5. Decision

`PARK`. Kill criterion reached for the counterexample route (≥ 2 exact adversarial searches, 0 violations). Reopen only
if a proof idea for K = 3 appears (e.g. a sign-regularity argument for the FMI system).
