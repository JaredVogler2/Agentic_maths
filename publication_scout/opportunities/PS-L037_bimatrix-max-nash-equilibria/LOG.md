# PS-L037 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-04 run claude/jolly-faraday-ydip6g
- Did: created the folder. Read arXiv:2609.24878 (S1) in full and arXiv:2411.12385v3 (S2, Thm 3); arXiv listing and
  API search for later work (none); Firsching 2017 classification statement. Wrote two exact equilibrium enumerators
  (support enumeration; best-response-polytope vertex enumeration) and an exact nondegeneracy check; built the
  dual-cyclic swap games of S1. Downloaded Firsching's polytope data (8, 9, 10 vertices) and computed the stable-set
  bound for every simple 4-polytope with 8, 9, 10 facets (CP-SAT), plus an independent SAT check.
- Found: F01 (open gate, high priority risk), F02 (all baselines reproduced, incl. S1's 39 types with bound 20),
  F03 (max stable-set bound over 10 facets is 30 -> 4x6 maximum = 29, matching S1 Conjecture 16), F04 (3 types reach 30).
- Compute: about 1.6 CPU-hours, at most 2 cores. Two completeness controls (exact check of all hulls; pairwise
  distinctness of the data) were killed unfinished at the time cap; A3 local search not run.
- Decision: GO (signal, §9.6).
- Next: red team F03; statement fidelity; owner decision on priority.

## 2026-10-04 run claude/jolly-faraday-ydip6g (red team)
- Did: red team of F03 (red_team/RED_TEAM_2026-10-04.md). Own exact C/GMP checker (chirotope facets, solver-free
  stable-set-pair test, canonical forms) over all 162,004 + 1,142 + 37 Firsching entries; own equilibrium enumerator
  for the 29-equilibrium game; negative controls; re-read S2 Thm 3 / Def 1 (artificial equilibrium counted); 5 arXiv
  API + 3 web searches + authors' data page.
- Found: all verdicts SURVIVES; completeness gaps closed (0 flagged, 162,004 distinct types); F04 scope corrected
  (types with 30-31 facets now covered; still exactly 3). Own checker v1 had 4 false DEGENERATE flags (affinely
  dependent 4-subsets), fixed and rerun.
- Compute: about 25 CPU-min, 2 cores.
- Decision: GO kept; ladder 3 -> 4; label VERIFIED_FINITE_RESULT kept.
- Next: level 5 blind replication (other model family / human); owner decision on priority.

## 2026-10-04 run claude/jolly-faraday-ydip6g (statement fidelity + novelty audit + note draft)
- Did: re-downloaded S1 (arXiv:2609.24878v1, still only v1) and S2 (2411.12385v3), same SHA-256; quoted definitions,
  counting convention, all 4 x n / Conjecture 16 / feasibility statements with pages (expert_review/STATEMENT_FIDELITY.md).
  Novelty audit by substance: 17 arXiv API queries, 7 web searches, author homepages, Theobald data page, Zenodo,
  Semantic Scholar citations, Firsching page, Frankfurt repository, OEIS (literature/NOVELTY_AUDIT_2026-10-04.md).
  Drafted manuscript/NOTE_draft.md. Re-ran verify_game.py: PASS (29, nondegenerate).
- Found: F03 answers exactly the 4 x 6 (and 6 x 4) question under S1's definitions; confirms Conj. 16 at (4,6) in the
  'attained' reading only. S1 never names 4 x 6 or calls any size 'open' (openness is inferred). Lower bound 29 is
  already published (S1 Thm 8/(16)); only the upper bound is new. No prior statement of M(4,6) found; S1 has 0 citing
  works. Novelty class: new result, apparently new; specialist bibliographic confirmation required.
- Gaps: Formal Conjectures repo not searchable (GitHub scope); no Ickstadt thesis found; Balthasar 2009 and pre-2000
  papers not read in full.
- Compute: negligible. Ladder unchanged (4); label VERIFIED_FINITE_RESULT unchanged.
- Next: level 5 blind replication; owner decision on priority/contact; owner tasks in the novelty audit.

## 2026-10-04 run claude/jolly-faraday-ydip6g (orchestrator)
- Blind replicator (did not read this folder) reproduced the 4x6 maximum 29 from scratch; statement-fidelity check and novelty audit written; ladder 4 → 5, label INDEPENDENTLY_VERIFIED_CANDIDATE (F03 too). Correlated verification (one model family).

## 2026-10-04 run research/run-2026-10-04-1140 (owner-directed finish)
- Owner instruction: advance the previously identified high-value findings toward publication; PS-L037 selected because its level-6/7 gates were autonomous and unclaimed.
- Wrote `manuscript/THEOREM_PROOF.md`: a self-contained reduction from an arbitrary nondegenerate 4×6 game to the finite 162,004-type stable-set computation, with published inputs and certified inputs separated.
- Hostile referee `expert_review/HOSTILE_REFEREE_2026-10-04.md`: SURVIVES_WITH_FIXES. Fixed three issues before promotion: explicit positivity/boundedness/full-dimensionality; combinatorial-dual wording instead of a casual polar at the origin; total-equilibrium vs Nash-equilibrium off-by-one wording in the ≤9-facet branch.
- Added `verification/verify_publication.sh` and `.github/workflows/ps-l037-publication.yml` to rerun the exact lower-bound witness, primary upper-bound computation, independent GMP red team, pinned public-data hash, and preserve evidence.
- Ladder 5 → 6 (written proof) → 7 (hostile referee). Level 8 remains a human/specialist bibliographic gate; no public contact or disclosure was made.


## 2026-10-04 run research/run-2026-10-04-1140 (owner-directed finish)
- Owner instruction: advance the previously identified high-value findings toward publication; PS-L037 selected because its level-6/7 gates were autonomous and unclaimed.
- Wrote `manuscript/THEOREM_PROOF.md`: a self-contained reduction from an arbitrary nondegenerate 4×6 game to the finite 162,004-type stable-set computation, with published inputs and certified inputs separated.
- Hostile referee `expert_review/HOSTILE_REFEREE_2026-10-04.md`: `SURVIVES_WITH_FIXES`. Fixed three issues before promotion: explicit positivity/boundedness/full-dimensionality; combinatorial-dual wording instead of a casual polar at the origin; total-equilibrium vs Nash-equilibrium off-by-one wording in the ≤9-facet branch.
- Added `verification/verify_publication.sh` and `.github/workflows/ps-l037-publication.yml` to rerun the exact lower-bound witness, primary upper-bound computation, independent GMP red team, pinned public-data hash, and preserve evidence.
- Ladder 5 → 6 (written proof) → 7 (hostile referee). Level 8 remains a human/specialist bibliographic gate; no public contact or disclosure was made.
