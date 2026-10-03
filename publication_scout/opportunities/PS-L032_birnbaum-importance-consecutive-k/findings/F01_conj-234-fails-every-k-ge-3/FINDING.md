# F01 Theorem 1: for every k >= 3 and infinitely many t, I_n(floor(n/2)) < I_n(tk+1) at p=1/2 for all large n, so (2.34) fails (both first-half readings)

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Lin/Con/k/n:F, i.i.d. components, p = 1/2, BI I_n(i) = ∂R_n/∂p_i. Let k ≥ 3. For every t ≥ 2 with
e(tk) > 0 (e = relative Binet error of the k-bonacci count; infinitely many such t by Lemma 5(i)) there is n_0 with
I_n(⌊n/2⌋) < I_n(tk+1) for all n ≥ n_0. i = ⌊n/2⌋ is admissible under both first-half readings (F) n ≥ 2i and
(C) i ≤ ⌈n/2⌉. Hence conjecture (2.34) ("i ≻c tk+1 for i > tk+1, t ≥ 2", Yao 2011 numbering, attributed to
Chang–Chen–Hwang 2002) is false for every k ≥ 3. Status: written proof (agent), red-team reviewed, not human-checked.

## Evidence
`../../work/PS-A01_birnbaum_234/PROOF_DRAFT.md` §§1–3 (Lemmas 1–6, Theorem 1). Lemma ingredients checked in Arb
interval arithmetic for k ≤ 60, t ≤ 40: `verify/lemma_checks.py` (re-run 2026-10-03: ALL LEMMA CHECKS PASSED, output
identical to the committed one, `../../verification/rerun_20261003/`lemma_checks_60_40.out). Finite witnesses: F04.

## Verification
Red-team review of the proof (`../../red_team/PS-A01_RED_TEAM.md` §3; findings 7–9 fixed in the proof). Independent
from-scratch replication of the witnesses by the red-team agent. All checks are by AI agents: correlated evidence.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (pending novelty confirmation).

## Caveats and open questions
The mechanism (a dominant non-real root pair forces sign changes of a linear-recurrence error) is standard and not
claimed as new. The original 2002 statement may carry qualifiers (n-range, t-range, tolerance) — unread.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
