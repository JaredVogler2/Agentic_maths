# F06 All four exceptional periodic orbits exist for every strictly decreasing speed vector (n = 4)

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (was `PROOF_DRAFT`; 2026-10-03 ajtslt: blind C8 reconstruction, F07 referee NO_GAP, CI gate run 37140337785) · Track(s): P

## Claim
Model: ADLM 2026 Sec. 1.2, n = 4, v1 > v2 > v3 > v4 > 0. Each of the four exceptional periodic orbits of Theorem A (F03)
exists for every such v:
(1) the balanced fixed point;
(2) the 4-cycle with two adjacent zero gaps;
(3) the 2-cycle with two opposite zero gaps;
(4) the 4-cycle with one zero gap.
The candidate point of each orbit is admissible (all gaps > 0 off the zero-gap set). So Theorem A holds with "exactly
four" in place of "at most four".
Status: (1)–(3) are proved by hand (blind C8 reconstruction). (4) is proved symbolically: substitute r3 = 1 + γ,
r2 = r3 + β, r1 = r2 + α (r_j = v_j/v4, α, β, γ > 0). The denominator and every gap numerator, in all four phases, then
become polynomials with only nonnegative coefficients and a positive term (comparison agent).

## Evidence
`red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md`: the blind agent's admissibility analysis, plus the section
"Comparison with the project proof". Scripts: `red_team/C8_blind/admissibility_scan.py` (1500/1500 random exact speed
vectors admit orbit (4)) and `red_team/C8_compare/adm.py` and `truecheck.py` (symbolic positivity; exact true-map
check of all four orbits at 400 random strictly decreasing rational speed vectors, near-ties included).

## Verification
Two agents of one model family, one blind and one comparing. Exact rational and symbolic computation. The evidence is
correlated. No human has read it.

## Novelty
ADLM 2026 treats n = 3 only. The forward-citation check (`literature/FORWARD_CITATIONS_2026-10-03.md`) found no n >= 4
classification. Novelty class (§10): new result (part of the Theorem A package; not a separate unit).

## Caveats and open questions
The positivity certificate should be rerun by a script committed alongside the write-up, and ideally checked in Lean or
by a second CAS.

## Provenance
Run `claude/jolly-faraday-v7iv3b`, 2026-10-03, workflow agents "L025 blind C8" and "L025 compare". Private.

## Promotion
Not promoted: it belongs to the Theorem A note (F03).
