# PS-L021 Extremal GI/GI/1 waiting-time moments given two interarrival moments (Chen–Whitt withdrawn Theorems 1–3)

**Status:** active · **Track(s):** P · **Ladder level:** 5 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE`
· **Portfolio role:** secondary

## The question
Chen & Whitt (QUESTA 97, 2021, Theorems 1 and 3, as restated in their 2021 preprint display (1)) asserted that for
GI/GI/1 with bounded supports, W_0 = 0, all 1 <= n <= ∞ and k >= 2, the two-point interarrival laws F_u (mass at the
upper support limit M) and F_0 (mass at 0) give the smallest and largest E[W_n^k] among all F with the same mean and
scv: E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k]. Their 2022 correction withdrew the proofs and called
Theorems 1–3 conjectures. Exact statement and definitions: STATUS.md.

## Why it matters
Two-moment extremal bounds are the standard way to bracket queue performance with partial information; the k >= 2
orderings were the "nice story" contrasting with the known k = 1 failures. Settling them corrects the record for the
extremal-queue literature (QUESTA).

## Why an agent can win here (§5)
Exact rational evaluation over 2–3-point laws plus float screening; rigorous monotone enclosures for the steady state.

## Where things stand
* **F01** (`INDEPENDENTLY_VERIFIED_CANDIDATE`): exact counterexamples at n = 2, 3 for k = 2, 3, 4, both sides.
  Simplest: c² = 1/10, M = 6/5, ρ = 9/10, G = {0: 1/5, 9/8: 4/5}, F = {2/5: 5/23, 7/6: 18/23}:
  E[W_2(F,G)^2] = 50453/264500 > 22771/121000 = E[W_2(F_0,G)^2]. Survives smoothing to continuous densities.
* **F02** (`CANDIDATE_COUNTEREXAMPLE`): steady-state violations certified by rigorous enclosures (upper side k = 2, 3, 4;
  lower side k = 2), cross-checked by Spitzer's identity.
* **F03** (`PROOF_DRAFT`): n = 1 holds for every k >= 2 and every G; failures start at n = 2 from the first-step
  coordinate (the Lemma 5 defect).
* **F04** (`OBSERVED_PATTERN`): null searches (two-point F, k = 3, 4; steady-state two-point screen).
* Strongest prior art: the 2022 correction (counterexample to Lemma 5 only). The published 2021 paper's exact
  hypotheses have NOT been read (paywalled): main residual risk.

## Findings
| finding | label | one-line claim |
|---|---|---|
| [F01](findings/F01_transient-counterexamples-k2-k4/FINDING.md) | `INDEPENDENTLY_VERIFIED_CANDIDATE` | Exact counterexamples to display (1) line 1 at n = 2, 3, k = 2, 3, 4 (both sides) |
| [F02](findings/F02_steady-state-counterexamples/FINDING.md) | `CANDIDATE_COUNTEREXAMPLE` | Steady-state violations: upper side k = 2, 3, 4; lower side k = 2 (rigorous enclosures) |
| [F03](findings/F03_n1-ordering-holds/FINDING.md) | `PROOF_DRAFT` | n = 1 ordering holds for all k >= 2, all G |
| [F04](findings/F04_two-point-f-null-k3-k4/FINDING.md) | `OBSERVED_PATTERN` | Nulls: two-point F gives no k = 3, 4 violation at n = 2, 3 on the grid |

## Next gate
Read the published Theorems 1–3 (hypotheses) and the Chen–Whitt 2021b / 2022 working papers; done when each
counterexample is matched against every stated hypothesis (or excluded, then search within the hypotheses). Then a
second rigorous steady-state implementation and smoothing for C3/S1.

## Existing material elsewhere in the repositories
Pilot: `publication_scout/DEEP_DIVES/pilots/chen_whitt/` (README.md, cw.py), to be moved by the orchestrator to
`work/A0_pilot/`. Nothing frozen or CI-referenced.
