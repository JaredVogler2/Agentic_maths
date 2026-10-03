# F04 Smallest counterexamples to (2.34) for k = 3..40 under both readings (38 + 38 exact certificates; e.g. k=3, n=72, i=36, j=34)

Opportunity: PS-L032 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
Explicit smallest counterexamples (k, n, i, j = tk+1) with I_n(i) < I_n(j) at p = 1/2 for every
k = 3..40, under reading (F) (38 records, e.g. k = 3: n = 72, i = 36, j = 34, t = 11; k = 40: n = 3127, i = 1563,
j = 1561) and reading (C) (38 records; e.g. k = 3: n = 65). Minimality in n is part of the claim. Status: exact
integer certificates, verified by three programs in three languages.

## Evidence
`../../work/PS-A01_birnbaum_234/certificates/first_counterexamples.json`, `first_counterexamples_ceil.json`.
Verifiers `verify/certify.py` (fractions, Lemma 0 + self-tests against brute force), `verify/certify.mjs` (Node BigInt +
Lemma-0-free counting DP), `verify/certify.gp`. Re-run 2026-10-03: Python and Node, both readings: "ALL 38 CERTIFICATES
VERIFIED" ×4 (76 records each language, <1 s each); Python floor output identical to the committed output. Discovery
program `verify/find_first.py 3 40 floor|ceil` regenerated both files: the ceil file is identical; the floor file is
identical record-for-record once the key `convention` (added to the script after the floor file was committed) is
dropped (`../../verification/rerun_20261003/`find_first_compare.out).

## Verification
Red-team from-scratch replication (`red_team/PS-A01_replication/`, `rt_*.log`) including minimality and n = 71;
mutation tests of the red team's checker. GP re-check of minimality in `exact_threshold.gp` (not re-run today). All by AI
agents: correlated evidence; an independent human check of one witness (k = 3, n = 72) takes minutes with any CAS.

## Novelty
Covered by the project-level audit `../../work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md` (13 steps, 2026-09-27, red-team agent): verdict `OPENNESS_UNCONFIRMED`. The origin Chang–Chen–Hwang 2002 (abstract only), Zhu–Yao–Kuo 2012 (metadata/snippet) and Kuo–Zhu 2012 book ch. 8 (unread) are the sources most likely to collide. 68 citing records were screened at title/metadata level only. Two confirmatory web searches on 2026-10-03 found nothing new (see `../../deep_dive.md` §2).
Novelty class (§10): new result (pending novelty confirmation).

## Caveats and open questions
Withdrawn earlier claim: "floating point explains why the failures were missed" is false for k = 3, 4 (double
precision detects them; red-team finding 2). Chang et al.'s reported grid (k = 3..8, n = 60, 70, …, 200) contains
violations, which is a concrete reason to suspect a qualifier in the unread 2002 statement.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A01 agents on branch `origin/claude/relaxed-euler-glw42o` (branch head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A01 project files last changed in `4fff3eba`, manuscript `17c6444b`). That PR was squash-merged without these commits, so the material is imported here on 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core (no human has checked it). Disclosure status: private.

## Promotion
Not promoted.
