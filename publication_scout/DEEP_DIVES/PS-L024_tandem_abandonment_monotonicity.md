# Deep dive PS-L024 — Monotone server allocation in a two-stage tandem queue with abandonment

**Date:** 2026-09-27 (orchestrator). **Status:** `EXPERIMENTAL_SIGNAL` (non-monotone optimal policies in truncated
models, stable in the truncation level; not yet certified for the infinite-state model).

## 1. Frozen statement
G. Zayas-Cabán & A. L. Cochran, *Scheduling servers in a two-stage queue with abandonments and costs*, Probability in
the Engineering and Informational Sciences (2023), DOI 10.1017/S0269964822000213 (open access; full text read,
sha256 `ca95c658…0fb5`). Single server, preemption and abandonment during service allowed; Poisson arrivals λ_c to
station c; exponential service μ_c and patience β_c; a station-1 completion joins station 2 w.p. p; holding cost h_c,
lump abandonment cost K_c; discounted or average cost. Their operator T (§4.1) has cost rate x_c(h_c + β_c K_c) and
the single server serves station 1 or 2; Prop. 4.1: a non-idling optimal policy exists. §5.1: "one might conjecture
that if it is optimal to serve in station 1 (2) in state (x1, x2), then it is also optimal to serve at station 1 (2)
when there are more customers in station 1 (2) in state (x1 + 1, x2) ((x1, x2 + 1))" — stated informally; their
numerical study evaluates heuristics by simulation and never computes optimal policies.

## 2. Prior art
Down, Koole & Lewis (2011) (p = 0 special case; abstract); Ayhan (2022) open-problem note in Queueing Systems 100
(metadata only); Stochastic Systems 2023 two-server throughput case (abstract). Citing works of the PEIS paper are
applications (per the scout). Openness of the monotonicity question: `OPENNESS_UNCONFIRMED` (informal statement).

## 3. Pilot (`pilots/tandem_abandon/tandem_vi.py`)
Uniformised discounted value iteration (factor 0.9995 per step), truncation N = 40 (arrivals blocked at the cap),
60 random parameter sets: 8 show interior non-monotonicity (x1 or x2 ≤ 18). Example: λ = (0.606, 0.145),
μ = (1.827, 2.417), β = (0.915, 0.839), h = (1.603, 2.304), K = (5.325, 0.653), p = 1: serve station 1 at (1,1)
(Q1 − Q2 = −0.153) but station 2 at (2,1) (Q1 − Q2 = +0.079); same at N = 60 — a violation of the x1-monotonicity.

## 4. Scores
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | First computed optimal policies for this model appear to refute the suggested monotonicity, but the conjecture was informal. |
| Publication significance | 2 | A counterexample to a "one might conjecture" remark in a PEIS paper is a short note at best. |
| LLM/coding-agent tractability | 5 | Found in minutes. |
| Verification strength | 3 | Truncated models are exact; the infinite-state claim needs a truncation-error bound (abandonment makes this feasible but not yet done). |
| Compute feasibility | 5 | Seconds per parameter set. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Done. |
| Path to minimum publishable unit | 2 | Needs a rigorous infinite-state certificate plus a structural explanation to be worth a note. |
| Prior-art saturation risk (5 = low) | 4 | Niche; Ayhan's 2022 open-problem note unread. |
| Venue fit | 3 | PEIS, OR Letters. |
| Reproducibility | 5 | Deterministic numerics. |
| Human-expert dependency (5 = low) | 4 | Self-contained once certified. |

## 5. Decision
`KEEP_SCOUTING` (backlog; possibly a short companion note). Kill criterion: the non-monotonicity disappears under a
rigorous truncation bound or under the average-cost criterion.
