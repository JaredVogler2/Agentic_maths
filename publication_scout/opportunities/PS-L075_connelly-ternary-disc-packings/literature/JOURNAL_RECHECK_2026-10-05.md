# PS-L075 Computational Geometry journal recheck — 2026-10-05

Purpose: attack the one remaining primary-source blocker for the cases 78/123 novelty audit.

## Publisher-hosted journal abstract

The ScienceDirect record for Fernique–Pchelina, *Density of triangulated ternary disc packings*, **Computational Geometry 115 (2023) 102032**, now exposes enough of the publisher abstract to confirm the final journal-level totals:

- 16 radius pairs are established as densest ternary triangulated cases;
- 16 other pairs have a densest triangulated packing using only two sizes;
- **45** radius pairs admit a non-triangulated packing denser than the triangulated candidate.

Source checked 2026-10-05:
https://www.sciencedirect.com/science/article/pii/S0925772123000666

This is important because the arXiv/SoCG version used an earlier 40-counterexample total, while Pchelina's later thesis records 45.

## Cross-check against later author sources

The later thesis, already read in full in this repository, lists the 45 counterexample case numbers and excludes **78** and **123**; it separately lists 78 and 123 among the unresolved cases. Its appendix groups known counterexamples by binary sources b1 and b3–b9/A/B, with no b2-derived counterexample.

The 2026 author survey/talk material already audited also continues to say "45 counterexamples".

Thus the new publisher-level total of 45 aligns with the later thesis rather than revealing an unseen larger journal set.

## What remains inaccessible

The full Computational Geometry article body / case list is still not readable in this environment, and searching the publisher page does not expose the internal occurrences of "78", "123" or "b2".

Therefore the strict O1 criterion from the prior novelty audit is **not yet satisfied**.

## Updated verdict

**BLOCKED on one literal primary-source list check, with residual collision risk now very low.**

The evidence chain is now:

1. publisher journal abstract -> 45 total counterexamples;
2. later thesis by the same author -> exactly 45 listed, not including 78/123, and explicitly treats 78/123 as open;
3. later 2025/2026 author material -> still reports 45;
4. no readable source found applying b2 to cases 78/123.

It would be highly anomalous for the journal paper to contain 78/123 among its 45 while the later thesis gives a different 45-case list and calls those cases open, but that possibility has not been eliminated by direct inspection.

### Remaining level-8 gate

A human/institutional-access reader should open DOI 10.1016/j.comgeo.2023.102032 and search the full article for:
- "78"
- "123"
- "b2"
- "counter"

Record whether 78/123 occur in the journal counterexample list and whether any counterexample is derived from b2.

If absent, the novelty label can move to APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW; if present, F01/F04 collide with prior art.
