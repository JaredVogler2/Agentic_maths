# T2-R02 — rational Diophantine septuple (repository P02)

**Frozen problem statement** (from `research/P02_FROZEN_STATEMENT.md` §1, unchanged): find seven pairwise distinct
nonzero rationals a_1, ..., a_7 such that a_i·a_j + 1 is the square of a rational number for all 21 pairs i < j.
Any signs are allowed (confirmed against the FrontierMath statement on 2026-09-26); a_i·a_j + 1 = 0 is flagged
`ZERO_SQUARE`.

**Status:** headline `OPEN_CONFIRMED_AS_OF_2026-09-26` (Dujella's open-problems list of 2026-09-18, Problem 3.2).
The user **stopped** all P02 work on 2026-09-26; take2 queue: **PARKED** (audit 2026-09-26). No septuple and no new
almost-septuple was ever found. One optional search-free write-up (the order-4 / 19/21 note, P1 in the audit) awaits
a user decision.

**Labels of the main partial results:** `PROOF_DRAFT` (order-4 theory, families, structure), `VERIFIED_FINITE_RESULT`
(certificates, censuses, diagonal search), `PRIOR_ART_FOUND` (order-4 criterion, Z/2×Z/8, regular order-4 family),
`NOVELTY_REQUIRES_EXPERT_REVIEW` (19/21 4-cycle sets, G_T septuple exclusion, X_T). Details: `AUDIT.md` §3, §6.

| file | contents |
|---|---|
| `AUDIT.md` | the take2 audit (Prompt2 §21): statement, file map, results, reproducibility, issues, literature, publishable parts, recommendation |
| `audit_scripts/run_verifiers.py`, `.json` | both repository verifiers on every stored certificate store |
| `audit_scripts/indep_check.py`, `.out` | third, independent implementation (gmpy2): stores, 39 order-4 triples, 4-cycles, Gamma members |
| `audit_scripts/gt_rank_gp.py` | Theorem 9.2 hypotheses (17 records) re-computed with command-line gp |
| `audit_scripts/mech37.py`, `.json` | mechanism check of all 37 public almost-septuples (2 have an irregular extension) |
| `audit_scripts/novelty_probe.py` | cause of the failing `test_novelty_flag` |
