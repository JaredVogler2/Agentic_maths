# PS-L021 Extremal GI/GI/1 waiting-time moments given two interarrival moments (Chen–Whitt withdrawn Theorems 1–3)

**Status:** active · **Track(s):** P · **Ladder level:** 6 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE`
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
* **F05** (`PROOF_DRAFT`): at n = ∞ every k >= 2 cumulant is line-1 ordered for every G, so mean order implies
  all-moment order; steady-state k >= 2 counterexamples exist only on top of k = 1 failures (S1–S3 are such).
* **F06** (`PROOF_DRAFT`): published Theorem 3 (`<=_{2,2}` over all t) forces mean order, so the known k = 1
  counterexamples already contradict it as stated.
* **F07** (`OBSERVED_PATTERN`): every transient k >= 2 violation found co-occurs with a same-side mean violation.
* 2026-10-03: the published QUESTA 97 paper, correction, cumulants and 2021b working papers and Yan Chen's thesis were
  read in full; all counterexamples satisfy every stated hypothesis; no prior k >= 2 counterexample found
  (literature/HYPOTHESIS_MATCH_2026-10-03.md). Kill criteria (a), (b) not triggered.

## Findings
| finding | label | one-line claim |
|---|---|---|
| [F01](findings/F01_transient-counterexamples-k2-k4/FINDING.md) | `INDEPENDENTLY_VERIFIED_CANDIDATE` | Exact counterexamples to display (1) line 1 at n = 2, 3, k = 2, 3, 4 (both sides) |
| [F02](findings/F02_steady-state-counterexamples/FINDING.md) | `CANDIDATE_COUNTEREXAMPLE` | Steady-state violations: upper side k = 2, 3, 4; lower side k = 2 (rigorous enclosures) |
| [F03](findings/F03_n1-ordering-holds/FINDING.md) | `PROOF_DRAFT` | n = 1 ordering holds for all k >= 2, all G |
| [F04](findings/F04_two-point-f-null-k3-k4/FINDING.md) | `OBSERVED_PATTERN` | Nulls: two-point F gives no k = 3, 4 violation at n = 2, 3 on the grid |
| [F05](findings/F05_steady-state-mean-order-implies-moment-order/FINDING.md) | `PROOF_DRAFT` | n = ∞: k >= 2 cumulants always ordered; mean order implies all-moment order |
| [F06](findings/F06_theorem3-refuted-by-mean-failures/FINDING.md) | `PROOF_DRAFT` | Theorem 3 as stated forces mean order, so known k = 1 failures contradict it |
| [F07](findings/F07_violations-cooccur-with-mean-failure/FINDING.md) | `OBSERVED_PATTERN` | All transient k >= 2 violations found co-occur with mean violations |

## Next gate
Level 7: search for a transient counterexample with the mean order intact (or prove impossibility), which would make
the correction independent of the k = 1 story; second rigorous steady-state implementation; smoothing for C3/S1;
human check of F05 and of literature/HYPOTHESIS_MATCH_2026-10-03.md.

## Existing material elsewhere in the repositories
Pilot: `publication_scout/DEEP_DIVES/pilots/chen_whitt/` (README.md, cw.py), to be moved by the orchestrator to
`work/A0_pilot/`. Nothing frozen or CI-referenced.
