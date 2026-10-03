# PS-L075 Connelly's conjecture for ternary triangulated disc packings

**Status:** active · **Track(s):** P · **Ladder level:** 7 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio role:** secondary (open high-value signal)

## The question
Connelly (2018), as stated in Fernique-Pchelina SoCG 2023 (Conj. 3): if a finite set of discs allows a triangulated
saturated packing, then a triangulated packing maximises the density. For three sizes 1 > r > s there are 164 cases
(Fernique-Hashemi-Sizova 2021), 149 of them saturated. Pchelina's thesis (2023) proves the conjecture in 32 cases,
refutes it in 45, and leaves **72 open** (Sec. 5.1). The 2026 survey still says "at least 45 counterexamples". The goal
here is to decide open cases, most cheaply by refutation: a packing by these discs that is denser than every
triangulated one.

## Why it matters
It is the next step after the proven unary and binary cases in the dense-packing programme, and it is relevant to
the self-assembly of ternary nanoparticle superlattices. Each decided case is a correction to the published status table.

## Why an agent can win here (§5)
Counterexamples are periodic packings with algebraic radii, so they can be certified exactly in seconds. Finding them
is a broad, mechanical sweep over published deformation families. The authors' own sweep had a gap: their b2 formula
evaluates the b2 packing at 0.5999 instead of 0.9116.

## Where things stand
* **2026-10-03 (run 8pbn9a), level 5 → 7.** [F04](findings/F04_exact-algebraic-certificates-and-written-proof/FINDING.md): exact algebraic certificates and a written proof ([manuscript/F01_proof.md](manuscript/F01_proof.md)) that every triangulated packing of cases 78/123 has density ≤ 0.9102079 / ≤ δ_T = 0.9094549 (bound attained in case 123), while the b2 competitors reach 0.9115878 / 0.9113578; also refutes the stricter all-three-sizes reading. [F06](findings/F06_redteam-review-of-F01-written-proof/FINDING.md): hostile red team with new code SURVIVES (one text gap, fixed). [F05](findings/F05_ternary-small-cell-slp-sweep/FINDING.md): SLP sweep of the other 70 open cases finds no further refutation. Evidence is AI-only (correlated); no human review yet.
* **F01 (`INDEPENDENTLY_VERIFIED_CANDIDATE`; survived red team 2026-10-03, `red_team/REDTEAM_2026-10-03.md`)**: open cases **78 and 123** are refuted, if the check holds. Binary packings
  (discs 1 and s) from the b2 flows of Fernique 2022 have density ≥ 0.9115878 and ≥ 0.9113578. A ball-arithmetic
  corona enumeration shows that every triangulated packing of these cases has density ≤ 0.9109483 and ≤ 0.9094549.
  The checks are exact rational certificates, two independent verifiers, a positive control (case 73) and 12 negative
  controls. A separate red-team agent re-verified both certificates and re-derived the bound by an LP with an
  arb-checked dual certificate (case 78 bound tightens to 0.9102079 with unit coronas). AI-only so far (correlated evidence).
* Data caveat: csv rows 49, 147, 152 have triangle counts inconsistent with their disc counts (red team), so their δ_T is suspect.
* F02: baseline reproduced (all 164 δ_T values; the case-73 counterexample 0.924545 > 0.920565).
* F03: no other open case is beaten by the binary flows or by a weak small-cell search. The closest is case 67, with
  margin -2.2e-4. Cases 16-18 are dominated by the triangulated b4/b5 packings, so there the conjecture means "b4/b5
  remains optimal".
* Prior art: thesis S3, surveys S4 (2026) and S7 (2025), all read. See `literature/SOURCES.md` and `deep_dive.md` (decision: **GO**).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | INDEPENDENTLY_VERIFIED_CANDIDATE | cases 78, 123: certified b2-flow binary packings beat every triangulated packing |
| F02 | REPRODUCED_BASELINE | published densities and the case-73 counterexample reproduced |
| F03 | OBSERVED_PATTERN | the remaining open cases resist binary flows; cases 16-18 reduce to b4/b5 optimality |

## Next gate
Red team done (F01 survives; AI-only, correlated evidence). Next: exact algebraic form of the competitor densities, the
written averaging argument, and reading the Computational Geometry 115 (2023) journal version (levels 6 and 8). Then sweep the implicit binary flows (r6<->1, rx<->r5) and ternary
flip-and-flow on the near-miss cases 67, 87, 90, 82 and 127. Done when either a new certified case is found or the
pre-registered PARK criterion (3 runs) triggers.

Reproduce: `sh verification/verify_all.sh` (fetches the public data into /tmp, then checks everything in about a minute).
