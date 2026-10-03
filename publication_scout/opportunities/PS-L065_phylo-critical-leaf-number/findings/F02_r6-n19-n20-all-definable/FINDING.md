# F02 r = 6: every binary tree with 19 or 20 leaves is defined by 4 six-state characters (explicit certificates)

Opportunity: PS-L065 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
For every unrooted binary tree shape with n = 19 leaves (5098 shapes) and n = 20 leaves (11020 shapes), there is an
explicit set of m = ceil((n-3)/5) = 4 characters, each with at most 6 states (edge-cut characters chi_B with B a matching
of at most 5 internal edges, the B's partitioning the internal edges), that defines the tree. Since leaf labels do not
matter (relabelling a certificate relabels the characters), this holds for all binary phylogenetic X-trees with
|X| in {19, 20}. Hence d_6(19) = 4 and d_6(20) = 4, i.e. the Semple-Steel bound is attained for r = 6 at n = 19, 20,
the first two values of the window that Li-Long's Conjecture 7.1 (n_6 = 19) requires.

Status: computationally certified by a sound procedure for every shape; independently re-checked on a sample (below).
Not a proof of n_6 = 19 (n >= 21 not covered; see STATUS.md).

## Evidence
`work/results/r6_n19.jsonl.gz`, `work/results/r6_n20.jsonl.gz` (one record per shape: canonical shape string and the 4
blocks of internal edges; vertex numbering as in `work/shapes_upto21.pkl`, regenerate deterministically with `work/count_shapes.py 21`; SHA-256 in `work/pickle_hashes.sha256`).
Certificate check per shape: 5-point quartet closure of Q(C) equals all C(n,4) quartets of T (`verification/SPEC.md`
P1, F4). Random search found a certificate within 2 random partitions for every shape (seed 1). Runtime 121 s and
351 s (one core).

## Verification
* `verification/verify_independent.py cert` (independent code: enumerates all binary trees on X carrying C convexly by
  leaf insertion with convexity pruning; checks distinguishedness from the definition) confirmed 204 of 204 sampled
  certificates for n = 19 (every 25th shape) and 111 of 111 for n = 20 (every 100th); in each case the 3-character
  subset was rejected (negative control; required by Semple-Steel). Output: `verification/independent_and_n23.log`.
* Not yet done: independent check of all 16118 certificates (estimated < 1 CPU-hour); a third check via the
  Semple-Steel chordal-completion criterion.
* Caveat: both implementations written by the same agent session (correlated).

## Novelty
Searched 2026-10-03 (deep_dive.md §2): no paper reports d_6(n) for any n; S1 (Li-Long, Jun 2026) states only
n_6 >= 19 and n_6 <= 902 (our arithmetic from their Theorem 1.1). Novelty class if it holds: new result (finite
evidence for Conjecture 7.1 at r = 6), but of minor weight on its own because slack cases (m(r-1) > n-3) appear easy.

## Caveats and open questions
* r-state = at most 6 states (S1). Whether exactly-6-state characters also suffice was not checked.
* The hard case is expected at the tight value n = 23 (m(r-1) = n-3 = 20), see F04.

## Provenance
Agent session 2026-10-03, PS-L065 pilot. Reproduce: `cd work && python3 count_shapes.py 21 && python3 search.py 6 19 300 1 0`.
Private.

## Promotion
Not promoted.
