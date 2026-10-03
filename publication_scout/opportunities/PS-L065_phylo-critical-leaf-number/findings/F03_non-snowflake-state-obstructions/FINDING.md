# F03 State-limited obstructions beyond the snowflake at n = 3r (r = 4, 5): complete lists of non-definable shapes

Opportunity: PS-L065 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
At the tight value n = 3r, m = 3 (so every one of the n-3 internal edges must be distinguished by exactly one of the 3
characters), exhaustive search over all shapes gives:
* r = 4, n = 12: exactly 2 of 37 shapes are not defined by any 3 four-state characters: the snowflake tree
  `(((()())(()()))((()())(()()))((()())(()())))` and the non-snowflake tree
  `(((()())(()()))(()()))|(((()())(()()))(()()))` (two "double-cherry" subtrees + a cherry on each side of a central
  edge). By S3 Theorem 1 the latter IS defined by 3 characters with unrestricted states, so this is an obstruction caused
  by the state bound alone.
* r = 5, n = 15: exactly 14 of 265 shapes are not defined by 3 five-state characters: the 9 shapes with an internal
  snowflake and 5 non-snowflake shapes (indices 188, 189, 243, 252, 254 in `work/shapes_upto21.pkl`; canonical strings
  in `work/results/r5_n15.jsonl`). All 5 have 5 internal-3-star centres (internal vertices with three internal
  neighbours); 2 other shapes with 5 such centres are definable. This matches the hypothesis "(2) no 5 internal
  subtrees isomorphic to the 3-star" that Long-Wang impose in their Lemma 4 (S2 Sec. 5.2), i.e. S2 appears to have
  been aware that such trees need separate treatment; S2 does not list them.
* Pattern (observed, n = 3r, r = 4, 5): every non-definable non-snowflake shape has >= r internal-3-star centres.
  For r = 6, n = 18: random search (100 tries) left 197 of 2410 shapes unresolved: all 159 snowflake shapes, and 38
  non-snowflake shapes, all with 6 or 7 internal-3-star centres (exhaustive check not run).

These obstructions live at n = 3r < n_r and so do not affect the conjecture n_r = 3r+1 directly; they show that the
state bound creates obstructions beyond the snowflake, which is the mechanism a counterexample to Conjecture 7.1 would
have to exploit at n >= 3r+1.

## Evidence
`work/results/r4_n12.jsonl`, `work/results/r5_n15.jsonl`, `work/results/r6_n18.jsonl.gz`; classification by
`work/analyze.py` and the inline tabulation recorded in LOG.md. Non-definability per shape: all tight partitions of the
internal edges into matchings of size r-1 enumerated (4 to 32 per shape); each fails by an explicit alternative binary
tree found by SAT and re-checked quartet by quartet.

## Verification
Independent verifier (`verification/verify_independent.py nondef`, enumerates all characters chi_F over ALL edge
sets |F| <= r-1 including pendant edges, all character sets covering the internal edges by distinguished edges, and
all binary trees carrying them): confirms the 12-leaf snowflake tree (8 covering sets) and the 12-leaf non-snowflake tree
(4 covering sets) are not definable by 3 four-state characters, and the 15-leaf non-snowflake shape 188 is not
definable by 3 five-state characters (10 covering sets, 523 s); see `verification/independent_and_n23.log`. The other
four 15-leaf non-snowflake witnesses (189, 243, 252, 254) were not independently re-checked. Caveat: same agent session wrote both
implementations.

## Novelty
Not searched beyond the deep-dive sources. Bordewich-Semple 2015 (full text not read) may already exhibit the 12-leaf
non-snowflake tree; S2's Lemma 4 hypothesis suggests awareness for r = 5. Novelty class: probably rediscovery /
literature-adjacent; record as an observation only.

## Caveats and open questions
Characterize all non-definable shapes at n = 3r for general r (is it "snowflake or >= r internal-3-star centres plus
a condition"?). Not needed for the main question.

## Provenance
Agent session 2026-10-03, PS-L065 pilot. Private.

## Promotion
Not promoted.
