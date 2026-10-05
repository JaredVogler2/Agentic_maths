# PS-L041 pre-submission review packet

Status: proposed result pending independent specialist review and priority confirmation.

## Headline claims

1. Explicit complete-preference stable-marriage instances establish
[
M(9)\ge420,quad M(11)\ge1855,quad M(13)\ge9936,quad M(15)\ge37622.
]
2. The project's schedule-to-instance construction realizes its creator–consumer precedence poset as the rotation poset under the stated no-repeated-couple hypothesis.
3. A helix subfamily gives a compact structural family for odd orders, but no asymptotic record is claimed.

## What the reviewer should attack

1. Are the reported public comparison bounds really the best dated bounds prior to these instances?
2. Do all four explicit instances use complete strict preference lists and satisfy the standard stable-marriage model?
3. Does the schedule realization proof establish both directions: every ideal gives a stable matching and every stable matching arises from an ideal?
4. Is the invocation of the classical rotation-poset theorem exactly correct?
5. Is any equivalent compact schedule/precedence realization already in Irving–Leather, Gusfield–Irving, Thurber, Eilers/Biola, or later 2025–2026 work?
6. Are the helix family and finite record claims scoped narrowly enough given partial prior art at small n?
7. Are the SAT/ASP/DFS recounts actually definition-level independent checks rather than variants of one implementation?

## Recommended reading

1. `manuscript/NOTE_draft.md`
2. `findings/F09_swap-schedule-search/PROOF_realisation.md`
3. `findings/F06_helix-family-odd-orders/PROOF_helix_family.md`
4. `verification/uncorrelated/RECOUNT.md`
5. `red_team/HOSTILE_REFEREE_2026-10-04.md`
6. `literature/ROTATION_THEOREM_CHECK_2026-10-04.md`
7. `literature/NOVELTY_AUDIT_2026-10-03_v8tfe7.md`

## Current evidence

Multiple counting routes reproduce the matching sets, not just totals, including external SAT/ASP solver engines. The general realization proof and helix proof survived hostile internal review. The remaining uncertainty is now primarily specialist bibliography/priority and primary-source interpretation, not whether the stored instances have the stated counts.

## Scope discipline

These are lower bounds, not exact values of (M(n)). The helix construction should not be sold as an asymptotic breakthrough. Partial structural prior art at n=5 and n=7 must be disclosed.
