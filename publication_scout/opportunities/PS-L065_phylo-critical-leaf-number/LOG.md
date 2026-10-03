# PS-L065 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-w0hui6; discovery pilot, agent session, no commits by this session)
- Did: created folder; novelty gate (read S1 Li-Long arXiv:2606.06905, S2 Long-Wang arXiv:2508.15533, S3 Huber et al.
  EJC 2024 in full; Semantic Scholar citation lists; web searches) BEFORE compute; wrote checker spec
  (verification/SPEC.md), search code (work/phylo.py, work/search.py: shape enumeration, edge-cut characters, 5-point
  quartet closure, exact SAT uniqueness with explicit alternative trees) and an independent verifier
  (verification/verify_independent.py: leaf-insertion enumeration of all trees carrying C convexly).
- Found: the scout missed S1 (June 2026), which already proves n_r >= 3r+1 (so n_6 >= 19, n_7 >= 22) and conjectures
  n_r = 3r+1; the open part is the upper bound. Baselines reproduced (F01). r = 6: all shapes n = 19, 20 definable by
  4 six-state characters (F02). Non-snowflake state obstructions at n = 3r (F03; 5 shapes for r = 5 all with 5
  internal-3-star centres, consistent with S2 Lemma 4's hypothesis). Tight-value samples r = 6 n = 23 (600 trees) and
  r = 7 n = 27 (60) all definable (F04). r = 6, n = 18: 197 shapes unresolved by random search (159 snowflake + 38 with
  6-7 internal-3-star centres) - consistent with the published n_6 >= 19, not further checked.
- Compute: about 50 CPU-minutes on one core (largest: r=6 n=20 351 s; independent check of 15-leaf witness 523 s).
- Commits / CI: none by this session (orchestrator commits). Large result files gzipped; tree pickles deleted (hashes kept).
- Next: exhaustive r = 6 for n = 21, 22, 23; draft the generalized inductive step (5 far-apart cherries) and list the
  special trees it misses.


## 2026-10-03 20:21 UTC (research/run-2026-10-03-202130; randomized v1.3 rotation)
- Selection: finish-and-primary role; starvation-protected draw set PS-L004, PS-L021, PS-L056, PS-L057, PS-L065.
  Seed `2026-10-03T20:21:30Z|PS-L004|PS-L021|PS-L056|PS-L057|PS-L065`,
  SHA-256 `22149cc07bce7cb6f83e931deedcde1486f730accaccc2a97bf7b61d6f60c85d`, index 4 -> PS-L065.
- Integration finding: the status was stale. `work/results/r6_n21.jsonl.gz` and `summary.jsonl` already contain a
  complete n=21 run: 23,846/23,846 DEFINABLE, 0 unresolved, 0 non-definable. The earlier batch log stopped after
  beginning n=22; no full n=22/n=23 result landed. Added F05 and corrected the project state instead of duplicating
  ~20 minutes of n=21 compute.
- Verification recovery: `verification/independent_n21_2026-10-03.log` records 120/120 independently confirmed
  certificates and 120/120 rejected drop-one-character controls. Kept F05 conservative because the full 23,846
  second-verifier pass / independent shape census is not yet complete.
- Theory: read Long-Wang arXiv:2508.15533 Sec. 3.3 and 5.4-5.5 again and generalized the cherry-deletion step.
  F06 proves a cherry-packing lemma: for n>=7, the close-cherry graph is a matching; c cherries therefore contain
  ceil(c/2) pairwise 3-separated cherries. This yields the generic threshold 2r-3 cherries -> r-1 usable cherries.
  Combined with Long-Wang/Bordewich-Semple Lemmas 2-3, this gives a proof-draft r-state induction step.
- r=6 consequence: >=9 cherries -> delete five leaves and reduce n -> n-5; the infinite exceptional class is <=8
  cherries. With bases n=19..23, this would prove n_6=19 once the <=8-cherry class is constructed.
- Independent finite regression: new `work/check_cherry_packing.py`, sharing no PS-L065 tree code, generated every
  unlabelled binary shape n=7..18 (4,638 shapes total over the checked sizes); max close-cherry degree was always 1.
  At n=18, all six shapes with 9 cherries have a five-cherry separated set. Output in
  `work/check_cherry_packing.out`.
- Openness/competition: targeted same-day web searches found Li-Long arXiv:2606.06905 as the newest direct n_r source
  and no n_6 settlement. Searches for the phrases/general formula around “2r-3 cherries” found no direct match.
  Novelty of F06 remains UNVERIFIED because Bordewich-Semple 2015 full text has not been checked for this lemma.
- Ladder: remains 3. F06 is a proof draft but has not yet had an independent hostile proof audit; no level inflation.
- Next: compute lane n=22/23; theory lane enumerate <=8-cherry internal-skeleton topologies with symbolic degree-2
  path lengths and attempt a uniform five-cut-edge construction.


### Addendum — prior-art audit and second structural reduction
- Retrieved and read the full Bordewich-Semple 2015 SIAM JDM paper from the author's Canterbury page. Lemma 3.2 is
  general in r, Lemma 5.2 supplies lifting from restrictions, and the Theorem 1.2 proof is already the r=4
  separated-cherry deletion/lift/add-one-character induction. Long-Wang 2025 is the r=5 analogue. F06 is therefore
  retained as a useful r=6 reduction, **not** a standalone novelty claim.
- Added F07: strip taxa, suppress degree-2 internal vertices. A c-cherry tree becomes a reduced degree-{1,3} skeleton
  with c leaves, c-2 branch vertices, 2c-3 edges and positive integer path lengths satisfying
  n=2c+sum(l_e-1). For c<=8 there are exactly **12** unlabelled reduced topology types (counts 1,1,1,1,2,2,4 for
  c=2..8), with at most 13 length parameters.
- Independent regression `work/check_reduced_skeletons.py` checked the structural formulas on all 4,642 unlabelled
  binary tree shapes n=4..18. All passed.
- Revised next theory milestone: do not enumerate full n-leaf shapes; solve the 12 symbolic skeleton families or reduce
  each to finite parameter exceptions.
