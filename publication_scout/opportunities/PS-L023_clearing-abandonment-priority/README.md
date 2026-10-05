# PS-L023 Chen–Gayon–Lemaire conjecture: strict priority in a two-type clearing system with abandonment

**Status:** active · **Track(s):** P · **Ladder level:** 7 · **Label:** `PROOF_DRAFT` (part (i); edge result) ·
**Portfolio role:** secondary (IE/OR). **2026-10-05:** F13 shrinks both F12 open bands by exact recurrence certificates; ladder remains 7 pending hostile review. **2026-10-03 (run 8pbn9a), level 5 → 6:** F08 red team SURVIVES (F09); combined statement in [manuscript/COMBINED_THEOREM.md](manuscript/COMBINED_THEOREM.md); interior for γ1 = γ2 reduced to Lemma M (F10, finitely verified, not red-teamed); wave 2: F11 red team of F10 + combined theorem SURVIVES, level 6 → 7; F12 proof draft for the strip n1 ≤ 2 outside two parameter bands.

## The question
In a clearing system there are n1 jobs of type 1 and n2 of type 2 and no arrivals. Service times are Exp(µi). Each
job abandons only while waiting, after an Exp(γi) lifetime. Rewards wi are paid at service start. Service is
non-preemptive and non-idling. When is the strict priority policy SP1 optimal from every initial state?
Chen–Gayon–Lemaire (*Operations Research* 71(5), 2023; author version HAL hal-03824928) solved the
homogeneous-service case. For heterogeneous exponential service they stated **Conjecture 1**: (i) the conditions
(C) w1µ1 ≥ w2µ2 and w1γ1/(µ2+γ1) ≥ w2γ2/(µ1+γ2) are necessary; (ii) they are sufficient when µ1 = µ2, γ1 = γ2 or
w1 = w2. The w1 = w2 case of (ii) is Argon–Ziya–Righter's 2008 Conjecture 1 (PEIS 22(3), p. 317).

## Why it matters
Index-type priority rules for impatient jobs (triage after mass-casualty incidents, call centres, emergency
response) are only known to be optimal under sufficient conditions. A necessary-and-sufficient characterisation for
heterogeneous service would settle a question two groups posed in print.

## Why an agent can win here (§5)
With exponential lifetimes and service times, the optimal priority index Δ(n1,n2) satisfies an exact rational
recursion, so every finite claim is decidable in seconds. Explicit single-type formulas turn the "many jobs"
asymptotics into closed forms that can be proved and then checked exactly against the DP.

## Where things stand
* **F04 (`PROOF_DRAFT`): Conjecture 1(i) holds.** Elementary proof via Δ(1,n) ≤ w1 − w2 L(n) with
  L(n) → µ2/µ1. Not yet red-teamed or expert-reviewed.
* **F07 (`PROOF_DRAFT` + finite):** for γ1 = γ2 both edges reduce to explicit sequences. (ii) is proved on the edge
  n2 = 1. On the edge n1 = 1 it is proved for n2 ≤ 16 and all parameters (symbolic), and screened to n2 = 600.
  For general rates the edge-B value has a closed form that reproduces the published γ1 > γ2 counterexample at (10,1).
* **F13 (`PROOF_DRAFT`, 2026-10-05):** F12's n1<=2 proof now also covers `mu2 < mu1 <= gamma/2` and, inside the upper open band, `mu1(mu1-mu2-gamma) >= 2 gamma^2`. Exact coefficient certificates plus 44,000 direct rational threshold checks; no ladder move before an uncorrelated red team.
* **F02, F03, F05 (`VERIFIED_FINITE_RESULT`):** exact grids with 0 counterexamples to (ii) and to observation O1:
  γ1 = γ2 (3,090 points, box 80² plus edges to 800), w1 = w2 (2,457 points, box 60² plus edges to 300), and w1 ≥ w2,
  µ1 ≥ µ2 (2,470 points).
* **F06:** seeded random rational points on or just inside the (C) boundary, screened in float64 with exact
  re-checks. No counterexample.
* **F01 (`REPRODUCED_BASELINE`):** Table 1 and Theorem 1 reproduced exactly, including where the published
  counterexamples fail (e.g. (10,1) with Δ = −7.95e−6).
* Strongest prior art: S1–S3 (`literature/SOURCES.md`). No citing work resolves the conjecture (checked 2026-10-03).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | Table 1 and Theorem 1 reproduced exactly; violation locations of Table 1 |
| F02 | VERIFIED_FINITE_RESULT | (ii), γ1 = γ2: no counterexample on 3,090 exact grid points |
| F03 | VERIFIED_FINITE_RESULT | (ii), w1 = w2 (AZR 2008 conjecture): no counterexample on 2,457 exact grid points |
| F04 | PROOF_DRAFT | Conjecture 1(i) (necessity) holds; explicit witnesses (1, n*) |
| F05 | VERIFIED_FINITE_RESULT | observation O1 (w1 ≥ w2, µ1 ≥ µ2 ⇒ (C) sufficient): no counterexample on 2,470 points |
| F06 | OBSERVED_PATTERN | random rational boundary search: no counterexample; Δ(1,n) → 0⁺ on the C1 boundary |
| F07 | PROOF_DRAFT | γ1 = γ2: edge reduction; (ii) proved on the edge n2 = 1, symbolic for edge n1 = 1 with n2 ≤ 16 |
| F13 | PROOF_DRAFT | γ1 = γ2, n1 ≤ 2: two additional subregions of F12's open bands closed by recurrence-sign certificates |

## Next gate
Red-team F13 independently. Then attack the residual n1 ≤ 2 regions: (O-A) γ/2 < µ1 < γ with µ2 < µ1, and (O-B) µ2+γ < µ1 < µ2+2γ with µ1(µ1−µ2−γ) < 2γ². In parallel, complete the specialist novelty audit / unread Jacobson sources and C0 harvest. Ladder remains 7 until those review gates move.

## Existing material elsewhere in the repositories
None (new folder, 2026-10-03).
