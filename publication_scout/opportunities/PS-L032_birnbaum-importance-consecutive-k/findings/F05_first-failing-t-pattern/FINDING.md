# F05 First failing t equals the first t >= 2 with e(tk) > 0, and equals k-1 for 16 <= k <= 41

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
For reading (F) and k = 3..40 except k = 11, the t of the smallest counterexample equals the first
t ≥ 2 with e(tk) > 0; that t is 11, 9, 9, 9, 9, 10, 10, 11, 12, 12, 13, 14, 15 for k = 3..15 and equals k − 1 for
16 ≤ k ≤ 41 (certified signs for t ≤ 40). Observed pattern, no proof of the k − 1 law.

## Evidence
`PROOF_DRAFT.md` §5; `DEEP_DIVES` pilot `../../work/pilots/birnbaum/binet_sign.py` and its output; certificates of F04.

## Verification
Agent computation only.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (observation).

## Caveats and open questions
Not proved for k > 41.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
