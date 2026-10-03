# F08 Negative: apparent small-p asymptotic failures of (2.35)-(2.39) were a cancellation artifact; exact checks show none

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `FALSIFIED` · Track(s): P

## Claim
Negative / retracted. A first n → ∞ probe of the other conjectures reported "failures" at small p;
these were catastrophic-cancellation artifacts of the order-(k+1) recurrence at 60 digits. With the positive order-k
recurrence there is no failure for p ≤ 0.95, k ≤ 12; isolated flags at p ≥ 0.955 (quantities < 10^-60) are refuted by
exact checks at p = 199/200 (k = 7, 9, 10, 12; n ≤ 400) and p = 1/50 (k = 2, 3, 4; n ≤ 1500).

## Evidence
`../../work/PS-A01_birnbaum_234/notes/ASYMPTOTIC_PROBE_NOTE.md`, `asymptotic_patterns_probe.py` + output, `exact_small_p_check.py`.

## Verification
Exact integer checks by agent.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): n/a (artifact refuted).

## Caveats and open questions
The asymptotic versions of (2.35)–(2.39) remain unproved.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
