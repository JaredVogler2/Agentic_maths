# F02 Theorem 1': (2.34) fails even for adjacent components, I_n(tk+2) < I_n(tk+1), for infinitely many t and all large n

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Let k ≥ 3. For every t ≥ 2 with e(tk+1) < e(tk) (infinitely many, Lemma 5(ii)) there is n_0 such that
I_n(tk+2) < I_n(tk+1) at p = 1/2 for all n ≥ n_0. So (2.34) fails even if i is restricted to the next block
tk+1 < i ≤ (t+1)k, and for adjacent components. Status: proof draft (agent).

## Evidence
`PROOF_DRAFT.md` §3 Theorem 1′; certified sign patterns of e(tk+1) − e(tk) for k = 3..40 in
`../../work/PS-A01_birnbaum_234/certificates/narrow_reading_k3-40.json`, `verify/narrow_reading.py` (re-run 2026-10-03,
output identical, `../../verification/rerun_20261003/`narrow_reading_3_40.out).

## Verification
Red-team review (agent). Correlated-verification caveat applies.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (pending novelty confirmation).

## Caveats and open questions
The first t with the required sign pattern starts at t = 12, 10, 10, 11, 13, 20 for k = 3, 4, 5, 8, 12, 20.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
