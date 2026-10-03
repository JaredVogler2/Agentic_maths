# F05 — r = 6, n = 21: all 23,846 binary tree shapes have four-character certificates

Opportunity: PS-L065 · Date: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track: P

## Claim

For every unlabelled unrooted binary phylogenetic tree shape with 21 leaves, the committed search found a set of four
characters, each using at most six states, whose quartet closure defines the tree. The run covered all 23,846 shapes.

This is the next finite base case toward the Li–Long conjecture (n_6=19). It was produced by an earlier 2026-10-03
program run but was not propagated into PS-L065's README/STATUS/card; the present randomized run recovered and
integrated the stranded result rather than recomputing it.

## Evidence

Primary committed artifacts:

- `work/results/r6_n21.jsonl.gz`: one record per shape, including the explicit edge-block certificate.
- `work/results/summary.jsonl`: final n=21 record:
  `shapes_checked=23846, definable=23846, not_definable=0, unresolved=0, tries=300, seed=1, seconds=1243.2`.
- `work/run_batch3.sh` and `work/run_batch3.log`: exact command and run transcript.
- `work/phylo.py` / `work/search.py`: shape generation, character construction, quartet closure, and exact fallback.
- `verification/independent_n21_2026-10-03.log`: a separate definition-level implementation checked 120 certificates;
  all 120 defined the intended tree, and all 120 controls obtained by dropping a character were rejected.

The independent verifier shares no code with the search implementation and checks convexity, distinguished interior
edges, and uniqueness by independently enumerating binary trees on which the characters are convex.

## What is and is not established

Established computationally: the primary enumeration contains 23,846 distinct shape records and every record carries a
positive certificate accepted by the primary exact checker; an independent implementation confirmed 120 certificates
and 120 negative controls.

Still needed before calling the exhaustive claim independently verified at the strongest level:

1. an independent census/reconstruction of the full 23,846-shape universe, and
2. either a full second-verifier pass over all certificates or a mathematically justified certificate compression.

Accordingly this finding remains `CANDIDATE_CONSTRUCTION`, not `INDEPENDENTLY_VERIFIED_CANDIDATE`.

## Consequence

The exhaustive r=6 base window is now complete for n=19,20,21. The still-missing finite cases are n=22 and n=23.
