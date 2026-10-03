# F03 Theorem 2: exact failing sets of n for 3 <= k <= 40 under both readings (exact scan + Arb-certified tail bound)

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For 3 ≤ k ≤ 40, the set of n at which (2.34) fails is exactly: reading (F): {n ≥ N_k} for k ≠ 11, and
{256} ∪ {n ≥ 270} for k = 11; reading (C): {n ≥ N_k^C} for k ∉ {3, 11}, {65} ∪ {n ≥ 71} for k = 3, {255,256,257} ∪ {n ≥ 270}
for k = 11. N_3..N_12 (F) = 72, 78, 96, 114, 134, 166, 188, 227, 256, 298; N_40 = 3127. Status: computer-assisted proof
(exact integer scan below N' + Arb-certified tail bound B(N') < e(t*k)).

## Evidence
`verify/exact_threshold.py` (python-flint/Arb) and independent `verify/exact_threshold.gp` (PARI/GP, all 76 rows);
certificates `certificates/exact_threshold_k3-12.json`, `…_k13-40.json`, `…_k3-40_ceil.json`. Re-run 2026-10-03 of the
Python program for k = 3..12 (F), 13..40 (F) and 3..40 (C): outputs byte-identical to the committed ones
(`../../verification/rerun_20261003/`exact_threshold_*.out; about 2 CPU-minutes). The GP program was not re-run (PARI/GP not installed here).

## Verification
Two implementations (Python/Arb, GP) by agents. The red team spot-checked only the tail-bound logic (residual risk
4 in `red_team/PS-A01_RED_TEAM.md`); it needs an independent human code review before "fails exactly for n ≥ N_k" is
published. The GP verifier's first version passed vacuously (bug caught and fixed; it now counts rows).

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (pending novelty confirmation).

## Caveats and open questions
Effective only for k ≤ 40. The first-half convention must be fixed with the source authors' wording.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
