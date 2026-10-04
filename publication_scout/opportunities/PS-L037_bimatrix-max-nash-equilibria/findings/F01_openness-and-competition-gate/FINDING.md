# F01 Openness and competition gate: maximum Nash-equilibrium numbers for 4x6, 4xn, 5x6, 6x6

Opportunity: PS-L037 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
As of 2026-10-04 (before F03), the exact maximum number of Nash equilibria of a nondegenerate d x n bimatrix game is
stated in print only for d <= 3 (all n), for n x n with n <= 5, and for 4 x 5 (= 17, arXiv:2609.24878 Thm 9). For
4 x 6 the literature has: lower bound 29 (Thm 8/(16): 30 equilibria incl. the artificial one, from dual cyclic
polytopes with the swap labelling), upper bound 34 from the Quint-Shubik / Upper Bound Theorem count (n^2+5n+2)/2,
reduced to 33 by parity (Prop. 2(a)); Theorem 10 proves 29 optimal only among dual-cyclic polytope pairs; Conjecture
16 (all even d, n) predicts 29. 6 x 6: >= 75 (76 incl. artificial), optimal among dual-cyclic pairs (Thm 11), general
maximum open. 5 x 6: >= 37 from Thm 12 (σ(2,3)+σ(2,2) = 25+13 = 38 incl. artificial; my arithmetic from (24), not
stated in S1). 4 x n for n >= 6: open, lower bound n^2/2+2n−1 (even n). Observed by reading, not proved.

## Evidence
S1 read in full (all 32 pages), S2 relevant sections, S3 classification statement (`literature/sources.md`, quotes there).

## Verification
Single agent. arXiv listing: 2609.24878 has only v1 (21 Sep 2026). arXiv API newest abstracts with "Nash
equilibria"+"bimatrix" (to 2026-10-04): nothing newer on equilibrium numbers. One web search: nothing on 4x6.
Not done: Semantic Scholar/OpenAlex citing-works list of S1 (13 days old, unlikely to have citations); author pages.

## Novelty
Novelty class (§10): literature identification of the open status (not a result).

## Caveats and open questions
**Competition / priority risk: high.** Ickstadt–Theobald–von Stengel posted S1 13 days ago, hold the code and the
Firsching data, and S1's proof of Thm 9 is exactly the method of F03 one size up. They promise "The code and the data
used in the proof will be made public." They could post 4 x 6 at any time; it may already be in their pipeline.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04, autonomous run. Private.

## Promotion
Not promoted.
