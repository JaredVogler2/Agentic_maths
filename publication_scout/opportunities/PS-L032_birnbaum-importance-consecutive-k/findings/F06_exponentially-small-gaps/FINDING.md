# F06 Violations are exponentially small: relative BI gap 10^-13.7 (k=3) to 10^-463.5 (k=40) at the smallest counterexample

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
At the smallest counterexample (reading F) the relative BI gap (I_n(j) − I_n(i))/I_n(j) ranges from
10^-13.71 (k = 3) to 10^-463.53 (k = 40). Exact finite statement.

## Evidence
`log10_rel_gap_BI` fields in `certificates/first_counterexamples*.json`; re-printed by `verify/certify.py` on 2026-10-03.

## Verification
Exact integers in three implementations.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (minor).

## Caveats and open questions
Explains why float tests miss k ≥ 5, not k = 3, 4.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
