# PS-L024 Monotone (switching-curve) server allocation in a two-stage tandem queue with abandonments

**Status:** active (decision PARK after red team) · **Track(s):** P · **Ladder level:** 3 · **Label:**
`CANDIDATE_COUNTEREXAMPLE` · **Portfolio role:** none

## The question
Zayas-Cabán & Cochran (PEIS 2023, Section 5.1, pp. 839–840): for one preemptive server shared by two stations in
tandem (Poisson arrivals to both, exponential services, abandonment of every customer present, including the one
in service, holding and lump abandonment costs, routing probability p from station 1 to 2), "one might conjecture
that if it is optimal to serve in station 1 (2) in state (x1, x2), then it is also optimal ... in state (x1 + 1, x2)
((x1, x2 + 1))." They could not prove it (submodularity fails at the boundary).

## Why it matters
Monotone (switching-curve) structure is what makes simple threshold heuristics, like the ones the paper simulates
for emergency-department split-flow models, reasonable. If the conjecture fails, threshold heuristics need other
justification.

## Why an agent can win here (§5)
The authors never solved the MDP. Exact policy iteration on truncated chains plus an independent substitution
checker finds and certifies counterexamples in seconds; a short coupling bound lifts discounted ones to the
infinite model.

## Where things stand
* **The conjecture is false as stated** (F03): strict violations of both halves for p = 1/4, 1/2, 1, certified in exact
  arithmetic on truncated chains for the average and discounted criteria; for discounting (α = 1/10, 1/100) lifted to
  the infinite-state model by an exact truncation bound (conditional on a coupling lemma the red team should check).
  Cleanest instance C1: p = 1, λ = (2, 1), µ = (8, 8), β = (4, 1/2), h = (1, 4), K = (4, 0): station 1 is the unique
  optimal action at (1,1), station 2 at (2,1).
* **Prior art for p = 0** (F02): Larrañaga–Ayesta–Verloop (Perf. Eval. 2013), cited by the conjecture's authors,
  already show (fluid proof + value iteration) decreasing switching curves, i.e. the same failure, in the p = 0
  special case. Mechanism: cµ ordering at small queues vs cµ/θ ordering at large queues.
* **Prevalence** (F05): in the authors' own single-server design, 23.5% of 6,400 sampled instances are non-monotone
  (float).
* Baseline (F01): Theorems 4.5/4.6 static priorities reproduced exactly.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `REPRODUCED_BASELINE` | Theorems 4.5/4.6 (cond. 2) static priorities reproduced exactly on truncated chains |
| F02 | `PRIOR_ART_COLLISION` | For p = 0 the conjecture is already contradicted by LAV 2013; C5/C6 certify it exactly |
| F03 | `CANDIDATE_COUNTEREXAMPLE` | p ∈ {1/4, 1/2, 1}: certified strict violations of both halves; discounted ones lifted to the infinite model |
| F04 | `OBSERVED_PATTERN` | D2 violates the conjecture under α = 1/10 but not under average cost or α = 1/100 |
| F05 | `EXPERIMENTAL_SIGNAL` | 1,501/6,400 instances of the paper's own design are non-monotone (float) |

## Next gate
Red team: re-derive the model from the paper, attack the coupling lemma (`verification/truncation_bound.py`),
independently recompute C1 and C2. Then PARK unless the owner wants a short correction note.

## Re-run
`cd verification && python3 verify_certificates.py && python3 negative_controls.py` (≈ 12 s);
`TB_L=30 python3 truncation_bound.py` (≈ 15 min) and `TB_L=20 python3 truncation_bound.py P46 P54 P55` (≈ 1 min).
