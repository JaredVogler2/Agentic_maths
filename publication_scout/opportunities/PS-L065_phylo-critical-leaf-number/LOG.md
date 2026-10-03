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
