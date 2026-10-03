# F07 Negative: no exact failure of (2.32), (2.33), (2.35)-(2.39) for k <= 20, n <= 10k+1 and k <= 12, n <= min(30k+1, 400)

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Negative result. Exact tests (python-flint BI polynomials; ≻u by exact root counting on (0,1); ≻c at
p = 1/2) find no failure of (2.32), (2.33), (2.35), (2.36), (2.37), (2.38), (2.39) for 3 ≤ k ≤ 20, n ≤ 10k+1, nor for
3 ≤ k ≤ 12, n ≤ min(30k+1, 400) (774,792 checks; all 24,476 failures in that run are of (2.34)).

## Evidence
`../../work/pilots/birnbaum/` (`test_conjectures.py`, `run_k3-8.log`, `run_k9-20_f10.log`, `run_k3-12_f30.log`, `conj_k3-12_f30.jsonl`, `verify_fail_strict.py` + output).

## Verification
Two BI implementations (polynomial and run-length counting) agree in `bi_count.py`; third rational recursion confirms (2.34) failures are strict. Not re-run 2026-10-03 (long log; not cheap enough to matter).

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): stronger or certified verification of a known claim (negative, finite).

## Caveats and open questions
Finite ranges only; says nothing about large n.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
